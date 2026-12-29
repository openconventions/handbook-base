"""Tests of phase 2 for handbook-base: the reference kit, an opt-in pack of components for the reference
implementation, and the delivery `fetched`, a file that stays in the handbook release for tools that
fetch it from the tagged release."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import test_handbook
from test_handbook import ROOT, Org, run

REFERENCE = ["check-script", "check-workflow", "claude-md", "claude-settings", "envrc", "git-hooks", "gitignore",
             "nix-flake", "renovate-config", "renovate-preset"]


def tearDownModule():
    test_handbook.tearDownModule()  # every error the tests provoke carries a hint


class ReferenceKitTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "agents", "software", "reference"]')
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nupdate_schedule = "monthly"\n'
                      'min_release_days = "5"\n'
                      'ci_runs = "releases-and-updates"')
        self.repo = self.org.repos / "website"
        code, _, err = run("build", self.org.profile, "--out", self.repo / "external/handbook")
        self.assertEqual(code, 0, err)
        self.release = self.repo / "external/handbook"

    def kit(self):
        return {c["id"]: c for c in json.loads((self.release / "kit.json").read_text())["components"]}

    def test_the_reference_pack_is_opt_in(self):
        code, out, _ = run("check", test_handbook.PROFILE)
        self.assertEqual(code, 0, out)
        self.assertIn("and 7 kit components", out)  # the fixture does not adopt it
        self.assertTrue(set(REFERENCE) <= set(self.kit()))

    def test_a_release_component_ships_only_in_the_release(self):
        preset = self.kit()["renovate-preset"]
        self.assertEqual((preset["delivery"], preset["targets"]), ("fetched", []))
        data = json.loads((self.release / "kit/renovate-preset/default.json").read_text())
        self.assertIn("schedule:monthly", data["extends"])
        self.assertEqual(data["packageRules"][0]["minimumReleaseAge"], "5 days")
        config = json.loads((self.release / "kit/renovate-config/renovate.json").read_text())
        self.assertEqual(config["extends"], ["github>example-co/handbook//dist/kit/renovate-preset/default#v1.0.0"])

    def test_templates_take_the_parameters(self):
        workflow = (self.release / "kit/check-workflow/check.yml").read_text()
        self.assertIn('on: { push: { branches: ["renovate/**"], tags: ["v*"] }, workflow_dispatch: {} }\n', workflow)
        self.assertIn("      - run: nix develop --command scripts/check\n", workflow)
        self.assertIn("group: check-${{ github.ref }}", workflow)  # an expression of the workflow stays
        self.assertIn('handbook_dir="external/handbook/"', (self.release / "kit/check-script/check").read_text())

    def test_apply_delivers_the_files_and_leaves_the_preset_in_the_release(self):
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        for path in ("scripts/check", ".github/workflows/check.yml", "CLAUDE.md", ".claude/settings.json",
                     ".envrc", ".gitignore", "flake.nix", "renovate.json"):
            self.assertTrue((self.repo / path).is_file(), path)
            self.assertFalse((self.repo / path).is_symlink(), path)
        self.assertTrue(os.access(self.repo / "scripts/check", os.X_OK))
        self.assertEqual(os.readlink(self.repo / ".githooks/commit-msg"),
                         "../external/handbook/kit/git-hooks/commit-msg")
        self.assertEqual((self.repo / "CLAUDE.md").read_text(), "@AGENTS.md\n")
        delivered = {p.relative_to(self.repo).as_posix() for p in self.repo.rglob("default.json")}
        self.assertEqual(delivered, {"external/handbook/kit/renovate-preset/default.json"})
        self.assertEqual(run("apply", self.repo, "--check")[0], 0)
        code, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks", "--verbose")
        links = [line for line in out.split("\n") if line.startswith("- Kit-Links:")]
        self.assertEqual(len(links), 1, out)
        self.assertIn("`renovate.json` Kopie", links[0])
        self.assertNotIn("renovate-preset", links[0])

    def test_the_check_script_verifies_the_releases_and_fails_until_the_gate_is_added(self):
        run("apply", self.repo)
        result = subprocess.run(["bash", self.repo / "scripts/check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("SEC-2", result.stdout + result.stderr)  # an error of the audit stops the gate first
        self.assertNotIn("the real gate is not set up yet", result.stderr)
        declaration = self.repo / "repository.toml"
        declaration.write_text(re.sub(r'\[\[explanation\]\]\nrule = "SEC-2"\nreason = .*\n', "", declaration.read_text()))
        result = subprocess.run(["bash", self.repo / "scripts/check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("the real gate is not set up yet", result.stderr)
        (self.release / "rules.json").write_text("{}")
        result = subprocess.run(["bash", self.repo / "scripts/check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("the real gate is not set up yet", result.stderr)  # the verification stops it first

    def test_a_public_repository_gets_no_release_notes_in_pull_requests(self):
        declaration = self.repo / "repository.toml"  # visibility = "public"
        self.assertEqual(run("apply", self.repo)[0], 0)
        public = json.loads((self.repo / "renovate.json").read_text())
        self.assertEqual(public["fetchChangeLogs"], "off")
        code, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks", "--verbose")
        self.assertNotIn("| website/renovate.json |", out)  # equals the file for its visibility
        (self.repo / "renovate.json").unlink()
        declaration.write_text(declaration.read_text().replace('"public"', '"private"'))
        self.assertEqual(run("apply", self.repo)[0], 0)
        private = json.loads((self.repo / "renovate.json").read_text())
        self.assertEqual({**private, "fetchChangeLogs": "off"}, public)
        self.assertNotIn("fetchChangeLogs", private)

    def test_one_path_has_two_targets_only_with_two_visibilities(self):
        target = 'path = "x.json"\n{}\n[[targets]]\nsource = "preset.json"\npath = "x.json"\n{}'
        public, private = ('visibility = "public"\n', 'visibility = "private"\n')
        self.assertEqual(self.own_component("scaffold", target.format(public, private))[0], 0)
        for first, second in (("", ""), (public, public), (public, "")):
            code, out, _ = self.own_component("scaffold", target.format(first, second))
            self.assertEqual(code, 1, out)
            self.assertIn("target x.json is also a target of x-preset", out)
        third = "\n[[targets]]\nsource = \"preset.json\"\npath = \"x.json\"\n" + public
        self.assertEqual(self.own_component("scaffold", target.format(public, private + third))[0], 1)

    def own_component(self, delivery, target, replaces=None):
        component = self.org.profile / "kit/x-preset"
        component.mkdir(parents=True, exist_ok=True)
        (component / "preset.json").write_text("{}\n")
        (component / "component.toml").write_text(
            'id = "x-preset"\nkind = "config"\npack = "reference"\ndescription = "A preset."\nlicence = "CC0-1.0"\n'
            'applies_to = { kind = ["all"], visibility = ["all"] }\n'
            f'delivery = "{delivery}"\n' + (f'replaces = "{replaces}"\n' if replaces else "")
            + f'\n[[targets]]\nsource = "preset.json"\n{target}')
        return run("check", self.org.profile)

    def test_a_fetched_component_names_no_path(self):
        code, out, _ = self.own_component("fetched", 'path = "preset.json"\n')
        self.assertEqual(code, 1, out)
        self.assertIn("delivery fetched: a target names only its source", out)

    def test_other_deliveries_need_a_path(self):
        code, out, _ = self.own_component("scaffold", "")
        self.assertEqual(code, 1, out)
        self.assertIn("'path' is a required property", out)

    def test_a_fetched_component_cannot_be_replaced(self):
        code, out, _ = self.own_component("fetched", "", replaces="renovate-preset")
        self.assertEqual(code, 1, out)
        self.assertIn("replaces renovate-preset, whose delivery is fetched", out)

    def test_no_component_replaces_a_fetched_one(self):
        code, out, _ = self.own_component("scaffold", 'path = "preset.json"\n', replaces="renovate-preset")
        self.assertEqual(code, 1, out)
        self.assertIn("replaces renovate-preset, whose delivery is fetched", out)

    def test_a_fetched_component_replaces_nothing(self):
        code, out, _ = self.own_component("fetched", "", replaces="gitignore")
        self.assertEqual(code, 1, out)
        self.assertIn("replaces gitignore, but its own delivery is fetched", out)

    def test_release_name_is_built_in(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nrelease_name = "other/handbook"')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1, out)
        self.assertIn("params.release_name: a built-in parameter", out)


class EmojiStyleTest(unittest.TestCase):
    def test_generated_pages_follow_the_parameter_unless_settings_say_otherwise(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.edit("handbook.toml", r"^\[params\]$", '[params]\nemoji_style = "guided"')
        org.append("handbook.toml", '\n[settings.docs.emoji]\nhandbook = "📘"\n')
        dist = org.root / "dist"
        code, _, err = run("build", org.profile, "--out", dist)
        self.assertEqual(code, 0, err)
        self.assertIn("\n# 📘 Handbuch von Example Co\n", (dist / "docs/handbook.md").read_text())
        org.edit("handbook.toml", r"^\[settings.docs.emoji\]$", '[settings.docs]\nemoji_style = "none"\n\n'
                 "[settings.docs.emoji]")
        code, _, err = run("build", org.profile, "--out", dist)
        self.assertEqual(code, 0, err)
        self.assertIn("\n# Handbuch von Example Co\n", (dist / "docs/handbook.md").read_text())


class MigrationAndPagesTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def test_retired_and_a_catalogue_id_with_the_same_name(self):
        self.org.write("CHANGELOG.md", "# Changelog\n\n## [1.0.0]\n\n### Migration\n\n- IDs: see the table.\n")
        listing = self.org.root / "old-ids.txt"
        listing.write_text("HW-1\nENV-5 -> retired\nDOC-7\n")
        code, out, _ = run("check", self.org.profile, "--since", listing)
        self.assertEqual(code, 0, out)
        self.assertIn("3 old ID(s): 2 kept, 0 mapped, 1 retired", out)
        self.assertIn('DOC-7 counts as kept, because the catalogue has a rule DOC-7: "', out)

    def test_an_own_page_takes_its_emoji_on_the_page_for_people(self):
        self.org.write("pages/new-repository.md", "# Repository anlegen\n\nSo geht es.\n")
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nemoji_style = "guided"')
        self.org.append("handbook.toml", '\n[settings.docs.emoji]\nnew-repository = "🚀"\n')
        dist = self.org.root / "dist"
        code, _, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err)
        self.assertTrue((dist / "docs/new-repository.md").read_text().split("\n")[2].startswith("# 🚀 Repository "))
        self.assertIn("\n# Repository anlegen\n", (dist / "agents/new-repository.md").read_text())


class CatalogueTest(unittest.TestCase):
    def test_no_rule_carries_the_removed_fields(self):
        """Every catalogue rule can be amended (decision 0031), so extensible is no field of a rule any more."""
        for path in sorted((ROOT / "catalog/rules").glob("*/*.en.md")):
            meta = tomllib.loads(path.read_text().split("+++")[1])
            self.assertNotIn("extensible", meta, path.name)
        schema = json.loads((ROOT / "schemas/v1/rule.schema.json").read_text())
        self.assertNotIn("extensible", schema["properties"])

    def test_every_catalogue_rule_can_be_amended(self):
        org = test_handbook.Org()
        self.addCleanup(org.cleanup)
        for rule in ("PRE-1", "AGT-4", "SEC-1", "SEC-2"):  # once closed to amendments
            org.write(f"amend/{rule}.de.md", f'+++\nrule = "{rule}"\n+++\n\nExample Co ergänzt {rule}.\n')
        code, out, _ = run("check", org.profile)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("is a MUST rule: its amendment may only add obligations"), 3, out)


class GitHooksTest(unittest.TestCase):
    HOOK = ROOT / "kit/git-hooks/commit-msg"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", self.repo], check=True)

    def folder(self):
        """Another temporary folder, outside the repository."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def commit_msg(self, message):
        path = self.repo / "MSG"
        path.write_text(message)
        return subprocess.run(["sh", self.HOOK, path], cwd=self.repo, capture_output=True, text=True).returncode

    def test_conventional_commits(self):
        for message in ("feat(api): add the export\n", "fix!: drop the old flag\n\nBREAKING CHANGE: gone.\n",
                        "# comment\ndocs: explain the setup\n", "Merge branch 'main'\n", "fixup! feat: x\n"):
            self.assertEqual(self.commit_msg(message), 0, message)
        for message in ("Add the export\n", "feat: add the export.\n", "feature: add\n", "feat:no space\n"):
            self.assertEqual(self.commit_msg(message), 1, message)

    def test_own_types_from_git_config(self):
        self.assertEqual(self.commit_msg("content: new page\n"), 1)
        subprocess.run(["git", "config", "handbook.commitTypes", "content design"], cwd=self.repo, check=True)
        self.assertEqual(self.commit_msg("content: new page\n"), 0)

    def test_pre_commit_protects_main_only_when_asked(self):
        hook = ROOT / "kit/git-hooks/pre-commit"
        subprocess.run(["git", "checkout", "-q", "-b", "main"], cwd=self.repo, check=True)
        self.assertEqual(subprocess.run(["sh", hook], cwd=self.repo).returncode, 0)
        subprocess.run(["git", "config", "handbook.protectMain", "true"], cwd=self.repo, check=True)
        self.assertEqual(subprocess.run(["sh", hook], cwd=self.repo, capture_output=True).returncode, 1)
        subprocess.run(["git", "checkout", "-q", "-b", "fix/typo"], cwd=self.repo, check=True)
        self.assertEqual(subprocess.run(["sh", hook], cwd=self.repo).returncode, 0)

    def shell_hook(self, folder, **env):
        """Runs the shellHook of the kit's flake as nix develop does; returns (core.hooksPath, output)."""
        script = re.search(r"shellHook = ''\n(.*?)\n *'';", (ROOT / "kit/nix-flake/flake.nix").read_text(), re.S)[1]
        for options in ("-eu", "-euo pipefail"):
            done = subprocess.run([shutil.which("bash"), *options.split(), "-c", script + "\necho alive"], cwd=folder,
                                  env={**os.environ, **env}, capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stdout), (0, "alive\n"), done.stderr)
        path = subprocess.run(["git", "config", "--local", "core.hooksPath"], cwd=folder, capture_output=True, text=True)
        return path.stdout.strip(), done.stderr

    def set_hooks(self, path):
        subprocess.run(["git", "config", "core.hooksPath", str(path)], cwd=self.repo, check=True)

    def test_the_dev_shell_sets_and_repairs_the_hooks_path(self):
        self.assertEqual(self.shell_hook(self.repo), ("", ""))  # no hooks in this checkout yet
        (self.repo / ".githooks").mkdir()
        self.assertEqual(self.shell_hook(self.repo), (".githooks", ""))
        self.assertEqual(self.shell_hook(self.repo), (".githooks", ""))
        for gone in ("external/handbook/hooks", self.repo / "gone folder"):
            self.set_hooks(gone)
            self.assertEqual(self.shell_hook(self.repo), (".githooks", ""))
        (self.repo / "own hooks").mkdir()
        self.set_hooks("own hooks")
        self.assertEqual(self.shell_hook(self.repo), ("own hooks", ""))  # a folder that exists is a choice

    def test_the_dev_shell_acts_only_in_the_root_of_a_worktree(self):
        nested = self.repo / "templates/new"  # a folder with hooks of its own, inside another repository
        (nested / ".githooks").mkdir(parents=True)
        self.assertEqual(self.shell_hook(nested), ("", ""))
        outside = self.folder() / "no repository"
        (outside / ".githooks").mkdir(parents=True)
        self.assertEqual(self.shell_hook(outside), ("", ""))
        self.assertEqual(self.shell_hook(outside, PATH="/nowhere"), ("", ""))  # without Git

    def test_the_dev_shell_keeps_the_hooks_of_a_submodule(self):
        git = ["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "-c", "commit.gpgsign=false",
               "-c", "protocol.file.allow=always"]
        subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "chore: x"], cwd=self.repo, check=True)
        outer = self.folder() / "outer"
        subprocess.run(["git", "init", "-q", outer], check=True)
        subprocess.run([*git, "submodule", "--quiet", "add", self.repo, "part"], cwd=outer, check=True, capture_output=True)
        part = outer / "part"
        for folder in (".githooks", "own hooks"):
            (part / folder).mkdir()
        subprocess.run(["git", "config", "core.hooksPath", "own hooks"], cwd=part, check=True)
        self.assertEqual(self.shell_hook(part), ("own hooks", ""))
        (part / "own hooks").rmdir()
        self.assertEqual(self.shell_hook(part), (".githooks", ""))

    def test_the_dev_shell_leaves_hooks_that_another_worktree_uses(self):
        git = ["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "-c", "commit.gpgsign=false"]
        subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "chore: x"], cwd=self.repo, check=True)
        linked = self.repo / "worktrees/new hooks"
        subprocess.run([*git, "worktree", "add", "-q", "-b", "new", linked], cwd=self.repo, check=True, capture_output=True)
        old = self.repo / "external/handbook/hooks"  # the main checkout still has the former folder
        old.mkdir(parents=True)
        (linked / ".githooks").mkdir()
        self.set_hooks("external/handbook/hooks")
        path, output = self.shell_hook(linked)
        self.assertEqual(path, "external/handbook/hooks")
        self.assertIn("do not run here", output)
        self.assertEqual(self.shell_hook(self.repo)[0], "external/handbook/hooks")
        old.rmdir()  # the main checkout moved too: the shared setting follows from either of them
        self.assertEqual(self.shell_hook(linked), (".githooks", ""))


class ChecksTest(unittest.TestCase):
    """The checks of the kit, run as the audit runs them: isolated, with the repository as argument."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def check(self, component, options=None):
        command = [sys.executable, "-I", "-B", ROOT / "kit" / component / "check.py", self.repo]
        if options is not None:
            command += ["--options", json.dumps(options)]
        done = subprocess.run(command, capture_output=True, text=True)
        result = json.loads(done.stdout)
        self.assertEqual((result["tool"], result["command"]), (component, "check"))
        self.assertEqual(done.returncode, 0 if result["ok"] else 1, done.stdout)
        return [(f["level"], f["where"], f["message"]) for f in result["findings"]]

    def test_no_secret_files(self):
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.write(".env.example", "TOKEN=\n")
        self.write("app/.env.example", "TOKEN=\n")
        self.write("id_ed25519.pub", "ssh-ed25519 AAAA\n")
        self.write("certs/ca.pem", "-----BEGIN CERTIFICATE-----\nMIIB\n-----END CERTIFICATE-----\n")
        self.assertEqual(self.check("no-secret-files"), [])
        self.write(".env.production", "TOKEN=secret\n")
        self.write("deploy/server.key", "-----BEGIN PRIVATE KEY-----\nMIIE\n-----END PRIVATE KEY-----\n")
        self.write("android/release.jks", "binary")
        self.write("ignored/.env", "TOKEN=secret\n")
        self.write(".gitignore", "ignored/\n")
        found = self.check("no-secret-files")
        self.assertEqual([(level, where) for level, where, _ in found],
                         [("error", ".env.production"), ("error", "android/release.jks"),
                          ("error", "deploy/server.key")])

    def test_no_secret_files_cannot_run_on_a_broken_working_tree(self):
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.write(".env", "TOKEN=secret\n")
        subprocess.run(["git", "-C", self.repo, "add", ".env"], check=True)
        (self.repo / ".git/index").write_bytes(b"broken")
        done = subprocess.run([sys.executable, "-I", "-B", ROOT / "kit/no-secret-files/check.py", self.repo],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 2, done.stdout)
        result = json.loads(done.stdout)
        self.assertFalse(result["ok"])
        self.assertIn("git ls-files failed", result["findings"][0]["message"])

    def test_no_secret_files_runs_no_program_of_the_repository(self):
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        marker = Path(self.tmp.name) / "ran"
        subprocess.run(["git", "-C", self.repo, "config", "core.fsmonitor", f"touch {marker}"], check=True)
        self.check("no-secret-files")
        self.assertFalse(marker.exists())

    def test_no_secret_files_cannot_run_where_git_distrusts_the_owner(self):
        """git refuses a working tree of another owner ("dubious ownership", exit 128, nothing on stdout);
        that is no answer, so the check could not run instead of passing as "no working tree"."""
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.write(".env", "TOKEN=secret\n")
        bin_dir = Path(self.tmp.name) / "bin"
        bin_dir.mkdir()
        fake = bin_dir / "git"
        fake.write_text("#!/bin/sh\necho \"fatal: detected dubious ownership in repository at '$PWD'\" >&2\nexit 128\n")
        fake.chmod(0o755)
        done = subprocess.run([sys.executable, "-I", "-B", ROOT / "kit/no-secret-files/check.py", self.repo],
                              capture_output=True, text=True, env={**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"})
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertIn("dubious ownership", json.loads(done.stdout)["findings"][0]["message"])

    def test_no_secret_files_outside_git_is_a_note(self):
        self.assertEqual(self.check("no-secret-files"), [("note", ".", "was not checked: it is no Git working tree")])

    def test_renovate_pin(self):
        self.write("external/handbook/manifest.json", json.dumps({"name": "example-co/handbook", "version": "1.4.0"}))
        preset = "github>example-co/handbook//dist/kit/renovate-preset/default"
        self.write("renovate.json", json.dumps({"extends": [f"{preset}#v1.4.0"]}))
        [(level, _, message)] = self.check("renovate-pin", {"handbook_dir": "external/handbook/"})
        self.assertIn("ships no Renovate preset", message)  # the release lacks kit/renovate-preset/
        self.write("renovate.json", json.dumps({"extends": [f"{preset}#v1.3.0"]}))
        found = self.check("renovate-pin", {"handbook_dir": "external/handbook/"})
        self.assertEqual([level for level, _, _ in found], ["warning", "warning"])
        self.assertIn("but the vendored handbook release is 1.4.0", found[1][2])
        self.write("renovate.json", json.dumps({"extends": ["github>other-example-co/handbook//x#v1.4.0"]}))
        self.assertIn("does not extend the Renovate preset", self.check("renovate-pin")[-1][2])
        self.write("external/handbook/kit/renovate-preset/default.json", "{}")
        self.write("renovate.json", json.dumps({"extends": [f"{preset}#v1.4.0"]}))
        self.assertEqual(self.check("renovate-pin"), [])

    def test_a_public_repository_says_whether_pull_requests_carry_release_notes(self):
        self.write("external/handbook/manifest.json", json.dumps({"name": "example-co/handbook", "version": "1.4.0"}))
        self.write("external/handbook/kit/renovate-preset/default.json", "{}")
        config = {"extends": ["github>example-co/handbook//dist/kit/renovate-preset/default#v1.4.0"]}
        self.write("renovate.json", json.dumps(config))
        self.write("repository.toml", 'name = "website"\nkind = ["code"]\nvisibility = "private"\n')
        self.assertEqual(self.check("renovate-pin"), [])
        self.write("repository.toml", 'name = "website"\nkind = ["code"]\nvisibility = "public"\n')
        [(level, where, message)] = self.check("renovate-pin")
        self.assertEqual((level, where), ("warning", "renovate.json"))
        self.assertIn("release notes of private repositories", message)
        for value in ("off", "pr"):  # either is an answer
            self.write("renovate.json", json.dumps({**config, "fetchChangeLogs": value}))
            self.assertEqual(self.check("renovate-pin"), [])

    def test_hooks_path(self):
        self.assertEqual([level for level, _, _ in self.check("hooks-path")], ["note", "warning", "warning"])
        self.write("flake.nix", "shellHook = ''\n  git config core.hooksPath .githooks\n'';\n")
        self.write(".githooks/commit-msg", "#!/bin/sh\n")
        [(level, _, message)] = self.check("hooks-path")  # a copy without .git
        self.assertEqual((level, message), ("note", "is no Git working tree, so core.hooksPath was not checked"))
        git = ["git", "-C", self.repo]
        subprocess.run([*git, "init", "-q"], check=True)
        self.assertEqual(self.check("hooks-path"), [])  # unset, as in CI
        subprocess.run([*git, "config", "core.hooksPath", "external/handbook/hooks"], check=True)
        [(level, _, message)] = self.check("hooks-path")
        self.assertEqual(level, "warning")
        self.assertIn("core.hooksPath names external/handbook/hooks, which does not exist here", message)
        (self.repo / "external/handbook/hooks").mkdir(parents=True)
        self.assertEqual(self.check("hooks-path"), [])

    def test_workflow_pins(self):
        good = ("permissions:\n  contents: read\nconcurrency:\n  group: ci\njobs:\n  check:\n    timeout-minutes: 20\n"
                "    steps:\n      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1\n"
                "        with:\n          persist-credentials: false\n      - uses: ./.github/actions/local\n"
                "  release:\n    uses: example-co/ci/.github/workflows/release.yml@3d3c42e5aac5ba805825da76410c181273ba90b1\n")
        self.write(".github/workflows/check.yml", good)
        self.assertEqual(self.check("workflow-pins"), [])
        self.write(".github/workflows/check.yml", (ROOT / "kit/check-workflow/check.yml").read_text()
                   .replace("{{check_on}}", "push").replace("{{check_command}}", "scripts/check"))
        self.assertEqual(self.check("workflow-pins"), [])  # the kit's own workflow
        self.write(".github/workflows/release.yaml", "jobs:\n  release:\n    uses: example-co/ci/.github/workflows/"
                   "release.yml@main\n")
        found = self.check("workflow-pins")
        self.assertEqual([where for _, where, _ in found], [".github/workflows/release.yaml",
                                                            ".github/workflows/release.yaml:3",
                                                            ".github/workflows/release.yaml"])
        self.assertIn("sets no concurrency", found[2][2])
        # an unpinned action and a token without permissions are errors (the audit lowers them for CI-2)
        self.assertEqual([level for level, _, _ in found], ["error", "error", "warning"])
        (self.repo / ".github/workflows/release.yaml").unlink()
        self.write(".github/workflows/check.yml", good.replace("    timeout-minutes: 20\n", "").replace(
            "        with:\n          persist-credentials: false\n", "        with:\n          fetch-depth: 0\n"))
        found = self.check("workflow-pins")
        self.assertEqual([(level, where, message.split(",")[0]) for level, where, message in found],
                         [("warning", ".github/workflows/check.yml:6", "job check sets no timeout-minutes"),
                          ("warning", ".github/workflows/check.yml:8", "checks out with persist-credentials left on")])

    def test_deny_rules(self):
        self.assertEqual(self.check("deny-rules")[0][2], "is missing")
        settings = json.loads((ROOT / "kit/claude-settings/settings.json").read_text())
        self.write(".claude/settings.json", json.dumps(settings))
        self.assertEqual(self.check("deny-rules"), [])
        settings["permissions"]["deny"].remove("Read(**/.env)")
        self.write(".claude/settings.json", json.dumps(settings))
        self.assertIn("does not deny Read(**/.env)", self.check("deny-rules")[0][2])
        for broken in ({"permissions": []}, {"permissions": {"deny": "Read(**/.env)"}}, []):
            self.write(".claude/settings.json", json.dumps(broken))
            self.assertIn("is no settings file", self.check("deny-rules")[0][2], broken)

    def test_deny_rules_accept_a_repository_that_denies_more(self):
        kit = json.loads((ROOT / "kit/claude-settings/settings.json").read_text())["permissions"]["deny"]

        def check(deny):
            self.write(".claude/settings.json", json.dumps({"permissions": {"deny": deny}}))
            return self.check("deny-rules")

        self.assertEqual(check([rule for rule in kit if "(!" not in rule]), [])  # an exemption is never missing
        broad = ["Read(**/.env*)", "Edit(.env*)", "Read(**/*.p*)", "Bash(sops:*)", "Bash(* sops *)"]
        covered = [rule for rule in kit if rule.startswith(("Read(**/.env", "Edit(**/.env", "Read(**/*.p", "Bash(sops",
                                                            "Bash(* sops"))]
        self.assertEqual(check([rule for rule in kit if rule not in covered] + broad), [])
        self.assertEqual(check(["Read", "Edit", "Bash"]), [])
        self.assertIn("does not deny Read(**/.env.*), Read(**/*.pem)", check(["Read(**/.env)", "Read(*/.env.*)",
                      "Read(!**/*.pem)", "Edit(**/*.pem)", "Read(**/*.key)", 1])[0][2])
        # A pattern of the project says nothing about the root of the system or the home folder.
        for lost in ("Read(//etc/ssh/ssh_host_*_key)", "Read(~/.config/sops/**)"):
            [(level, _, message)] = check([rule for rule in kit if rule != lost] + ["Read(**/sops/**)"])
            self.assertEqual((level, message.rsplit(": ", 1)[1]), ("note", lost))
        self.assertEqual(check([rule for rule in kit if "/etc/ssh/" not in rule] + ["Read(//etc/**)", "Edit(//etc/**)"]), [])
        # An exemption takes back what stands before it.
        for exemption in ("Read(!**/.env)", "Read(!.env*)"):
            self.assertIn("does not deny Read(**/.env)", check([*kit, exemption])[0][2])
        self.assertEqual(check(["Read(!**/.env)", *kit]), [])
        note = check([rule for rule in kit if rule != "Bash(age -d *)"])
        self.assertEqual([level for level, _, _ in note], ["note"])
        self.assertIn(": Bash(age -d *)", note[0][2])

    def test_update_gate(self):
        template = (ROOT / "kit/check-workflow/check.yml").read_text()
        workflow = template.replace("{{check_on}}", '{ push: { branches: ["renovate/**"], tags: ["v*"] }, '
                                    'workflow_dispatch: {} }').replace("{{check_command}}", "scripts/check")
        self.write(".github/workflows/check.yml", workflow)
        self.write("renovate.json", "{}")
        self.assertEqual(self.check("update-gate", {"check_command": "scripts/check"}), [])
        self.write(".github/workflows/check.yml", workflow.replace(
            "      - run: nix develop --command scripts/check", "      - if: false\n        run: scripts/check"))
        found = self.check("update-gate", {"check_command": "scripts/check"})
        self.assertEqual([(level, message) for level, _, message in found],
                         [("error", "has no unconditional step that runs the whole gate")])  # a real defect
        self.write(".github/workflows/check.yml", "jobs: [unclosed\n")
        self.assertEqual([level for level, _, _ in self.check("update-gate")], ["warning"])  # unreadable
        (self.repo / ".github/workflows/check.yml").unlink()
        (self.repo / ".github/workflows/check.yml").mkdir()  # a folder is no workflow file
        self.assertEqual([level for level, _, _ in self.check("update-gate")], ["warning"])
        (self.repo / ".github/workflows/check.yml").rmdir()
        if os.name == "posix" and Path("/dev/zero").exists():  # a link to an endless file is never read
            (self.repo / ".github/workflows/check.yml").symlink_to("/dev/zero")
            self.assertEqual([level for level, _, _ in self.check("update-gate")], ["warning"])
            (self.repo / ".github/workflows/check.yml").unlink()
        self.write(".github/workflows/check.yml", workflow.replace("contents: read", "contents: write"))
        self.assertIn("does not limit its token to read rights", self.check("update-gate")[0][2])
        default = template.replace("{{check_on}}", '{ pull_request: {}, push: { branches: [main], tags: ["v*"] }, '
                                   'workflow_dispatch: {} }').replace("{{check_command}}", "scripts/check")
        self.write(".github/workflows/check.yml", default)  # the kit's default: the gate on pull requests
        self.assertEqual(self.check("update-gate"), [])
        self.write(".github/workflows/check.yml", default.replace("permissions:", "defaults:\n  run:\n    shell: "
                                                                   "sh -c 'exit 0' {0}\npermissions:", 1))
        self.assertIn("has no unconditional step", self.check("update-gate")[0][2])
        self.write(".github/workflows/check.yml", default.replace("    runs-on:", "    needs: release\n    runs-on:")
                   + "  release:\n    if: github.event_name == 'release'\n    runs-on: ubuntu-24.04\n    steps:\n"
                   "      - run: echo\n")
        self.assertIn("has no unconditional step", self.check("update-gate")[0][2])
        jobs_only = default.replace("permissions:\n  contents: read\n", "").replace(
            "    timeout-minutes: 20\n", "    timeout-minutes: 20\n    permissions:\n      contents: read\n")
        self.write(".github/workflows/check.yml", jobs_only)
        self.assertEqual(self.check("update-gate"), [])
        self.write(".github/workflows/check.yml", workflow.replace('branches: ["renovate/**"]',
                                                                   'branches: ["**"], paths: ["src/**"]'))
        self.assertIn("by changed paths", self.check("update-gate")[0][2])
        self.write(".github/workflows/check.yml", default.replace("    runs-on:", "    env:\n      ALL: ${{ toJSON(secrets) "
                                                                   "}}\n    runs-on:"))
        self.assertIn("uses secrets", self.check("update-gate")[0][2])
        self.write(".github/workflows/check.yml", default.replace("    runs-on:", "    needs: b\n    runs-on:")
                   + "  a:\n    if: false\n    runs-on: ubuntu-24.04\n    steps:\n      - run: echo\n"
                   "  b:\n    needs: a\n    runs-on: ubuntu-24.04\n    steps:\n      - run: echo\n")
        self.assertIn("has no unconditional step", self.check("update-gate")[0][2])  # a skipped need, two away
        self.write(".github/workflows/check.yml", default.replace("      - run: nix develop --command scripts/check",
                                                                   "      - run: nix develop --command scripts/check\n"
                                                                   "        working-directory: elsewhere"))
        self.assertIn("has no unconditional step", self.check("update-gate")[0][2])
        self.write(".github/workflows/check.yml", workflow.replace('push: { branches: ["renovate/**"], tags: ["v*"] }',
                                                                   "push: { branches-ignore: ['*'] }"))
        self.assertEqual(self.check("update-gate"), [])  # `*` stops at `/`, so the service's branches run
        (self.repo / ".github/workflows/check.yml").unlink()
        self.assertIn("no workflow runs for the update service's branches", self.check("update-gate")[0][2])

    def test_bad_arguments_exit_with_2(self):
        done = subprocess.run([sys.executable, "-I", ROOT / "kit/deny-rules/check.py"], capture_output=True,
                              text=True)
        self.assertEqual(done.returncode, 2)


if __name__ == "__main__":
    unittest.main()

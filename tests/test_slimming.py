"""The short core, the texts of packs, and the command update (decision 0033 of the project)."""

import argparse
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tomllib
import unittest
from unittest import mock

from test_handbook import ROOT, Org, oc_release, run, run_json

handbook_tool = sys.modules["handbook_tool"]
UPDATE = sys.modules["handbook_tool.update"]


class Case(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def build(self):
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, out + err)
        return dist

    def core(self):
        return (self.build() / "agents/handbook.md").read_text()

    def core_rules(self):
        return re.findall(r"^- \*\*([A-Z0-9-]+)\*\*", self.core(), re.M)

    def settings(self, text):
        self.org.edit("handbook.toml", r"^\[params\]$", f"{text}\n\n[params]")

    def findings(self, level):
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 0, data)
        return [f"{f['where']}: {f['message']}" for f in data["findings"] if f["level"] == level]


class CoreTest(Case):
    def test_the_core_of_the_catalogue_is_short(self):
        """Every pack that a software organisation uses: at most 30 rules, every MUST rule among them."""
        packs = {"core", "agents", "software", "release", "ops", "ui", "brand", "publishing", "reference"}
        chosen = [meta for path in sorted((ROOT / "catalog/rules").glob("*/*.en.md"))
                  for meta in [tomllib.loads(path.read_text().split("+++")[1])] if meta["pack"] in packs]
        core = [meta["id"] for meta in chosen if meta.get("core") or meta["level"] == "MUST"]
        self.assertLessEqual(len(core), 30, core)
        self.assertGreaterEqual(len(core), 25, core)
        self.assertFalse([meta["id"] for meta in chosen if meta.get("core") and meta["level"] == "MUST"],
                         "a MUST rule needs no mark")

    def test_every_area_says_when_to_read_it_in_every_language(self):
        catalog = tomllib.loads((ROOT / "catalog/catalog.toml").read_text())
        for key, area in catalog["areas"].items():
            self.assertEqual(sorted(area["when"]), sorted(catalog["languages"]), key)

    def test_an_organisation_adds_and_removes_rules_but_no_must_rule(self):
        before = self.core_rules()
        self.assertNotIn("CI-1", before)
        self.settings('[settings.core]\nadd = ["AGT-3", "X-HW-1"]\nremove = ["WORK-1", "SEC-1", "NO-1"]')
        after = self.core_rules()
        self.assertEqual(set(after), set(before) - {"WORK-1"} | {"AGT-3", "X-HW-1"})
        warnings = "\n".join(self.findings("warning"))
        self.assertIn("settings.core.remove: SEC-1 is a MUST rule, which the agents' core always has", warnings)
        self.assertIn("settings.core.remove: NO-1 is not a rule of this handbook", warnings)

    def test_one_setting_gives_every_rule(self):
        self.settings('[settings.core]\nrules = "all"')
        rules = json.loads((self.build() / "rules.json").read_text())["rules"]
        self.assertEqual(self.core_rules(), [rule["id"] for rule in rules])
        self.assertTrue(all(rule["core"] for rule in rules))

    def test_an_own_rule_marks_itself(self):
        self.assertNotIn("X-HW-1", self.core_rules())
        self.org.edit("rules/hw/X-HW-1.de.md", r'^status = "active"$', 'status = "active"\ncore = true')
        self.assertIn("X-HW-1", self.core_rules())

    def test_a_short_does_not_bring_a_rule_into_the_core(self):
        self.org.write("amend/AGT-3.de.md", '+++\nrule = "AGT-3"\nshort = "Immer mit Tag."\n+++\n')
        self.assertNotIn("AGT-3", self.core_rules())
        self.assertIn("add AGT-3 to settings.core.add", "\n".join(self.findings("note")))
        self.settings('[settings.core]\nadd = ["AGT-3"]')
        self.assertRegex(self.core(), r"\n- \*\*AGT-3\*\*: .* Example Co: Immer mit Tag\.\n")
        self.assertNotIn("add AGT-3 to", "\n".join(self.findings("note")))

    def test_own_areas_say_when_or_name_their_title(self):
        self.assertRegex(self.core(), r"\n- .* Geräte: `external/handbook/agents/hardware.md` \(X-HW\)\n")
        self.org.edit("handbook.toml", r"^X-HW = .*$", 'X-HW = { key = "hardware", title = { de = "Geräte" }, '
                      'when = { de = "Testgeräte ausleihst" } }\ngit = { when = { de = "taggst" } }')
        core = self.core()
        self.assertIn("\n- Bevor du Testgeräte ausleihst: `external/handbook/agents/hardware.md` (X-HW)\n", core)
        self.assertIn("\n- Bevor du taggst: `external/handbook/agents/git.md` (GIT)\n", core)


    def test_an_amendment_of_a_must_rule_without_a_short_is_a_warning(self):
        self.org.write("amend/SEC-1.de.md", '+++\nrule = "SEC-1"\n+++\n\nExample Co: Secrets nie ablegen.\n')
        self.org.write("amend/CODE-1.de.md", '+++\nrule = "CODE-1"\n+++\n\nExample Co nutzt make.\n')
        [warning] = self.findings("warning")  # not for a SHOULD rule
        self.assertIn("amend/SEC-1.de.md: adds to the MUST rule SEC-1 without a short", warning)
        self.org.edit("amend/SEC-1.de.md", r'^rule = "SEC-1"$', 'rule = "SEC-1"\nshort = "Secrets nie ablegen."')
        self.assertEqual(self.findings("warning"), [])


class PackTextTest(Case):
    def adopt(self):
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "agents", "software", "reference"]')

    def test_the_catalogue_has_every_text_in_every_language(self):
        files = sorted((ROOT / "catalog/packs/reference").iterdir())
        ids = {path.name.split(".")[0] for path in files}
        self.assertEqual({path.name for path in files}, {f"{i}.{lang}.md" for i in ids for lang in ("en", "de")})
        catalog = tomllib.loads((ROOT / "catalog/catalog.toml").read_text())
        self.assertLessEqual({path.name for path in (ROOT / "catalog/packs").iterdir() if path.is_dir()}, set(catalog["packs"]))

    def test_a_text_shows_only_with_its_pack_and_before_the_amendment(self):
        self.assertNotIn("`reference`:**", (self.build() / "agents/dependencies.md").read_text())
        self.adopt()
        dist = self.build()
        for folder in ("agents", "docs"):
            text = (dist / folder / "dependencies.md").read_text()
            rule = text.split("## DEP-2")[0]
            self.assertIn("`reference`:** ", rule)
            self.assertIn("Renovate", rule.split("`reference`:** ")[1])
            self.assertLess(rule.index("`reference`:**"), rule.index("**Ergänzung von Example Co:**"))
        [entry] = next(r for r in json.loads((dist / "rules.json").read_text())["rules"] if r["id"] == "DEP-1")["pack_texts"]
        self.assertEqual((entry["pack"], entry["language"]), ("reference", "de"))
        for path in (dist / "agents").glob("*.md"):  # every parameter of a text is filled in
            self.assertNotRegex(path.read_text(), r"(?<!\$)\{\{", path.name)

    def test_a_text_falls_back_to_english(self):
        self.adopt()
        (self.org.root / "base/catalog/packs/reference/DEP-1.de.md").unlink()
        self.assertIn("Renovate is the service", (self.build() / "agents/dependencies.md").read_text())

    def test_a_broken_text_is_an_error_of_the_catalogue(self):
        self.adopt()
        self.org.write("base/catalog/packs/reference/DEP-1.de.md", '+++\nrule = "DEP-2"\n+++\n\nText.\n')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1)
        self.assertIn("is not a text <ID>.<lang>.md of a rule of the catalogue", out)


class QuietTest(Case):
    def test_notes_are_a_number_unless_verbose(self):
        # test_handbook.run adds --verbose, so the command line runs as people type it.
        tool = [sys.executable, "-B", str(ROOT / "tools/handbook.py")]
        for command, stream in (("check", "stdout"), ("build", "stderr")):
            quiet = getattr(subprocess.run([*tool, command, str(self.org.profile)], capture_output=True, text=True), stream)
            self.assertNotIn("note: ", quiet)
            self.assertRegex(quiet, r"\d+ note\(s\); --verbose shows them")
            loud = getattr(subprocess.run([*tool, command, str(self.org.profile), "--verbose"], capture_output=True,
                                          text=True), stream)
            self.assertIn("note: ", loud)


class RepositoryTest(Case):
    def repository(self, params=""):
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "agents", "software", "reference"]')
        repo = self.org.root / "app"
        repo.mkdir()
        (repo / "repository.toml").write_text(f'name = "app"\nkind = ["code"]\nvisibility = "private"\n{params}')
        shutil.copytree(self.build(), repo / "external/handbook")
        return repo

    def test_apply_links_the_skills_folder_for_claude_code(self):
        repo = self.repository()
        code, out, _ = run("apply", repo)
        self.assertEqual(code, 0, out)
        self.assertEqual(os.readlink(repo / ".claude/skills"), "../.agents/skills")
        self.assertTrue((repo / ".claude/skills/review-deviations/SKILL.md").is_file())
        self.assertEqual(run("apply", repo, "--check")[0], 0)
        (repo / ".claude/skills").unlink()
        self.assertEqual(run("apply", repo, "--check")[0], 1)
        (repo / ".claude/skills").mkdir()  # a folder of the repository's own stays
        code, out, _ = run("apply", repo)
        self.assertEqual(code, 0, out)
        self.assertIn("kept: .claude/skills (the repository's own)", out)

    def test_no_link_onto_the_skills_folder_itself(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nskills_dir = ".claude/skills/"')
        repo = self.repository()
        code, out, _ = run("apply", repo)
        self.assertEqual(code, 0, out)
        self.assertFalse((repo / ".claude/skills").is_symlink())

    def test_a_repository_with_its_own_gate_gets_no_check_script(self):
        repo = self.repository('\n[params]\ncheck_command = "npm run check"\n')
        code, out, _ = run("apply", repo)
        self.assertEqual(code, 0, out)
        self.assertFalse((repo / "scripts/check").exists())
        self.assertIn("skipped: scripts/check (scaffold of check-script; check_command", out)

    def test_the_audit_reports_a_tag_without_vendir_sync(self):
        repo = self.repository()
        run("apply", repo)
        vendir = ("directories:\n  - path: external/handbook\n    contents:\n      - path: .\n        git:\n"
                  "          url: https://git.example.com/example-co/handbook.git\n          ref: {}\n"
                  "        legalPaths: []\n")
        for ref, stale in (("v1.0.0", False), ("v1.1.0", True), ("main", False)):
            (repo / "vendir.yml").write_text(vendir.format(ref))
            code, data = run_json(self, "audit", self.org.profile, repo)
            found = [f for f in data["findings"] if "vendir.yml names" in f["message"]]
            self.assertEqual(bool(found), stale, (ref, data["findings"]))
            if stale:
                self.assertEqual((code, found[0]["level"], found[0]["where"]), (1, "error", "app/external/handbook/"))
                self.assertIn("vendir.yml names v1.1.0, but the folder holds version 1.0.0", found[0]["message"])

    def test_an_npm_scope_is_no_owner(self):
        foreign = handbook_tool.repository.foreign_git_owner
        self.assertFalse(foreign("https://git.example.com/example-co/brand.git", "@example/brand"))
        self.assertTrue(foreign("https://git.example.com/example-co/brand.git", "example/brand"))


class LaterReleaseTest(Case):
    def test_a_file_of_old_ids_outlives_the_first_release_on_the_bases(self):
        ids = self.org.root / "ids.txt"
        ids.write_text("SEC-1\n")
        self.org.write("VERSION", "2.1.0\n")
        self.org.write("CHANGELOG.md", "# Changelog\n\n## [2.1.0]\n\n### Added\n\n- A rule.\n")
        _, first, _ = run("check", self.org.profile, "--since", ids)
        self.assertIn("the first release on the bases", first)
        self.assertIn("2.1.0 is no major version", first)
        shutil.copytree(self.build(), self.org.profile / "external/handbook")
        _, later, _ = run("check", self.org.profile, "--since", ids)
        self.assertNotIn("the first release on the bases", later)


# What vendir 0.45 prints when Git cannot read a source, shortened to its structure.
VENDIR_FAILS = """vendir: Error: Syncing directory 'external':
  Syncing directory 'handbook-base' with git contents:
    Fetching git repository:
      Git [fetch origin]: exit status 128 (stderr: fatal: could not read Username for 'https://git.example.com': \
terminal prompts disabled
Please make sure you have the correct access rights
and the repository exists.
)"""
VENDIR = """#!/usr/bin/env python3
# A stand-in for vendir sync --directory external/handbook-base: copies the folder of its ref in
# vendir.yml and writes the lock; it fails after it has changed files, as an interrupted run would.
import re, shutil, sys
from pathlib import Path
if sys.argv[1:] != ["sync", "--directory", "external/handbook-base"]:
    sys.exit(f"Error: unexpected {{sys.argv}}")
ref = re.search(r"ref: (\\S+)", Path("vendir.yml").read_text())[1]
Path("vendir.lock.yml").write_text(f"tags: [{{ref}}]\\n")
shutil.rmtree("external/handbook-base")
if not (source := Path("{releases}") / ref).is_dir():
    sys.exit({fails!r})
shutil.copytree(source, "external/handbook-base")
"""


class UpdateTest(Case):
    """update with two releases of handbook-base in folders, a repository with their tags, and a
    stand-in for vendir."""

    def setUp(self):
        super().setUp()
        root = self.org.root
        self.releases = root / "releases"
        self.source = root / "handbook-base.git"
        subprocess.run(["git", "init", "-q", str(self.source)], check=True)
        git = ["git", "-C", str(self.source), "-c", "user.name=Example", "-c", "user.email=example@example.com",
               "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]
        subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "chore: start"], check=True)
        for version in ("1.0.0", "1.1.0"):
            subprocess.run([*git, "tag", f"v{version}"], check=True)
            self.release(version)
        subprocess.run([*git, "tag", "v2.0.0-rc.1"], check=True)
        shutil.copytree(self.releases / "v1.0.0", self.org.profile / "external/handbook-base")
        self.org.edit("handbook.toml", r"^source = .*$", 'source = "external/handbook-base"')
        self.org.write("vendir.yml", "directories:\n  - path: external\n    contents:\n      - path: handbook-base\n"
                       f"        git:\n          url: {self.source}\n          ref: v1.0.0  # the catalogue\n")
        self.org.write("amend/DEP-3.de.md", '+++\nrule = "DEP-3"\n+++\n\nDer Kalender hält Zeiten des neuen Dienstes '
                       "immer aktuell. Der Dienst heißt Kurierbote und läuft auf dem Server im Keller.\n")
        folder = root / "bin"
        folder.mkdir()
        (folder / "vendir").write_text(VENDIR.format(releases=self.releases, fails=VENDIR_FAILS))
        (folder / "vendir").chmod(0o755)
        self.path = mock.patch.dict(os.environ, {"PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"})
        self.path.start()
        self.addCleanup(self.path.stop)

    def release(self, version):
        folder = self.releases / f"v{version}"
        shutil.copytree(ROOT / "dist", folder)
        (folder / "VERSION").write_text(version + "\n")
        changelog = "# Changelog\n\n## [Unreleased]\n\n## [1.1.0] - 2026-02-01\n\n- The calendar.\n\n## [1.0.0] - 2026-01-01\n\n- The start.\n"
        (folder / "CHANGELOG.md").write_text(changelog)
        if version == "1.0.0":  # an older catalogue than the tool: update renders nothing with it
            locale = folder / "locales/en.toml"
            locale.write_text(re.sub(r"^core_rules = .*\n", "", locale.read_text(), flags=re.M))
        if version == "1.1.0":
            for lang, text in (("en", "The calendar."), ("de", "Der Kalender hält Zeiten des Dienstes immer aktuell.")):
                path = folder / f"catalog/rules/dep/DEP-3.{lang}.md"
                current = path.read_text()
                revision = int(re.search(r"^revision = (\d+)$", current, re.M)[1])
                path.write_text(current.replace(f"revision = {revision}\n", f"revision = {revision + 1}\n")
                                .replace("\n## Rule\n", f"\n## Rule\n\n{text}\n"))
        oc_release.write_manifest(folder, "openconventions/handbook-base", version,
                                           executable=["tools/handbook.py"])
        oc_release.write_sha256sums(folder)

    def test_update_says_whose_code_runs(self):
        lock = ("directories:\n- contents:\n  - git:\n      commitTitle: 'feat: x'\n      sha: 1111\n    path: other\n"
                "  - git:\n      sha: 2222\n    path: handbook-base\n  path: external\n")
        vendir = self.org.root / "bin/vendir"
        vendir.write_text(vendir.read_text().replace('f"tags: [{ref}]\\n"', repr(lock)))
        _, out, _ = run("update", self.org.profile, "1.1.0")
        lines = out.split("\n")
        self.assertEqual(lines[0], f"update: fetches v1.1.0 from {self.source}")
        self.assertEqual(lines[1], "update: openconventions/handbook-base 1.0.0 -> 1.1.0, commit 2222; check and build "
                         "now run the tool of this release")

    def test_a_url_is_no_option_of_git(self):
        path = self.org.path("vendir.yml")
        path.write_text(path.read_text().replace(f"url: {self.source}", "url: --upload-pack=example"))
        code, out, err = run("update", self.org.profile)
        self.assertEqual(code, 2)
        self.assertIn("--upload-pack=example", out + err)  # Git refuses it as the address, instead of
        self.assertNotIn("No remote", out + err)  # taking it as an option and missing the address

    def test_update_takes_the_latest_release_and_says_what_changed(self):
        code, out, err = run("update", self.org.profile)
        self.assertEqual(code, 0, out + err)
        self.assertIn("ref: v1.1.0  # the catalogue", self.org.path("vendir.yml").read_text())
        self.assertEqual(self.org.path("external/handbook-base/VERSION").read_text(), "1.1.0\n")
        self.assertIn("openconventions/handbook-base 1.0.0 -> 1.1.0", out)
        self.assertIn("CHANGELOG.md 1.1.0: - The calendar.", out)
        self.assertNotIn("The start.", out)
        self.assertRegex(out, r"rules: DEP-3 has revision \d+, before \d+; the organisation amends it")
        self.assertRegex(out, r"\namend/DEP-3.de.md: 1 of 2 sentence\(s\) nearly repeat DEP-3 .*:\n  - \S.*\.\n")
        self.assertIn("nothing is committed", out)
        self.assertTrue(self.org.path("dist/manifest.json").is_file())
        self.assertIn("vendor the handbook's own release (vendir sync), run apply", out)
        code, out, _ = run("update", self.org.profile)
        self.assertEqual((code, out), (0, "update: openconventions/handbook-base is at 1.1.0 already\n"))

    def test_the_comparison_names_short_sentences_and_keeps_abbreviations_whole(self):
        rule = ["Agents deploy only on instruction, never alone, and ask before they publish."]
        same, total = UPDATE.covered("Never deploy. Agents ask before they publish anything alone, e. g. never deploy "
                                     "only.\n\n- Ask first, z. B. before they publish something alone!", rule)
        self.assertEqual(total, "3 sentence(s) (1 too short to compare)")
        self.assertEqual(same, ["Agents ask before they publish anything alone, e. g. never deploy only."])
        self.assertEqual(UPDATE.covered("Never alone; agents publish only on instruction.", rule)[1],
                         "2 sentence(s) (1 too short to compare)")

    def test_update_warns_before_a_duty_of_a_must_rule_is_deleted(self):
        text = "KI-Agenten tun es auf keine ausdrückliche Anweisung, auch nicht zur Diagnose."
        self.org.write("amend/AGT-4.de.md", f'+++\nrule = "AGT-4"\nshort = "Nie ausliefern."\n+++\n\n{text}\n')
        for lang in ("en", "de"):  # the rule says it only since the new release
            path = self.org.path(f"external/handbook-base/catalog/rules/agt/AGT-4.{lang}.md")
            path.write_text(re.sub(r"\n## Rule\n.*?(?=\n## )", "\n## Rule\n\nText.\n", path.read_text(), flags=re.S))
        code, data = run_json(self, "update", self.org.profile)
        self.assertEqual(code, 0, data)
        [finding] = [f for f in data["findings"] if "use the words of AGT-4" in f["message"]]
        self.assertEqual((finding["level"], finding["where"]), ("warning", "amend/AGT-4.de.md"))
        self.assertIn(f"\n  - {text}", finding["message"])
        self.assertIn("is stricter than", finding["hint"])

    def test_update_names_a_repetition_only_once(self):
        text = "KI-Agenten tun es auf keine ausdrückliche Anweisung, auch nicht zur Diagnose."
        self.org.write("amend/AGT-4.de.md", f'+++\nrule = "AGT-4"\nshort = "Nie ausliefern."\n+++\n\n{text}\n')
        _, data = run_json(self, "update", self.org.profile)  # the rule said the same before the update
        self.assertFalse([f for f in data["findings"] if "use the words of AGT-4" in f["message"]])

    def test_the_ref_is_found_in_either_form_of_vendir_yml(self):
        with_ref = UPDATE.with_ref
        text = ("directories:\n  - path: external/brand\n    contents:\n      - path: .\n        git:\n"
                "          ref: v1.0.0\n  - path: external/handbook-base\n    contents:\n      - path: .\n"
                "        git:\n          ref: \"v1.0.0\"\n        legalPaths: []\n")
        after = with_ref(text, "handbook-base", "v1.0.0", "v1.1.0")
        self.assertEqual(after, text.replace('"v1.0.0"', '"v1.1.0"'))

    def state(self):
        """vendir.yml, its lock and every file of the vendored release with its bytes and mode."""
        files = [self.org.path("vendir.yml"), self.org.path("vendir.lock.yml"),
                 *sorted(p for p in self.org.path("external").rglob("*") if p.is_file())]
        return {str(p): (p.read_bytes(), p.stat().st_mode) for p in files if p.is_file()}

    def test_a_release_that_cannot_be_fetched_changes_nothing(self):
        for lock in (False, True):  # a lock that was not there goes, another one comes back
            if lock:
                self.org.write("vendir.lock.yml", "tags: [v1.0.0]\n")
            before = self.state()
            code, data = run_json(self, "update", self.org.profile, "1.2.0")
            self.assertEqual(code, 2, data)
            [finding] = data["findings"]
            self.assertEqual(finding["message"].splitlines(), [
                "vendir sync failed (exit code 1):", "vendir: Error: Syncing directory 'external':",
                "      Git [fetch origin]: exit status 128 (stderr: fatal: could not read Username for "
                "'https://git.example.com': terminal prompts disabled"])
            self.assertIn("network", finding["hint"])
            self.assertEqual(self.state(), before)

    def test_an_abort_at_any_point_changes_nothing(self):
        before = self.state()
        for step in ("changes", "built_rules", "the check"):  # the last one stops in a program it runs
            for abort in (KeyboardInterrupt, SystemExit, RuntimeError):
                target = UPDATE if hasattr(UPDATE, step) else UPDATE.subprocess
                name = step if hasattr(UPDATE, step) else "run"
                real = subprocess.run

                def fail(*args, **kwargs):
                    if name == "run" and "check" not in args[0]:
                        return real(*args, **kwargs)
                    raise abort

                with mock.patch.object(target, name, fail), self.assertRaises(abort):
                    UPDATE.update(argparse.Namespace(profile=self.org.profile, version="1.1.0"), io.StringIO())
                self.assertEqual(self.state(), before, (step, abort))

    def test_a_request_to_terminate_is_an_abort(self):
        before = self.state()

        def terminate(*_):
            os.kill(os.getpid(), signal.SIGTERM)

        handler = signal.getsignal(signal.SIGTERM)
        with mock.patch.object(UPDATE, "changes", terminate), self.assertRaises(SystemExit):
            UPDATE.update(argparse.Namespace(profile=self.org.profile, version="1.1.0"), io.StringIO())
        self.assertEqual(self.state(), before)
        self.assertEqual(signal.getsignal(signal.SIGTERM), handler)

    def test_the_last_lines_stand_for_output_without_an_error(self):
        done = subprocess.CompletedProcess([], 1, stdout="", stderr="\n".join(f"step {n}" for n in range(15)))
        self.assertEqual(UPDATE.reason(done).splitlines(), [f"step {n}" for n in range(5, 15)])
        self.assertEqual(UPDATE.reason(subprocess.CompletedProcess([], 1, stdout="", stderr="")), "no output")

    def test_update_names_what_the_core_no_longer_shows(self):
        self.org.write("amend/SEC-1.de.md", '+++\nrule = "SEC-1"\n+++\n\nExample Co: Secrets nie ablegen.\n')
        # The last build, by a release before the core mark: rules.json says nothing about the core.
        self.org.write("dist/manifest.json", '{"name": "example-co/handbook"}')
        self.org.write("dist/rules.json", json.dumps({"rules": [{"id": "SEC-1"}, {"id": "X-HW-1"}]}))
        code, out, err = run("update", self.org.profile)
        self.assertEqual(code, 0, out + err)
        self.assertIn("agents/handbook.md: no longer has the own rule(s) X-HW-1: mark one", out)
        self.assertIn("agents/handbook.md: no longer shows the organisation's amendment of the MUST rule(s) SEC-1", out)
        self.assertIn("warning: amend/SEC-1.de.md: adds to the MUST rule SEC-1 without a short", out)

    def test_what_update_needs(self):
        with mock.patch.dict(os.environ, {"PATH": str(self.org.root / "empty")}):
            code, data = run_json(self, "update", self.org.profile, "1.1.0")
        self.assertEqual(code, 2)
        self.assertIn("vendir is not installed", data["findings"][0]["message"])
        self.assertIn("ref: v1.0.0", self.org.path("vendir.yml").read_text())
        self.assertEqual(run("update", self.org.profile, "next")[0], 2)
        self.org.edit("vendir.yml", r"^        git:\n.*\n.*$", "        directory:\n          path: ../base")
        code, data = run_json(self, "update", self.org.profile, "1.1.0")
        self.assertIn("from no Git source with a ref", data["findings"][0]["message"])


if __name__ == "__main__":
    unittest.main()

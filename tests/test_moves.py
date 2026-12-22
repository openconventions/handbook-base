"""Tests of what the moves of organisations onto the bases asked for: the language of commits, parameters
that describe a repository, aspects of a check's findings, templates of .env files, releases vendored in
part, the options of the Renovate preset and the Git sources of vendored releases."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import test_handbook
from test_handbook import ROOT, Org, run

sys.path.insert(0, str(ROOT / "tools"))
from handbook_tool import audit as audit_module  # noqa: E402
from handbook_tool.check import has_migration  # noqa: E402
from handbook_tool.profile import Handbook  # noqa: E402
from handbook_tool.repository import foreign_git_owner, git_path  # noqa: E402
import oc_release  # noqa: E402


def tearDownModule():
    test_handbook.tearDownModule()  # every error the tests provoke carries a hint


def core_line(dist, rule):
    return next(line for line in (dist / "agents/handbook.md").read_text().split("\n") if f"**{rule}**" in line
                or line.startswith(f"- {rule}") or f" {rule} " in line or f"{rule}:" in line)


class ParametersTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def build(self):
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, out + err)
        return dist, {name: entry["value"] for name, entry in
                      json.loads((dist / "rules.json").read_text())["parameters"].items()}

    def test_commit_language_follows_prose_language_unless_it_is_set(self):
        dist, values = self.build()
        self.assertEqual((values["prose_language"], values["commit_language"]), ("en", "en"))
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nprose_language = "de"')
        dist, values = self.build()
        self.assertEqual(values["commit_language"], "de")
        self.assertIn("`de`", core_line(dist, "GIT-1"))
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\ncommit_language = "en"')
        dist, values = self.build()
        self.assertEqual((values["prose_language"], values["commit_language"]), ("de", "en"))
        doc, git = core_line(dist, "DOC-1"), core_line(dist, "GIT-1")
        self.assertLess(doc.index("`de`"), doc.index("`en`"))  # prose in de, then commits in en
        self.assertIn("`en`", git)
        self.assertNotIn("`de`", git)

    def own_rule(self, params):
        self.org.write("rules/hw/X-HW-9.de.md", '+++\nid = "X-HW-9"\npack = "core"\nlevel = "SHOULD"\n'
                       'applies_to = { kind = ["all"], visibility = ["all"] }\nrevision = 1\nstatus = "active"\n'
                       'title = "Geräte haben eine Nummer"\nshort = "Jedes Gerät hat eine Nummer."\n\n'
                       f'{params}+++\n\n## Rule\n\nGib jedem Gerät eine Nummer.\n\n## Why\n\nSo findet man es.\n')
        return run("check", self.org.profile)

    def test_a_default_names_a_declared_parameter(self):
        code, out, _ = self.own_rule('[params.x_room]\ndescription = "The room."\ndefault = "{{x_nowhere}}"\n')
        self.assertEqual(code, 1, out)
        self.assertIn("the default of x_room names the parameter x_nowhere, which nothing declares", out)
        code, out, _ = self.own_rule('[params.x_room]\ndescription = "The room."\ndefault = "{{private_dir}}"\n')
        self.assertEqual(code, 0, out)

    def test_a_cycle_of_defaults_is_an_error(self):
        code, out, _ = self.own_rule('[params.x_a]\ndescription = "A."\ndefault = "{{x_b}}"\n\n'
                                     '[params.x_b]\ndescription = "B."\ndefault = "{{x_a}}"\n')
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("name each other in a cycle"), 1, out)
        self.assertIn("the defaults of x_a, x_b name each other in a cycle", out)

    def test_a_default_that_follows_another_parameter_is_held_to_its_enum(self):
        rule = '[params.x_lang]\ndescription = "A language."\ndefault = "{{prose_language}}"\nenum = ["en", "de"]\n'
        code, out, _ = self.own_rule(rule)
        self.assertEqual(code, 0, out)  # prose_language is en
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nprose_language = "fr"')
        code, out, _ = self.own_rule(rule)
        self.assertEqual(code, 1, out)
        self.assertIn("params.x_lang follows prose_language, whose value 'fr' is not one of en, de", out)
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nx_lang = "de"')
        self.assertEqual(self.own_rule(rule)[0], 0)

    def test_text_in_a_json_template_is_escaped_and_the_result_must_be_json(self):
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "software", "reference"]')
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nupdate_timezone = \'Etc/UTC", "x": "y\'')
        dist, _ = self.build()
        preset = json.loads((dist / "kit/renovate-preset/default.json").read_text())
        self.assertEqual(preset["timezone"], 'Etc/UTC", "x": "y')
        self.assertNotIn("x", preset)
        self.org.write("kit/x-data/data.json", '{"count": {{x_count}}}\n')
        self.org.write("kit/x-data/component.toml", 'id = "x-data"\nkind = "config"\npack = "core"\n'
                       'description = "Data."\nlicence = "CC0-1.0"\napplies_to = { kind = ["all"], visibility = ["all"] }\n'
                       'delivery = "scaffold"\ntemplated = ["data.json"]\n\n[options.x_count]\n'
                       'description = "A count."\ndefault = 1\n\n[[targets]]\nsource = "data.json"\npath = "data.json"\n')
        self.assertEqual(run("check", self.org.profile)[0], 0)
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nx_count = "many"')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1, out)
        self.assertIn("kit/x-data/data.json: filled with the handbook's parameters, it is no valid JSON", out)

    def test_a_parameter_with_an_order_is_never_per_repository(self):
        code, out, _ = self.own_rule('[params.x_level]\ndescription = "A level."\ndefault = "a"\nenum = ["a", "b"]\n'
                                     'order = ["a", "b"]\nper_repository = true\n')
        self.assertEqual(code, 1, out)
        self.assertIn("x_level declares per_repository and order", out)

    def test_a_catalogue_parameter_keeps_its_per_repository(self):
        code, out, _ = self.own_rule('[params.check_command]\ndescription = "The gate."\ndefault = "scripts/check"\n'
                                     'per_repository = false\n')
        self.assertEqual(code, 1, out)
        self.assertIn("parameter check_command is declared differently", out)
        code, out, _ = self.own_rule('[params.check_command]\ndescription = "The gate."\ndefault = "scripts/check"\n')
        self.assertEqual(code, 0, out)  # an own rule that does not say it keeps the catalogue's

    def test_the_renovate_preset_takes_its_options(self):
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "software", "reference"]')
        dist, _ = self.build()
        preset = json.loads((dist / "kit/renovate-preset/default.json").read_text())
        self.assertEqual(preset["rebaseWhen"], "auto")
        self.assertIn("packagist", preset["packageRules"][0]["matchDatasources"])
        runtimes = [rule for rule in preset["packageRules"] if rule.get("enabled") is False
                    and "matchPackageNames" in rule]
        self.assertEqual(runtimes[0]["matchPackageNames"], [])  # matches nothing (Renovate)
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nrebase_when = "conflicted"\n'
                      'manual_runtimes = ["node", "@types/node"]\nmarkdown_max_line_length = "100"')
        dist, _ = self.build()
        preset = json.loads((dist / "kit/renovate-preset/default.json").read_text())
        self.assertEqual(preset["rebaseWhen"], "conflicted")
        self.assertIn({"description": runtimes[0]["description"], "matchPackageNames": ["node", "@types/node"],
                       "matchUpdateTypes": ["major"], "enabled": False}, preset["packageRules"])
        editorconfig = (dist / "kit/editorconfig/editorconfig").read_text()
        self.assertIn("[*.md]\nmax_line_length = 100\n", editorconfig)
        self.assertIn("[{external/**,vendir.lock.yml}]\ncharset = unset\n", editorconfig)
        kit = {c["id"]: c for c in json.loads((dist / "kit.json").read_text())["components"]}
        self.assertEqual(kit["check-workflow"]["applies_to"]["kind"], ["all"])
        self.assertEqual(kit["update-gate"]["aspects"], ["gate", "safety"])
        self.org.edit("handbook.toml", r'^rebase_when = "conflicted"$', 'rebase_when = "sometimes"')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1, out)
        self.assertIn("params.rebase_when: 'sometimes' is not one of auto, conflicted", out)

    def test_the_migration_heading_may_be_translated_and_carry_an_emoji(self):
        hb = Handbook(self.org.profile)
        for heading in ("### Migration", "### 🧭 Migration", "### Migration notes"):
            self.assertTrue(has_migration(hb, f"Text.\n\n{heading}\n\n- Change.\n"), heading)
        for heading in ("### Keine Migration", "#### Migration", "### Migrations", "Migration"):
            self.assertFalse(has_migration(hb, f"Text.\n\n{heading}\n"), heading)
        self.org.write("locales/de.toml", 'changelog_migration = "Umstellung"\n')
        self.assertTrue(has_migration(Handbook(self.org.profile), "### ⚠️ Umstellung\n"))


class AuditTest(unittest.TestCase):
    WORKFLOW = ('name: check\non: { push: { branches: ["renovate/**"] } }\npermissions:\n  contents: read\n'
                "jobs:\n  check:\n    runs-on: ubuntu-24.04\n    steps:\n      - run: {command}\n")

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "software", "release", "reference"]')
        self.repo = self.org.repos / "website"
        (self.repo / ".github/workflows").mkdir(parents=True)

    def audit(self, *more):
        report = self.org.root / "report.json"
        run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--report", report, *more)
        return json.loads(report.read_text())

    def gate(self, data):
        return [(f["level"], f["message"].split(": ", 1)[1]) for f in data["findings"]
                if f["where"] == "website/.github/workflows/check.yml" and "update-gate" in f["message"]]

    def declare(self, text):
        path = self.repo / "repository.toml"
        path.write_text(path.read_text() + text)

    def test_a_repository_names_its_own_gate_command(self):
        (self.repo / ".github/workflows/check.yml").write_text(self.WORKFLOW.replace("{command}", "npm run check"))
        self.assertEqual(self.gate(self.audit()), [("warning", "has no unconditional step that runs the whole gate")])
        self.declare('\n[params]\ncheck_command = "npm run check"\n')
        data = self.audit()
        self.assertEqual(self.gate(data), [])  # the check got the repository's command
        [entry] = [p for p in data["repositories"][0]["params"] if p["name"] == "check_command"]
        self.assertEqual(entry["status"], "repository's own")
        self.assertFalse([f for f in data["findings"] if "check_command" in f["message"]])  # no deviation

    def test_an_explanation_names_one_aspect_of_a_check(self):
        (self.repo / ".github/workflows/check.yml").write_text(
            self.WORKFLOW.replace("{command}", "scripts/check-part").replace(
                "    runs-on:", "    env:\n      TOKEN: ${{ secrets.TOKEN }}\n    runs-on:"))
        self.declare('\n[[explanation]]\nrule = "CI-3"\nreason = "The gate runs in parts, one job each, to save '
                     'time."\nchecks = ["update-gate:gate"]\n')
        data = self.audit()
        [(level, message)] = self.gate(data)  # the aspect safety still counts
        self.assertEqual(level, "warning")
        self.assertTrue(message.startswith("uses secrets outside jobs that run only for version tags; CI-3 is "
                                           "explained, but its explanation does not name this check, or the "
                                           "aspect of this finding"), message)
        _, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--json")
        notes = [f["message"] for f in json.loads(out)["findings"] if f["level"] == "note"
                 and "update-gate" in f["message"]]
        self.assertTrue(any("has no unconditional step" in note for note in notes), notes)  # a note, counted no more
        self.declare('\n[[explanation]]\nrule = "CI-1"\nreason = "Builds run on every push."\n'
                     'checks = ["update-gate:speed"]\n')
        messages = [f["message"] for f in self.audit()["findings"]]
        self.assertIn("checks names update-gate:speed, which is no check of the handbook that implements CI-1",
                      messages)

    def vendor_handbook(self, url):
        release = self.repo / "external/handbook"
        self.assertEqual(run("build", self.org.profile, "--out", release)[0], 0)
        (self.repo / "vendir.yml").write_text(
            "apiVersion: vendir.k14s.io/v1alpha1\nkind: Config\ndirectories:\n  - path: external\n    contents:\n"
            f"      - path: handbook\n        git:\n          url: {url}\n          ref: v1.0.0\n")

    def vendir_findings(self, *more):
        return [(f["level"], f["message"]) for f in self.audit("--no-checks", *more)["findings"]
                if f["where"] == "website/vendir.yml"]

    def test_a_git_source_under_another_owner_is_a_warning(self):
        self.vendor_handbook("https://git.example.com/example-co/handbook.git")
        self.assertEqual(self.vendir_findings(), [])
        self.vendor_handbook("https://git.example.com/old-example/handbook.git")
        [(level, message)] = self.vendir_findings()
        self.assertEqual(level, "warning")
        self.assertIn("whose owner differs from that of the release example-co/handbook", message)

    def test_audit_network_asks_whether_the_platform_forwards_a_source(self):
        self.vendor_handbook("https://git.example.com/example-co/handbook.git")
        with mock.patch.object(audit_module, "git_redirect", return_value="https://git.example.com/new/handbook.git"):
            self.assertEqual(self.vendir_findings(), [])  # offline, nothing is asked
            [(level, message)] = self.vendir_findings("--network")
        self.assertEqual(level, "warning")
        self.assertIn("which the platform forwards to https://git.example.com/new/handbook.git", message)
        with mock.patch.object(audit_module, "git_redirect", side_effect=OSError("unreachable")):
            self.assertEqual([level for level, _ in self.vendir_findings("--network")], [])  # a note only

    def test_a_git_url_that_is_not_valid_stops_no_audit(self):
        self.vendor_handbook("https://[git.example.com/example-co/handbook.git")
        self.assertEqual(self.vendir_findings(), [])  # no owner to compare
        self.vendor_handbook("https://git.example.com:example-co/handbook.git")  # a port that is no number
        code, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks", "--network",
                           "--json")
        self.assertIn(code, (0, 1), out)
        notes = [f["message"] for f in json.loads(out)["findings"] if f["where"] == "website/vendir.yml"]
        self.assertTrue(any("could not ask" in note and "not a valid URL" in note for note in notes), notes)

    def test_git_urls(self):
        for url, path in (("https://github.com/example-co/handbook.git", "example-co/handbook"),
                          ("git@git.example.com:group/sub/brand.git", "group/sub/brand"),
                          ("ssh://git@git.example.com/example-co/brand", "example-co/brand"),
                          ("../brand/dist", None)):
            self.assertEqual(git_path(url), path, url)
        self.assertFalse(foreign_git_owner("https://github.com/Example-Co/handbook.git", "example-co/handbook"))
        self.assertTrue(foreign_git_owner("https://github.com/old/handbook.git", "example-co/handbook"))
        self.assertFalse(foreign_git_owner("https://gitlab.example.com/example-co/infra/handbook.git",
                                           "example-co/handbook"))  # a group below the owner
        self.assertTrue(foreign_git_owner("https://gitlab.example.com/old/example-co/handbook.git",
                                          "example-co/handbook"))
        self.assertIsNone(git_path("https://[git.example.com/example-co/handbook.git"))


class ApplyTest(unittest.TestCase):
    def test_apply_says_that_it_merges_nothing_into_a_kept_scaffold(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "software", "reference"]')
        repo = org.repos / "website"
        self.assertEqual(run("build", org.profile, "--out", repo / "external/handbook")[0], 0)
        (repo / ".claude").mkdir()
        (repo / ".claude/settings.json").write_text('{"permissions": {"deny": ["Read(**/.env)"]}}\n')
        code, out, _ = run("apply", repo)
        self.assertEqual(code, 0, out)
        self.assertIn("kept: .claude/settings.json (scaffold of claude-settings, owned by the repository; it differs "
                      "from the release's copy, and apply merges nothing into it", out)
        self.assertIn("kept: .claude/settings.json", run("apply", repo, "--check")[1])
        code, out, _ = run("apply", repo)
        self.assertIn("kept: .gitignore (scaffold of gitignore, owned by the repository)\n", out)  # as copied


class ChecksTest(unittest.TestCase):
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
        self.assertEqual(done.returncode, 0 if result["ok"] else 1, done.stdout)
        return result["findings"]

    def test_templates_of_env_files_are_no_secrets(self):
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        for name in (".env.example", ".env.production.example", "app/.env.local.example", ".env.sample",
                     ".env.template"):
            self.write(name, "TOKEN=\n")
        self.assertEqual(self.check("no-secret-files"), [])
        self.write(".env.example.local", "TOKEN=secret\n")
        self.write(".env.production", "TOKEN=secret\n")
        self.assertEqual([f["where"] for f in self.check("no-secret-files")], [".env.example.local", ".env.production"])
        settings = (ROOT / "kit/claude-settings/settings.json").read_text()
        ignore = (ROOT / "kit/gitignore/gitignore").read_text()
        for template in (".env.*.example", ".env.sample", ".env.template"):
            self.assertIn(f'"Read(!**/{template})"', settings)
            self.assertIn(f"\n!{template}\n", ignore)

    def test_deny_rules_notes_the_rules_of_the_kit_a_settings_file_lacks(self):
        settings = json.loads((ROOT / "kit/claude-settings/settings.json").read_text())
        deny = settings["permissions"]["deny"]
        self.write(".claude/settings.json", json.dumps({"permissions": {"deny": [r for r in deny if "sops" not in r]}}))
        [note] = self.check("deny-rules")
        self.assertEqual(note["level"], "note")
        self.assertIn("lacks these rules of the component claude-settings", note["message"])
        self.assertIn("Bash(sops -d *)", note["message"])
        self.write(".sops.yaml", "creation_rules: []\n")
        warning, note = self.check("deny-rules")
        self.assertEqual((warning["level"], note["level"]), ("warning", "note"))
        self.assertIn("Read(~/.config/sops/**)", note["message"])
        self.assertIn("does not deny decrypting with sops or age, although the repository has a .sops.yaml",
                      warning["message"])

    def test_the_findings_of_update_gate_carry_their_aspect(self):
        self.write("renovate.json", "{}")
        self.assertEqual([f.get("aspect") for f in self.check("update-gate")], ["gate"])
        self.write(".github/workflows/check.yml", AuditTest.WORKFLOW.replace("{command}", "scripts/check").replace(
            "contents: read", "contents: write"))
        self.assertEqual([(f["level"], f["aspect"]) for f in self.check("update-gate")], [("error", "safety")])

    def release(self, folder, files):
        dist = self.repo / folder
        for rel, text in files.items():
            path = dist / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        oc_release.write_manifest(dist, "example-co/brand", "1.0.0")
        return dist

    def test_external_releases_verifies_releases_also_in_part(self):
        dist = self.release("external/brand", {"logo/a.svg": "<svg/>\n", "fonts/a.woff2": "font\n"})
        self.release("external/handbook", {"x": "x\n"})
        (self.repo / "external/handbook/x").write_text("changed\n")  # the audit verifies the handbook itself
        self.assertEqual(self.check("external-releases"), [])
        (dist / "fonts/a.woff2").unlink()
        [finding] = self.check("external-releases")
        self.assertEqual((finding["level"], finding["where"], finding["message"]),
                         ("error", "external/brand/", "fonts/a.woff2: listed but missing"))
        self.write("vendir.yml", "apiVersion: vendir.k14s.io/v1alpha1\nkind: Config\ndirectories:\n"
                   "  - path: external\n    contents:\n      - path: brand\n        git:\n"
                   "          url: https://git.example.com/example-co/brand.git\n          ref: v1.0.0\n"
                   "        includePaths:\n          - dist/manifest.json\n          - dist/logo/**\n"
                   "        newRootPath: dist\n")
        self.assertEqual(self.check("external-releases"), [])  # a part, as vendir.yml selects it
        (dist / "logo/a.svg").write_text("<svg changed/>\n")
        self.assertEqual([f["message"] for f in self.check("external-releases")],
                         ["logo/a.svg: content differs from the manifest"])
        self.write("vendir.yml", "directories: [{path: external}]\n")
        self.assertEqual([f["level"] for f in self.check("external-releases")], ["note", "error", "error"])

    def test_external_releases_accepts_a_release_from_before_the_contract(self):
        manifest = self.release("external/brand", {"logo/a.svg": "<svg/>\n"}) / "manifest.json"
        data = json.loads(manifest.read_text())
        del data["executable"]
        manifest.write_text(json.dumps(data))
        [finding] = self.check("external-releases")
        self.assertEqual(finding["level"], "warning")
        self.assertIn("no list of executable files", finding["message"])

    def test_external_releases_notes_a_part_without_its_manifest(self):
        self.write("external/brand/logo/a.svg", "<svg/>\n")
        self.write("vendir.yml", "directories:\n  - path: external\n    contents:\n      - path: brand\n"
                   "        git:\n          url: https://git.example.com/example-co/brand.git\n"
                   "        includePaths:\n          - dist/logo/**\n        newRootPath: dist\n")
        [finding] = self.check("external-releases")
        self.assertEqual((finding["level"], finding["where"]), ("note", "external/brand/"))
        self.assertIn("without its manifest.json", finding["message"])

    def test_external_releases_writes_no_byte_code_into_the_release(self):
        """Run by hand without -B, the check imports oc_release.py of its release and must not leave
        __pycache__ there, which would be a stray file of the vendored release."""
        release = Path(self.tmp.name) / "release"
        (release / "kit/external-releases").mkdir(parents=True)
        (release / "tools").mkdir()
        (release / "kit/external-releases/check.py").write_text((ROOT / "kit/external-releases/check.py").read_text())
        (release / "tools/oc_release.py").write_text(Path(oc_release.__file__).read_text())
        self.release("external/brand", {"logo/a.svg": "<svg/>\n"})
        environment = {key: value for key, value in os.environ.items() if key != "PYTHONDONTWRITEBYTECODE"}
        done = subprocess.run([sys.executable, "-I", release / "kit/external-releases/check.py", self.repo],
                              capture_output=True, text=True, env=environment)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(list(release.rglob("__pycache__")), [])

    @unittest.skipUnless(os.name == "posix", "symbolic links")
    def test_external_releases_reads_no_linked_folder(self):
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        (self.repo / "external").mkdir()
        (self.repo / "external/brand").symlink_to(outside)
        [finding] = self.check("external-releases")
        self.assertIn("is a symbolic link or lies behind one", finding["message"])


if __name__ == "__main__":
    unittest.main()

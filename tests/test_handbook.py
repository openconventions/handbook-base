"""Tests of tools/handbook.py against the fictional organisation in tests/fixtures/example-co."""

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
BASE_VERSION = (ROOT / "VERSION").read_text().strip()  # the catalogue version this tree releases
FIXTURE = ROOT / "tests" / "fixtures" / "example-co"
PROFILE = FIXTURE / "handbook"
sys.path.insert(0, str(ROOT / "tools"))
import handbook_tool as handbook  # noqa: E402  (it puts oc_release of external/common/ on the path)
import oc_release  # noqa: E402


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        argv = [str(arg) for arg in argv]
        notes = ["--verbose"] if argv and argv[0] in ("check", "build") and "--json" not in argv else []
        code = handbook.main([*argv, *notes])  # with the notes, which only --verbose prints
    return code, out.getvalue(), err.getvalue()


# Every error that the tests provoke must tell the adopter how to fix it (tooling.md of common): the
# errors without a hint are collected here and fail the module at its end.
ERRORS_WITHOUT_HINT = []
_add_finding = handbook.Findings.add


def _add_finding_with_hint_check(self, level, where, message, hint=None, code=None, label=None):
    if level == "error" and not hint:
        ERRORS_WITHOUT_HINT.append(f"{where}: {message}")
    _add_finding(self, level, where, message, hint, code, label)


handbook.Findings.add = _add_finding_with_hint_check


def tearDownModule():
    if ERRORS_WITHOUT_HINT:
        raise AssertionError("errors without a hint:\n" + "\n".join(sorted(set(ERRORS_WITHOUT_HINT))))


class Org:
    """A writable copy of the fixture organisation with its own copy of the catalogue."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copytree(FIXTURE, self.root / "example-co")
        for name in ("catalog", "locales", "kit", "schemas", "LICENSES", "external/common"):
            shutil.copytree(ROOT / name, self.root / "base" / name)
        shutil.copy(ROOT / "VERSION", self.root / "base" / "VERSION")
        self.profile = self.root / "example-co" / "handbook"
        self.repos = self.root / "example-co" / "repos"
        self.edit("handbook.toml", r"^source = .*$", 'source = "../../base"')

    def path(self, rel):
        return self.root / "base" / rel[5:] if rel.startswith("base/") else self.profile / rel

    def edit(self, rel, pattern, replacement):
        path = self.path(rel)
        text, count = re.subn(pattern, replacement, path.read_text(encoding="utf-8"), flags=re.M)
        assert count, f"{pattern!r} not found in {rel}"
        path.write_text(text, encoding="utf-8")

    def write(self, rel, text):
        path = self.path(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def append(self, rel, text):
        path = self.path(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        path.write_text(old + text, encoding="utf-8")

    def bump(self, rule="AGT-4", folder="agt", languages=("en", "de")):
        for lang in languages:
            path = self.root / f"base/catalog/rules/{folder}/{rule}.{lang}.md"
            current = int(re.search(r"^revision = (\d+)$", path.read_text(), re.M).group(1))
            self.edit(f"base/catalog/rules/{folder}/{rule}.{lang}.md", rf"^revision = {current}$",
                      f"revision = {current + 1}")

    def cleanup(self):
        self.tmp.cleanup()


class CheckTest(unittest.TestCase):
    def check(self, *changes):
        org = Org()
        self.addCleanup(org.cleanup)
        for change in changes:
            change(org)
        return run("check", org.profile)

    def test_fixture_passes(self):
        code, out, _ = run("check", PROFILE)
        self.assertEqual(code, 0, out)
        self.assertIn("0 error(s), 0 warning(s), 50 rules and 7 kit components", out)

    def test_errors(self):
        explanation = '\n[[explanation]]\nrule = "{}"\nscope = "*"\nreason = "We follow our own practice here."\n'
        cases = {
            "explanations are for SHOULD rules": [
                lambda o: o.append("exceptions.toml", explanation.format("SEC-2"))],
            "DOC-99 is not a rule": [lambda o: o.append("exceptions.toml", explanation.format("DOC-99"))],
            "expires must be later than granted": [
                lambda o: o.edit("exceptions.toml", r"^expires = 2027-02-01$", "expires = 2026-01-01")],
            "kit.strict: nothing is not a component of the catalogue or of the profile": [
                lambda o: o.append("handbook.toml", '\n[kit]\nstrict = ["nothing"]\n')],
            "the reason is empty": [
                lambda o: o.append("exceptions.toml", '\n[[explanation]]\nrule = "GIT-1"\nscope = "*"\n'
                                   'reason = "  "\n')],
            "'exception_max_months' was unexpected": [
                lambda o: o.edit("handbook.toml", r"^\[params\]$", "[settings]\nexception_max_months = 12\n\n[params]")],
            "'scope' is a required property": [
                lambda o: o.append("exceptions.toml", '\n[[exception]]\nrule = "SEC-1"\nreason = "A test."\n')],
            "'amend' was unexpected": [
                lambda o: o.append("handbook.toml", '\n[[amend]]\nrule = "PRE-1"\ntext = "Also emoji."\n')],
            "X-HW-1 is an own rule of the organisation, which changes its text in the rule itself": [
                lambda o: o.write("amend/X-HW-1.de.md", '+++\nrule = "X-HW-1"\n+++\n\nAuch Leihgeräte.\n')],
            "rule GIT-1 does not match the file name": [
                lambda o: o.write("amend/GIT-2.de.md", '+++\nrule = "GIT-1"\n+++\n\nText.\n')],
            "DEP-99 is not a rule of the catalogue or of the profile": [
                lambda o: o.write("amend/DEP-99.de.md", '+++\nrule = "DEP-99"\n+++\n\nText.\n')],
            "applies_to names infra, where CODE-4 does not apply": [
                lambda o: o.write("amend/CODE-4.de.md", '+++\nrule = "CODE-4"\napplies_to = { kind = ["infra"], '
                                  'visibility = ["all"] }\n+++\n\nText.\n')],
            "has the heading '## Mehr'": [
                lambda o: o.write("amend/GIT-1.de.md", '+++\nrule = "GIT-1"\n+++\n\n## Mehr\n\nText.\n')],
            "does not start with a +++ front matter block": [
                lambda o: o.write("amend/GIT-1.de.md", 'rule = "GIT-1"\n\nText.\n')],
            "has no text below its front matter": [
                lambda o: o.write("amend/GIT-1.de.md", '+++\nrule = "GIT-1"\n+++\n')],
            "amendments are files amend/<ID>.<lang>.md": [lambda o: o.write("amend/notes.txt", "Text.\n")],
            "only the canonical file of an amendment, amend/DEP-1.de.md, says where it applies": [
                lambda o: o.write("amend/DEP-1.en.md", '+++\nrule = "DEP-1"\napplies_to = { kind = ["code"], '
                                  'visibility = ["all"] }\n+++\n\nText.\n')],
            "but none in the handbook's language de or in en": [
                lambda o: o.write("amend/GIT-1.fr.md", '+++\nrule = "GIT-1"\n+++\n\nTexte.\n'),
                lambda o: o.write("amend/GIT-1.es.md", '+++\nrule = "GIT-1"\n+++\n\nTexto.\n')],
            "own rules start with X-": [
                lambda o: o.append("rules/hw/HW-2.de.md", (PROFILE / "rules/hw/X-HW-1.de.md")
                                   .read_text().replace('"X-HW-1"', '"HW-2"'))],
            "pack 'ui' is not one of the adopted packs": [
                lambda o: o.edit("rules/hw/X-HW-1.de.md", r'^pack = "core"$', 'pack = "ui"')],
            "AGT-4.de.md: revision 3 differs from revision 4": [lambda o: o.bump(languages=("en",))],
            "unknown parameter {{lab_dir}}": [
                lambda o: o.edit("rules/hw/X-HW-1.de.md", r"Inventar e[i]n\.$", "Inventar `{{lab_dir}}`.")],
            "params.git_autonomy: 'everything' is not one of propose, edit, local, branch, merge": [
                lambda o: o.edit("handbook.toml", r'^git_autonomy = .*$', 'git_autonomy = "everything"')],
            "params.colour: no rule or kit component declares this parameter": [
                lambda o: o.edit("handbook.toml", r"^\[params\]$", '[params]\ncolour = "blue"')],
            "level: 'OUGHT' is not one of": [
                lambda o: o.edit("rules/hw/X-HW-1.de.md", r'^level = "SHOULD"$', 'level = "OUGHT"')],
            "'version' was unexpected": [
                lambda o: o.edit("handbook.toml", r'^language = "de"$', 'version = "0.1.0"\nlanguage = "de"')],
            "'deviations' is reserved": [
                lambda o: o.edit("handbook.toml", r'^X-HW = .*$', 'X-HW = "deviations"')],
            "parameter git_autonomy is declared differently by AGT-4": [
                lambda o: o.edit("rules/hw/X-HW-1.de.md", r"^\+\+\+\n\n## Rule",
                                 '\n[params.git_autonomy]\ndescription = "Lab autonomy."\ndefault = "wild"\n'
                                 'enum = ["wild", "tame"]\n+++\n\n## Rule')],
            "family SEC belongs to pack 'core'": [
                lambda o: o.append("rules/sec/X-SEC-9.de.md", (PROFILE / "rules/hw/X-HW-1.de.md")
                                   .read_text().replace('"X-HW-1"', '"X-SEC-9"')
                                   .replace('pack = "core"', 'pack = "software"'))],
            "expires must be later than granted": [
                lambda o: o.edit("exceptions.toml", r"^expires = 2027-02-01$", "expires = 2026-02-01")],
        }
        for expected, changes in cases.items():
            with self.subTest(expected):
                code, out, _ = self.check(*changes)
                self.assertEqual(code, 1, out)
                self.assertIn(expected, out)

    def test_advice_is_no_error(self):
        """What breaks nothing is a warning or a note (decision 0032 of the project): the check passes."""
        cases = {
            ("note", "GIT-1 is a SHOULD rule; its exception counts, an explanation would be enough"): [
                lambda o: o.edit("exceptions.toml", r'^rule = "AGT-4"$', 'rule = "GIT-1"')],
            ("warning", "kit.strict: editorconfig is a component of kind config, not a check, so it changes "
                        "nothing"): [lambda o: o.append("handbook.toml", '\n[kit]\nstrict = ["editorconfig"]\n')],
            ("warning", "kit.strict: the check update-gate is not part of this handbook"): [
                lambda o: o.append("handbook.toml", '\n[kit]\nstrict = ["update-gate"]\n')],
            ("warning", "kit.deselect: nothing is not a component of the catalogue, so it leaves nothing out"): [
                lambda o: o.append("handbook.toml", '\n[kit]\ndeselect = ["nothing"]\n')],
            ("warning", "differs from revision 1 of the canonical file; the build uses X-HW-1.de.md instead"): [
                lambda o: o.append("rules/hw/X-HW-1.en.md", '+++\nid = "X-HW-1"\nrevision = 2\n+++\n\n'
                                   "## Rule\n\nText.\n\n## Why\n\nText.\n")],
            ("warning", "section '## Why' is missing, so the pages for people give no reason"): [
                lambda o: o.edit("rules/hw/X-HW-1.de.md", r"^## Why\n\nGeräte ohne.*\n.*\n\n", "")],
            ("warning", "GIT-1 is a MAY rule, which needs no explanation"): [
                lambda o: o.append("exceptions.toml", '\n[[explanation]]\nrule = "GIT-1"\nscope = "*"\n'
                                   'reason = "We write commits our way."\n'),
                lambda o: o.edit("base/catalog/rules/git/GIT-1.en.md", r'^level = "SHOULD"$', 'level = "MAY"')],
            ("warning", "CHANGELOG.md: has no section for version"): [
                lambda o: o.edit("CHANGELOG.md", r"^## \[", "## [9.")],
            ("warning", "the component has no files of its own; the release files it links carry the release's "
                        "licence, so its licence is not used"): [
                lambda o: o.write("base/kit/handbook-core/component.toml", (ROOT / "kit/handbook-core/component.toml")
                                  .read_text().replace('delivery =', 'licence = "Apache-2.0"\ndelivery ='))],
            ("warning", "title has 81 characters, more than the recommended 80"): [
                lambda o: o.edit("rules/hw/X-HW-1.de.md", r'^title = ".*"$', 'title = "' + "T" * 81 + '"')],
        }
        for (level, expected), changes in cases.items():
            with self.subTest(expected):
                code, out, _ = self.check(*changes)
                self.assertEqual(code, 0, out)
                line = next((line for line in out.splitlines() if expected in line), "")
                self.assertTrue(line.startswith(level), out)

    def test_an_own_rule_needs_no_scope_or_status(self):
        """applies_to and status are optional: the rule applies everywhere and is active."""
        code, out, _ = self.check(lambda o: o.edit("rules/hw/X-HW-1.de.md", r"^(applies_to|status) = .*\n", ""))
        self.assertEqual(code, 0, out)
        self.assertIn("0 error(s), 0 warning(s), 50 rules", out)

    def test_vendored_base_release_works_as_source(self):
        """The tool of dist/ checks a profile against dist/ and leaves the release intact."""
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp) / "handbook"
            shutil.copytree(PROFILE, profile)
            shutil.copytree(ROOT / "dist", profile / "external/handbook-base")
            toml = profile / "handbook.toml"
            toml.write_text(re.sub(r"^source = .*$", 'source = "external/handbook-base"',
                                   toml.read_text(), flags=re.M))
            tool = profile / "external/handbook-base/tools/handbook.py"
            result = subprocess.run([sys.executable, tool, "check", profile], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(oc_release.verify(profile / "external/handbook-base"), [])

    def test_outdated_exception_is_a_warning(self):
        code, out, _ = self.check(lambda o: o.bump())
        self.assertEqual(code, 0, out)
        self.assertIn("warning: exceptions.toml: exception AGT-4: given for revision 3; review it against revision 4",
                      out)


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dist = Path(cls.tmp.name) / "dist"
        cls.code, cls.out, cls.err = run("build", PROFILE, "--out", cls.dist)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def read(self, rel):
        return (self.dist / rel).read_text(encoding="utf-8")

    def build(self, org, *extra):
        dist = org.root / "dist"
        return (*run("build", org.profile, "--out", dist, *extra), dist)

    def test_release_files(self):
        self.assertEqual(self.code, 0, self.err)
        areas = ["agents", "code", "dependencies", "documentation", "git", "hardware", "repositories", "security",
                 "working"]
        expected = {"SHA256SUMS", "manifest.json", "rules.json", "agents/handbook.md", "docs/deviations.md",
                    "docs/handbook.md"}
        expected |= {f"{folder}/{area}.md" for folder in ("agents", "docs") for area in areas}
        expected |= {"kit.json", "REUSE.toml", "kit/agents-entry/check.py", "kit/decision-record/template.md",
                     "kit/editorconfig/editorconfig", "kit/review-deviations/SKILL.md",
                     "kit/x-device-register/devices.md", "kit/no-secret-files/check.py"}
        expected |= {f"LICENSES/{name}.txt" for name in ("CC-BY-4.0", "LicenseRef-Example-Co", "CC0-1.0",
                                                          "Apache-2.0")}
        # The tool, its schemas and the resolved labels, so that repositories can apply and audit
        expected |= {"tools/handbook.py", "tools/oc_release.py", "tools/oc_tools.py", "locales/en.toml",
                     "locales/de.toml"}
        expected |= {f"tools/handbook_tool/{p.name}" for p in (ROOT / "tools/handbook_tool").glob("*.py")}
        expected |= {f"schemas/v1/{p.name}" for p in (ROOT / "schemas/v1").glob("*.schema.json")}
        expected |= {f"schemas/common/v1/{p.name}"
                     for p in (ROOT / "external/common/schemas/v1").glob("*.schema.json")}
        files = {p.relative_to(self.dist).as_posix() for p in self.dist.rglob("*") if p.is_file()}
        self.assertEqual(files, expected)
        self.assertEqual(json.loads(self.read("manifest.json"))["executable"], ["tools/handbook.py"])
        labels = tomllib.loads(self.read("locales/de.toml"))
        self.assertEqual(labels["amendment"], "Ergänzung von {organisation}")
        self.assertEqual(set(labels), set(tomllib.loads((ROOT / "locales/en.toml").read_text())))

    def test_manifest_verifies(self):
        self.assertEqual(oc_release.verify(self.dist), [])
        manifest = json.loads(self.read("manifest.json"))
        self.assertEqual((manifest["name"], manifest["version"]), ("example-co/handbook", "1.0.0"))
        self.assertEqual(manifest["standard"], {"name": "openconventions/handbook-base", "version": BASE_VERSION})

    def test_every_markdown_file_starts_with_the_managed_header(self):
        for path in [*self.dist.glob("agents/*.md"), *self.dist.glob("docs/*.md")]:
            first = path.read_text(encoding="utf-8").split("\n")[0]
            self.assertRegex(first, r"^<!-- Verwaltet vom Handbuch-Build von Example Co .* -->$", path)

    def test_the_core_has_the_core_rules_and_says_when_to_read_the_rest(self):
        core = self.read("agents/handbook.md")
        self.assertIn("- **AGT-4** (MUST): ", core)
        self.assertNotIn("### AGT-4", core)
        self.assertNotIn("#### Regel", core)
        self.assertIn("- **WORK-2**: Fakten", core)  # only a level other than SHOULD is marked
        self.assertNotIn("**REPO-3**", core)
        self.assertRegex(core, r"\n- Bevor du .*: `external/handbook/agents/repositories.md` \(REPO\)\n")

    def test_agents_files_leave_out_why_and_docs_keep_it(self):
        self.assertNotIn("### Warum", self.read("agents/security.md"))
        self.assertIn("### Warum", self.read("docs/security.md"))
        self.assertIn("### Regel", self.read("agents/security.md"))
        self.assertIn("**Kurz:**", self.read("agents/security.md"))

    def test_parameters_are_filled_in(self):
        self.assertIn("Git-Befugnis `branch`", self.read("agents/handbook.md"))
        self.assertIn("`../private/<repo>/`", self.read("agents/security.md"))
        for path in self.dist.rglob("*"):
            if path.is_file() and path.parent.name not in ("tools", "handbook_tool", "v1"):
                self.assertNotIn("{{", path.read_text(encoding="utf-8"), path)

    def test_amendment_is_appended(self):
        text = "**Ergänzung von Example Co:** Example Co fasst die Updates des Content-Management-Systems"
        self.assertIn(text, self.read("agents/dependencies.md"))
        self.assertIn(text, self.read("docs/dependencies.md"))
        self.assertIn("in einem Pull Request zusammen.\n\n### Beispiel", self.read("agents/dependencies.md"))

    def test_own_rule_goes_to_its_area_in_the_handbook_language(self):
        hardware = self.read("agents/hardware.md")
        self.assertIn("\n# Geräte\n", hardware)
        self.assertIn("## X-HW-1 (SHOULD): Testgeräte tragen", hardware)
        self.assertIn("### Regel", hardware)
        self.assertNotIn("X-HW-1", self.err)
        rule = next(r for r in json.loads(self.read("rules.json"))["rules"] if r["id"] == "X-HW-1")
        self.assertEqual((rule["origin"], rule["area"], rule["language"]), ("own", "hardware", "de"))
        self.assertIsNone(rule["catalogue_version"])

    def test_rules_json_carries_deviations(self):
        rules = {r["id"]: r for r in json.loads(self.read("rules.json"))["rules"]}
        self.assertEqual(rules["AGT-4"]["params"], {"git_autonomy": "branch"})
        [exception] = rules["AGT-4"]["deviations"]
        self.assertEqual((exception["type"], exception["for_current_revision"]), ("exception", True))
        self.assertEqual(rules["DOC-7"]["deviations"][0]["type"], "explanation")
        self.assertEqual(rules["DEP-1"]["amendments"], [{
            "language": "de",
            "text": "Example Co fasst die Updates des Content-Management-Systems in einem Pull Request zusammen."}])
        self.assertEqual((rules["AGT-4"]["core"], rules["DEP-1"]["core"], rules["DEP-4"]["core"]), (True, False, True))
        self.assertEqual(list(rules)[:3], ["PRE-1", "AGT-1", "AGT-2"])

    def test_deviations_file(self):
        text = self.read("docs/deviations.md")
        self.assertIn("## Ausnahmen\n\n### AGT-4: Was KI-Agenten dürfen", text)
        self.assertIn("- Geltungsbereich: `legacy-*`", text)
        self.assertIn("## Begründungen\n\n### DOC-7", text)

    def test_missing_catalogue_translation_falls_back(self):
        org = Org()
        self.addCleanup(org.cleanup)
        (org.root / "base/catalog/rules/doc/DOC-5.de.md").unlink()
        code, _, err, dist = self.build(org)
        self.assertEqual(code, 0, err)
        self.assertIn("DOC-5.en.md: no 'de' translation, using 'en'", err)
        self.assertIn("## DOC-5 (SHOULD): One authoritative place per statement",
                      (dist / "docs/documentation.md").read_text())

    def test_english_build(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.edit("handbook.toml", r'^language = "de"$', 'language = "en"')
        code, _, err, dist = self.build(org)
        self.assertEqual(code, 0, err)
        self.assertEqual([line for line in err.splitlines() if "translation" in line],
                         ["note: rules/hw/X-HW-1.de.md: no 'en' translation, using 'de'"])
        security = (dist / "docs/security.md").read_text()
        self.assertIn("**Short:**", security)
        self.assertIn("### Why", security)

    def test_outdated_exception_is_marked(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.bump()
        code, _, err, dist = self.build(org)
        self.assertEqual(code, 0, err)
        self.assertIn("**Gegeben für Revision 3; gegen Revision 4 prüfen, gilt weiter.**",
                      (dist / "docs/deviations.md").read_text())

    def test_build_is_deterministic_and_check_compares(self):
        org = Org()
        self.addCleanup(org.cleanup)
        code, _, err, dist = self.build(org)
        self.assertEqual(code, 0, err)
        again = org.root / "again"
        run("build", org.profile, "--out", again)
        self.assertEqual(handbook.compare(dist, again), [])
        self.assertEqual(handbook.compare(self.dist, dist), [])
        self.assertEqual(self.build(org, "--check")[0], 0)
        (dist / "docs/git.md").write_text("changed\n")
        (dist / "stray.md").write_text("stray\n")
        code, out, err, _ = self.build(org, "--check")
        self.assertEqual(code, 1)
        self.assertIn("docs/git.md: differs", err)
        self.assertIn("stray.md: not part of the build", err)
        self.assertIn("out of date", out)

    def test_writes_to_dist_next_to_the_profile_by_default(self):
        org = Org()
        self.addCleanup(org.cleanup)
        code, out, err = run("build", org.profile)
        self.assertEqual(code, 0, err)
        self.assertIn(f"build: {org.profile / 'dist'}:", out)
        self.assertEqual(oc_release.verify(org.profile / "dist"), [])
        self.assertEqual(run("build", org.profile, "--check")[0], 0)
        (org.profile / "dist/docs/git.md").write_text("changed\n")
        self.assertEqual(run("build", org.profile, "--check")[0], 1)

    def test_the_handbook_repository_follows_its_own_handbook(self):
        org = Org()
        self.addCleanup(org.cleanup)
        self.assertEqual(run("build", org.profile)[0], 0)  # 1. build
        shutil.copytree(org.profile / "dist", org.profile / "external/handbook")  # 2. vendor
        code, out, _ = run("apply", org.profile)  # 3. apply
        self.assertEqual(code, 0, out)
        self.assertEqual(os.readlink(org.profile / ".agents/handbook.md"), "../external/handbook/agents/handbook.md")
        self.assertIn("`external/handbook/agents/security.md`", (org.profile / ".agents/handbook.md").read_text())
        self.assertEqual((org.profile / "LICENSES/LicenseRef-Example-Co.txt").read_bytes(),
                         (PROFILE / "LICENSES/LicenseRef-Example-Co.txt").read_bytes())
        report = org.root / "report.json"
        code, _, _ = run("audit", org.profile, org.profile, "--today", "2026-02-15", "--report", report)
        data = json.loads(report.read_text())
        self.assertEqual(code, 0, data["findings"])
        [repo] = data["repositories"]
        self.assertEqual((repo["name"], repo["handbook"]["verified"]), ("handbook", True))
        self.assertEqual(run("check", org.profile)[0], 0)
        self.assertEqual(run("build", org.profile, "--check")[0], 0)

    def test_refuses_to_replace_a_folder_that_is_no_release(self):
        org = Org()
        self.addCleanup(org.cleanup)
        (org.root / "dist").mkdir()
        (org.root / "dist" / "notes.txt").write_text("mine\n")
        code, _, err, _ = self.build(org)
        self.assertEqual(code, 1)
        self.assertIn("refusing to replace", err)

    def test_refuses_to_replace_a_foreign_release_or_a_file(self):
        org = Org()
        self.addCleanup(org.cleanup)
        (org.root / "dist").mkdir()
        (org.root / "dist" / "manifest.json").write_text('{"name": "openconventions/handbook-base"}\n')
        (org.root / "dist" / "index.html").write_text("mine\n")
        code, _, err, _ = self.build(org)
        self.assertEqual(code, 1)
        self.assertIn("holds the release 'openconventions/handbook-base'", err)
        self.assertTrue((org.root / "dist" / "index.html").exists())
        shutil.rmtree(org.root / "dist")
        (org.root / "dist").write_text("a file\n")
        code, _, err, _ = self.build(org)
        self.assertEqual(code, 1)
        self.assertIn("is not a folder", err)

    def test_rebuilds_its_own_release_from_inside_it(self):
        org = Org()
        self.addCleanup(org.cleanup)
        code, _, err, dist = self.build(org)
        self.assertEqual(code, 0, err)
        cwd = Path.cwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(dist)
        code, _, err = run("build", org.profile, "--out", ".")
        os.chdir(cwd)
        self.assertEqual(code, 0, err)
        self.assertEqual(oc_release.verify(dist), [])

    def test_same_parameter_declared_alike_is_fine(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.edit("rules/hw/X-HW-1.de.md", r"^\+\+\+\n\n## Rule",
                 '\n[params.git_autonomy]\ndescription = "Lab autonomy."\ndefault = "local"\n'
                 'enum = ["propose", "edit", "local", "branch", "merge"]\n'
                 'order = ["merge", "branch", "local", "edit", "propose"]\n'
                 '+++\n\n## Rule')
        code, out, _ = run("check", org.profile)
        self.assertEqual(code, 0, out)

    def test_build_stops_on_check_errors(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.edit("handbook.toml", r'^git_autonomy = .*$', 'git_autonomy = "everything"')
        code, _, err, dist = self.build(org)
        self.assertEqual(code, 1)
        self.assertIn("git_autonomy", err)
        self.assertFalse(dist.exists())


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def pin(self, repo="deploy-bot"):
        code, _, err = run("build", self.org.profile, "--out", self.org.repos / repo / "external/handbook")
        self.assertEqual(code, 0, err)
        code, out, _ = run("apply", self.org.repos / repo)
        self.assertEqual(code, 0, out)

    def audit(self, *repos, today="2027-01-15", strict=False, complete=False):
        report = self.org.root / "report.json"
        code, out, _ = run("audit", self.org.profile, *[self.org.repos / r for r in repos],
                           "--today", today, "--report", report, *(["--strict"] if strict else []),
                           *(["--all"] if complete else []))
        data = json.loads(report.read_text())
        findings = [(f["level"], f["where"], f["message"]) for f in data["findings"]]
        return code, out, data, findings

    def assertFinding(self, findings, level, where, message):
        self.assertTrue(
            any(f[0] == level and f[1].startswith(where) and message in f[2] for f in findings),
            f"no {level} at {where} containing {message!r} in {findings}",
        )

    def test_findings(self):
        self.pin()
        code, out, data, findings = self.audit("deploy-bot", "website")
        self.assertEqual(code, 1)
        # Errors only where a MUST rule is unmet: the expired exception and the MUST rule without one.
        self.assertEqual(sorted(f[1] for f in findings if f[0] == "error"),
                         ["website/repository.toml: explanation SEC-2"])
        # Expired, but its scope covers no audited repository: a warning; with --all an error.
        self.assertFinding(findings, "warning", "exceptions.toml: exception SEC-2", "expired on 2026-03-01")
        self.assertFinding(findings, "error", "website/repository.toml: explanation SEC-2", "SEC-2 is a MUST rule")
        self.assertFinding(findings, "warning", "exceptions.toml: exception AGT-4", "expires on 2027-02-01, in 17 day(s)")
        self.assertFinding(findings, "warning", "website/repository.toml: explanation DOC-99", "DOC-99 is not a rule")
        self.assertFinding(findings, "warning", "website", "pins no handbook release")
        self.assertFinding(findings, "warning", "website/.agents/handbook.md", "check agents-entry: does not resolve")
        self.assertFalse(any("matches none" in f[2] for f in findings))  # a note: not every repository is audited
        self.assertFalse(any("SEC-4" in f[1] for f in findings))  # a short reason is a reason
        self.assertEqual([f for f in findings if f[1].startswith("deploy-bot")], [])
        self.assertEqual(len(findings), 6, findings)
        _, _, _, every = self.audit("deploy-bot", "website", complete=True)
        self.assertFinding(every, "error", "exceptions.toml: exception SEC-2", "expired on 2026-03-01")
        repos = {r["name"]: r for r in data["repositories"]}
        self.assertEqual(repos["deploy-bot"]["handbook"],
                         {"name": "example-co/handbook", "version": "1.0.0", "verified": True})
        self.assertEqual([d["status"] for d in repos["deploy-bot"]["deviations"]], ["explained"])
        self.assertEqual(repos["website"]["explanations"], ["DOC-7"])
        # The Markdown report follows the handbook's language; the JSON report keeps English values.
        self.assertIn("# Konformitätsbericht: Example Co", out)
        self.assertIn("| SEC-2 | 2 | legacy-* | 2025-03-01 | 2026-03-01 | abgelaufen |", out)
        self.assertEqual([e["status"] for e in data["exceptions"]], ["valid", "expired"])

    def test_clean_repository_passes(self):
        self.pin()
        code, _, data, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 0, findings)
        self.assertEqual(findings, [("warning", "exceptions.toml: exception SEC-2", "expires on 2026-03-01, in 14 "
                                     "day(s)")])  # entries for unaudited repositories are notes

    def test_a_new_revision_asks_for_a_review(self):
        self.org.bump()
        self.pin()
        code, _, data, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 0, findings)  # a new revision asks for a review; the exception still counts
        self.assertFinding(findings, "warning", "exceptions.toml: exception AGT-4", "given for revision 3 of AGT-4; "
                           "review it against revision 4, it still counts")
        self.assertEqual(len([f for f in findings if "review it against" in f[2]]), 1)  # not also from check
        self.assertEqual(data["exceptions"][0]["status"], "valid")
        self.assertEqual(data["repositories"][0]["exceptions"], ["AGT-4"])

    def test_changed_pin_and_other_version(self):
        self.pin()
        (self.org.repos / "deploy-bot/external/handbook/agents/git.md").write_text("changed\n")
        self.org.write("VERSION", "1.1.0\n")
        code, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 1)
        self.assertFinding(findings, "error", "deploy-bot/external/handbook/", "agents/git.md: content differs")
        self.assertFinding(findings, "warning", "deploy-bot", "pins version 1.0.0, the profile is at 1.1.0")

    def test_exception_counts_only_from_granted(self):
        self.pin()
        code, _, data, findings = self.audit("deploy-bot", today="2025-12-01")
        self.assertFinding(findings, "warning", "exceptions.toml: exception AGT-4", "counts only from")
        self.assertEqual(data["repositories"][0]["exceptions"], [])  # not yet counting
        self.explain_must = (self.org.repos / "deploy-bot/repository.toml")
        self.explain_must.write_text(self.explain_must.read_text() + '\n[[explanation]]\nrule = "AGT-4"\n'
                                     'reason = "Merging deploys."\n')
        code, _, data, findings = self.audit("deploy-bot", today="2025-12-01")
        self.assertEqual(code, 1)
        self.assertFinding(findings, "error", "deploy-bot/repository.toml: explanation AGT-4", "AGT-4 is a MUST rule")
        code, _, data, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 0, findings)  # once it counts, the repository need not repeat it
        self.assertFinding(findings, "warning", "deploy-bot/repository.toml: explanation AGT-4",
                           "already covers for deploy-bot")

    def test_declaration_names_the_repository_and_limits_the_rules(self):
        self.pin()
        checkout = self.org.repos / "deploy-bot-checkout"
        (self.org.repos / "deploy-bot").rename(checkout)
        declaration = checkout / "repository.toml"
        declaration.write_text(declaration.read_text() + '\n[[explanation]]\nrule = "CODE-4"\n'
                               'reason = "The repository holds no code of its own at all."\n')
        code, _, data, findings = self.audit("deploy-bot-checkout", today="2026-02-15")
        self.assertEqual(code, 0, findings)
        [repo] = data["repositories"]
        self.assertEqual((repo["name"], repo["kind"], repo["visibility"]), ("deploy-bot", ["infra"], "private"))
        self.assertEqual(repo["rules_not_applying"], ["CODE-4", "CODE-5", "CODE-7", "CODE-10", "CODE-11"])
        self.assertEqual(repo["exceptions"], ["AGT-4"])
        self.assertEqual(repo["deviations"][1]["status"], "does not apply")
        self.assertFinding(findings, "warning", "deploy-bot/repository.toml: explanation CODE-4", "CODE-4 does not apply")

    def test_missing_and_invalid_declaration(self):
        self.pin()
        (self.org.repos / "deploy-bot/repository.toml").unlink()
        (self.org.repos / "website/repository.toml").write_text('name = "website"\nkind = ["web"]\n')
        _, _, data, findings = self.audit("deploy-bot", "website", today="2026-02-15")
        self.assertFinding(findings, "warning", "deploy-bot", "has no repository.toml; the audit uses the folder")
        self.assertFinding(findings, "warning", "website/repository.toml", "'visibility' is a required property")
        self.assertEqual([r["name"] for r in data["repositories"]], ["deploy-bot", "website"])

    def test_kit_links(self):
        self.pin()
        code, out, data, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 0, findings)
        [repo] = data["repositories"]
        self.assertEqual(repo["kit"], [
            {"component": "decision-record", "path": "docs/decisions/template.md", "status": "scaffold"},
            {"component": "handbook-core", "path": ".agents/handbook.md", "status": "ok"},
            {"component": "review-deviations", "path": ".agents/skills/review-deviations/SKILL.md", "status": "ok"}])
        self.assertEqual({c["id"]: c["implements"] for c in data["components"]}["decision-record"], ["DOC-7"])
        self.assertIn("| decision-record | template | scaffold | CC0-1.0 | DOC-7 | - |", out)
        self.assertIn("| handbook-core | config | reference | die des Releases | AGT-3 | - |", out)
        skill = self.org.repos / "deploy-bot/.agents/skills/review-deviations/SKILL.md"
        skill.unlink()
        _, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertFinding(findings, "warning", "deploy-bot/.agents/skills", "link to the kit component "
                           "review-deviations is missing")
        skill.symlink_to("../../../external/handbook/kit/review-deviations/GONE.md")
        _, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertFinding(findings, "warning", "deploy-bot/.agents/skills", "other link")
        skill.unlink()
        skill.symlink_to("../../../external/handbook/kit/review-deviations/SKILL.md")
        shutil.rmtree(self.org.repos / "deploy-bot/external/handbook/kit/review-deviations")
        code, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 1, findings)  # the release no longer verifies; the broken link is advice
        self.assertFinding(findings, "error", "deploy-bot/external/handbook/", "listed but missing")
        self.assertFinding(findings, "warning", "deploy-bot/.agents/skills", "is broken")
        code, _, _, findings = self.audit("deploy-bot", today="2026-02-15", strict=True)
        self.assertEqual(code, 1)
        self.assertFinding(findings, "error", "deploy-bot/.agents/skills", "is broken")

    def test_deselected_component_needs_no_link_and_unknown_ids_are_reported(self):
        self.pin()
        (self.org.repos / "deploy-bot/.agents/skills/review-deviations/SKILL.md").unlink()
        declaration = self.org.repos / "deploy-bot/repository.toml"
        declaration.write_text(declaration.read_text().replace(
            '["x-device-register"]', '["x-device-register", "review-deviations", "x-nothing"]'))
        _, _, data, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual([k["component"] for k in data["repositories"][0]["kit"]],
                         ["decision-record", "handbook-core"])
        self.assertFinding(findings, "warning", "deploy-bot/repository.toml", "x-nothing is not a component")

    def test_handbook_dir_must_match_the_handbook(self):
        self.pin()
        declaration = self.org.repos / "deploy-bot/repository.toml"
        declaration.write_text(declaration.read_text().replace('visibility = "private"\n',
                                                               'visibility = "private"\nhandbook_dir = "vendor/"\n'))
        code, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 0, findings)
        self.assertFinding(findings, "warning", "deploy-bot/repository.toml", "handbook_dir is vendor/, but the "
                           "handbook's is external/handbook/; the generated files name the handbook's folder")

    def test_licence_texts_and_unsafe_links(self):
        self.pin()
        (self.org.repos / "deploy-bot/LICENSES/CC0-1.0.txt").unlink()
        _, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertFinding(findings, "warning", "deploy-bot/LICENSES/CC0-1.0.txt", "REUSE reads licence texts only")
        agents = self.org.repos / "deploy-bot/.agents"
        shutil.rmtree(agents)
        (self.org.root / "outside").mkdir()
        agents.symlink_to("../../../outside")
        code, _, _, findings = self.audit("deploy-bot", today="2026-02-15", strict=True)
        self.assertEqual(code, 1)
        self.assertFinding(findings, "error", "deploy-bot/.agents/handbook.md", "resolves to a place outside")

    # REUSE-IgnoreStart (the test writes licence headers of a fictional repository)
    def test_stale_licence_texts_and_root_reuse_toml(self):
        self.pin()
        repo = self.org.repos / "deploy-bot"
        (repo / "LICENSES/LicenseRef-Old.txt").write_text("Old terms.\n")
        (repo / "LICENSES/MIT.txt").write_text("MIT terms.\n")
        (repo / "src").mkdir()
        (repo / "src/tool.py").write_text("# SPDX-License-Identifier: MIT\n")
        (repo / "REUSE.toml").write_text('version = 1\n\n[[annotations]]\npath = "**"\nprecedence = "aggregate"\n'
                                         'SPDX-FileCopyrightText = "Example Co"\nSPDX-License-Identifier = "MIT"\n')
        _, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertFinding(findings, "warning", "deploy-bot/LICENSES/LicenseRef-Old.txt", "reports it as unused")
        self.assertFalse(any("MIT.txt" in f[1] for f in findings), findings)
        self.assertFinding(findings, "warning", "deploy-bot/REUSE.toml", "precedence 'aggregate' covers external/handbook/")
        (repo / "REUSE.toml").write_text('version = 1\n\n[[annotations]]\npath = "src/**"\nprecedence = "override"\n'
                                         'SPDX-FileCopyrightText = "Example Co"\nSPDX-License-Identifier = "MIT"\n')
        _, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertFalse(any(f[1] == "deploy-bot/REUSE.toml" for f in findings), findings)
    # REUSE-IgnoreEnd

    def test_kit_errors_do_not_stop_the_audit(self):
        self.pin()
        self.org.edit("kit/x-device-register/component.toml", r'^path = .*$', 'path = "{{room}}/devices.md"')
        code, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 1)
        self.assertFinding(findings, "error", "kit/x-device-register/component.toml", "unknown parameter {{room}}")

    def test_german_quotes_end_a_sentence(self):
        self.assertTrue(handbook.is_sentence("Das Team sagt: „Wir bleiben dabei.“"))

    def test_explained_pin_and_a_list_in_agents_md_that_counts_no_more(self):
        repo = self.org.repos / "intranet"
        repo.mkdir()
        (repo / "repository.toml").write_text(
            'name = "intranet"\nkind = ["docs"]\nvisibility = "private"\n\n[[explanation]]\nrule = "AGT-3"\n'
            'reason = "The intranet is a prototype that is deleted at the end of the month."\n\n[[explanation]]\n'
            'rule = "GIT-1"\nreason = """Commits come from a\npublishing tool with fixed messages."""\n')
        (repo / "AGENTS.md").write_text("# AGENTS.md\n\n## Deviations from the handbook\n\n"
                                        "- SEC-2: An old list that the audit no longer reads.\n")
        code, _, data, findings = self.audit("intranet", today="2026-02-15")
        self.assertEqual([f for f in findings if f[1].startswith("intranet") and f[0] == "error"], [])
        [repo_report] = data["repositories"]
        self.assertEqual([d["rule"] for d in repo_report["deviations"]], ["AGT-3", "GIT-1"])
        self.assertEqual(repo_report["deviations"][1]["reason"],
                         "Commits come from a\npublishing tool with fixed messages.")



class VersionAndLanguageTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def build(self):
        dist = self.org.root / "dist"
        return (*run("build", self.org.profile, "--out", dist), dist)

    def test_version_comes_from_the_version_file(self):
        self.org.write("VERSION", "2.3.0\n")
        self.assertIn("CHANGELOG.md: has no section for version 2.3.0", run("check", self.org.profile)[1])
        self.org.append("CHANGELOG.md", "\n## [2.3.0] - 2027-01-01\n\n### Changed\n\n- A test.\n")
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads((dist / "manifest.json").read_text())["version"], "2.3.0")
        (self.org.profile / "VERSION").unlink()
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1)
        self.assertIn("VERSION: is missing", out)
        self.org.write("VERSION", "two\n")
        self.assertIn("'two' is not a version", run("check", self.org.profile)[1])
        self.org.write("VERSION", "1.02.0\n")
        self.assertIn("'1.02.0' is not a version X.Y.Z without leading zeros", run("check", self.org.profile)[1])
        self.org.write("VERSION", "1.0.0\n")
        self.org.edit("handbook.toml", r"^name = \"example-co/handbook\".*$", 'name = "example-co/handbook"\nversion = "1.0.0"')
        self.assertIn("Additional properties are not allowed ('version'", run("check", self.org.profile)[1])

    def test_catalogue_version_comes_from_its_version_file(self):
        self.org.write("base/VERSION", "0.2.0\n")  # the profile does not repeat it
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(json.loads((dist / "rules.json").read_text())["standard"]["version"], "0.2.0")
        (self.org.root / "base/VERSION").unlink()
        self.assertIn("no VERSION in", run("check", self.org.profile)[1])

    def test_own_locale_translation_and_area_title(self):
        self.org.edit("handbook.toml", r'^language = "de"$', 'language = "fr"')
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        documentation = (dist / "docs/documentation.md").read_text()
        self.assertIn("## DOC-7 (SHOULD): Les décisions sont consignées", documentation)
        self.assertIn("**En bref:** Les décisions difficiles à défaire ont une trace qui fait foi, par défaut "
                      "un fichier chacune dans `docs/decisions/`.", documentation)
        self.assertIn("### Règle", documentation)
        self.assertIn("## DOC-5 (SHOULD): One authoritative place per statement", documentation)
        self.assertIn("\n# Matériel\n", (dist / "agents/hardware.md").read_text())
        self.assertIn("# Manuel de Example Co", (dist / "agents/handbook.md").read_text())
        self.assertRegex(err, r"labels missing in 'fr', using a fallback for: [^\n]*\bamendment\b")
        rules = {r["id"]: r for r in json.loads((dist / "rules.json").read_text())["rules"]}
        self.assertEqual((rules["DOC-7"]["language"], rules["DOC-5"]["language"]), ("fr", "en"))

    def test_own_translation_replaces_the_catalogue_one(self):
        text = (self.org.profile / "translations/fr/doc/DOC-7.fr.md").read_text()
        self.org.write("translations/de/doc/DOC-7.de.md", text.replace("Les décisions sont consignées",
                                                                       "Entscheidungen von Example Co"))
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        self.assertIn("## DOC-7 (SHOULD): Entscheidungen von Example Co",
                      (dist / "docs/documentation.md").read_text())

    def test_outdated_own_translation_falls_back_to_english(self):
        self.org.bump("DOC-7", "doc")
        self.org.edit("handbook.toml", r'^language = "de"$', 'language = "fr"')
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        self.assertIn("DOC-7.fr.md: revision 2 is older than revision 3", err)
        self.assertIn("## DOC-7 (SHOULD): Decisions are recorded", (dist / "docs/documentation.md").read_text())

    def test_errors(self):
        translation = (FIXTURE / "handbook/translations/fr/doc/DOC-7.fr.md").read_text()
        cases = {
            "translations of own rules live next to them": [
                lambda o: o.write("translations/fr/hw/X-HW-1.fr.md", translation.replace("DOC-7", "X-HW-1"))],
            "belongs in the folder translations/fr/doc/": [
                lambda o: o.write("translations/fr/sec/DOC-7.fr.md", translation)],
            "translations are named translations/<lang>/<family>/<ID>.<lang>.md": [
                lambda o: o.write("translations/de/doc/DOC-7.fr.md", translation)],
            "revision 3 differs from revision 2": [
                lambda o: o.edit("translations/fr/doc/DOC-7.fr.md", r"^revision = 2$", "revision = 3")],
            "handbook: unknown placeholder name": [
                lambda o: o.edit("locales/fr.toml", r"^handbook = .*$", 'handbook = "Manuel de {name}"')],
        }
        for expected, changes in cases.items():
            with self.subTest(expected):
                org = Org()
                self.addCleanup(org.cleanup)
                for change in changes:
                    change(org)
                code, out, _ = run("check", org.profile)
                self.assertEqual(code, 1, out)
                self.assertIn(expected, out)

    def test_unknown_label_is_a_warning(self):
        self.org.append("locales/fr.toml", 'colour = "Couleur"\n')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        self.assertIn("colour: not a label of the catalogue", out)


def component(cid, kind="template", delivery="scaffold", licence="CC0-1.0", targets=(("file.md", "docs/file.md"),),
              extra=""):
    """The text of a component.toml for tests."""
    lines = [f'id = "{cid}"', f'kind = "{kind}"', 'pack = "core"', 'description = "A component."',
             f'licence = "{licence}"', 'applies_to = { kind = ["all"], visibility = ["all"] }',
             f'delivery = "{delivery}"', extra]
    for source, path in targets:
        lines += ["", "[[targets]]", f'source = "{source}"', f'path = "{path}"']
    return "\n".join(lines) + "\n"


class KitTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def build(self, org=None):
        org = org or self.org
        dist = org.root / "dist"
        return (*run("build", org.profile, "--out", dist), dist)

    def kit(self, dist):
        return {c["id"]: c for c in json.loads((dist / "kit.json").read_text())["components"]}

    def check_fails(self, *expected):
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1, out)
        for message in expected:
            self.assertIn(message, out)
        return out

    def test_build_copies_and_fills_in_the_components(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\ndevice_prefix = "LAB-"\nskills_dir = ".claude/skills"')
        code, out, err, dist = self.build()
        self.assertEqual(code, 0, err)
        self.assertIn("7 kit components", out)
        kit = self.kit(dist)
        self.assertEqual(list(kit), ["agents-entry", "decision-record", "editorconfig", "handbook-core", "no-secret-files",
                                     "review-deviations", "x-device-register"])
        self.assertEqual(kit["review-deviations"]["targets"], [{
            "source": "kit/review-deviations/SKILL.md", "path": ".claude/skills/review-deviations/SKILL.md"}])
        self.assertEqual(kit["handbook-core"]["targets"], [{"source": "agents/handbook.md",
                                                            "path": ".agents/handbook.md"}])
        self.assertEqual(kit["decision-record"]["targets"][0]["path"], "docs/decisions/template.md")
        self.assertEqual((kit["x-device-register"]["options"], kit["x-device-register"]["origin"]),
                         ({"device_prefix": "LAB-"}, "own"))
        skill = (dist / "kit/review-deviations/SKILL.md").read_text()
        self.assertIn("`external/handbook/agents/handbook.md`", skill)
        self.assertNotIn(".agents/handbook.md", skill)
        self.assertIn("| LAB-0001 |", (dist / "kit/x-device-register/devices.md").read_text())
        self.assertEqual((dist / "kit/editorconfig/editorconfig").read_text(),  # templated, with its default
                         (ROOT / "kit/editorconfig/editorconfig").read_text().replace("{{markdown_max_line_length}}", "off"))
        self.assertFalse((dist / "kit/handbook-core").exists())

    def test_translated_sources_follow_the_language(self):
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        self.assertEqual((dist / "kit/decision-record/template.md").read_bytes(),
                         (ROOT / "kit/decision-record/template.de.md").read_bytes())
        self.assertFalse((dist / "kit/decision-record/template.de.md").exists())
        self.org.edit("handbook.toml", r'^language = "de"$', 'language = "fr"')
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        self.assertEqual((dist / "kit/decision-record/template.md").read_bytes(),
                         (ROOT / "kit/decision-record/template.md").read_bytes())
        self.assertIn("template.md: no 'fr' variant, using 'en'", err)

    def test_own_component_replaces_a_catalogue_component(self):
        self.org.write("kit/x-decision-record/component.toml", component(
            "x-decision-record", extra='replaces = "decision-record"',
            targets=(("adr.md", "{{decisions_dir}}/template.md"),)))
        self.org.write("kit/x-decision-record/adr.md", "# Our decision template\n")
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        self.assertIn("note: kit/x-decision-record/component.toml: replaces the catalogue component "
                      "decision-record", out)
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        kit = self.kit(dist)
        self.assertNotIn("decision-record", kit)
        self.assertEqual(kit["x-decision-record"]["replaces"], "decision-record")
        self.assertFalse((dist / "kit/decision-record").exists())

    def test_replacing_needs_the_same_targets_and_a_component_of_the_handbook(self):
        self.org.write("kit/x-decision-record/component.toml", component(
            "x-decision-record", extra='replaces = "decision-record"', targets=(("adr.md", "adr/template.md"),)))
        self.org.write("kit/x-decision-record/adr.md", "# Ours\n")
        self.check_fails("replaces decision-record, so it delivers the same targets: docs/decisions/template.md")
        self.org.edit("kit/x-decision-record/component.toml", r"^replaces = .*$", 'replaces = "nothing"')
        self.check_fails("replaces nothing, which is not a component of the catalogue")
        self.org.edit("kit/x-decision-record/component.toml", r"^replaces = .*$", 'replaces = "editorconfig"')
        self.org.edit("handbook.toml", r'^packs = .*$', 'packs = ["core"]')
        self.org.path("amend/DEP-1.de.md").unlink()  # DEP-1 is a rule of the pack software
        self.check_fails("replaces editorconfig, which is not part of this handbook")

    def test_only_identifier_placeholders_are_parameters(self):
        workflow = ("on: push\njobs:\n  check:\n    if: ${{ github.ref == 'refs/heads/main' }}\n"
                    "    runs-on: ${{ matrix.os }}\n    env:\n      RUNNER: ${{ runner }}\n"
                    "    container: {{ ci_image }}\n")
        self.org.write("kit/x-ci/component.toml", component(
            "x-ci", kind="workflow", delivery="reference", licence="Apache-2.0",
            targets=(("check.yml", ".github/workflows/check.yml"),),
            extra='templated = ["check.yml"]\n\n[options.ci_image]\ndescription = "Image."\ndefault = "alpine:3"'))
        self.org.write("kit/x-ci/check.yml", workflow)
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        built = (dist / "kit/x-ci/check.yml").read_text()
        self.assertIn("if: ${{ github.ref == 'refs/heads/main' }}", built)
        self.assertIn("runs-on: ${{ matrix.os }}", built)
        self.assertIn("RUNNER: ${{ runner }}", built)
        self.assertIn("container: alpine:3", built)
        self.org.write("kit/x-ci/check.yml", workflow + "    name: {{runner}}\n")
        self.check_fails("unknown parameter {{runner}}")

    def test_templated_files_use_no_options_of_other_components(self):
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "software", "reference"]')
        self.org.append("kit/x-device-register/devices.md", "\nChecks run `{{check_on}}`.\n")
        self.check_fails("{{check_on}} is an option of another component")

    def test_executable_sources(self):
        self.org.write("kit/x-hook/component.toml", component(
            "x-hook", kind="hook", delivery="reference", licence="Apache-2.0",
            targets=(("pre-commit", ".githooks/pre-commit"),), extra='executable = ["pre-commit"]'))
        self.org.write("kit/x-hook/pre-commit", "#!/bin/sh\nexit 0\n")
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        self.assertIn("kit/x-hook/pre-commit", json.loads((dist / "manifest.json").read_text())["executable"])
        self.assertTrue(os.access(dist / "kit/x-hook/pre-commit", os.X_OK))
        self.assertEqual(oc_release.verify(dist), [])

    def test_errors(self):
        fixture = (FIXTURE / "handbook/kit/x-device-register/component.toml").read_text()
        target = r'^path = .*$'
        cases = {
            "own components start with x-": [
                lambda o: o.write("kit/device-register/component.toml", fixture.replace('"x-device-register"',
                                                                                     '"device-register"')),
                lambda o: o.write("kit/device-register/devices.md", "Devices.\n")],
            "id x-other does not match the folder name": [
                lambda o: o.edit("kit/x-device-register/component.toml", r'^id = .*$', 'id = "x-other"')],
            "unknown parameter {{room}}": [
                lambda o: o.edit("kit/x-device-register/component.toml", target, 'path = "{{room}}/devices.md"')],
            "implements X-HW-9, which is not a rule": [
                lambda o: o.edit("kit/x-device-register/component.toml", r'^implements = .*$', 'implements = ["X-HW-9"]')],
            "templated: notes.md is not the source of a target": [
                lambda o: o.edit("kit/x-device-register/component.toml", r'^templated = .*$', 'templated = ["notes.md"]')],
            "source missing.md is not a file of the component": [
                lambda o: o.edit("kit/x-device-register/component.toml", r'^source = .*$', 'source = "missing.md"')],
            "option decisions_dir is declared differently by DOC-7": [
                lambda o: o.edit("kit/x-device-register/component.toml", r"^\[options.device_prefix\]$",
                                 '[options.decisions_dir]\ndescription = "Elsewhere."\ndefault = "adr/"\n\n'
                                 '[options.device_prefix]')],
            "pack 'ui' is not one of the adopted packs": [
                lambda o: o.edit("kit/x-device-register/component.toml", r'^pack = .*$', 'pack = "ui"')],
            "target docs/decisions/template.md is also a target of decision-record": [
                lambda o: o.edit("kit/x-device-register/component.toml", target, 'path = "{{decisions_dir}}template.md"')],
            "target .git/hooks/devices.md lies in .git/": [
                lambda o: o.edit("kit/x-device-register/component.toml", target, 'path = ".git/hooks/devices.md"')],
            "lies in .git/ or in the handbook folder external/handbook/": [
                lambda o: o.edit("kit/x-device-register/component.toml", target, 'path = "external/handbook/devices.md"')],
            "release agents/nothing.md is not a file the build writes": [
                lambda o: o.edit("kit/x-device-register/component.toml", r'^source = .*$', 'release = "agents/nothing.md"')],
            "kind: 'x_Register' is not valid": [
                lambda o: o.edit("kit/x-device-register/component.toml", r'^kind = .*$', 'kind = "x_Register"')],
            "licence: LICENSES/LicenseRef-Nothing.txt is missing": [
                lambda o: o.edit("kit/x-device-register/component.toml", r'^licence = .*$', 'licence = "LicenseRef-Nothing"')],
            "organisation.licence: LICENSES/LicenseRef-Example.txt is missing": [
                lambda o: o.edit("handbook.toml", r"^licence = .*$", 'licence = "LicenseRef-Example"')],
            "licence: a component with files of its own names their licence": [
                lambda o: o.edit("kit/x-device-register/component.toml", r"^licence = .*\n", "")],
            "organisation: 'copyright' is a required property": [
                lambda o: o.edit("handbook.toml", r"^copyright = .*\n", "")],
            "organisation/copyright: ['2026 Example Co', ' '] is not valid": [
                lambda o: o.edit("handbook.toml", r"^copyright = .*$", 'copyright = ["2026 Example Co", " "]')],
            "organisation: 'licence' is a required property": [
                lambda o: o.edit("handbook.toml", r"^licence = .*\n", "")],
        }
        for expected, changes in cases.items():
            with self.subTest(expected):
                org = Org()
                self.addCleanup(org.cleanup)
                for change in changes:
                    change(org)
                code, out, _ = run("check", org.profile)
                self.assertEqual(code, 1, out)
                self.assertIn(expected, out)

    def test_every_kit_error_is_reported(self):
        self.org.edit("kit/x-device-register/component.toml", r'^implements = .*$', 'implements = ["X-HW-9"]')
        self.org.edit("kit/x-device-register/component.toml", r'^path = .*$', 'path = "{{decisions_dir}}/template.md"')
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nskills_dir = "../skills/"')
        self.check_fails("implements X-HW-9", "is also a target of decision-record",
                         "becomes ../skills//review-deviations/SKILL.md, which leaves the repository")

    def test_licences_travel_with_the_release(self):
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        for name in ("CC-BY-4.0", "CC0-1.0", "Apache-2.0"):
            self.assertEqual((dist / f"LICENSES/{name}.txt").read_bytes(), (ROOT / f"LICENSES/{name}.txt").read_bytes())
        self.assertEqual((dist / "LICENSES/LicenseRef-Example-Co.txt").read_bytes(),
                         (PROFILE / "LICENSES/LicenseRef-Example-Co.txt").read_bytes())
        annotations = tomllib.loads((dist / "REUSE.toml").read_text())["annotations"]
        self.assertEqual([(a["path"], a["SPDX-License-Identifier"]) for a in annotations], [
            ("**", "CC-BY-4.0 AND LicenseRef-Example-Co"),
            (["tools/**", "schemas/**"], "Apache-2.0"),
            (["kit/agents-entry/**", "kit/decision-record/**", "kit/editorconfig/**", "kit/no-secret-files/**",
              "kit/review-deviations/**"], "CC0-1.0"),
            (["kit/x-device-register/**"], "CC0-1.0"),
        ])
        self.assertIn(f"Open Conventions contributors: catalogue openconventions/handbook-base {BASE_VERSION}",
                      annotations[0]["SPDX-FileCopyrightText"][0])
        self.assertEqual(annotations[0]["SPDX-FileCopyrightText"][1:], ["2026 Example Co"])
        self.assertEqual(annotations[3]["SPDX-FileCopyrightText"], ["2026 Example Co"])
        self.assertEqual(oc_release.verify(dist), [])
        self.reuse_lint(dist)

    def test_several_copyright_lines(self):
        self.org.edit("handbook.toml", r"^copyright = .*$", 'copyright = ["2026 Example Co", "2027 Example Labs"]')
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        annotations = tomllib.loads((dist / "REUSE.toml").read_text())["annotations"]
        self.assertEqual(annotations[0]["SPDX-FileCopyrightText"][1:], ["2026 Example Co", "2027 Example Labs"])
        self.assertEqual(annotations[-1]["SPDX-FileCopyrightText"], ["2026 Example Co", "2027 Example Labs"])
        self.reuse_lint(dist)

    def test_catalogue_licence_for_own_texts(self):
        self.org.edit("handbook.toml", r"^licence = .*$", 'licence = "CC-BY-4.0"')
        code, _, err, dist = self.build()
        self.assertEqual(code, 0, err)
        annotations = tomllib.loads((dist / "REUSE.toml").read_text())["annotations"]
        self.assertEqual(annotations[0]["SPDX-License-Identifier"], "CC-BY-4.0")
        self.assertFalse((dist / "LICENSES/LicenseRef-Example-Co.txt").exists())
        self.reuse_lint(dist)

    def test_repository_reuse_toml_follows_the_component_licences(self):
        annotations = tomllib.loads((ROOT / "REUSE.toml").read_text())["annotations"]
        self.assertEqual([a["SPDX-License-Identifier"] for a in annotations if "kit/**" in a["path"]], ["CC0-1.0"])
        for path in sorted((ROOT / "kit").glob("*/component.toml")):  # the whole kit is CC0-1.0 (decision 0031)
            self.assertIn(tomllib.loads(path.read_text()).get("licence", "CC0-1.0"), ("CC0-1.0",), path)

    def test_base_release_is_reuse_compliant(self):
        self.reuse_lint(ROOT / "dist", copy=True)

    def reuse_lint(self, dist, copy=False):
        if not shutil.which("reuse"):
            self.skipTest("reuse is not installed; the dev shell has it")
        if copy:
            target = Path(self.org.root) / "copy"
            shutil.copytree(dist, target)
            dist = target
        result = subprocess.run(["reuse", "--root", dist, "lint"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class ApplyTest(unittest.TestCase):
    LICENCES = {"Apache-2.0.txt", "CC-BY-4.0.txt", "CC0-1.0.txt", "LicenseRef-Example-Co.txt"}

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.repo = self.org.repos / "website"
        code, _, err = run("build", self.org.profile, "--out", self.repo / "external/handbook")
        self.assertEqual(code, 0, err)

    def rewrite_kit(self, change):
        """Changes kit.json of the vendored release and writes its manifest again, as a forged release would."""
        release = self.repo / "external/handbook"
        data = json.loads((release / "kit.json").read_text())
        change(data)
        (release / "kit.json").write_text(json.dumps(data))
        manifest = json.loads((release / "manifest.json").read_text())
        oc_release.write_manifest(release, manifest["name"], manifest["version"], standard=manifest["standard"],
                                  extra={"language": manifest["language"]})
        oc_release.write_sha256sums(release)

    def test_links_references_and_copies_scaffolds_once(self):
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        skill = self.repo / ".agents/skills/review-deviations/SKILL.md"
        self.assertEqual(os.readlink(skill), "../../../external/handbook/kit/review-deviations/SKILL.md")
        self.assertEqual(os.readlink(self.repo / ".agents/handbook.md"), "../external/handbook/agents/handbook.md")
        self.assertEqual(os.readlink(self.repo / ".editorconfig"), "external/handbook/kit/editorconfig/editorconfig")
        template = self.repo / "docs/decisions/template.md"
        self.assertFalse(template.is_symlink())
        self.assertEqual(template.read_text(), (ROOT / "kit/decision-record/template.de.md").read_text())
        self.assertEqual({p.name for p in (self.repo / "LICENSES").iterdir()}, self.LICENCES)
        self.assertIn("skipped: x-device-register (does not apply)", out)  # private only; website is public
        self.assertIn("3 linked, 1 copied, 4 licence text(s), 0 problem(s)", out)
        template.write_text("Our own template.\n")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        self.assertIn("0 linked, 0 copied, 0 licence text(s), 0 problem(s)", out)
        self.assertIn("kept: docs/decisions/template.md", out)
        self.assertEqual(template.read_text(), "Our own template.\n")
        self.assertEqual(run("apply", self.repo, "--check")[0], 0)

    def test_check_changes_nothing(self):
        code, out, _ = run("apply", self.repo, "--check")
        self.assertEqual(code, 1, out)
        self.assertIn("problem: .editorconfig: missing", out)
        self.assertIn("would copy: docs/decisions/template.md", out)
        self.assertIn("would copy: LICENSES/CC0-1.0.txt", out)
        for path in (".editorconfig", ".agents", "docs", "LICENSES"):
            self.assertFalse((self.repo / path).exists(), path)

    def test_never_overwrites(self):
        (self.repo / ".editorconfig").write_text("root = true\n")
        (self.repo / "LICENSES").mkdir()
        (self.repo / "LICENSES/CC0-1.0.txt").write_text("mine\n")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("problem: .editorconfig: not a link", out)
        self.assertEqual((self.repo / ".editorconfig").read_text(), "root = true\n")
        self.assertEqual((self.repo / "LICENSES/CC0-1.0.txt").read_text(), "mine\n")
        self.assertTrue((self.repo / ".agents/skills/review-deviations/SKILL.md").is_symlink())

    def test_never_writes_through_a_link_out_of_the_repository(self):
        outside = self.org.root / "outside"
        outside.mkdir()
        (self.repo / ".agents").symlink_to("../../outside")
        for argv in (("apply", self.repo, "--check"), ("apply", self.repo)):
            code, out, _ = run(*argv)
            self.assertEqual(code, 1, out)
            self.assertIn("problem: .agents/handbook.md: its folder resolves to a place outside the repository", out)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertIn("linked: .editorconfig", out)

    def test_links_through_a_folder_link_inside_the_repository(self):
        (self.repo / "config/agents").mkdir(parents=True)
        (self.repo / ".agents").symlink_to("config/agents")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        core = self.repo / "config/agents/handbook.md"
        self.assertEqual(os.readlink(core), "../../external/handbook/agents/handbook.md")
        self.assertEqual(core.read_text(), (self.repo / "external/handbook/agents/handbook.md").read_text())
        self.assertEqual(run("apply", self.repo, "--check")[0], 0)

    def test_reports_what_cannot_be_written_and_goes_on(self):
        (self.repo / "docs").mkdir()
        (self.repo / "docs/decisions").write_text("a file\n")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("problem: docs/decisions/template.md: cannot be written", out)
        self.assertIn("linked: .editorconfig", out)
        self.assertIn("copied: LICENSES/CC0-1.0.txt", out)

    def test_links_that_are_not_permitted_are_problems(self):
        with mock.patch.object(Path, "symlink_to", side_effect=PermissionError(1, "Operation not permitted")):
            code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("problem: .editorconfig: cannot be written: Operation not permitted", out)
        self.assertIn("copied: docs/decisions/template.md", out)

    def test_kit_json_is_validated_and_unsafe_targets_refused(self):
        self.rewrite_kit(lambda data: data["components"][0].update(delivery="copy"))
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("kit.json: components/0/delivery: 'copy' is not one of", out)

        def unsafe(data):
            components = {c["id"]: c for c in data["components"]}
            data["components"][0]["delivery"] = "reference"
            components["decision-record"]["delivery"] = "scaffold"
            components["decision-record"]["targets"][0]["path"] = ".git/hooks/template.md"
            components["editorconfig"]["targets"][0]["path"] = "external/handbook/x"
        self.rewrite_kit(unsafe)
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("problem: .git/hooks/template.md: lies in .git/", out)
        self.assertIn("problem: external/handbook/x: lies in .git/ or in the handbook folder", out)

    def test_deselected_and_inapplicable_components(self):
        declaration = self.repo / "repository.toml"
        declaration.write_text(declaration.read_text().replace('["code", "docs"]', '["docs"]')
                               + '\n[kit]\ndeselect = ["decision-record"]\n')
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        self.assertIn("skipped: decision-record (deselected)", out)
        self.assertIn("skipped: editorconfig (does not apply)", out)
        self.assertFalse((self.repo / ".editorconfig").exists())

    def test_needs_a_declaration_and_a_verified_release(self):
        (self.repo / "external/handbook/kit.json").write_text("{}\n")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1)
        self.assertIn("kit.json: content differs from the manifest", out)
        (self.repo / "repository.toml").unlink()
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1)
        self.assertIn("has no repository.toml", out)

    def test_own_handbook_dir_must_match_the_release(self):
        (self.repo / "external/handbook").rename(self.repo / "handbook")
        declaration = self.repo / "repository.toml"
        declaration.write_text(re.sub(r"(?m)^(visibility = .*\n)", '\\1handbook_dir = "handbook/"\n',
                                      declaration.read_text(), count=1))
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("handbook_dir is handbook/, but the release was built for external/handbook/", out)
        self.assertFalse((self.repo / ".editorconfig").exists())
        shutil.rmtree(self.repo / "handbook")
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nhandbook_dir = "handbook/"')
        code, _, err = run("build", self.org.profile, "--out", self.repo / "handbook")
        self.assertEqual(code, 0, err)
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        self.assertEqual(os.readlink(self.repo / ".editorconfig"), "handbook/kit/editorconfig/editorconfig")
        self.assertEqual(json.loads((self.repo / "handbook/kit.json").read_text())["handbook_dir"], "handbook/")

    def test_licence_texts_never_go_out_of_the_repository(self):
        outside = self.org.root / "outside"
        outside.mkdir()
        (self.repo / "LICENSES").symlink_to("../../outside")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("problem: LICENSES: resolves to a place outside the repository; no licence texts copied", out)
        self.assertEqual(list(outside.iterdir()), [])
        (self.repo / "LICENSES").unlink()
        (self.repo / "LICENSES").mkdir()
        (self.repo / "LICENSES/CC0-1.0.txt").symlink_to("../../../outside/planted.txt")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        self.assertFalse((outside / "planted.txt").exists())
        self.assertNotIn("copied: LICENSES/CC0-1.0.txt", out)
        self.assertIn("copied: LICENSES/Apache-2.0.txt", out)

    def test_scaffolds_and_licences_are_created_exclusively(self):
        (self.repo / "docs/decisions").mkdir(parents=True)
        (self.repo / "docs/decisions/template.md").symlink_to("../../../outside-template.md")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        self.assertIn("kept: docs/decisions/template.md", out)
        self.assertFalse((self.org.repos / "outside-template.md").exists())
        target = self.repo / "new.md"
        handbook.create_file(target, b"one")
        with self.assertRaises(FileExistsError):
            handbook.create_file(target, b"two")
        self.assertEqual(target.read_bytes(), b"one")

    def test_reserved_folders_are_judged_on_resolved_paths_and_without_case(self):
        (self.repo / ".git").mkdir()
        (self.repo / "docs").symlink_to(".git")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("problem: docs/decisions/template.md: lies in .git/", out)
        self.assertFalse((self.repo / ".git/decisions").exists())

        def unsafe(data):
            data["components"][1]["targets"][0]["path"] = ".GIT/hooks/pre-commit"
            data["components"][3]["targets"][0]["path"] = "External/Handbook/x"
        self.rewrite_kit(unsafe)
        code, out, _ = run("apply", self.repo)
        self.assertIn("problem: .GIT/hooks/pre-commit: lies in .git/", out)
        self.assertIn("problem: External/Handbook/x: lies in .git/ or in the handbook folder", out)
        for spelling in ("./external/handbook/", "external//handbook/"):
            declaration = self.repo / "repository.toml"
            text = re.sub(r"(?m)^handbook_dir = .*\n", "", declaration.read_text())
            declaration.write_text(re.sub(r"(?m)^(visibility = .*\n)", f'\\1handbook_dir = "{spelling}"\n', text,
                                          count=1))
            code, out, _ = run("apply", self.repo)
            self.assertEqual(code, 1, out)
            self.assertIn("handbook_dir: '" + spelling + "' does not match", out)
        self.assertTrue(handbook.reserved_target("external/handbook/x", "./external//handbook/"))


FINDINGS_SCHEMA = json.loads((ROOT / "external/common/schemas/v1/findings.schema.json").read_text())


def run_json(test, *argv):
    """Runs a command with --json; checks that stdout is one valid findings object and returns it."""
    code, out, _ = run(*argv, "--json")
    data = json.loads(out)  # exactly one JSON object and nothing else
    errors = list(Draft202012Validator(FINDINGS_SCHEMA).iter_errors(data))
    test.assertEqual(errors, [], data)
    test.assertEqual((data["tool"], data["version"]), ("handbook.py", (ROOT / "VERSION").read_text().strip()))
    test.assertEqual(data["ok"], code == 0, data)
    test.assertIn(code, (0, 1, 2))
    for finding in data["findings"]:
        if finding["level"] == "error":
            test.assertTrue(finding.get("hint"), finding)
    return code, data


def vendor(folder, source=ROOT / "dist", name="handbook-base"):
    """Copies a release into external/<name>/, as vendir sync would."""
    shutil.copytree(source, folder / "external" / name)


INIT = ("--name", "Example Co", "--copyright", "2026 Example Co")


class InitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def init(self, folder, *extra, licence="CC-BY-4.0"):
        return run("init", folder, *INIT, "--licence", licence, *extra)

    def test_skeleton_checks_and_builds_for_every_kind_of_licence(self):
        for licence in ("CC-BY-4.0", "CC0-1.0", "Apache-2.0", "LicenseRef-Example-Co", "MIT"):
            with self.subTest(licence):
                folder = self.root / licence / "handbook"
                code, out, _ = self.init(folder, "--packs", "software", licence=licence)
                self.assertEqual(code, 0, out)
                vendor(folder)
                code, out, _ = run("check", folder)
                self.assertEqual(code, 0, out)
                shipped = (ROOT / "LICENSES" / f"{licence}.txt").is_file()
                self.assertEqual("is the placeholder that handbook.py init wrote" in out, not shipped, out)
                self.assertIn("49 rules and 6 kit components", out)
                code, _, err = run("build", folder)
                self.assertEqual(code, 0, err)
                self.assertEqual(oc_release.verify(folder / "dist"), [])
                text = (folder / "dist/LICENSES" / f"{licence}.txt").read_bytes()
                self.assertEqual(text.startswith(handbook.PLACEHOLDER.encode()), not shipped)
                manifest = json.loads((folder / "dist/manifest.json").read_text())
                self.assertEqual((manifest["name"], manifest["version"]), ("example-co/handbook", "0.1.0"))
                if licence in ("CC-BY-4.0", "LicenseRef-Example-Co"):
                    self.reuse_lint(folder)

    def reuse_lint(self, folder):
        if not shutil.which("reuse"):
            return  # the dev shell has it; the gate runs there
        result = subprocess.run(["reuse", "--root", folder, "lint"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_files_and_sources(self):
        folder = self.root / "handbook"
        code, out, _ = self.init(folder, "--language", "de", "--release", "example/rules")
        self.assertEqual(code, 0, out)
        files = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
        self.assertEqual(files, {"handbook.toml", "VERSION", "exceptions.toml", "repository.toml", "AGENTS.md",
                                 "README.md", "CHANGELOG.md", ".gitattributes", "REUSE.toml", "vendir.yml",
                                 "LICENSES/CC-BY-4.0.txt", "LICENSES/CC0-1.0.txt", "LICENSES/Apache-2.0.txt"})
        # The Markdown files follow the handbook's language (decision 0025); config files stay English.
        agents = (folder / "AGENTS.md").read_text()
        self.assertIn("Lies zuerst `.agents/handbook.md`: Das", agents)
        self.assertIn("Handbuch von Example Co.", agents)
        self.assertIn("## Befehle", agents)
        de = tomllib.loads((ROOT / "locales/de.toml").read_text())
        self.assertIn(de["agents_deviations"], " ".join(agents.split()))
        self.assertNotIn("Abweichungen vom Handbuch\n", agents)
        self.assertIn('# [[explanation]]\n# rule = "DOC-8"', (folder / "repository.toml").read_text())
        self.assertIn("# Handbuch von Example Co", (folder / "README.md").read_text())
        self.assertIn("## [0.1.0]\n\n### Hinzugefügt", (folder / "CHANGELOG.md").read_text())
        self.assertIn("* text=auto eol=lf", (folder / ".gitattributes").read_text())
        self.assertTrue(all(len(line) <= 100 for name in ("AGENTS.md", "README.md", "CHANGELOG.md")
                            for line in (folder / name).read_text().splitlines()))
        profile = tomllib.loads((folder / "handbook.toml").read_text())
        self.assertEqual(profile["packs"], ["core"])
        self.assertEqual(profile["standard"], {"source": "external/handbook-base", "language": "de"})
        self.assertEqual(profile["organisation"], {"name": "Example Co", "copyright": "2026 Example Co",
                                                   "licence": "CC-BY-4.0"})
        self.assertEqual(profile["release"], {"name": "example/rules"})
        self.assertIn('# git_autonomy = "local"   # AGT-4:', (folder / "handbook.toml").read_text())
        self.assertEqual(tomllib.loads((folder / "exceptions.toml").read_text()), {})
        self.assertEqual(tomllib.loads((folder / "repository.toml").read_text()),
                         {"name": "handbook", "kind": ["docs"], "visibility": "private"})
        self.assertEqual(tomllib.loads((folder / "REUSE.toml").read_text())["annotations"][0]["precedence"], "closest")
        self.assertEqual((folder / "VERSION").read_text(), "0.1.0\n")
        vendir = (folder / "vendir.yml").read_text()
        for line in ('url: "https://github.com/openconventions/handbook-base"', f'ref: "v{BASE_VERSION}"',
                     "\n        lazy: true  # ", '- "dist/**/*"', "newRootPath: dist", "#     path: dist"):
            self.assertIn(line, vendir)
        # A folder next to the repository stays relative, so that both can move together; a folder that
        # shares only the root or the home folder with it is absolute and marked as one of this machine.
        local = self.root / "local" / "handbook"
        shutil.copytree(ROOT / "dist", self.root / "handbook-base-dist")
        code, out, _ = self.init(local, "--source", self.root / "handbook-base-dist")
        self.assertEqual(code, 0, out)
        self.assertIn('path: "../../handbook-base-dist"', (local / "vendir.yml").read_text())
        far = self.root / "far" / "handbook"
        shared = Path(os.path.commonpath([ROOT.resolve(), far.parent.resolve()]))
        if shared in (Path(shared.anchor), Path.home().resolve()):  # the temporary folder lies far from ROOT
            code, out, _ = self.init(far, "--source", ROOT / "dist")
            self.assertEqual(code, 0, out)
            vendir = (far / "vendir.yml").read_text()
            self.assertIn(f'path: "{(ROOT / "dist").resolve().as_posix()}"', vendir)
            self.assertIn("# A folder of this machine only", vendir)
        code, out, _ = self.init(self.root / "tagged", "--ref", "v0.2.0")
        self.assertEqual(code, 0, out)
        self.assertIn('ref: "v0.2.0"', (self.root / "tagged/vendir.yml").read_text())
        self.assertNotIn("version", tomllib.loads((self.root / "tagged/handbook.toml").read_text())["standard"])

    def test_only_the_licence_texts_of_the_release_are_copied(self):
        folder = self.root / "handbook"
        self.assertTrue((ROOT / "LICENSES/LicenseRef-OpenConventions-Brand.txt").is_file())  # of the logo, only here
        self.assertEqual(self.init(folder)[0], 0)
        self.assertEqual({p.name for p in (folder / "LICENSES").iterdir()},
                         {p.name for p in (ROOT / "dist/LICENSES").iterdir()})

    def test_never_overwrites(self):
        folder = self.root / "handbook"
        folder.mkdir()
        (folder / "README.md").write_text("Our own README.\n")
        code, data = run_json(self, "init", folder, *INIT, "--licence", "CC-BY-4.0")
        self.assertEqual(code, 2)
        self.assertIn("--force", data["findings"][0]["hint"])
        self.assertEqual([p.name for p in folder.iterdir()], ["README.md"])
        code, data = run_json(self, "init", folder, *INIT, "--licence", "CC-BY-4.0", "--force")
        self.assertEqual(code, 0, data)
        self.assertIn({"level": "note", "where": "README.md", "message": "kept, it exists"}, data["findings"])
        self.assertEqual((folder / "README.md").read_text(), "Our own README.\n")
        code, out, _ = self.init(folder, "--force")
        self.assertIn("0 file(s) written, 13 kept", out)

    def test_usage_errors(self):
        cases = {
            "is not an SPDX identifier": ["--licence", "CC BY"],
            "is not a BCP 47 language tag": ["--licence", "CC0-1.0", "--language", "German"],
            "not in the catalogue": ["--licence", "CC0-1.0", "--packs", "core,lab"],
            "is not a release tag": ["--licence", "CC0-1.0", "--ref", "main"],
            "is neither a folder nor a Git URL": ["--licence", "CC0-1.0", "--source", self.root / "nowhere"],
            "the following arguments are required: --licence": [],
        }
        for expected, extra in cases.items():
            with self.subTest(expected):
                code, data = run_json(self, "init", self.root / "handbook", *INIT, *extra)
                self.assertEqual(code, 2, data)
                [finding] = data["findings"]
                self.assertIn(expected, finding["message"])
                self.assertEqual(finding["where"], "command line")
                self.assertFalse((self.root / "handbook").exists())

    def test_the_new_handbook_follows_itself(self):
        folder = self.root / "handbook"
        self.assertEqual(self.init(folder)[0], 0)
        vendor(folder)
        self.assertEqual(run("build", folder)[0], 0)
        vendor(folder, folder / "dist", "handbook")
        code, out, _ = run("apply", folder)
        self.assertEqual(code, 0, out)
        code, data = run_json(self, "audit", folder, folder, "--today", "2026-12-20")
        self.assertEqual(code, 0, data)
        self.assertEqual([f for f in data["findings"] if f["level"] != "note"], [])

    def test_one_repository_builds_the_handbook_into_dist_handbook(self):
        folder = self.root / "example"
        self.assertEqual(self.init(folder)[0], 0)
        vendor(folder)
        path = folder / "handbook.toml"  # stated once: apply finds the release that names dist/handbook/
        path.write_text(path.read_text().replace("[params]\n", '[params]\nhandbook_dir = "dist/handbook/"\n'))
        self.assertEqual(run("build", folder, "--out", folder / "dist/handbook")[0], 0)
        code, out, _ = run("apply", folder)
        self.assertEqual(code, 0, out)
        self.assertEqual(os.readlink(folder / ".agents/handbook.md"), "../dist/handbook/agents/handbook.md")
        code, data = run_json(self, "audit", folder, folder, "--today", "2026-12-20")
        self.assertEqual(code, 0, data)

    def test_init_repository(self):
        handbook_dir = self.root / "handbook"
        self.assertEqual(self.init(handbook_dir)[0], 0)
        vendor(handbook_dir)
        self.assertEqual(run("build", handbook_dir)[0], 0)
        repo = self.root / "website"
        code, data = run_json(self, "init-repository", repo, "--kind", "code,docs", "--visibility", "public",
                              "--source", handbook_dir / "dist")
        self.assertEqual(code, 0, data)
        self.assertEqual(tomllib.loads((repo / "repository.toml").read_text()),
                         {"name": "website", "kind": ["code", "docs"], "visibility": "public"})
        self.assertIn('path: "../handbook/dist"', (repo / "vendir.yml").read_text())
        self.assertIn("Read `.agents/handbook.md` first", (repo / "AGENTS.md").read_text())
        vendor(repo, handbook_dir / "dist", "handbook")
        self.assertEqual(run("apply", repo)[0], 0)
        code, data = run_json(self, "audit", handbook_dir, repo, "--today", "2026-12-20")
        self.assertEqual(code, 0, data)
        self.assertEqual([f for f in data["findings"] if f["level"] == "warning"], [])
        # The release comes from a folder of this machine until it is tagged: a note the report shows.
        self.assertIn("website/vendir.yml", [f["where"] for f in data["findings"] if f["level"] == "note"])

        other = self.root / "app"
        other.mkdir()
        (other / "AGENTS.md").write_text("# AGENTS.md – app\n\nRun the tests.\n")
        code, data = run_json(self, "init-repository", other, "--kind", "code", "--visibility", "private",
                              "--source", "https://git.example.com/example-co/handbook", "--ref", "v1.0.0",
                              "--handbook-dir", "vendor/handbook/")
        self.assertEqual(code, 0, data)
        text = (other / "AGENTS.md").read_text()
        self.assertEqual(text, "# AGENTS.md – app\n\nRun the tests.\n")  # an AGENTS.md of its own stays as it is
        self.assertIn({"level": "warning", "where": "AGENTS.md",
                       "message": "does not tell agents to read .agents/handbook.md"},
                      [{k: v for k, v in f.items() if k != "hint"} for f in data["findings"]])
        self.assertEqual(tomllib.loads((other / "repository.toml").read_text())["handbook_dir"], "vendor/handbook/")
        vendir = (other / "vendir.yml").read_text()
        self.assertIn('- path: "vendor"', vendir)
        self.assertIn('- path: "handbook"', vendir)
        self.assertIn('ref: "v1.0.0"', vendir)
        code, data = run_json(self, "init-repository", other, "--kind", "code", "--visibility", "private")
        self.assertEqual(code, 0, data)
        self.assertEqual(text, (other / "AGENTS.md").read_text())
        for extra, expected in ((["--kind", "website"], "is not a list of"),
                                (["--kind", "code", "--handbook-dir", "../x/"], "is not a folder inside"),
                                (["--kind", "code", "--handbook-dir", "handbook/", "--source", "dist"],
                                 "has no parent folder")):
            code, data = run_json(self, "init-repository", other, "--visibility", "private", *extra)
            self.assertEqual(code, 2, data)
            self.assertIn(expected, data["findings"][0]["message"])

    def test_init_repository_keeps_the_repository_reuse_clean(self):
        handbook_dir = self.root / "handbook"
        self.assertEqual(self.init(handbook_dir, "--language", "de")[0], 0)
        vendor(handbook_dir)
        self.assertEqual(run("build", handbook_dir)[0], 0)
        repo = self.root / "website"
        code, data = run_json(self, "init-repository", repo, "--kind", "code", "--visibility", "public",
                              "--source", handbook_dir / "dist", "--licence", "Apache-2.0",
                              "--copyright", "2026 Example Co")
        self.assertEqual(code, 0, data)
        agents = (repo / "AGENTS.md").read_text()  # in the language of the release in --source
        self.assertIn("## Befehle", agents)
        self.assertIn("`python3 external/handbook/tools/handbook.py audit external/handbook/ .`", agents)
        de = tomllib.loads((ROOT / "locales/de.toml").read_text())
        self.assertIn(de["agents_deviations"], " ".join(agents.split()))
        self.assertIn("# [[explanation]]", (repo / "repository.toml").read_text())
        self.assertEqual(tomllib.loads((repo / "REUSE.toml").read_text())["annotations"][0]["SPDX-License-Identifier"],
                         "Apache-2.0")
        self.assertEqual((repo / "LICENSES/Apache-2.0.txt").read_bytes(), (ROOT / "LICENSES/Apache-2.0.txt").read_bytes())
        own = self.root / "own-terms"
        self.assertEqual(self.init(own, licence="LicenseRef-Example-Co")[0], 0)
        (own / "LICENSES/LicenseRef-Example-Co.txt").write_text("All rights reserved.\n")
        vendor(own)
        self.assertEqual(run("build", own)[0], 0)
        member = self.root / "member"
        code, data = run_json(self, "init-repository", member, "--kind", "docs", "--visibility", "private",
                              "--source", own / "dist", "--licence", "LicenseRef-Example-Co",
                              "--copyright", "2026 Example Co")
        self.assertEqual(code, 0, data)  # the release carries the organisation's own terms
        self.assertEqual((member / "LICENSES/LicenseRef-Example-Co.txt").read_text(), "All rights reserved.\n")
        nowhere = self.root / "nowhere"
        code, data = run_json(self, "init-repository", nowhere, "--kind", "docs", "--visibility", "private",
                              "--source", own / "dist", "--licence", "LicenseRef-Nowhere", "--copyright", "2026 Example Co")
        self.assertEqual(code, 0, data)  # no text anywhere: a placeholder, and a warning that says so
        self.assertIn(("warning", "LICENSES/LicenseRef-Nowhere.txt"), [(f["level"], f["where"]) for f in data["findings"]])
        self.assertIn("* text=auto eol=lf", (repo / ".gitattributes").read_text())
        vendor(repo, handbook_dir / "dist", "handbook")
        self.assertEqual(run("apply", repo)[0], 0)
        self.reuse_lint(repo)
        code, data = run_json(self, "audit", repo / "external/handbook", repo, "--today", "2026-12-20")
        self.assertEqual(code, 0, data)
        code, data = run_json(self, "init-repository", self.root / "app", "--kind", "code", "--visibility",
                              "private", "--licence", "MIT")
        self.assertEqual(code, 2)
        self.assertIn("--licence and --copyright go together", data["findings"][0]["message"])
        code, data = run_json(self, "init-repository", self.root / "app", "--kind", "code", "--visibility",
                              "private", "--language", "en")
        self.assertEqual(code, 0, data)
        self.assertIn("## Commands", (self.root / "app/AGENTS.md").read_text())
        self.assertFalse((self.root / "app/REUSE.toml").exists())


class FindingsTest(unittest.TestCase):
    """--json of every command: one object valid against findings.schema.json, hints and exit codes."""

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def test_an_incomplete_release_cannot_run(self):
        for keep, missing in ((("handbook.py",), "handbook_tool/"), (("handbook.py", "handbook_tool"), "oc_release")):
            with self.subTest(missing), tempfile.TemporaryDirectory() as tmp:
                for name in keep:
                    source = ROOT / "tools" / name
                    if source.is_dir():
                        shutil.copytree(source, Path(tmp) / name, ignore=shutil.ignore_patterns("__pycache__"))
                    else:
                        shutil.copy(source, tmp)
                result = subprocess.run([sys.executable, "-I", "-B", str(Path(tmp) / "handbook.py"), "check", tmp,
                                         "--json"], capture_output=True, text=True, check=False)
                self.assertEqual(result.returncode, 2, result.stderr)
                finding = json.loads(result.stdout)["findings"][0]
                self.assertIn(missing.rstrip("/"), finding["message"])
                self.assertIn("again", finding["hint"])

    def test_check(self):
        code, data = run_json(self, "check", PROFILE)
        self.assertEqual((code, data["command"], data["target"]), (0, "check", str(PROFILE)))
        self.org.edit("handbook.toml", r"^git_autonomy = .*$", 'git_autonomy = "everything"')
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 1)
        self.assertIn({"level": "error", "where": "handbook.toml",
                       "message": "params.git_autonomy: 'everything' is not one of propose, edit, local, branch, merge",
                       "hint": "Set params.git_autonomy in handbook.toml to one of propose, edit, local, branch, merge."},
                      data["findings"])
        self.org.edit("handbook.toml", r"^\[release\]\nname = .*$", "")
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 1)
        [finding] = [f for f in data["findings"] if f["level"] == "error"]
        self.assertEqual(finding["hint"], "Add release to handbook.toml, as spec/profiles.md (profile file) describes.")

    def test_text_output_carries_the_hints(self):
        self.org.edit("handbook.toml", r"^git_autonomy = .*$", 'git_autonomy = "everything"')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1)
        self.assertIn("error: handbook.toml: params.git_autonomy: 'everything' is not one of propose, edit, "
                      "local, branch, merge\n  hint: Set params.git_autonomy in handbook.toml", out)

    def test_build(self):
        dist = self.org.root / "dist"
        code, data = run_json(self, "build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, data)
        (dist / "rules.json").write_text("{}\n")
        code, data = run_json(self, "build", self.org.profile, "--out", dist, "--check")
        self.assertEqual(code, 1)
        self.assertIn({"level": "error", "where": "../../dist/rules.json", "message": "differs",  # relative
                       "hint": "Build again with handbook.py build into ../../dist and commit the result."},
                      data["findings"])
        (self.org.root / "other").mkdir()
        (self.org.root / "other/notes.txt").write_text("Mine.\n")
        code, data = run_json(self, "build", self.org.profile, "--out", self.org.root / "other")
        self.assertEqual(code, 1)
        self.org.edit("handbook.toml", r"^git_autonomy = .*$", 'git_autonomy = "everything"')
        code, data = run_json(self, "build", self.org.profile, "--out", dist)
        self.assertEqual(code, 1)
        self.assertIn("params.git_autonomy", data["findings"][-1]["hint"])

    def test_apply(self):
        repo = self.org.repos / "website"
        self.assertEqual(run("build", self.org.profile, "--out", repo / "external/handbook")[0], 0)
        code, data = run_json(self, "apply", repo, "--check")
        self.assertEqual(code, 1)
        self.assertIn({"level": "error", "where": ".editorconfig",
                       "message": "missing -> external/handbook/kit/editorconfig/editorconfig",
                       "hint": "Run handbook.py apply without --check."}, data["findings"])
        code, data = run_json(self, "apply", repo)
        self.assertEqual(code, 0, data)
        self.assertIn({"level": "note", "where": ".editorconfig",
                       "message": "linked -> external/handbook/kit/editorconfig/editorconfig"}, data["findings"])
        (repo / "repository.toml").unlink()
        code, data = run_json(self, "apply", repo)
        self.assertEqual(code, 1)
        self.assertIn("handbook.py init-repository", data["findings"][0]["hint"])

    def test_audit(self):
        report, markdown = self.org.root / "audit.json", self.org.root / "conformance.md"
        code, data = run_json(self, "audit", self.org.profile, self.org.repos / "website", "--today", "2027-01-15",
                              "--report", report, "--markdown", markdown)
        self.assertEqual(code, 1)
        self.assertIn("pins no handbook release", " ".join(f["message"] for f in data["findings"]))
        saved = json.loads(report.read_text())
        self.assertEqual(saved["findings"], [f for f in data["findings"] if f["level"] != "note"])
        self.assertTrue(markdown.read_text().startswith("# Konformitätsbericht: Example Co"))

    def test_usage_errors_and_folders_that_do_not_exist(self):
        cases = [
            (["lint", PROFILE], "", "invalid choice"),
            (["check"], "check", "the following arguments are required: profile"),
            (["check", self.org.root / "nowhere"], "check", "is not a folder"),
            (["apply", self.org.root / "nowhere"], "apply", "is not a folder"),
            (["audit", PROFILE, "--today", "someday"], "audit", "invalid fromisoformat value"),
        ]
        for argv, command, expected in cases:
            with self.subTest(expected):
                code, data = run_json(self, *argv)
                self.assertEqual((code, data["command"]), (2, command), data)
                self.assertIn(expected, data["findings"][0]["message"])
        code, data = run_json(self, "audit", PROFILE, self.org.root / "audit.json")
        self.assertEqual(code, 2)
        self.assertIn("--report", data["findings"][0]["hint"])
        code, out, err = run("check")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("hint: Run handbook.py check --help", err)

    def test_a_folder_without_a_profile(self):
        code, data = run_json(self, "check", self.org.root)
        self.assertEqual(code, 1)
        self.assertIn("handbook.py init", data["findings"][0]["hint"])

    def test_a_tool_that_cannot_run(self):
        with mock.patch.object(handbook.Handbook, "write", side_effect=OSError(28, "No space left on device")):
            code, data = run_json(self, "build", self.org.profile, "--out", self.org.root / "dist")
        self.assertEqual(code, 2)
        self.assertIn("No space left on device", data["findings"][-1]["message"])


class OwnRuleLanguageTest(unittest.TestCase):
    """Own rules are canonical in the handbook's language (decision 0025)."""

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def test_an_english_only_own_rule_still_builds_with_a_fallback(self):
        text = (PROFILE / "rules/hw/X-HW-1.de.md").read_text()
        (self.org.profile / "rules/hw/X-HW-1.de.md").unlink()
        self.org.write("rules/hw/X-HW-1.en.md", text.replace("Testgeräte", "Devices"))
        code, _, err = run("build", self.org.profile, "--out", self.org.root / "dist")
        self.assertEqual(code, 0, err)
        self.assertIn("X-HW-1.en.md: no 'de' translation, using 'en'", err)

    def test_one_canonical_file_with_the_full_front_matter(self):
        self.org.write("rules/hw/X-HW-1.en.md", (PROFILE / "rules/hw/X-HW-1.de.md").read_text())
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1)
        self.assertIn("X-HW-1 has a full front matter in de, en; only its canonical file has one", out)
        self.org.write("rules/hw/X-HW-1.en.md", '+++\nid = "X-HW-1"\nrevision = 1\ntitle = "Devices carry a label"\n'
                       '+++\n\n## Rule\n\nLabel them.\n\n## Why\n\nThey get lost.\n')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        (self.org.profile / "rules/hw/X-HW-1.de.md").unlink()
        code, out, _ = run("check", self.org.profile)
        self.assertIn("translation without a canonical file of X-HW-1", out)
        self.assertIn("in the handbook's language, as X-HW-1.de.md", out)


class CatalogueEvolutionTest(unittest.TestCase):
    """Retired IDs, rules announced to become MUST, revisions of explanations and --since (H6)."""

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def test_retired_ids_are_never_assigned_again(self):
        self.org.edit("base/catalog/catalog.toml", r"^retired = \[\]$",
                      'retired = [{ id = "DOC-7", reason = "It moved to the governance pack." }]')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1)
        self.assertIn("DOC-7 is retired (It moved to the governance pack.) and never assigned again", out)
        self.org.edit("base/catalog/catalog.toml", r"^retired = .*$", 'retired = ["DOC-7"]')
        self.assertIn("retired: 'DOC-7' is not", run("check", self.org.profile)[1])

    def test_a_rule_announced_to_become_must(self):
        self.org.edit("base/catalog/rules/doc/DOC-7.en.md", r"^status = \"active\"$",
                      'status = "active"\nmust_from = "1.0.0"')
        self.org.edit("base/catalog/rules/git/GIT-1.en.md", r"^status = \"active\"$",
                      'status = "active"\nmust_from = "1.0.0"')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        self.assertIn("warning: exceptions.toml: explanation DOC-7: DOC-7 becomes a MUST rule in version 1.0.0 "
                      "of the catalogue; then an explanation is no longer enough", out)
        self.assertIn("note: ../../base/catalog/rules/git/GIT-1.en.md: GIT-1 becomes a MUST rule", out)
        dist = self.org.root / "dist"
        self.assertEqual(run("build", self.org.profile, "--out", dist)[0], 0)
        self.assertIn("*Angekündigt: wird ab Version 1.0.0 eine MUST-Regel.*", (dist / "docs/git.md").read_text())
        rules = {r["id"]: r for r in json.loads((dist / "rules.json").read_text())["rules"]}
        self.assertEqual(rules["GIT-1"]["must_from"], "1.0.0")
        self.assertNotIn("must_from", rules["SEC-2"])
        # A repository that explains the rule hears about it in the audit, from its own release too
        repo = self.org.repos / "website"
        self.assertEqual(run("build", self.org.profile, "--out", repo / "external/handbook")[0], 0)
        _, data = run_json(self, "audit", repo / "external/handbook", repo, "--today", "2027-01-15")
        self.assertIn(("warning", "website/repository.toml: explanation GIT-1"), [(f["level"], f["where"]) for f in data["findings"]
                                                            if "GIT-1 becomes a MUST rule" in f["message"]])
        self.org.edit("base/catalog/rules/sec/SEC-2.en.md", r"^status = \"active\"$",
                      'status = "active"\nmust_from = "1.0.0"')
        self.assertIn("must_from announces a rise to MUST, but the rule is a MUST rule",
                      run("check", self.org.profile)[1])

    def test_explanations_may_record_the_revision(self):
        self.org.edit("exceptions.toml", r'^rule = "DOC-7"$', 'rule = "DOC-7"\nrevision = 2')
        self.assertEqual(run("check", self.org.profile)[0], 0)
        self.org.bump("DOC-7", "doc")
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        self.assertIn("warning: exceptions.toml: explanation DOC-7: given for revision 2; review it against revision 3",
                      out)
        self.org.edit("exceptions.toml", r"^revision = 2\n(scope = \[\"website\"\])", r"revision = 4\n\1")
        self.assertIn("revision 4 does not exist; the rule is at revision 3", run("check", self.org.profile)[1])

    def test_a_vendored_catalogue_needs_its_manifest(self):
        shutil.copytree(self.org.root / "base", self.org.profile / "external/handbook-base")
        self.org.edit("handbook.toml", r"^source = .*$", 'source = "external/handbook-base"')
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 1)
        self.assertIn({"level": "error", "where": "external/handbook-base",
                       "message": "has no manifest.json, so the vendored catalogue cannot be verified"},
                      [{k: v for k, v in f.items() if k != "hint"} for f in data["findings"]])
        self.assertFalse([f for f in data["findings"] if os.path.isabs(f["where"])], data)

    def previous(self):
        previous = self.org.root / "previous"
        self.assertEqual(run("build", self.org.profile, "--out", previous)[0], 0)
        return previous

    def release(self, version, notes="### Changed\n\n- A test.\n"):
        self.org.write("VERSION", f"{version}\n")
        self.org.append("CHANGELOG.md", f"\n## [{version}]\n\n{notes}")

    def test_since_reports_what_is_gone_without_a_major_version(self):
        previous = self.previous()
        code, out, _ = run("check", self.org.profile, "--since", previous)
        self.assertEqual(code, 0, out)
        self.assertIn("warning: VERSION: 1.0.0 is not later than the previous release 1.0.0", out)
        self.org.edit("handbook.toml", r'^packs = .*$', 'packs = ["core"]')
        self.org.path("amend/DEP-1.de.md").unlink()  # DEP-1 is a rule of the pack software
        self.org.write("rules/hw/X-HW-2.de.md", (PROFILE / "rules/hw/X-HW-1.de.md").read_text()
                       .replace("X-HW-1", "X-HW-2"))
        self.release("1.1.0")
        code, data = run_json(self, "check", self.org.profile, "--since", previous)
        self.assertEqual(code, 1, data)
        gone = sorted(f["message"].split(" of 1.0.0")[0] for f in data["findings"] if f["level"] == "error")
        software = [f"rule {path.name.split('.')[0]}" for family in ("code", "dep", "git")
                    for path in (ROOT / "catalog/rules" / family).glob("*.en.md")]
        self.assertEqual(gone, sorted(["area code", "area dependencies", "area git", "kit component editorconfig",
                                       *software]))
        self.assertIn("Raise VERSION to 2.0.0", " ".join(f.get("hint", "") for f in data["findings"]))
        self.assertTrue(any(f["message"].startswith("new rule X-HW-2 (SHOULD) since 1.0.0: Testgeräte")
                            for f in data["findings"] if f["level"] == "note"), data)
        self.release("2.0.0")
        code, out, err = run("build", self.org.profile, "--out", self.org.root / "dist", "--since", previous)
        self.assertEqual(code, 0, out + err)  # migration notes are advice: no tool reads them
        self.assertIn("warning: CHANGELOG.md: the major version 2.0.0 has no section '### Migration'", out + err)
        shutil.rmtree(self.org.root / "dist")
        self.release("3.0.0", "### Removed\n\n- The pack software.\n\n### Migration\n\n- Drop the editorconfig link.\n")
        code, out, err = run("build", self.org.profile, "--out", self.org.root / "dist", "--since", previous)
        self.assertEqual(code, 0, out + err)
        self.assertIn("note: VERSION: rule GIT-1 of 1.0.0 is gone", err)
        code, data = run_json(self, "check", self.org.profile, "--since", self.org.repos)
        self.assertEqual(code, 2)
        self.assertIn("holds no handbook release", data["findings"][0]["message"])


    def test_a_retired_rule_may_go_in_a_minor_version(self):
        previous = self.previous()
        self.org.edit("base/catalog/rules/doc/DOC-7.en.md", r'^status = "active"$',
                      'status = "retired"\nreplaced_by = ["DOC-5"]')
        self.release("1.1.0")
        code, out, _ = run("check", self.org.profile, "--since", previous)
        self.assertEqual(code, 0, out)
        self.assertIn("note: VERSION: rule DOC-7 of 1.0.0 is gone (retired)", out)


class ReleaseToolsTest(unittest.TestCase):
    """A handbook release ships its tool, so a repository applies and audits itself (H5), and the audit
    notes what drifted from the release (H7)."""

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.repo = self.org.repos / "deploy-bot"
        self.release = self.repo / "external/handbook"
        self.assertEqual(run("build", self.org.profile, "--out", self.release)[0], 0)
        self.assertEqual(run("apply", self.repo)[0], 0)

    def tool(self, *argv):
        tool = self.release / "tools/handbook.py"
        result = subprocess.run([sys.executable, tool, *map(str, argv), "--json"], capture_output=True, text=True,
                                cwd=self.repo)
        return result.returncode, json.loads(result.stdout)

    def test_the_tool_of_the_release_applies_and_audits(self):
        code, data = self.tool("apply", ".", "--check")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["version"], (ROOT / "VERSION").read_text().strip())  # the base's version
        markdown = self.org.root / "conformance.md"
        code, data = self.tool("audit", "external/handbook", ".", "--today", "2026-12-20", "--markdown", markdown)
        self.assertEqual(code, 0, data)
        self.assertEqual([f for f in data["findings"] if f["level"] != "note"], [])
        self.assertIn("# Konformitätsbericht: Example Co", markdown.read_text())
        self.assertIn("| AGT-4 | 3 | deploy-bot | 2026-02-01 | 2027-02-01 | gültig |", markdown.read_text())
        self.assertIn("- Ausnahmen der Organisation: AGT-4", markdown.read_text())
        code, data = self.tool("audit", "external/handbook", ".", "--today", "2027-03-01")
        self.assertEqual(code, 1)
        self.assertIn("expired on 2027-02-01", " ".join(f["message"] for f in data["findings"]))
        (self.release / "rules.json").write_text("{}")
        code, data = self.tool("audit", "external/handbook", ".")
        self.assertEqual(code, 1)
        self.assertIn("content differs from the manifest", data["findings"][0]["message"])

    def test_changed_scaffolds_and_stale_links(self):
        template = self.repo / "docs/decisions/template.md"
        template.write_text(template.read_text() + "\nOur own addition.\n")
        stale = self.repo / ".agents/skills/old/SKILL.md"
        stale.parent.mkdir(parents=True)
        stale.symlink_to("../../../external/handbook/kit/old/SKILL.md")
        code, data = run_json(self, "audit", self.org.profile, self.repo, "--today", "2026-12-20")
        findings = {(f["level"], f["where"]): f["message"] for f in data["findings"]}
        self.assertIn("differs from the original of the kit component decision-record",
                      findings[("note", "deploy-bot/docs/decisions/template.md")])
        self.assertEqual(findings[("warning", "deploy-bot/.agents/skills/old/SKILL.md")],
                         "links to external/handbook/kit/old/SKILL.md, which the vendored handbook release no "
                         "longer ships")

    def test_a_link_checked_out_as_a_text_file(self):
        core = self.repo / ".agents/handbook.md"
        link = os.readlink(core)
        core.unlink()
        core.write_text(link)
        code, data = run_json(self, "audit", self.org.profile, self.repo, "--today", "2026-12-20")
        [finding] = [f for f in data["findings"] if f["where"] == "deploy-bot/.agents/handbook.md"]
        self.assertIn("is a text file that holds the link", finding["message"])
        self.assertIn("core.symlinks", finding["hint"])
        code, data = run_json(self, "apply", self.repo)
        self.assertEqual(code, 1)
        self.assertIn("core.symlinks", " ".join(f.get("hint", "") for f in data["findings"]))

    def test_licence_texts_of_every_vendored_release(self):
        brand = self.repo / "external/brand"
        (brand / "LICENSES").mkdir(parents=True)
        (brand / "LICENSES/LicenseRef-Example-Co-Brand.txt").write_text("All rights reserved.\n")
        oc_release.write_manifest(brand, "example-co/brand", "1.0.0")
        _, data = run_json(self, "audit", self.org.profile, self.repo, "--today", "2026-12-20")
        self.assertIn("copy it from external/brand/LICENSES/", " ".join(f["message"] for f in data["findings"]))
        code, data = run_json(self, "apply", self.repo)
        self.assertEqual(code, 0, data)
        self.assertEqual((self.repo / "LICENSES/LicenseRef-Example-Co-Brand.txt").read_text(), "All rights reserved.\n")


class PortabilityTest(unittest.TestCase):
    """Every text file is written with LF line endings (G6), and versions have no leading zeros (G8)."""

    def test_text_files_are_written_with_lf(self):
        calls, original = [], Path.write_text

        def write_text(path, data, *args, **kwargs):
            calls.append((path.name, kwargs.get("newline")))
            return original(path, data, *args, **kwargs)

        org = Org()
        self.addCleanup(org.cleanup)
        with mock.patch.object(Path, "write_text", autospec=True, side_effect=write_text):
            self.assertEqual(run("build", org.profile, "--out", org.root / "dist")[0], 0)
            run("audit", org.profile, "--today", "2026-12-20", "--report", org.root / "a.json",
                "--markdown", org.root / "a.md")
        written = [call for call in calls if call[0] not in ("handbook.toml",)]
        self.assertTrue(written)
        self.assertEqual([call for call in written if call[1] != "\n"], [])

    def test_tags_without_leading_zeros(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, data = run_json(self, "init", Path(tmp) / "h", *INIT, "--licence", "CC-BY-4.0", "--ref", "v01.0.0")
        self.assertEqual(code, 2)
        self.assertIn("is not a release tag", data["findings"][0]["message"])


class SkillTest(unittest.TestCase):
    SKILL = ROOT / "skills" / "adopt-open-conventions"

    def front_matter(self, path):
        lines = path.read_text(encoding="utf-8").split("\n")
        self.assertEqual(lines[0], "---")
        end = lines.index("---", 1)
        fields = {}
        for line in lines[1:end]:
            key, _, value = line.partition(": ")
            self.assertRegex(key, r"^[a-z-]+$", line)
            fields[key] = value.strip()
        return fields

    def test_front_matter_follows_the_agent_skills_format(self):
        fields = self.front_matter(self.SKILL / "SKILL.md")
        self.assertEqual(fields["name"], self.SKILL.name)
        self.assertRegex(fields["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(fields["name"]), 64)
        self.assertTrue(0 < len(fields["description"]) <= 1024, len(fields["description"]))
        for mark in (": ", " #"):  # a plain YAML scalar, which needs no quotes
            self.assertNotIn(mark, fields["description"])
        self.assertEqual(fields["license"], "CC-BY-4.0")
        self.assertLess(len((self.SKILL / "SKILL.md").read_text().split("\n")), 500)


if __name__ == "__main__":
    unittest.main()

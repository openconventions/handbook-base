"""Tests of tools/handbook.py against the fictional organisation in tests/fixtures/example-co."""

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "example-co"
PROFILE = FIXTURE / "handbook"
sys.path.insert(0, str(ROOT / "tools"))
import handbook  # noqa: E402
import oc_release  # noqa: E402


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = handbook.main([str(arg) for arg in argv])
    return code, out.getvalue(), err.getvalue()


class Org:
    """A writable copy of the fixture organisation with its own copy of the catalogue."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copytree(FIXTURE, self.root / "example-co")
        for name in ("catalog", "locales", "schemas"):
            shutil.copytree(ROOT / name, self.root / "base" / name)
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

    def append(self, rel, text):
        path = self.path(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        path.write_text(old + text, encoding="utf-8")

    def bump(self, rule="AGT-4", folder="agt", languages=("en", "de")):
        for lang in languages:
            self.edit(f"base/catalog/rules/{folder}/{rule}.{lang}.md", r"^revision = 1$", "revision = 2")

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
        self.assertIn("0 error(s), 0 warning(s), 10 rules", out)

    def test_errors(self):
        explanation = '\n[[explanation]]\nrule = "{}"\nscope = "*"\nreason = "We follow our own practice here."\n'
        cases = {
            "explanations are for SHOULD rules": [
                lambda o: o.append("exceptions.toml", explanation.format("SEC-2"))],
            "DOC-9 is not a rule": [lambda o: o.append("exceptions.toml", explanation.format("DOC-9"))],
            "exceptions are for MUST rules": [
                lambda o: o.edit("exceptions.toml", r'^rule = "AGT-4"$', 'rule = "GIT-1"')],
            "later than granted plus 12 months": [
                lambda o: o.edit("exceptions.toml", r"^expires = 2027-02-01$", "expires = 2027-03-01")],
            "the reason must be at least one full sentence": [
                lambda o: o.append("exceptions.toml", '\n[[explanation]]\nrule = "GIT-1"\nscope = "*"\n'
                                   'reason = "historic reasons"\n')],
            "the rule is not extensible": [
                lambda o: o.append("handbook.toml", '\n[[amend]]\nrule = "GIT-1"\ntext = "Also emoji."\n')],
            "own rules start with X-": [
                lambda o: o.append("rules/hw/HW-2.en.md", (PROFILE / "rules/hw/X-HW-1.en.md")
                                   .read_text().replace('"X-HW-1"', '"HW-2"'))],
            "pack 'ui' is not one of the adopted packs": [
                lambda o: o.edit("rules/hw/X-HW-1.en.md", r'^pack = "core"$', 'pack = "ui"')],
            "differs from revision 1 of the canonical file": [
                lambda o: o.append("rules/hw/X-HW-1.de.md", '+++\nid = "X-HW-1"\nrevision = 2\n+++\n\n'
                                   "## Rule\n\nText.\n\n## Why\n\nText.\n")],
            "AGT-4.de.md: revision 1 differs from revision 2": [lambda o: o.bump(languages=("en",))],
            "unknown parameter {{lab_dir}}": [
                lambda o: o.edit("rules/hw/X-HW-1.en.md", r"^the inventory before first use\.$",
                                 "the inventory in `{{lab_dir}}` before first use.")],
            "section '## Why' is missing": [
                lambda o: o.edit("rules/hw/X-HW-1.en.md", r"^## Why\n\nUnlabelled.*\n\n", "")],
            "params.git_autonomy: 'everything' is not one of propose, local, branch, merge": [
                lambda o: o.edit("handbook.toml", r'^git_autonomy = .*$', 'git_autonomy = "everything"')],
            "params.colour: no rule declares this parameter": [
                lambda o: o.edit("handbook.toml", r"^\[params\]$", '[params]\ncolour = "blue"')],
            "level: 'OUGHT' is not one of": [
                lambda o: o.edit("rules/hw/X-HW-1.en.md", r'^level = "SHOULD"$', 'level = "OUGHT"')],
            "standard.version is 0.2.0": [
                lambda o: o.edit("handbook.toml", r'^version = "0.1.0"$', 'version = "0.2.0"')],
            "'deviations' is reserved": [
                lambda o: o.edit("handbook.toml", r'^X-HW = "hardware"$', 'X-HW = "deviations"')],
            "parameter git_autonomy is declared differently by AGT-4": [
                lambda o: o.edit("rules/hw/X-HW-1.en.md", r"^\+\+\+\n\n## Rule",
                                 '\n[params.git_autonomy]\ndescription = "Lab autonomy."\ndefault = "wild"\n'
                                 'enum = ["wild", "tame"]\n+++\n\n## Rule')],
            "family SEC belongs to pack 'core'": [
                lambda o: o.append("rules/sec/X-SEC-9.en.md", (PROFILE / "rules/hw/X-HW-1.en.md")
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
        self.assertIn("no longer counts: granted for revision 1, the rule is at revision 2", out)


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
        areas = ["agents", "dependencies", "documentation", "git", "hardware", "security"]
        expected = {"SHA256SUMS", "manifest.json", "rules.json", "agents/handbook.md", "docs/deviations.md"}
        expected |= {f"{folder}/{area}.md" for folder in ("agents", "docs") for area in areas}
        files = {p.relative_to(self.dist).as_posix() for p in self.dist.rglob("*") if p.is_file()}
        self.assertEqual(files, expected)

    def test_manifest_verifies(self):
        self.assertEqual(oc_release.verify(self.dist), [])
        manifest = json.loads(self.read("manifest.json"))
        self.assertEqual((manifest["name"], manifest["version"]), ("example-co/handbook", "1.0.0"))
        self.assertEqual(manifest["standard"], {"name": "openconventions/handbook-base", "version": "0.1.0"})

    def test_every_markdown_file_starts_with_the_managed_header(self):
        for path in self.dist.rglob("*.md"):
            first = path.read_text(encoding="utf-8").split("\n")[0]
            self.assertRegex(first, r"^<!-- Verwaltet vom Handbuch-Build von Example Co .* -->$", path)

    def test_core_rules_in_full_and_one_line_for_the_others(self):
        core = self.read("agents/handbook.md")
        self.assertIn("### AGT-4 (MUST): Was Agents dürfen", core)
        self.assertIn("#### Regel", core)
        self.assertNotIn("#### Warum", core)
        self.assertIn("- **SEC-2** (MUST): Geheimnisse", core)
        self.assertNotIn("SEC-2 (MUST)", core)
        self.assertIn("`external/handbook/agents/security.md`", core)

    def test_agents_files_leave_out_why_and_docs_keep_it(self):
        self.assertNotIn("### Warum", self.read("agents/security.md"))
        self.assertIn("### Warum", self.read("docs/security.md"))
        self.assertIn("### Regel", self.read("agents/security.md"))
        self.assertIn("**Kurz:**", self.read("agents/security.md"))

    def test_parameters_are_filled_in(self):
        self.assertIn("Git-Befugnis `branch`", self.read("agents/handbook.md"))
        self.assertIn("`../private/<repo>/`", self.read("agents/security.md"))
        for path in self.dist.rglob("*"):
            if path.is_file():
                self.assertNotIn("{{", path.read_text(encoding="utf-8"), path)

    def test_amendment_is_appended(self):
        text = "**Ergänzung von Example Co:** Example Co groups all updates"
        self.assertIn(text, self.read("agents/dependencies.md"))
        self.assertIn(text, self.read("docs/dependencies.md"))

    def test_own_rule_goes_to_its_area_and_falls_back_to_english(self):
        hardware = self.read("agents/hardware.md")
        self.assertIn("## X-HW-1 (SHOULD): Test devices carry a label", hardware)
        self.assertIn("### Regel", hardware)
        self.assertIn("X-HW-1.en.md: no 'de' translation, using 'en'", self.err)
        rule = next(r for r in json.loads(self.read("rules.json"))["rules"] if r["id"] == "X-HW-1")
        self.assertEqual((rule["origin"], rule["area"], rule["language"]), ("own", "hardware", "en"))
        self.assertIsNone(rule["catalogue_version"])

    def test_rules_json_carries_deviations(self):
        rules = {r["id"]: r for r in json.loads(self.read("rules.json"))["rules"]}
        self.assertEqual(rules["AGT-4"]["params"], {"git_autonomy": "branch"})
        [exception] = rules["AGT-4"]["deviations"]
        self.assertEqual((exception["type"], exception["for_current_revision"]), ("exception", True))
        self.assertEqual(rules["DOC-7"]["deviations"][0]["type"], "explanation")
        self.assertEqual(rules["DEP-1"]["amendments"], [
            "Example Co groups all updates of the content management system in one pull request."])
        self.assertEqual(list(rules)[:3], ["PRE-1", "AGT-3", "AGT-4"])

    def test_deviations_file(self):
        text = self.read("docs/deviations.md")
        self.assertIn("## Ausnahmen\n\n### AGT-4: Was Agents dürfen", text)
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
        self.assertNotIn("translation", err)
        security = (dist / "docs/security.md").read_text()
        self.assertIn("**Short:**", security)
        self.assertIn("### Why", security)

    def test_outdated_exception_is_marked(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.bump()
        code, _, err, dist = self.build(org)
        self.assertEqual(code, 0, err)
        self.assertIn("**Gilt nicht mehr: erteilt für Revision 1, die Regel",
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
        org.edit("rules/hw/X-HW-1.en.md", r"^\+\+\+\n\n## Rule",
                 '\n[params.git_autonomy]\ndescription = "Lab autonomy."\ndefault = "local"\n'
                 'enum = ["propose", "local", "branch", "merge"]\n+++\n\n## Rule')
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

    def pin(self):
        code, _, err = run("build", self.org.profile, "--out", self.org.repos / "deploy-bot/external/handbook")
        self.assertEqual(code, 0, err)

    def audit(self, *repos, today="2027-01-15"):
        report = self.org.root / "report.json"
        code, out, _ = run("audit", self.org.profile, *[self.org.repos / r for r in repos],
                           "--today", today, "--json", report)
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
        self.assertFinding(findings, "error", "exceptions.toml: exception SEC-2", "expired on 2026-03-01")
        self.assertFinding(findings, "warning", "exceptions.toml: exception SEC-2", "matches none")
        self.assertFinding(findings, "error", "website/AGENTS.md:8", "at least one full sentence")
        self.assertFinding(findings, "error", "website/AGENTS.md:9", "SEC-2 is a MUST rule")
        self.assertFinding(findings, "error", "website/AGENTS.md:10", "DOC-9 is not a rule")
        self.assertFinding(findings, "error", "website", "pins no handbook release")
        self.assertEqual([f for f in findings if f[1].startswith("deploy-bot")], [])
        self.assertEqual(len(findings), 6, findings)
        repos = {r["name"]: r for r in data["repositories"]}
        self.assertEqual(repos["deploy-bot"]["handbook"],
                         {"name": "example-co/handbook", "version": "1.0.0", "verified": True})
        self.assertEqual([d["status"] for d in repos["deploy-bot"]["deviations"]],
                         ["exception until 2027-02-01", "explained"])
        self.assertEqual(repos["website"]["explanations"], ["DOC-7"])
        self.assertIn("# Conformance report: Example Co", out)
        self.assertIn("| SEC-2 | 1 | legacy-* | 2025-03-01 | 2026-03-01 | expired |", out)

    def test_clean_repository_passes(self):
        self.pin()
        code, _, data, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 0, findings)
        self.assertEqual({f[0] for f in findings}, {"warning"})  # entries for unaudited repositories

    def test_outdated_revision_is_an_error(self):
        self.org.bump()
        self.pin()
        code, _, data, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 1)
        self.assertFinding(findings, "error", "exceptions.toml: exception AGT-4", "granted for revision 1")
        self.assertFinding(findings, "error", "deploy-bot/AGENTS.md:7", "AGT-4 is a MUST rule")
        self.assertFalse(any("no longer counts" in f[2] for f in findings))
        self.assertEqual(data["exceptions"][0]["status"], "outdated revision")

    def test_changed_pin_and_other_version(self):
        self.pin()
        (self.org.repos / "deploy-bot/external/handbook/agents/git.md").write_text("changed\n")
        self.org.edit("handbook.toml", r'^version = "1.0.0"$', 'version = "1.1.0"')
        code, _, _, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 1)
        self.assertFinding(findings, "error", "deploy-bot/external/handbook/", "agents/git.md: content differs")
        self.assertFinding(findings, "warning", "deploy-bot", "pins version 1.0.0, the profile is at 1.1.0")

    def test_heading_case_does_not_matter(self):
        self.pin()
        agents = self.org.repos / "deploy-bot/AGENTS.md"
        agents.write_text(agents.read_text().replace("Deviations from the handbook", "Deviations From the Handbook"))
        code, _, data, findings = self.audit("deploy-bot", today="2026-02-15")
        self.assertEqual(code, 0, findings)
        self.assertEqual([d["rule"] for d in data["repositories"][0]["deviations"]], ["AGT-4", "GIT-1"])

    def test_exception_counts_only_from_granted(self):
        self.pin()
        code, _, data, findings = self.audit("deploy-bot", today="2025-12-01")
        self.assertEqual(code, 1)
        self.assertFinding(findings, "warning", "exceptions.toml: exception AGT-4", "counts only from")
        self.assertFinding(findings, "error", "deploy-bot/AGENTS.md:7", "AGT-4 is a MUST rule")

    def test_german_quotes_end_a_sentence(self):
        self.assertTrue(handbook.is_sentence("Das Team sagt: „Wir bleiben dabei.“"))

    def test_translated_heading_and_explained_pin(self):
        repo = self.org.repos / "intranet"
        repo.mkdir()
        (repo / "AGENTS.md").write_text(
            "# AGENTS.md\n\n## Abweichungen vom Handbuch\n\n"
            "- AGT-3: The intranet is a prototype that is deleted at the end of the month.\n"
            "- GIT-1: Commits come from a\n  publishing tool with fixed messages.\n\n```text\n- not: an item\n```\n"
        )
        code, _, data, findings = self.audit("intranet", today="2026-02-15")
        self.assertEqual(code, 0, findings)
        [repo_report] = data["repositories"]
        self.assertEqual([d["rule"] for d in repo_report["deviations"]], ["AGT-3", "GIT-1"])
        self.assertEqual(repo_report["deviations"][1]["reason"],
                         "Commits come from a publishing tool with fixed messages.")


if __name__ == "__main__":
    unittest.main()

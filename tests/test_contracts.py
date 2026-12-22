"""Tests of the contracts changed before the first release (decision 0031 of the project): amendments as
files, a repository's explanations in repository.toml, catalogue checks that the organisation counts
strictly ([kit] strict), and an audit that advises: it fails only where a MUST rule is unmet, a vendored
release does not verify or a parameter is looser than the handbook's, and audit --strict fails on every
finding as before; light exceptions without a maximum duration; reasons that only must not be empty."""

import json
import subprocess
import tomllib
import unittest
from unittest import mock

import test_handbook
from test_handbook import Org, handbook, oc_release, run, run_json
from test_pilot_gaps import Case, finish


def tearDownModule():
    test_handbook.tearDownModule()  # every error the tests provoke carries a hint


class AmendmentTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def build(self):
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        return dist, err

    def test_text_for_some_repositories_is_marked_in_the_area_file_and_the_core(self):
        self.org.write("amend/GIT-1.de.md", '+++\nrule = "GIT-1"\napplies_to = { kind = ["code"], visibility = '
                       '["public"] }\n+++\n\n- Der Scope nennt die App.\n- Kein Scope bei Änderungen am '
                       'Repository selbst.\n\n### Gültige Scopes\n\n`api`, `web`.\n')
        dist, _ = self.build()
        git = (dist / "agents/git.md").read_text()
        self.assertIn("**Ergänzung von Example Co für Repositorys der Art code und der Sichtbarkeit public:**\n\n- Der Scope nennt die App.", git)
        self.assertIn("\n#### Gültige Scopes\n", git)  # below the rule's Rule section, one level deeper
        self.assertNotIn("Ergänzung von", (dist / "agents/handbook.md").read_text())  # the core names the file once
        self.org.edit("amend/GIT-1.de.md", r'^rule = "GIT-1"$', 'rule = "GIT-1"\nshort = "Der Scope nennt die App."')
        self.assertIn(" Example Co für Repositorys der Art code und der Sichtbarkeit public: Der Scope nennt die App.\n",
                      (self.build()[0] / "agents/handbook.md").read_text())
        rules = {r["id"]: r for r in json.loads((dist / "rules.json").read_text())["rules"]}
        [amendment] = rules["GIT-1"]["amendments"]
        self.assertEqual(amendment["applies_to"], {"kind": ["code"], "visibility": ["public"]})
        self.assertEqual(rules["GIT-1"]["applies_to"], {"kind": ["all"], "visibility": ["all"]})  # the rule's own

    def test_widen_and_a_text_for_the_wider_scope(self):
        self.org.write("amend/CODE-4.de.md", '+++\nrule = "CODE-4"\nwiden = { kind = ["code", "infra"], visibility = '
                       '["all"] }\napplies_to = { kind = ["infra"], visibility = ["all"] }\n+++\n\n'
                       "Auch Ansible-Rollen haben Tests.\n")
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        dist, _ = self.build()
        rules = {r["id"]: r for r in json.loads((dist / "rules.json").read_text())["rules"]}
        self.assertEqual(rules["CODE-4"]["applies_to"], {"kind": ["code", "infra"], "visibility": ["all"]})
        self.assertIn("**Ergänzung von Example Co für Repositorys der Art infra:** Auch Ansible-Rollen", (dist / "docs/code.md").read_text())

    def test_the_text_falls_back_like_an_own_rule(self):
        self.org.path("amend/DEP-1.de.md").unlink()
        self.org.write("amend/DEP-1.en.md", '+++\nrule = "DEP-1"\n+++\n\nExample Co groups the CMS updates.\n')
        self.org.write("amend/DEP-1.fr.md", '+++\nrule = "DEP-1"\n+++\n\nExample Co regroupe les mises à jour.\n')
        dist, err = self.build()
        self.assertIn("amend/DEP-1.en.md: no 'de' text of the amendment of DEP-1, using 'en'", err)
        self.assertIn("**Ergänzung von Example Co:** Example Co groups the CMS updates.",
                      (dist / "agents/dependencies.md").read_text())
        self.org.write("amend/DEP-1.de.md", '+++\nrule = "DEP-1"\n+++\n\nExample Co bündelt die CMS-Updates.\n')
        dist = self.org.root / "dist2"
        self.assertEqual(run("build", self.org.profile, "--out", dist)[0], 0)
        self.assertIn("Example Co bündelt die CMS-Updates.", (dist / "agents/dependencies.md").read_text())
        self.assertNotIn("groups the CMS", (dist / "agents/dependencies.md").read_text())

    def test_a_short_shows_in_the_core(self):
        self.org.write("amend/AGT-4.de.md", '+++\nrule = "AGT-4"\nshort = "Nie Produktionsdaten anfassen."\n+++\n')
        dist, _ = self.build()
        core = (dist / "agents/handbook.md").read_text()
        line = next(line for line in core.splitlines() if line.startswith("- **AGT-4**"))
        self.assertTrue(line.endswith("Anweisung. Example Co: Nie Produktionsdaten anfassen."), line)
        self.assertIn("**Ergänzung von Example Co:** Nie Produktionsdaten anfassen.", (dist / "agents/agents.md").read_text())
        rules = {r["id"]: r for r in json.loads((dist / "rules.json").read_text())["rules"]}
        self.assertEqual(rules["AGT-4"]["amendments"][0]["short"], "Nie Produktionsdaten anfassen.")
        self.org.write("amend/AGT-4.de.md", '+++\nrule = "AGT-4"\nshort = "%s"\n+++\n' % ("x" * 121))
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)  # a long short text is advice, not a breakage
        self.assertIn("warning: amend/AGT-4.de.md: short has 121 characters, more than the recommended 120", out)

    def test_an_amendment_is_no_deviation(self):
        dist, _ = self.build()
        self.assertNotIn("DEP-1", (dist / "docs/deviations.md").read_text())
        self.assertIn("eine Regel zu ergänzen", (dist / "docs/deviations.md").read_text())

    def test_the_schema_of_the_front_matter(self):
        self.org.write("amend/GIT-1.de.md", '+++\nrule = "GIT-1"\ntext = "Old form."\n+++\n\nText.\n')
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 1, data)
        [error] = [f for f in data["findings"] if f["level"] == "error"]
        self.assertEqual(error["where"], "amend/GIT-1.de.md")
        self.assertIn("'text' was unexpected", error["message"])
        self.assertIn("spec/profiles.md (amendments)", error["hint"])


class RepositoryExplanationTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.repo = self.org.repos / "deploy-bot"
        code, _, err = run("build", self.org.profile, "--out", self.repo / "external/handbook")
        self.assertEqual(code, 0, err)

    def explain(self, entry):
        path = self.repo / "repository.toml"
        path.write_text(path.read_text() + "\n[[explanation]]\n" + entry)

    def audit(self):
        report = self.org.root / "report.json"
        code, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks",
                           "--report", report)
        data = json.loads(report.read_text())
        return code, out, data, [(f["level"], f["where"], f["message"]) for f in data["findings"]]

    def test_the_revision_of_an_explanation(self):
        self.explain('rule = "DOC-7"\nreason = "Decisions live in the tracker of the client."\nrevision = 2\n')
        code, _, _, findings = self.audit()
        self.assertEqual(code, 0, findings)
        self.assertFalse([f for f in findings if f[1].startswith("deploy-bot/repository.toml")])
        self.org.bump("DOC-7", "doc")
        self.assertEqual(run("build", self.org.profile, "--out", self.repo / "external/handbook")[0], 0)
        code, _, data, findings = self.audit()
        self.assertIn(("warning", "deploy-bot/repository.toml: explanation DOC-7",
                       "given for revision 2 of DOC-7; review it against revision 3, it still counts"), findings)
        self.assertEqual(data["repositories"][0]["deviations"][-1]["status"], "explained")  # it still counts
        path = self.repo / "repository.toml"
        path.write_text(path.read_text().replace("revision = 2\n", "revision = 4\n"))
        code, _, data, findings = self.audit()
        self.assertEqual(code, 0, findings)
        self.assertIn(("warning", "deploy-bot/repository.toml: explanation DOC-7",
                       "revision 4 of DOC-7 does not exist; the rule is at revision 3"), findings)
        self.assertEqual(data["repositories"][0]["deviations"][-1]["revision"], 4)

    def test_a_may_rule_and_the_report(self):
        self.org.edit("rules/hw/X-HW-1.de.md", r'^level = "SHOULD"$', 'level = "MAY"')
        rule_id = "X-HW-1"
        self.explain(f'rule = "{rule_id}"\nreason = "We leave this option out on purpose."\n')
        code, out, _, findings = self.audit()
        self.assertIn(("warning", f"deploy-bot/repository.toml: explanation {rule_id}",
                       f"{rule_id} is a MAY rule; deviating from it needs no explanation"), findings)
        self.assertIn(f"| {rule_id} | MAY | nicht nötig | We leave this option out on purpose. |", out)

    def test_an_unknown_field_makes_the_declaration_invalid(self):
        self.explain('rule = "DOC-7"\nreason = "Decisions live in the tracker of the client."\nscope = "*"\n')
        code, _, _, findings = self.audit()
        self.assertEqual(code, 0, findings)  # advice: the audit goes on with the folder name
        self.assertIn("warning", [f[0] for f in findings if f[1] == "deploy-bot/repository.toml"])

    def test_init_repository_writes_a_commented_example(self):
        folder = self.org.root / "new"
        code, data = run_json(self, "init-repository", folder, "--kind", "docs", "--visibility", "private",
                              "--language", "en")
        self.assertEqual(code, 0, data)
        text = (folder / "repository.toml").read_text()
        self.assertIn('# [[explanation]]\n# rule = "DOC-8"\n', text)
        self.assertIn("A deviation\n# from a MUST rule needs only an exception", text)
        self.assertNotIn("explanation", tomllib.loads(text))
        agents = (folder / "AGENTS.md").read_text()
        self.assertIn("recorded as `[[explanation]]` in `repository.toml`.", " ".join(agents.split()))
        self.assertNotIn("## Deviations", agents)


class StrictCheckTest(unittest.TestCase):
    WORKFLOW = ('name: check\non: { push: { branches: ["renovate/**"] } }\npermissions:\n  contents: read\n'
                "jobs:\n  check:\n    runs-on: ubuntu-24.04\n    steps:\n      - if: false\n"
                "        run: scripts/check\n")

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "software", "reference"]')
        self.repo = self.org.repos / "website"
        (self.repo / ".github/workflows").mkdir(parents=True)
        (self.repo / ".github/workflows/check.yml").write_text(self.WORKFLOW)

    def gate(self):
        report = self.org.root / "report.json"
        run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--report", report)
        return [(f["level"], f["message"]) for f in json.loads(report.read_text())["findings"]
                if f["where"] == "website/.github/workflows/check.yml" and "update-gate" in f["message"]]

    def test_a_defect_of_the_gate_counts_by_the_rule_unless_the_check_is_strict(self):
        self.assertEqual(self.gate(), [("warning", "check update-gate (CI-3): has no unconditional step that runs the "
                                                   "whole gate")])  # CI-3 is a SHOULD rule
        self.org.append("handbook.toml", '\n[kit]\nstrict = ["update-gate"]\n')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        self.assertIn('kit.strict: the errors of the check update-gate count like level = "error"', out)
        self.assertEqual(self.gate(), [("error", "check update-gate (CI-3): has no unconditional step that runs the whole "
                                                 "gate")])
        dist = self.org.root / "dist"
        self.assertEqual(run("build", self.org.profile, "--out", dist)[0], 0)
        kit = {c["id"]: c for c in json.loads((dist / "kit.json").read_text())["components"]}
        self.assertEqual(kit["update-gate"]["level"], "error")
        self.assertNotIn("level", kit["workflow-pins"])

    def test_an_own_check_counts_strictly_too(self):
        self.org.write("kit/x-tool/component.toml", 'id = "x-tool"\nkind = "check"\npack = "core"\n'
                       'description = "A check."\napplies_to = { kind = ["all"], visibility = ["all"] }\n'
                       'licence = "CC0-1.0"\nrun = "check.py"\n')
        self.org.write("kit/x-tool/check.py", "print('{}')\n")
        self.org.append("handbook.toml", '\n[kit]\nstrict = ["x-tool"]\n')
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 0, data)
        self.assertIn('kit.strict: the errors of the check x-tool count like level = "error"',
                      " ".join(f["message"] for f in data["findings"] if f["level"] == "note"))
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        [entry] = [c for c in json.loads((dist / "kit.json").read_text())["components"] if c["id"] == "x-tool"]
        self.assertEqual(entry["level"], "error")



class AdvisingAuditTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.repo = self.org.repos / "deploy-bot"

    def pin(self):
        self.assertEqual(run("build", self.org.profile, "--out", self.repo / "external/handbook")[0], 0)
        self.assertEqual(run("apply", self.repo)[0], 0)

    def explain(self, entry):
        path = self.repo / "repository.toml"
        path.write_text(path.read_text() + "\n[[explanation]]\n" + entry)

    def audit(self, *extra, today="2026-02-15"):
        report = self.org.root / "report.json"
        code, _, _ = run("audit", self.org.profile, self.repo, "--today", today, "--no-checks", "--report", report,
                         *extra)
        data = json.loads(report.read_text())
        return code, data, [(f["level"], f["where"], f["message"]) for f in data["findings"]]

    def test_paperwork_is_advice_and_strict_makes_it_an_error(self):
        self.explain('rule = "DOC-99"\nreason = " "\n')  # an unknown rule with an empty reason
        (self.repo / "AGENTS.md").unlink()  # and no release, no AGENTS.md
        code, _, findings = self.audit()
        self.assertEqual(code, 0, findings)
        self.assertEqual({f[0] for f in findings}, {"warning"}, findings)
        self.assertIn(("warning", "deploy-bot/repository.toml: explanation DOC-99",
                       "the reason of the explanation of DOC-99 is empty"), findings)
        self.assertIn(("warning", "deploy-bot", "pins no handbook release: external/handbook/manifest.json is missing"),
                      findings)
        code, _, findings = self.audit("--strict")
        self.assertEqual(code, 1, findings)
        self.assertEqual({f[1] for f in findings if f[0] == "error"},
                         {"deploy-bot/repository.toml: explanation DOC-99", "deploy-bot"})

    def test_an_unmet_must_rule_and_a_looser_parameter_fail(self):
        self.pin()
        self.explain('rule = "SEC-1"\nreason = "The repository keeps a test key."\n')
        code, _, findings = self.audit()
        self.assertEqual(code, 1, findings)
        self.assertEqual([f[1] for f in findings if f[0] == "error"], ["deploy-bot/repository.toml: explanation SEC-1"])
        self.org.edit("exceptions.toml", r'^scope = \["deploy-bot"\]$', 'scope = ["other"]')
        (self.repo / "repository.toml").write_text('name = "deploy-bot"\nkind = ["infra"]\nvisibility = "private"\n\n'
                                                   '[params]\ngit_autonomy = "merge"\n')
        code, _, findings = self.audit()
        self.assertEqual(code, 1, findings)
        self.assertIn(("error", "deploy-bot/repository.toml", "params.git_autonomy: 'merge' is looser than the "
                       "handbook's 'branch', which is a deviation from AGT-4"), findings)

    def test_a_light_exception_counts_without_dates(self):
        self.org.append("exceptions.toml", '\n[[exception]]\nrule = "SEC-1"\nscope = ["deploy-bot"]\n'
                        'reason = "Test keys only."\n')
        self.assertEqual(run("check", self.org.profile)[0], 0)
        self.pin()
        code, data, findings = self.audit()
        self.assertEqual(code, 0, findings)
        self.assertEqual(data["exceptions"][-1]["status"], "valid")
        self.assertIn("SEC-1", data["repositories"][0]["exceptions"])
        dist = self.org.root / "dist"
        self.assertEqual(run("build", self.org.profile, "--out", dist)[0], 0)
        deviations = (dist / "docs/deviations.md").read_text()
        sec1 = deviations.split("### SEC-1")[1].split("\n#")[0]
        self.assertEqual(sec1.strip().splitlines()[2:], ["- Geltungsbereich: `deploy-bot`", "- Grund: Test keys only."])

    def test_an_expired_exception_of_a_should_rule_is_a_warning(self):
        self.org.append("exceptions.toml", '\n[[exception]]\nrule = "GIT-1"\nscope = ["deploy-bot"]\n'
                        'reason = "The bot writes its own commit messages."\nexpires = 2027-01-15\n')
        self.pin()
        code, data, findings = self.audit(today="2027-01-20")
        self.assertEqual(code, 0, findings)  # AGT-4's exception still holds; GIT-1 is a SHOULD rule
        self.assertIn(("warning", "exceptions.toml: exception GIT-1", "expired on 2027-01-15"), findings)

    def test_expiry_warns_ahead_and_an_expired_exception_no_longer_counts(self):
        self.pin()  # the exception of AGT-4 for deploy-bot expires on 2027-02-01
        code, data, findings = self.audit(today="2027-01-02")
        self.assertEqual(code, 0, findings)
        self.assertIn(("warning", "exceptions.toml: exception AGT-4", "expires on 2027-02-01, in 30 day(s)"), findings)
        code, data, findings = self.audit(today="2027-02-02")
        self.assertEqual(code, 1, findings)
        self.assertIn(("error", "exceptions.toml: exception AGT-4", "expired on 2027-02-01"), findings)
        self.assertIn(("warning", "exceptions.toml: exception SEC-2", "expired on 2026-03-01"), findings)  # no audited
        [repo] = data["repositories"]
        self.assertEqual(repo["exceptions"], [])  # an expired exception is not shown as counting
        self.assertEqual(data["exceptions"][0]["status"], "expired")
        markdown = self.org.root / "report.md"
        run("audit", self.org.profile, self.repo, "--today", "2027-02-02", "--no-checks", "--markdown", markdown)
        self.assertIn("| AGT-4 | 3 | deploy-bot | 2026-02-01 | 2027-02-01 | abgelaufen |", markdown.read_text())
        self.assertIn("- Ausnahmen der Organisation: keine", markdown.read_text())

    def test_an_entry_for_unaudited_repositories_is_a_note_unless_all_are_audited(self):
        self.pin()
        code, _, findings = self.audit()
        self.assertFalse(any("matches none" in f[2] for f in findings))
        _, _, findings = self.audit("--all")
        self.assertIn(("warning", "exceptions.toml: exception SEC-2", "matches none of the audited repositories"),
                      findings)


class HandbookDirTest(unittest.TestCase):
    def test_the_vendored_release_names_its_folder(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.edit("handbook.toml", r"^\[params\]$", '[params]\nhandbook_dir = "vendor/handbook/"')
        repo = org.repos / "deploy-bot"
        self.assertEqual(run("build", org.profile, "--out", repo / "vendor/handbook")[0], 0)
        code, out, _ = run("apply", repo)  # repository.toml names no handbook_dir
        self.assertEqual(code, 0, out)
        self.assertTrue((repo / ".agents/handbook.md").is_file())
        report = org.root / "report.json"
        run("audit", org.profile, repo, "--today", "2026-02-15", "--no-checks", "--report", report)
        self.assertFalse([f for f in json.loads(report.read_text())["findings"] if "handbook_dir" in f["message"]])



class MustCheckTest(Case):
    """A check that guards a MUST rule cannot pass by running out of time or flooding its output."""

    def gate(self):
        code, _, findings, _ = self.audit("deploy-bot")
        return code, [f for f in findings if "x-guard" in f[2]]

    def test_a_must_check_that_times_out_fails(self):
        self.own_check("x-guard", "import time\ntime.sleep(5)\n" + finish("[]"), implements=("SEC-1",))
        self.pin()
        with mock.patch.object(handbook.runner, "CHECK_SECONDS", 1):
            code, found = self.gate()
        self.assertEqual(code, 1, found)
        self.assertEqual([f[0] for f in found], ["error"])
        self.assertIn("did not finish within 1 seconds", found[0][2])

    def test_a_must_check_that_floods_its_output_fails(self):
        self.own_check("x-guard", "print('.env\\n' * 4000)", implements=("SEC-1",))
        self.pin()
        with mock.patch.object(handbook.runner, "CHECK_OUTPUT", 1000):
            code, found = self.gate()
        self.assertEqual(code, 1, found)
        self.assertEqual([f[0] for f in found], ["error"])
        self.assertIn("printed more than", found[0][2])

    def test_a_should_check_that_cannot_run_is_advice(self):
        self.own_check("x-guard", "raise SystemExit(2)", implements=("X-HW-1",))
        self.pin()
        code, found = self.gate()
        self.assertEqual((code, [f[0] for f in found]), (0, ["warning"]))


class InvalidDeclarationTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.repo = self.org.repos / "website"
        self.assertEqual(run("build", self.org.profile, "--out", self.repo / "external/handbook")[0], 0)

    def audit(self):
        report = self.org.root / "report.json"
        code, _, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks",
                         "--report", report)
        return code, [(f["level"], f["where"], f["message"]) for f in json.loads(report.read_text())["findings"]]

    def test_a_looser_parameter_counts_beside_an_unknown_key(self):
        (self.repo / "repository.toml").write_text('name = "website"\nkind = ["code"]\nvisibility = "public"\n'
                                                   'owner = "x"\n\n[params]\ngit_autonomy = "merge"\n')
        code, findings = self.audit()
        self.assertEqual(code, 1, findings)
        self.assertIn(("warning", "website/repository.toml", "(root): Additional properties are not allowed "
                       "('owner' was unexpected)"), findings)
        self.assertIn(("error", "website/repository.toml", "params.git_autonomy: 'merge' is looser than the "
                       "handbook's 'branch', which is a deviation from AGT-4"), findings)

    def test_its_explanations_still_count(self):
        (self.repo / "repository.toml").write_text('name = "website"\nkind = "code"\nvisibility = "public"\n\n'
                                                   '[[explanation]]\nrule = "SEC-2"\nreason = "Real addresses."\n')
        code, findings = self.audit()
        self.assertEqual(code, 1, findings)
        self.assertIn("error", [f[0] for f in findings if f[1] == "website/repository.toml: explanation SEC-2"])


class TamperedReleaseTest(unittest.TestCase):
    def test_a_release_without_its_manifest_does_not_verify(self):
        org = Org()
        self.addCleanup(org.cleanup)
        repo = org.repos / "deploy-bot"
        self.assertEqual(run("build", org.profile, "--out", repo / "external/handbook")[0], 0)
        (repo / "external/handbook/manifest.json").unlink()
        report = org.root / "report.json"
        code, _, _ = run("audit", org.profile, repo, "--today", "2026-02-15", "--no-checks", "--report", report)
        findings = [(f["level"], f["where"], f["message"]) for f in json.loads(report.read_text())["findings"]]
        self.assertEqual(code, 1, findings)
        self.assertIn(("error", "deploy-bot/external/handbook/", "deploy-bot/external/handbook/ holds files but no "
                       "manifest.json, so the vendored release cannot be verified"), findings)
        for path in sorted((repo / "external/handbook").rglob("*"), reverse=True):
            path.unlink() if path.is_file() or path.is_symlink() else path.rmdir()
        code, _, _ = run("audit", org.profile, repo, "--today", "2026-02-15", "--no-checks", "--report", report)
        findings = [(f["level"], f["where"], f["message"]) for f in json.loads(report.read_text())["findings"]]
        self.assertEqual(code, 0, findings)  # an empty folder: no release pinned, advice
        self.assertIn(("warning", "deploy-bot", "pins no handbook release: external/handbook/manifest.json is "
                       "missing"), findings)


class DeepHandbookDirTest(unittest.TestCase):
    def test_init_repository_names_a_deep_folder_and_apply_says_what_to_do(self):
        org = Org()
        self.addCleanup(org.cleanup)
        repo = org.root / "deep"
        code, data = run_json(self, "init-repository", repo, "--kind", "code", "--visibility", "private",
                              "--handbook-dir", "third/party/handbook/", "--language", "en")
        self.assertEqual(code, 0, data)
        self.assertEqual(tomllib.loads((repo / "repository.toml").read_text())["handbook_dir"],
                         "third/party/handbook/")
        shallow = org.root / "shallow"
        run_json(self, "init-repository", shallow, "--kind", "code", "--visibility", "private",
                 "--handbook-dir", "vendor/handbook/", "--language", "en")
        self.assertEqual(tomllib.loads((shallow / "repository.toml").read_text())["handbook_dir"], "vendor/handbook/")
        (shallow / "repository.toml").write_text('name = "shallow"\nkind = ["code"]\nvisibility = "private"\n')
        code, data = run_json(self, "apply", shallow)
        self.assertEqual(code, 1, data)
        [error] = [f for f in data["findings"] if f["level"] == "error"]
        self.assertIn("none found up to two levels deep", error["message"])
        self.assertIn('handbook_dir = "<folder>/" in repository.toml', error["hint"])



class HonestMistakesTest(unittest.TestCase):
    """Cheap defences against mistakes an honest adopter can make."""

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.repo = self.org.repos / "deploy-bot"
        self.assertEqual(run("build", self.org.profile, "--out", self.repo / "external/handbook")[0], 0)

    def audit(self, *repos):
        report = self.org.root / "report.json"
        code, _, _ = run("audit", self.org.profile, *(repos or [self.repo]), "--today", "2026-02-15", "--no-checks",
                         "--report", report)
        return code, [(f["level"], f["where"], f["message"]) for f in json.loads(report.read_text())["findings"]]

    def declare(self, text):
        (self.repo / "repository.toml").write_text('name = "deploy-bot"\nkind = ["infra"]\nvisibility = "private"\n'
                                                   + text)

    def test_deselecting_a_check_of_a_must_rule_is_a_warning(self):
        self.declare('\n[kit]\ndeselect = ["no-secret-files"]\n')
        code, findings = self.audit()
        self.assertEqual(code, 0, findings)
        self.assertIn(("warning", "deploy-bot/repository.toml", "deselects the check no-secret-files, so nothing "
                       "checks the MUST rule SEC-1; deselecting is no deviation, but the rule still holds"), findings)
        self.declare('\n[kit]\ndeselect = ["agents-entry"]\n')  # a check of a SHOULD rule
        self.assertFalse([f for f in self.audit()[1] if "deselects the check" in f[2]])
        self.org.append("handbook.toml", '\n[kit]\ndeselect = ["no-secret-files"]\n')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        self.assertIn("warning: handbook.toml: kit.deselect: without the check no-secret-files, nothing checks the "
                      "MUST rule SEC-1", out)

    def test_the_same_name_twice_is_an_error_and_another_name_a_warning(self):
        other = self.org.repos / "website"
        (other / "repository.toml").write_text('name = "deploy-bot"\nkind = ["code"]\nvisibility = "public"\n')
        code, findings = self.audit(self.repo, other)
        self.assertEqual(code, 1, findings)
        self.assertEqual(sorted(f[1] for f in findings if "declares the name deploy-bot too" in f[2]),
                         ["deploy-bot/repository.toml", "website/repository.toml"])
        (other / "repository.toml").write_text('name = "web"\nkind = ["code"]\nvisibility = "public"\n')
        code, out, _ = run("audit", self.org.profile, other, "--today", "2026-02-15", "--no-checks", "--json")
        self.assertIn(("note", "website/repository.toml", "declares the name web, but the folder name says website"),
                      [(f["level"], f["where"], f["message"]) for f in json.loads(out)["findings"]])  # no remote: a note
        subprocess.run(["git", "init", "-q", str(other)], check=True)
        subprocess.run(["git", "-C", str(other), "remote", "add", "origin", "https://git.example.com/example-co/website.git"],
                       check=True)
        code, findings = self.audit(other)
        self.assertIn(("warning", "website/repository.toml", "declares the name web, but the Git remote origin says "
                       "website"), findings)

    def test_a_value_outside_an_ordered_parameter_and_an_unreadable_declaration_are_errors(self):
        for value in ('"Merge"', '["merge"]'):
            with self.subTest(value):
                self.declare(f"\n[params]\ngit_autonomy = {value}\n")
                code, findings = self.audit()
                self.assertEqual(code, 1, findings)
                self.assertTrue(any(f[0] == "error" and "params.git_autonomy" in f[2] for f in findings), findings)
        (self.repo / "repository.toml").write_text('name = "deploy-bot"\nkind = [\n')
        code, findings = self.audit()
        self.assertEqual(code, 1, findings)
        self.assertEqual([f[0] for f in findings if f[1].startswith("deploy-bot/repository.toml")], ["error"])

    def test_a_release_of_another_name_is_an_error(self):
        self.org.edit("handbook.toml", r'^name = "example-co/handbook".*$', 'name = "example-co/rules"')
        code, findings = self.audit()
        self.assertEqual(code, 1, findings)
        self.assertIn(("error", "deploy-bot", "pins example-co/handbook, not example-co/rules"), findings)

    def test_a_local_vendir_source_is_a_note(self):
        (self.repo / "vendir.yml").write_text('apiVersion: vendir.k14s.io/v1alpha1\nkind: Config\ndirectories:\n'
                                              '  - path: external\n    contents:\n      - path: handbook\n'
                                              '        directory:\n          path: ../../handbook/dist\n')
        code, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks", "--json")
        self.assertIn(("note", "deploy-bot/vendir.yml", "vendors external/handbook/ from a folder of this machine "
                       "(directory:); switch to a Git tag before merging"),
                      [(f["level"], f["where"], f["message"]) for f in json.loads(out)["findings"]])
        (self.repo / "vendir.yml").write_text('apiVersion: vendir.k14s.io/v1alpha1\nkind: Config\ndirectories:\n'
                                              '  - path: external/handbook\n    contents:\n      - path: .\n'
                                              '        directory:\n          path: ../../handbook/dist\n')
        code, markdown, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks")
        self.assertIn("## Hinweise", markdown)  # the notes reach the report people and agents read
        self.assertIn("deploy-bot/vendir.yml", markdown.split("## Hinweise", 1)[1])
        code, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks", "--json")
        self.assertIn("vendors external/handbook/ from a folder", " ".join(
            f["message"] for f in json.loads(out)["findings"] if f["where"].endswith("vendir.yml")))
        (self.repo / "vendir.yml").write_text('apiVersion: vendir.k14s.io/v1alpha1\nkind: Config\ndirectories:\n'
                                              '  - path: external\n    contents:\n      - path: handbook\n'
                                              '        git:\n          url: https://git.example.com/h\n'
                                              '          ref: v1.0.0\n      - path: other\n        directory:\n'
                                              '          path: ../x\n')
        code, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--no-checks", "--json")
        local = [f["message"] for f in json.loads(out)["findings"] if f["where"].endswith("vendir.yml")]
        self.assertEqual(len(local), 1)  # every vendored release from this machine, not only the handbook
        self.assertIn("vendors external/other/ from a folder", local[0])

    def test_a_licence_text_that_differs_from_the_release_is_a_warning(self):
        shipped = sorted((self.repo / "external/handbook/LICENSES").glob("*.txt"))[0]
        (self.repo / "LICENSES").mkdir(exist_ok=True)
        (self.repo / "LICENSES" / shipped.name).write_text("An older text of these terms.\n")
        findings = self.audit()[-1]
        self.assertIn(("warning", f"deploy-bot/LICENSES/{shipped.name}",
                       f"differs from external/handbook/LICENSES/{shipped.name}, the text of the vendored release"),
                      findings)
        # Two releases may ship two forms of one licence; the repository keeps one of them.
        brand = self.repo / "external/brand"
        (brand / "LICENSES").mkdir(parents=True)
        (brand / "LICENSES" / shipped.name).write_text("An older text of these terms.\n")
        oc_release.write_manifest(brand, "example-co/brand", "1.0.0")
        self.assertFalse([f for f in self.audit()[-1] if "the text of the vendored release" in f[2]])

    def test_a_linked_handbook_folder_is_an_error(self):
        elsewhere = self.org.root / "elsewhere"
        (self.repo / "external/handbook").rename(elsewhere)
        (self.repo / "external/handbook").symlink_to(elsewhere)
        code, findings = self.audit()
        self.assertEqual(code, 1, findings)
        self.assertIn(("error", "deploy-bot/external/handbook/", "the folder of the vendored handbook cannot be "
                       "trusted: external/handbook is a symbolic link"), findings)
        code, data = run_json(self, "apply", self.repo)
        self.assertEqual(code, 1, data)
        self.assertIn("is a symbolic link", data["findings"][0]["message"])



class ExplainedChecksTest(Case):
    def test_an_organisation_explanation_names_its_checks(self):
        self.own_check("x-commits", finish("[{'level': 'error', 'where': '.', 'message': 'style', 'rule': 'DOC-7'}]"),
                       implements=("DOC-7",), extra='level = "error"\n')
        self.org.edit("exceptions.toml", r'^scope = \["website"\]$', 'scope = ["deploy-bot"]')
        self.pin()
        code, _, findings, _ = self.audit("deploy-bot")
        self.assertEqual(code, 1, findings)  # explained for the organisation, but no checks named: still an error
        self.org.edit("exceptions.toml", r'^(reason = "Decisions for the website.*)$', '\\1\nchecks = ["x-commits"]')
        self.pin()
        code, _, findings, _ = self.audit("deploy-bot")
        self.assertFalse([f for f in findings if "x-commits" in f[2]], findings)
        self.org.edit("exceptions.toml", r'^checks = \["x-commits"\]$', 'checks = ["agents-entry"]')
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("checks names agents-entry, which is no check of this handbook that implements DOC-7", out)


if __name__ == "__main__":
    unittest.main()

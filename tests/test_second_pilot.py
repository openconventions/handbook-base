"""Tests of the work list of the second pilot of 2026-12-20 for handbook-base: findings in the handbook's
language (Q5), parameters per repository (Q6), requirements, network, levels and
rules of checks (Q7), the compact core (Q8), emojis (Q9), licences of own sources (Q13) and the frictions."""

import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
import unittest.mock
from pathlib import Path

import test_handbook
from test_handbook import ROOT, Org, handbook, run, run_json
from test_pilot_gaps import Case, finish

from handbook_tool.labels import one_full_stop
from handbook_tool.repository import reuse_annotation_glob


def tearDownModule():
    test_handbook.tearDownModule()  # every error the tests provoke carries a hint


class FindingsInTheHandbookLanguageTest(Case):
    def test_the_report_shows_findings_and_hints_in_german_and_the_json_stays_english(self):
        self.pin()
        declaration = self.org.repos / "deploy-bot/repository.toml"
        declaration.write_text(declaration.read_text() + '\n[[explanation]]\nrule = "DOC-99"\n'
                               'reason = "This rule does not exist anymore."\n')
        report = self.org.root / "report.json"
        code, markdown, _ = run("audit", self.org.profile, self.org.repos / "deploy-bot", "--today", "2026-02-15",
                                "--report", report, "--verbose")
        self.assertEqual(code, 0, markdown)
        self.assertIn("| Stufe | Ort | Befund | Behebung |", markdown)
        de = tomllib.loads((ROOT / "locales/de.toml").read_text())
        values = {"rule": "DOC-99", "repository": "deploy-bot"}
        self.assertIn(de["audit_unknown_rule"].format(**values) + " | " + de["audit_unknown_rule_hint"].format(**values),
                      markdown)
        findings = json.loads(report.read_text())["findings"]
        self.assertIn({"level": "warning", "where": "deploy-bot/repository.toml: explanation DOC-99", "message": "DOC-99 is "
                       "not a rule of the handbook", "hint": "Correct the rule ID DOC-99 in deploy-bot/repository.toml, "
                       "or remove the [[explanation]]."},
                      findings)

    def test_every_audit_label_has_a_german_translation_with_the_same_placeholders(self):
        en, de = (tomllib.loads((ROOT / f"locales/{lang}.toml").read_text()) for lang in ("en", "de"))
        for key in (k for k in en if k.startswith("audit_")):
            self.assertEqual(handbook.placeholders(de[key]), handbook.placeholders(en[key]), key)


class RepositoryParametersTest(Case):
    def declare(self, repo, params):
        path = self.org.repos / repo / "repository.toml"
        path.write_text(path.read_text() + f"\n[params]\n{params}\n")

    def test_the_release_lists_the_order_of_git_autonomy(self):
        rules = json.loads((self.build() / "rules.json").read_text())
        self.assertEqual(rules["parameters"]["git_autonomy"],
                         {"value": "branch", "enum": ["propose", "edit", "local", "branch", "merge"],
                          "order": ["merge", "branch", "local", "edit", "propose"], "rules": ["AGT-4"]})

    def test_stricter_is_no_deviation_looser_is_one(self):
        self.pin("website")
        cases = {
            'git_autonomy = "propose"': ([], "stricter"),
            'git_autonomy = "edit"': ([], "stricter"),
            'git_autonomy = "branch"': ([], "same"),
            'git_autonomy = "merge"': ([("error", "website/repository.toml", "params.git_autonomy: 'merge' is looser "
                                        "than the handbook's 'branch', which is a deviation from AGT-4")],
                                       "no deviation recorded"),
            'git_autonomy = "all"': ([("error", "website/repository.toml", "params.git_autonomy: 'all' is not one of "
                                       "propose, edit, local, branch, merge")], "not allowed"),
            'colour = "blue"': ([("warning", "website/repository.toml", "params.colour: no rule of the handbook "
                                  "declares this parameter")], "unknown"),
        }
        declaration = (self.org.repos / "website/repository.toml").read_text()
        for params, (errors, status) in cases.items():
            with self.subTest(params):
                (self.org.repos / "website/repository.toml").write_text(declaration)
                self.declare("website", params)
                _, data, findings, out = self.audit("website")
                self.assertEqual([f for f in findings if f[1] == "website/repository.toml"], errors)
                self.assertEqual(data["repositories"][0]["params"][0]["status"], status)
        self.assertIn("- Parameter des Repositorys: `colour = blue` unbekannt", out)

    def test_a_looser_value_of_should_rules_is_advice(self):
        self.pin("website")
        self.declare("website", 'emoji_style = "guided"')  # DOC-3, a SHOULD rule
        message = "params.emoji_style: 'guided' is looser than the handbook's 'none', which is a deviation from DOC-3"
        _, data, findings, _ = self.audit("website")
        self.assertIn(("warning", "website/repository.toml", message), findings)
        _, data, findings, _ = self.audit("website", strict=True)
        self.assertIn(("error", "website/repository.toml", message), findings)

    def test_an_explanation_of_a_retired_rule_is_a_note(self):
        self.pin("website")
        path = self.org.repos / "website/repository.toml"
        path.write_text(path.read_text() + '\n[[explanation]]\nrule = "REPO-4"\nreason = "No ignore file."\n')
        _, data, findings, _ = self.audit("website", strict=True)
        self.assertFalse([f for f in findings if "REPO-4" in f[1] and f[0] != "note"], findings)
        [entry] = [e for e in data["repositories"][0]["deviations"] if e["rule"] == "REPO-4"]
        self.assertEqual(entry["status"], "retired rule")

    def test_a_looser_value_with_a_deviation_counts(self):
        self.pin()  # deploy-bot lists AGT-4, which an exception covers
        self.declare("deploy-bot", 'git_autonomy = "merge"')
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertEqual(code, 0, findings)
        self.assertEqual(data["repositories"][0]["params"][0]["status"], "deviation")

    def test_no_exception_loosens_what_agents_never_do(self):
        self.pin()
        message = "gives agents more rights than the handbook's '{}', which AGT-4 allows in no repository"
        self.declare("deploy-bot", 'agent_user_data = "on-instruction"')  # an exception covers AGT-4 there
        code, _, findings, _ = self.audit("deploy-bot")
        self.assertEqual(code, 1, findings)
        self.assertTrue([f for f in findings if f[0] == "error" and message.format("never") in f[2]], findings)

    def test_agent_exceptions_none_locks_every_right(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nagent_exceptions = "none"')
        self.pin()
        message = "gives agents more rights than the handbook's '{}', which AGT-4 allows in no repository"
        for line, handbook in (('git_autonomy = "merge"', "branch"), ('agent_exceptions = "allowed"', "none")):
            with self.subTest(line):
                path = self.org.repos / "deploy-bot/repository.toml"
                before = path.read_text()
                self.declare("deploy-bot", line)
                _, _, findings, _ = self.audit("deploy-bot")
                path.write_text(before)
                self.assertTrue([f for f in findings if f[0] == "error" and message.format(handbook) in f[2]], findings)

    def test_production_stays_closed_also_with_an_exception(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nagent_deploys = "outside-production"')
        self.pin()
        self.declare("deploy-bot", 'agent_deploys = "on-instruction"')
        _, _, findings, _ = self.audit("deploy-bot")
        self.assertTrue([f for f in findings if f[0] == "error" and "than the handbook's 'outside-production'" in f[2]],
                        findings)

    def test_a_repository_may_close_itself_to_exceptions(self):
        self.pin()
        self.declare("deploy-bot", 'agent_exceptions = "none"\ngit_autonomy = "merge"')
        _, _, findings, _ = self.audit("deploy-bot")
        self.assertTrue([f for f in findings if f[0] == "error" and "than the handbook's 'branch'" in f[2]], findings)

    def test_the_lock_covers_only_the_rights_of_agents(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nagent_exceptions = "none"')
        self.pin("website")
        self.declare("website", 'emoji_style = "guided"')
        _, _, findings, _ = self.audit("website")
        self.assertIn(("warning", "website/repository.toml", "params.emoji_style: 'guided' is looser than the "
                       "handbook's 'none', which is a deviation from DOC-3"), findings)

    def test_check_warns_about_an_exception_that_gives_nothing(self):
        message = "exception AGT-4: params.agent_exceptions is 'none', so no exception gives agents more rights"
        self.assertNotIn(message, self.check()[1])
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nagent_exceptions = "none"')
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn(message, out)

    def test_a_stricter_deployment_right_needs_no_deviation(self):
        self.pin("website")
        self.declare("website", 'agent_deploys = "outside-production"')
        _, data, findings, _ = self.audit("website", strict=True)
        self.assertEqual(data["repositories"][0]["params"][0]["status"], "stricter", findings)

    def test_a_repository_audits_its_parameters_against_its_vendored_release(self):
        self.pin("website")
        self.declare("website", 'git_autonomy = "merge"')
        release = self.org.repos / "website/external/handbook"
        code, out, _ = run("audit", release, self.org.repos / "website", "--today", "2026-02-15")
        de = tomllib.loads((ROOT / "locales/de.toml").read_text())
        self.assertIn(de["audit_param_looser"].format(param="git_autonomy", value="merge", handbook="branch",
                                                      rules="AGT-4"), out)

    def test_an_order_lists_exactly_the_allowed_values(self):
        self.org.edit("base/catalog/rules/agt/AGT-4.en.md", r'^order = .*$', 'order = ["merge", "local"]')
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("order of parameter git_autonomy does not list exactly its allowed values", out)


class CheckRequirementsNetworkAndLevelTest(Case):
    def statuses(self, data):
        return {c["component"]: c for c in data["repositories"][0]["checks"]}

    def test_requirements_are_provided_by_the_auditor(self):
        self.own_check("x-needs", finish("[]"), extra='requirements = ["jsonschema>=4.18"]\n')
        self.pin()
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertEqual(self.statuses(data)["x-needs"]["status"], "passed", findings)
        self.own_check("x-needs", finish("[]"), extra='requirements = ["no-such-package-of-example-co>=1"]\n')
        self.pin()
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertEqual(code, 0, findings)
        self.assertIn(("warning", "deploy-bot", "check x-needs could not run: the Python that runs the audit lacks "
                       "no-such-package-of-example-co>=1"), findings)
        self.assertEqual(self.statuses(data)["x-needs"]["status"], "could not run")

    def test_only_a_python_check_has_requirements(self):
        self.org.write("kit/x-tool/component.toml", 'id = "x-tool"\nkind = "config"\npack = "core"\n'
                       'description = "A file."\napplies_to = { kind = ["all"], visibility = ["all"] }\n'
                       'licence = "CC0-1.0"\ndelivery = "scaffold"\nnetwork = true\n'
                       '[[targets]]\nsource = "a.txt"\npath = "a.txt"\n')
        self.org.write("kit/x-tool/a.txt", "a\n")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("kit/x-tool/component.toml", out)

    def test_a_check_that_needs_the_network_runs_only_with_network(self):
        self.own_check("x-online", finish("[]"), extra="network = true\n")
        self.pin()
        _, data, _, _ = self.audit("deploy-bot")
        self.assertEqual(self.statuses(data)["x-online"], {"component": "x-online", "status": "skipped",
                                                           "reason": "needs the network; audit --network runs it"})
        report = self.org.root / "network.json"
        run("audit", self.org.profile, self.org.repos / "deploy-bot", "--today", "2026-02-15", "--network",
            "--report", report)
        checks = json.loads(report.read_text())["repositories"][0]["checks"]
        self.assertIn({"component": "x-online", "status": "passed"}, checks)

    def test_an_error_about_a_should_rule_is_a_warning_unless_the_organisation_says_error(self):
        error = "[{'level': 'error', 'where': '.', 'message': 'no label'}]"
        for extra, level in (("", "warning"), ('level = "error"\n', "error")):
            with self.subTest(extra):
                self.own_check("x-label", finish(error), extra=extra)  # implements X-HW-1, a SHOULD rule
                self.pin()
                _, data, findings, _ = self.audit("deploy-bot")
                self.assertIn((level, "deploy-bot", "check x-label: no label"), findings)
        self.own_check("x-label", finish(error), implements=("SEC-2",), extra='level = "warning"\n')  # a MUST rule
        self.pin()
        _, _, findings, _ = self.audit("deploy-bot")
        self.assertIn(("warning", "deploy-bot", "check x-label: no label"), findings)

    def test_findings_of_a_rule_the_repository_deviates_from_do_not_count(self):
        body = finish("[{'level': 'error', 'where': '.', 'message': 'commit style', 'rule': 'GIT-1'}, "
                      "{'level': 'error', 'where': '.', 'message': 'no label', 'rule': 'X-HW-1'}]")
        self.own_check("x-two", body, implements=("GIT-1", "X-HW-1"), extra='level = "error"\n')
        self.pin()  # deploy-bot explains GIT-1, without checks: a strict check stays an error
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertEqual(code, 1, findings)
        self.assertIn(("error", "deploy-bot", "check x-two (X-HW-1): no label"), findings)
        self.assertIn(("error", "deploy-bot", "check x-two (GIT-1): commit style; GIT-1 is explained, but its "
                       "explanation does not name this check, or the aspect of this finding, in checks"), findings)
        declaration = self.org.repos / "deploy-bot/repository.toml"
        declaration.write_text(declaration.read_text().replace(
            'which writes its own messages."', 'which writes its own messages."\nchecks = ["x-two"]'))
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertNotIn("commit style", " ".join(f[2] for f in findings))
        declaration.write_text(declaration.read_text().replace('checks = ["x-two"]', 'checks = ["agents-entry"]'))
        _, _, findings, _ = self.audit("deploy-bot")
        self.assertIn(("warning", "deploy-bot/repository.toml: explanation GIT-1", "checks names agents-entry, which "
                       "is no check of the handbook that implements GIT-1"), findings)
        self.own_check("x-two", body, implements=("X-HW-1",), extra='level = "error"\n')
        self.pin()
        _, _, findings, _ = self.audit("deploy-bot")
        self.assertIn(("error", "deploy-bot", "check x-two misbehaved: a finding names the rule 'GIT-1', which it "
                       "does not implement"), findings)


class CompactCoreTest(unittest.TestCase):
    def test_a_core_with_every_one_of_sixty_rules_fits_in_120_lines(self):
        org = Org()
        self.addCleanup(org.cleanup)
        families = [f"X-F{chr(65 + i)}" for i in range(6)]  # 12 areas with the catalogue's
        areas = "\n".join(f'{family} = "area-{family[-1].lower()}"' for family in families)
        org.edit("handbook.toml", r"^X-HW = .*$", f'X-HW = {{ key = "hardware", title = {{ de = "Geräte" }} }}\n{areas}')
        org.append("handbook.toml", '\n[settings.core]\nrules = "all"\nmax_lines = 120\n')
        for index in range(10):  # with the 50 rules of the fixture's packs, 60 rules
            family = families[index % 6]
            rule = f"{family}-{index // 6 + 1}"
            org.write(f"rules/{family[2:].lower()}/{rule}.de.md",
                      f'+++\nid = "{rule}"\npack = "core"\nlevel = "SHOULD"\n'
                      'applies_to = { kind = ["all"], visibility = ["all"] }\nrevision = 1\nstatus = "active"\n'
                      f'title = "Regel {rule}"\nshort = "Eine kurze Regel."\n+++\n\n## Rule\n\nText.\n\n## Why\n\nText.\n')
        dist = org.root / "dist"
        code, out, err = run("build", org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        core = (dist / "agents/handbook.md").read_text()
        self.assertEqual(len(json.loads((dist / "rules.json").read_text())["rules"]), 60)
        self.assertLessEqual(core.count("\n"), 120)
        self.assertEqual(sum(line.startswith("- **") for line in core.splitlines()), 60)


class EmojiTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def guided(self):
        self.org.append("handbook.toml", '\n[settings.docs]\nemoji_style = "guided"\n'
                        'emoji = { handbook = "📘", security = "🔒", MUST = "❗" }\n')

    def test_an_emoji_in_a_code_span_is_content(self):
        self.org.edit("rules/hw/X-HW-1.de.md", r"Inventar e[i]n\.$", "Inventar; Etikett `🏷️`.")
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)

    def test_emojis_in_lists_and_tables_stay_on_the_pages_for_people_under_guided(self):
        self.org.edit("rules/hw/X-HW-1.de.md", r"Inventar e[i]n\.$",
                      "Inventar.\n\n- 🏷️ Etikett mit Nummer\n- ✅ Eintrag im Inventar\n\n| Gerät | Etikett |\n"
                      "| --- | --- |\n| Laptop | ✅ |")
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)  # under none, the pages carry no emojis: a warning, style
        self.assertIn("holds an emoji, which the files for agents should not carry", out)
        self.guided()
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        people, agents = (dist / "docs/hardware.md").read_text(), (dist / "agents/hardware.md").read_text()
        self.assertIn("- 🏷️ Etikett mit Nummer", people)
        self.assertIn("| Laptop | ✅ |", people)
        self.assertIn("- Etikett mit Nummer\n- Eintrag im Inventar", agents)
        self.assertIn("| Laptop | |", agents)
        self.assertIsNone(handbook.EMOJI.search(agents))

    def test_running_text_keeps_no_emoji_under_guided(self):
        self.guided()
        self.org.edit("rules/hw/X-HW-1.de.md", r"Inventar e[i]n\.$", "Inventar 🏷️.")
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        self.assertIn("warning: rules/hw/X-HW-1.de.md: holds an emoji", out)

    def test_the_overview_page_lists_the_areas_and_the_legend(self):
        self.guided()
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        overview = (dist / "docs/handbook.md").read_text()
        self.assertIn("# 📘 Handbuch von Example Co", overview)
        self.assertIn("- [Sicherheit und Daten](security.md): 5 Regel(n)", overview)
        self.assertIn("- [Abweichungen von Example Co vom Katalog](deviations.md)", overview)
        self.assertIn("| 🔒 | Sicherheit und Daten |", overview)
        self.assertIn("| ❗ | MUST |", overview)


class OwnLicencesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "brand"
        (self.repo / "src/fonts").mkdir(parents=True)
        (self.repo / "src/fonts/OFL-1.1.txt").write_text("SIL OPEN FONT LICENSE Version 1.1\n")
        (self.repo / "src/fonts/example-sans.woff2").write_bytes(b"wOF2")

    def test_init_repository_leaves_a_folder_with_its_own_licence_its_licence(self):
        code, data = run_json(self, "init-repository", self.repo, "--kind", "assets", "--visibility", "private",
                              "--licence", "LicenseRef-Example-Co-Brand", "--copyright", "2026 Example Co")
        self.assertEqual(code, 0, data)
        reuse = tomllib.loads((self.repo / "REUSE.toml").read_text())
        self.assertEqual(reuse["annotations"][-1], {"path": "src/fonts/**", "precedence": "closest",
                                                     "SPDX-License-Identifier": "OFL-1.1"})
        self.assertIn(("warning", "REUSE.toml"), [(f["level"], f["where"]) for f in data["findings"]])

    def test_apply_copies_the_licence_texts_the_repository_keeps_in_its_sources(self):
        org = Org()
        self.addCleanup(org.cleanup)
        repo = org.repos / "deploy-bot"
        (repo / "src/fonts").mkdir(parents=True)
        (repo / "src/fonts/OFL-1.1.txt").write_text("SIL OPEN FONT LICENSE Version 1.1\n")
        (repo / "REUSE.toml").write_text('version = 1\n\n[[annotations]]\npath = "src/fonts/**"\n'
                                         'SPDX-FileCopyrightText = "2020 Example Type Foundry"\n'
                                         'SPDX-License-Identifier = "OFL-1.1"\n')
        code, _, err = run("build", org.profile, "--out", repo / "external/handbook")
        self.assertEqual(code, 0, err)
        report = org.root / "report.json"
        run("audit", org.profile, repo, "--today", "2026-02-15", "--no-checks", "--report", report)
        self.assertIn(("warning", "deploy-bot/LICENSES/OFL-1.1.txt"),
                      [(f["level"], f["where"]) for f in json.loads(report.read_text())["findings"]])
        code, out, _ = run("apply", repo)
        self.assertEqual(code, 0, out)
        self.assertIn("copied: LICENSES/OFL-1.1.txt (licence text of src/fonts/)", out)
        self.assertEqual((repo / "LICENSES/OFL-1.1.txt").read_text(), "SIL OPEN FONT LICENSE Version 1.1\n")

    @unittest.skipIf(os.name == "nt", "symbolic links")
    def test_apply_copies_no_licence_text_through_a_link_of_a_release(self):
        org = Org()
        self.addCleanup(org.cleanup)
        repo, secret = org.repos / "deploy-bot", org.root / "secret"
        code, _, err = run("build", org.profile, "--out", repo / "external/handbook")
        self.assertEqual(code, 0, err)
        secret.mkdir()
        (secret / "diary.txt").write_text("private\n")
        for name in ("brand", "other"):
            (repo / "external" / name).mkdir()
            (repo / "external" / name / "manifest.json").write_text("{}")
        (repo / "external/brand/LICENSES").mkdir()
        (repo / "external/brand/LICENSES/MIT.txt").symlink_to(secret / "diary.txt")
        (repo / "external/other/LICENSES").symlink_to(secret)
        _, out, _ = run("apply", repo)
        self.assertNotIn("diary", out)
        self.assertFalse((repo / "LICENSES/MIT.txt").exists())
        self.assertFalse((repo / "LICENSES/diary.txt").exists())

    def test_the_audit_names_a_placeholder_licence(self):
        org = Org()
        self.addCleanup(org.cleanup)
        repo, report = org.repos / "deploy-bot", org.root / "report.json"
        self.assertEqual(run("build", org.profile, "--out", repo / "external/handbook")[0], 0)
        (repo / "LICENSES").mkdir(exist_ok=True)
        (repo / "LICENSES/MIT.txt").write_text(handbook.PLACEHOLDER + ": replace this whole file.\n")
        run("audit", org.profile, repo, "--today", "2026-02-15", "--no-checks", "--report", report)
        self.assertIn(("deploy-bot/LICENSES/MIT.txt", "is a placeholder, not a licence text"),
                      [(f["where"], f["message"]) for f in json.loads(report.read_text())["findings"]])

    def test_a_long_run_of_stars_in_reuse_toml_ends(self):
        self.assertFalse(reuse_annotation_glob("*" * 48 + "z").match("external/handbook/" + "a" * 60))
        self.assertTrue(reuse_annotation_glob("src/***").match("src/a/b"))

    def test_init_repository_warns_about_a_private_handbook_in_a_public_repository(self):
        org = Org()
        self.addCleanup(org.cleanup)
        message = "is public, but the handbook in this folder is private"
        (org.profile / "repository.toml").write_text('name = "handbook"\nkind = ["docs"]\nvisibility = "private"\n')
        for visibility, expected in (("public", True), ("private", False)):
            done = subprocess.run([sys.executable, "-B", str(ROOT / "tools/handbook.py"), "init-repository",
                                   str(org.root / visibility), "--kind", "docs", "--visibility", visibility],
                                  cwd=org.profile, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(message in done.stdout, expected, done.stdout)
            # The last line does not ask for what the warning advises against.
            self.assertEqual("next: vendor the handbook release" in done.stdout, not expected, done.stdout)
            self.assertNotIn("vendir.yml", done.stdout)  # none was written without --source

    @unittest.skipIf(os.name == "nt", "symbolic links")
    def test_init_repository_writes_nothing_through_a_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, outside = Path(tmp) / "repo", Path(tmp) / "outside"
            repo.mkdir()
            outside.mkdir()
            (repo / "LICENSES").symlink_to(outside)
            code, out, err = run("init-repository", repo, "--kind", "docs", "--visibility", "private", "--licence", "MIT",
                                 "--copyright", "2026 Example Co")
            self.assertNotEqual(code, 0)
            self.assertIn("because a folder above it is a link", out + err)
            self.assertEqual(list(outside.iterdir()), [])

    @unittest.skipIf(os.name == "nt", "symbolic links")
    def test_init_repository_copies_no_licence_text_through_a_link_of_the_release(self):
        org = Org()
        self.addCleanup(org.cleanup)
        repo, diary = org.root / "new", org.root / "diary.txt"
        self.assertEqual(run("build", org.profile, "--out", repo / "external/handbook")[0], 0)
        diary.write_text("private\n")
        (repo / "external/handbook/LICENSES/Zlib.txt").symlink_to(diary)
        code, out, err = run("init-repository", repo, "--kind", "docs", "--visibility", "private", "--licence", "Zlib",
                             "--copyright", "2026 Example Co")
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("private", (repo / "LICENSES/Zlib.txt").read_text())

    def test_an_exception_says_when_it_counts(self):
        org = Org()
        self.addCleanup(org.cleanup)
        path, dist = org.profile / "exceptions.toml", org.root / "dist"
        text = path.read_text()
        for dates, expected in (("", "Ausnahme für die ganze Organisation)"),
                                ("granted = 2026-02-01\n", "Ausnahme für die ganze Organisation ab 2026-02-01)"),
                                ("expires = 2027-02-01\n", "Ausnahme für die ganze Organisation bis 2027-02-01)")):
            path.write_text(text.replace('scope = ["deploy-bot"]', 'scope = ["*"]').replace(
                "granted = 2026-02-01\nexpires = 2027-02-01\n", dates))
            code, _, err = run("build", org.profile, "--out", dist)
            self.assertEqual(code, 0, err)
            self.assertIn(expected, (dist / "agents/handbook.md").read_text())

    def test_an_own_rule_of_a_catalogue_family_may_belong_to_another_pack(self):
        org = Org()
        self.addCleanup(org.cleanup)
        path = org.profile / "rules/sec/X-SEC-9.de.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text((org.profile / "rules/hw/X-HW-1.de.md").read_text().replace('"X-HW-1"', '"X-SEC-9"')
                        .replace('pack = "core"', 'pack = "software"'))
        _, out, err = run("check", org.profile)
        self.assertNotIn("X-SEC-9.de.md: pack", out + err)

    def test_a_name_with_a_full_stop_ends_a_sentence_once(self):
        self.assertEqual(one_full_stop("The handbook of Chess Club e. V.. Read it.", "Chess Club e. V."),
                         "The handbook of Chess Club e. V. Read it.")
        self.assertEqual(one_full_stop("Example Co. Read it.", "Example Co"), "Example Co. Read it.")

    def test_packs_for_everyone_name_only_rules_that_are_there(self):
        rules = {}
        for path in sorted((ROOT / "catalog/rules").glob("*/*.md")):
            rules.setdefault(path.name.split(".")[0], []).append(path)
        packs = {rule: re.search(r'^pack = "(\w+)"', next(p for p in paths if p.name.endswith(".en.md")).read_text(),
                                 re.M)[1] for rule, paths in rules.items()}
        for rule, paths in rules.items():
            if packs[rule] in ("core", "governance", "publishing", "oss", "ui", "brand"):
                for path in paths:
                    for named in set(re.findall(r"\b[A-Z]+-\d+\b", path.read_text())) & set(packs):
                        self.assertIn(packs[named], ("core", packs[rule]), f"{path.name} names {named}")


class FrictionTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def test_a_folder_in_a_linked_worktree_is_marked_as_local(self):
        main = self.org.root / "handbook"
        subprocess.run(["git", "init", "-q", str(main)], check=True)
        worktree = self.org.root / "handbook.worktrees/pilot"
        subprocess.run(["git", "-C", str(main), "worktree", "add", "-q", "--orphan", "-b", "pilot", str(worktree)],
                       check=True)
        (worktree / "dist").mkdir()
        code, _ = run_json(self, "init-repository", self.org.root / "website", "--kind", "code", "--visibility",
                           "public", "--source", worktree / "dist", "--language", "en")
        self.assertEqual(code, 0)
        vendir = (self.org.root / "website/vendir.yml").read_text()
        self.assertIn("# A folder of this machine only (a temporary copy or a Git worktree)", vendir)
        self.assertIn(json.dumps((worktree / "dist").resolve().as_posix()), vendir)

    def test_init_repository_takes_the_language_of_the_profile_and_leaves_an_agents_md_alone(self):
        repo = self.org.root / "app"
        repo.mkdir()
        cwd = Path.cwd()
        try:
            os.chdir(self.org.profile)
            code, out, err = run("init-repository", repo, "--kind", "code", "--visibility", "private")
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0, err)
        de = tomllib.loads((ROOT / "locales/de.toml").read_text())
        agents = (repo / "AGENTS.md").read_text()
        self.assertIn(de["agents_deviations"].split(" `[[")[0], agents)
        self.assertNotIn("##" + " Abweichungen", agents)
        other = self.org.root / "other"
        other.mkdir()
        (other / "AGENTS.md").write_text("# AGENTS.md – other\n\nRead `.agents/handbook.md` first.\n")
        code, out, err = run("init-repository", other, "--kind", "code", "--visibility", "private", "--language", "de")
        self.assertEqual(code, 0, err)
        self.assertEqual((other / "AGENTS.md").read_text(), "# AGENTS.md – other\n\nRead `.agents/handbook.md` first.\n")
        self.assertNotIn("appended", out)

    def test_own_titles_of_catalogue_areas(self):
        self.org.edit("handbook.toml", r'^X-HW = \{ key = "hardware"', 'X-HW = { key = "working"')
        self.org.edit("handbook.toml", r"^(X-HW = .*)$", '\\1\nsecurity = { title = { de = "Sicherheit" } }\n'
                      'nothing = { title = { de = "Nichts" } }')
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 0, out)
        self.assertIn("warning: handbook.toml: areas.nothing: not an area with rules of this handbook", out)
        self.assertNotIn("takes its title from the catalogue", out)
        self.org.edit("handbook.toml", r"^nothing = .*$", "")
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        self.assertIn("# Sicherheit\n", (dist / "docs/security.md").read_text())
        self.assertIn("# Geräte\n", (dist / "docs/working.md").read_text())

    def test_own_pages(self):
        self.org.write("pages/new-repository.md", "# Creating a repository\n\nHow a repository is created.\n")
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        self.assertIn("How a repository is created.", (dist / "agents/new-repository.md").read_text())
        self.assertIn("How a repository is created.", (dist / "docs/new-repository.md").read_text())
        self.assertIn("Weitere Seiten des Handbuchs: `external/handbook/agents/new-repository.md`.",
                      (dist / "agents/handbook.md").read_text())
        self.assertIn("- [Creating a repository](new-repository.md)", (dist / "docs/handbook.md").read_text())
        self.org.write("pages/security.md", "# Sicherheit\n")
        self.org.write("pages/Bad Name.md", "# Name\n")
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1, out)
        self.assertIn("pages/security.md: 'security' is the key of an area, of a generated file or of a place of the legend", out)
        self.assertIn("pages/Bad Name.md: pages are Markdown files pages/<key>.md", out)


if __name__ == "__main__":
    unittest.main()


class ReviewFindingsTest(Case):
    """The findings of the review of the second pilot's work."""

    def guided(self):
        self.org.append("handbook.toml", '\n[settings.docs]\nemoji_style = "guided"\nemoji = { security = "🔒" }\n')

    def rule_text(self, text):
        self.org.edit("rules/hw/X-HW-1.de.md", r"Inventar e[i]n\.$", "Inventar.\n\n" + text)

    def test_every_kind_of_emoji_leaves_the_files_for_agents(self):
        self.guided()
        emojis = ["1️⃣", "©️", "↔️", "‼️", "ℹ️", "Ⓜ️", "〰️", "🏳️‍🌈", "🇩🇪", "👍🏽"]
        self.rule_text("\n".join(f"- {emoji} Punkt {n}" for n, emoji in enumerate(emojis)))
        dist = self.build()
        agents = (dist / "agents/hardware.md").read_text()
        self.assertIsNone(handbook.EMOJI.search(agents), agents)
        self.assertIn("- Punkt 0\n- Punkt 1\n", agents)
        self.assertIn("- 1️⃣ Punkt 0", (dist / "docs/hardware.md").read_text())

    def test_only_a_leading_emoji_or_a_cell_of_one_emoji_is_decoration(self):
        self.guided()
        original = (self.org.profile / "rules/hw/X-HW-1.de.md").read_text()
        for text in ("- Etikett 🏷️ mit Nummer", "- 🏷️ Etikett 🏷️", "| Laptop ✅ |\n| --- |"):
            with self.subTest(text):
                self.rule_text(text)
                code, out = self.check()
                self.assertEqual(code, 0, out)
                self.assertIn("holds an emoji, which the files for agents should not carry", out)
                (self.org.profile / "rules/hw/X-HW-1.de.md").write_text(original)

    def test_the_build_warns_about_an_emoji_in_a_file_for_agents(self):
        self.rule_text("Etikett 🏷️ hilft.")
        with unittest.mock.patch.object(handbook.Handbook, "_check_audiences", lambda self: None):
            code, out, err = run("build", self.org.profile, "--out", self.org.root / "dist")
        self.assertEqual(code, 0, out + err)
        self.assertIn("agents/hardware.md: holds an emoji outside code", out + err)

    def test_an_invalid_deviation_does_not_silence_the_findings_of_a_check(self):
        self.own_check("x-secrets", finish("[{'level': 'error', 'where': '.', 'message': 'a token', 'rule': 'SEC-2'}]"),
                       implements=("SEC-2",))
        self.pin()
        agents = self.org.repos / "deploy-bot/AGENTS.md"
        agents.write_text(agents.read_text() + "- SEC-2: The test data holds real addresses of the old shop.\n")
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertIn(("error", "deploy-bot", "check x-secrets (SEC-2): a token"), findings)
        self.assertEqual({c["component"]: c["status"] for c in data["repositories"][0]["checks"]}["x-secrets"],
                         "failed")
        self.declare_looser()
        _, _, findings, _ = self.audit("deploy-bot")
        self.assertNotIn("params.git_autonomy", " ".join(f[2] for f in findings))  # AGT-4 has a valid exception
        _, _, findings, _ = self.audit("deploy-bot", today="2027-03-01")  # which has expired by then
        self.assertIn(("error", "deploy-bot/repository.toml", "params.git_autonomy: 'merge' is looser than the "
                       "handbook's 'branch', which is a deviation from AGT-4"), findings)

    def declare_looser(self):
        path = self.org.repos / "deploy-bot/repository.toml"
        path.write_text(path.read_text().replace("[kit]", '[params]\ngit_autonomy = "merge"\n\n[kit]'))


class LicenceTextsTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.repo = self.org.repos / "deploy-bot"

    def write(self, rel, text="SIL OPEN FONT LICENSE Version 1.1\n"):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_ordinary_text_files_are_no_licence_texts(self):
        folder = self.org.root / "brand"
        for rel in ("docs/minutes/minutes-2026.txt", "scripts/python-3.12.txt", "src/fonts/OFL-1.1.txt",
                    "src/fonts/extra/MIT.txt", ".venv/lib/Apache-2.0.txt", "art/LicenseRef-Example-Art.txt"):
            (folder / rel).parent.mkdir(parents=True, exist_ok=True)
            (folder / rel).write_text("text\n")
        self.assertEqual(handbook.third_party_folders(folder, "CC0-1.0"),
                         [("art", "LicenseRef-Example-Art"), ("src/fonts", "OFL-1.1")])
        self.assertIsNone(handbook.licence_text_id("minutes-2026.txt"))
        self.assertEqual(handbook.licence_text_id("GPL-3.0-or-later.txt"), "GPL-3.0-or-later")

    def apply(self):
        (self.repo / "REUSE.toml").write_text('version = 1\n\n[[annotations]]\npath = "src/fonts/**"\n'
                                              'SPDX-FileCopyrightText = "2020 Example Type Foundry"\n'
                                              'SPDX-License-Identifier = "OFL-1.1"\n')
        code, _, err = run("build", self.org.profile, "--out", self.repo / "external/handbook")
        self.assertEqual(code, 0, err)
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        return out

    def test_tool_folders_are_not_the_repository_s_sources(self):
        self.write(".venv/share/OFL-1.1.txt")
        self.write(".claude/worktrees/x/src/fonts/OFL-1.1.txt")
        self.assertNotIn("OFL-1.1", self.apply())
        self.assertFalse((self.repo / "LICENSES/OFL-1.1.txt").exists())

    def test_with_git_ignored_files_are_not_the_repository_s_sources(self):
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.repo / ".gitignore").write_text("build/\n")
        self.write("build/fonts/OFL-1.1.txt")
        self.assertNotIn("OFL-1.1", self.apply())
        self.write("src/fonts/OFL-1.1.txt")
        self.assertIn("copied: LICENSES/OFL-1.1.txt (licence text of src/fonts/)", run("apply", self.repo)[1])

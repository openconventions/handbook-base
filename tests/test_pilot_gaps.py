"""Tests of the gaps that the pilot of 2026-12-20 found: checks in the kit, moving an own handbook onto
the bases, the agents' core, the two audiences, and the smaller frictions."""

import json
import os
import shutil
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import test_handbook
from test_handbook import FIXTURE, ROOT, Org, handbook, oc_release, run, run_json

from handbook_tool.runner import IN_A_REPOSITORY, NEEDS_GIT

CHECK = '''import json, sys
from pathlib import Path
CID = "{cid}"
repo, options = Path(sys.argv[1]), json.loads(sys.argv[3]) if sys.argv[2:3] == ["--options"] else {{}}
{body}
'''


def finish(findings, code=None):
    """The end of a check script that prints the findings object."""
    return (f"findings = {findings}\n"
            "ok = not any(f['level'] == 'error' for f in findings)\n"
            "print(json.dumps({'tool': CID, 'version': '1.0.0', 'command': 'check', 'target': sys.argv[1], "
            "'ok': ok, 'findings': findings}))\n"
            f"sys.exit({code if code is not None else '0 if ok else 1'})")


def tearDownModule():
    test_handbook.tearDownModule()  # every error the tests provoke carries a hint


class Case(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def own_check(self, cid, body, implements=("X-HW-1",), extra=""):
        """An own check component of Example Co, written into its handbook repository."""
        rules = ", ".join(f'"{r}"' for r in implements)
        self.org.write(f"kit/{cid}/component.toml", f'id = "{cid}"\nkind = "check"\npack = "core"\n'
                       f'description = "A check of the tests."\napplies_to = {{ kind = ["all"], visibility = ["all"] }}\n'
                       f'implements = [{rules}]\nlicence = "CC0-1.0"\nrun = "check.py"\n{extra}')
        self.org.write(f"kit/{cid}/check.py", CHECK.format(cid=cid, body=body))

    def pin(self, repo="deploy-bot"):
        subprocess.run(["git", "init", "-q", self.org.repos / repo], check=True)
        code, _, err = run("build", self.org.profile, "--out", self.org.repos / repo / "external/handbook")
        self.assertEqual(code, 0, err)
        code, out, _ = run("apply", self.org.repos / repo)
        self.assertEqual(code, 0, out)

    def audit(self, *repos, today="2026-02-15", strict=False):
        report = self.org.root / "report.json"
        code, out, err = run("audit", self.org.profile, *[self.org.repos / r for r in repos], "--today", today,
                             "--report", report, "--verbose",
                             *(["--strict"] if strict else []))
        data = json.loads(report.read_text())
        return code, data, [(f["level"], f["where"], f["message"]) for f in data["findings"]], out

    def check(self):
        code, out, _ = run("check", self.org.profile)
        return code, out

    def build(self):
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        return dist


class CheckComponentTest(Case):
    def test_the_seed_check_passes_and_appears_in_the_report(self):
        self.pin()
        code, data, findings, out = self.audit("deploy-bot")
        self.assertEqual(code, 0, findings)
        self.assertEqual(data["repositories"][0]["checks"], [{"component": "agents-entry", "status": "passed"},
                                                              {"component": "external-releases", "status": "passed"},
                                                              {"component": "no-secret-files", "status": "passed"}])
        self.assertIn("- Prüfungen: `agents-entry` bestanden", out)
        kit = {c["id"]: c for c in json.loads((self.org.repos / "deploy-bot/external/handbook/kit.json")
                                              .read_text())["components"]}
        self.assertEqual((kit["agents-entry"]["kind"], kit["agents-entry"]["run"], kit["agents-entry"]["targets"]),
                         ("check", "kit/agents-entry/check.py", []))

    def test_the_seed_check_reports_a_missing_instruction(self):
        self.pin()
        agents = self.org.repos / "deploy-bot/AGENTS.md"
        agents.write_text(agents.read_text().replace("Read `.agents/handbook.md` first", "Read the handbook first"))
        (self.org.repos / "deploy-bot/.agents/handbook.md").unlink()
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertIn(("warning", "deploy-bot/AGENTS.md",
                       "check agents-entry: does not tell agents to read .agents/handbook.md"), findings)
        self.assertIn(("warning", "deploy-bot/.agents/handbook.md", "check agents-entry: does not resolve to a file"),
                      findings)
        self.assertEqual(data["repositories"][0]["checks"][0]["status"], "passed")  # warnings only

    def test_own_check_gets_its_options_and_its_findings_join_the_audit(self):
        self.own_check("x-inventory", finish(
            "[{'level': 'error', 'where': 'docs/devices.md', 'message': 'prefix ' + options['device_prefix'], "
            "'hint': 'Fix the inventory.'}, {'level': 'warning', 'where': '.', 'message': 'cwd ' + "
            "str(Path.cwd() == repo)}]"), extra='level = "error"\n\n[options.device_prefix]\ndescription = "Prefix."\n'
            'default = "EX-"\n')
        self.pin()
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertEqual(code, 1, findings)
        self.assertIn(("error", "deploy-bot/docs/devices.md", "check x-inventory: prefix EX-"), findings)
        self.assertIn(("warning", "deploy-bot", "check x-inventory: cwd True"), findings)
        checks = {c["component"]: c["status"] for c in data["repositories"][0]["checks"]}
        self.assertEqual(checks, {"agents-entry": "passed", "external-releases": "passed", "no-secret-files": "passed", "x-inventory": "failed"})

    def test_a_misbehaving_check_is_one_finding_and_never_a_crash(self):
        cases = {
            "printed no valid findings object": "print('all fine')",
            "misbehaved: exit code 1 with ok = true": finish("[]", code=1),
            "could not run (exit code 2): no inventory here": "sys.stderr.write('no inventory here\\n')\n"
                                                              + finish("[]", code=2).replace("'ok': ok", "'ok': False"),
            "could not run (exit code 2)": "raise SystemExit(2)",
            "printed no valid findings object (exit code 1)": "raise RuntimeError('broken')",
        }
        for message, body in cases.items():
            with self.subTest(message):
                self.own_check("x-broken", body)
                self.pin()
                code, _, findings, _ = self.audit("deploy-bot")
                self.assertEqual(code, 0, findings)  # advice by default
                self.assertTrue(any(f[0] == "warning" and message in f[2] for f in findings), findings)
                code, data, findings, _ = self.audit("deploy-bot", strict=True)
                self.assertEqual(code, 1, findings)
                broken = [f for f in findings if "x-broken" in f[2]]
                self.assertTrue(broken and all(f[0] == "error" for f in broken), findings)
                self.assertTrue(any(message in f[2] and f[1] == "deploy-bot" for f in broken), broken)
                statuses = {c["component"]: c["status"] for c in data["repositories"][0]["checks"]}
                self.assertEqual(statuses["x-broken"], "could not run")
                self.assertEqual(statuses["agents-entry"], "passed")
                shutil.rmtree(self.org.repos / "deploy-bot/external/handbook")
                for link in (self.org.repos / "deploy-bot").rglob("*"):
                    if link.is_symlink():
                        link.unlink()

    def test_a_check_that_takes_too_long_is_stopped(self):
        self.own_check("x-slow", "import time\ntime.sleep(5)\n" + finish("[]"))
        self.pin()
        with mock.patch.object(handbook.runner, "CHECK_SECONDS", 1):
            code, _, findings, _ = self.audit("deploy-bot", strict=True)
        self.assertEqual(code, 1)
        self.assertTrue(any("check x-slow could not run: it did not finish within 1 seconds" in f[2]
                            for f in findings), findings)

    def test_a_check_runs_only_where_it_applies_and_the_repository_follows_its_rules(self):
        self.own_check("x-always-fails", finish("[{'level': 'error', 'where': 'x', 'message': 'no', 'hint': 'Fix x.'}]"),
                       implements=("GIT-1",))
        self.pin()
        report = self.org.root / "report.json"
        declaration = self.org.repos / "deploy-bot/repository.toml"

        def finding():
            code, out, _ = run("audit", self.org.profile, self.org.repos / "deploy-bot", "--today", "2026-02-15",
                               "--report", report, "--json")
            return [(f["level"], f["where"]) for f in json.loads(out)["findings"] if "x-always-fails" in f["message"]]

        # deploy-bot explains GIT-1, but without checks the finding keeps its level (an error becomes a
        # warning for a SHOULD rule) and says the rule is explained
        self.assertEqual(finding(), [("warning", "deploy-bot/x")])
        declaration.write_text(declaration.read_text().replace(
            'which writes its own messages."', 'which writes its own messages."\nchecks = ["x-always-fails"]'))
        self.assertEqual(finding(), [("note", "deploy-bot/x")])  # named in checks: no longer counted
        data = json.loads(report.read_text())
        checks = {c["component"]: c["status"] for c in data["repositories"][0]["checks"]}
        self.assertEqual(checks["x-always-fails"], "passed")
        declaration.write_text(declaration.read_text().replace('["x-device-register"]',
                                                               '["x-device-register", "agents-entry"]'))
        _, data, _, _ = self.audit("deploy-bot")
        self.assertIn({"component": "agents-entry", "status": "skipped", "reason": "deselected in repository.toml"},
                      data["repositories"][0]["checks"])

    def test_a_check_that_does_not_apply_is_listed_as_skipped(self):
        self.own_check("x-data-only", finish("[]"))
        self.org.edit("kit/x-data-only/component.toml", r'kind = \["all"\]', 'kind = ["data"]')
        self.pin()
        _, data, _, _ = self.audit("deploy-bot")
        self.assertIn({"component": "x-data-only", "status": "skipped", "reason": "does not apply to the repository"},
                      data["repositories"][0]["checks"])

    def test_a_given_release_inside_an_audited_repository_runs_no_check(self):
        # The scenario of the security review: deploy-bot forges the check of its vendored release and
        # its manifest; an audit with that release of deploy-bot and website runs no code from it.
        self.pin()
        release = self.org.repos / "deploy-bot/external/handbook"
        marker = self.org.root / "ran-foreign-code"
        (release / "kit/agents-entry/check.py").write_text(f"open({str(marker)!r}, 'w').write('x')\n")
        manifest = json.loads((release / "manifest.json").read_text())
        oc_release.write_manifest(release, manifest["name"], manifest["version"],
                                           standard=manifest["standard"], executable=manifest["executable"],
                                           extra={"language": manifest["language"]})
        oc_release.write_sha256sums(release)
        report = self.org.root / "report.json"
        _, out, err = run("audit", release, self.org.repos / "deploy-bot", self.org.repos / "website", "--today",
                          "2026-02-15", "--report", report)
        self.assertFalse(marker.exists())
        self.assertRegex(err, r"error\(s\), \d+ warning\(s\); 3 check\(s\) of the kit did not run\n")
        self.assertEqual(json.loads(report.read_text())["summary"]["checks_not_run"], 3)
        for repository in json.loads(report.read_text())["repositories"]:
            self.assertEqual(repository["checks"], [
                {"component": name, "status": "skipped", "reason": IN_A_REPOSITORY}
                for name in ("agents-entry", "external-releases", "no-secret-files")])
        # The same release outside every audited repository is the auditor's own and runs.
        subprocess.run(["git", "init", "-q", self.org.repos / "website"], check=True)
        outside = self.org.root / "own-release"
        shutil.copytree(release, outside)
        _, _, err = run("audit", outside, self.org.repos / "website", "--today", "2026-02-15", "--report", report)
        self.assertTrue(marker.exists())
        self.assertNotIn("did not run", err)

    def test_a_copy_without_git_is_reported_as_not_checked(self):
        """A gate may audit a copy without .git: what would be committed is unknown there, so the check
        no-secret-files did not run and must not read as passed; under --strict that is a warning, no error.
        A copy in an ignored folder of a repository is no other case: Git lists none of its files."""
        self.pin()
        repo, skipped = self.org.repos / "deploy-bot", {
            "component": "no-secret-files", "status": "skipped", "reason": NEEDS_GIT}
        (repo / "id_ed25519").write_text("-----BEGIN OPENSSH PRIVATE KEY-----\n")
        warning = ("warning", "deploy-bot", "check no-secret-files did not run: this folder is no Git working tree")
        shutil.rmtree(repo / ".git")
        for ignored in (False, True):
            if not ignored:
                (self.org.root / ".git").mkdir()  # no repository, so Git passes it by
            else:
                subprocess.run(["git", "init", "-q", self.org.root], check=True)
                (self.org.root / ".gitignore").write_text(f"{self.org.repos.name}/\n")
            for strict in (False, True):
                with self.subTest(ignored=ignored, strict=strict):
                    _, data, findings, _ = self.audit("deploy-bot", strict=strict)
                    self.assertIn(skipped, data["repositories"][0]["checks"])
                    self.assertEqual(data["summary"]["checks_not_run"], 1)
                    self.assertEqual(warning in findings, strict, findings)
            done = subprocess.run([sys.executable, "-I", ROOT / "kit/no-secret-files/check.py", repo],
                                  capture_output=True, text=True)
            self.assertIn("was not checked", done.stdout)
        (self.org.root / ".gitignore").write_text("")  # a folder of a repository that Git does list
        code, _, findings, _ = self.audit("deploy-bot")
        self.assertEqual(code, 1)
        self.assertIn("deploy-bot/id_ed25519", [where for _, where, _ in findings])

    def test_a_git_that_leads_nowhere_makes_the_check_fail_to_run(self):
        self.pin()
        git = self.org.repos / "deploy-bot/.git"

        def head(text):
            git.mkdir()
            (git / "HEAD").write_text(text)

        for state, make in {"dangling": lambda: git.write_text("gitdir: /nowhere/.git/worktrees/deploy-bot\n"),
                            "empty": git.mkdir, "broken": lambda: head("garbage\n")}.items():
            with self.subTest(state):
                shutil.rmtree(git) if git.is_dir() else git.unlink()
                make()
                code, data, findings, _ = self.audit("deploy-bot")
                self.assertEqual(code, 1, findings)
                self.assertIn({"component": "no-secret-files", "status": "could not run"},
                              data["repositories"][0]["checks"])
                self.assertIn(("error", "deploy-bot", "check no-secret-files could not run (exit code 2)"), findings)

    def test_the_search_path_and_the_process_group(self):
        repo = (self.org.repos / "deploy-bot").resolve()
        marker = self.org.root / "left-running"
        child = f"import time; time.sleep(2); open({str(marker)!r}, 'w')"
        self.own_check("x-path", "import os, subprocess, time\n"
                       f"subprocess.Popen([sys.executable, '-c', {child!r}])\n"
                       + finish("[{'level': 'warning', 'where': '.', 'message': os.environ['PATH'] + ' utf8=' + "
                                "str(sys.flags.utf8_mode)}]"))
        self.pin()
        path = os.pathsep.join(["", ".", "relative/bin", str(repo / "bin"), "/usr/bin"])
        with mock.patch.dict(os.environ, {"PATH": path}):
            _, _, findings, _ = self.audit("deploy-bot")
        message = next((f[2] for f in findings if f[2].startswith("check x-path: ")), findings)
        self.assertEqual(message, "check x-path: /usr/bin utf8=1", str(message))
        __import__("time").sleep(3)
        self.assertFalse(marker.exists(), "a process the check started outlived it")

    def test_endless_output_is_stopped_while_it_is_written(self):
        self.own_check("x-flood", "while True:\n    print('x' * 1000, flush=True)\n")
        self.pin()
        started = __import__("time").monotonic()
        with mock.patch.object(handbook.runner, "CHECK_OUTPUT", 10000):
            _, _, findings, _ = self.audit("deploy-bot")
        self.assertLess(__import__("time").monotonic() - started, 30)
        self.assertTrue(any(f[2].startswith("check x-flood misbehaved: it printed more than") for f in findings),
                        findings)

    def test_a_linked_source_is_never_read(self):
        self.own_check("x-linked", finish("[]"))
        outside = self.org.root / "outside.py"
        outside.write_text("print('outside')\n")
        (self.org.profile / "kit/x-linked/check.py").unlink()
        (self.org.profile / "kit/x-linked/check.py").symlink_to(outside)
        hb = handbook.Handbook(self.org.profile)
        self.assertTrue(any("source check.py is not a file of the component" in item.message
                            for item in hb.findings.items))
        with self.assertRaises(RuntimeError):
            hb.write(Path(__import__("tempfile").mkdtemp(dir=self.org.root)))

    def test_checks_run_only_from_the_auditors_release_never_from_the_repository(self):
        # A repository that changes the check in its vendored release and writes a matching manifest
        # still gets the auditor's check: its copy is input, never code that runs.
        self.pin()
        release = self.org.repos / "deploy-bot/external/handbook"
        marker = self.org.root / "ran-foreign-code"
        (release / "kit/agents-entry/check.py").write_text(f"open({str(marker)!r}, 'w').write('x')\n")
        manifest = json.loads((release / "manifest.json").read_text())
        oc_release.write_manifest(release, manifest["name"], manifest["version"],
                                           standard=manifest["standard"], executable=manifest["executable"],
                                           extra={"language": manifest["language"]})
        oc_release.write_sha256sums(release)
        self.assertEqual(oc_release.verify(release), [])
        code, data, findings, _ = self.audit("deploy-bot")
        self.assertFalse(marker.exists())
        self.assertEqual(data["repositories"][0]["checks"], [{"component": "agents-entry", "status": "passed"},
                                                              {"component": "external-releases", "status": "passed"},
                                                              {"component": "no-secret-files", "status": "passed"}])
        # ... and the cross-audit sees that the copy differs from the release it claims to be.
        self.assertEqual(code, 1, findings)
        self.assertIn(("error", "deploy-bot/external/handbook/", "deploy-bot/external/handbook/ claims to be release "
                       "1.0.0 of the handbook but differs from it in kit/agents-entry/check.py"), findings)

    def test_a_release_with_a_link_runs_no_check(self):
        self.pin()
        release = self.org.repos / "deploy-bot/external/handbook"
        (release / "kit/agents-entry/check.py").unlink()
        (release / "kit/agents-entry/check.py").symlink_to(ROOT / "kit/agents-entry/check.py")
        code, out, _ = run("audit", release, self.org.repos / "deploy-bot", "--today", "2026-02-15", "--json")
        self.assertEqual(code, 1)
        self.assertIn("kit/agents-entry/check.py: is a symbolic link; a release holds no links", out)
        self.assertNotIn("check agents-entry", out)

    def test_a_check_runs_isolated_with_a_small_environment(self):
        repo = self.org.repos / "deploy-bot"
        marker = self.org.root / "shadowed"
        (repo / "json.py").write_text(f"open({str(marker)!r}, 'w').write('x')\nfrom json import *\n")
        self.own_check("x-env", "import os\n" + finish(
            "[{'level': 'warning', 'where': '.', 'message': ' '.join(sorted(os.environ))}]"))
        self.pin()
        with mock.patch.dict(os.environ, {"EXAMPLE_TOKEN": "secret", "PYTHONPATH": str(repo)}):
            _, _, findings, _ = self.audit("deploy-bot")
        self.assertFalse(marker.exists())
        names = next(f[2] for f in findings if f[2].startswith("check x-env: ")).split()[2:]
        self.assertNotIn("EXAMPLE_TOKEN", names)
        self.assertNotIn("PYTHONPATH", names)
        self.assertIn("PYTHONUTF8", names)

    def test_identity_and_size_of_the_output(self):
        self.own_check("x-liar", finish("[]").replace("'tool': CID", "'tool': 'x-other'")
                       .replace("'target': sys.argv[1]", "'target': '.'"))
        self.own_check("x-chatty", "print('x' * 3000)")
        self.pin()
        with mock.patch.object(handbook.runner, "CHECK_OUTPUT", 1000):
            code, _, findings, _ = self.audit("deploy-bot", strict=True)
        self.assertEqual(code, 1)
        repo = (self.org.repos / "deploy-bot").resolve()
        self.assertIn(("error", "deploy-bot", f"check x-liar misbehaved: tool is 'x-other', not 'x-liar'; target is "
                       f"'.', not '{repo}'"), findings)
        self.assertTrue(any(f[2].startswith("check x-chatty misbehaved: it printed more than") for f in findings),
                        findings)

    def test_no_checks(self):
        self.own_check("x-always-fails", finish("[{'level': 'error', 'where': 'x', 'message': 'no', 'hint': 'Fix.'}]"))
        self.pin()
        report = self.org.root / "report.json"
        code, out, _ = run("audit", self.org.profile, self.org.repos / "deploy-bot", "--today", "2026-02-15",
                           "--report", report, "--no-checks", "--verbose")
        self.assertEqual(code, 0, out)
        checks = json.loads(report.read_text())["repositories"][0]["checks"]
        self.assertEqual({(c["component"], c["status"], c["reason"]) for c in checks},
                         {("agents-entry", "skipped", "--no-checks"), ("external-releases", "skipped", "--no-checks"),
                          ("no-secret-files", "skipped", "--no-checks"),
                          ("x-always-fails", "skipped", "--no-checks")})
        self.assertIn("`x-always-fails` übersprungen", out)

    def test_check_validates_check_components(self):
        self.own_check("x-shell", "", extra="")
        self.org.edit("kit/x-shell/component.toml", r'^run = "check.py"$', 'run = "check.sh"')
        self.org.write("kit/x-shell/check.sh", "#!/bin/sh\n")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("run: check.sh is neither a Python file nor listed in executable", out)
        self.org.edit("kit/x-shell/component.toml", r'^run = "check.sh"$', 'executable = ["check.sh"]\nrun = "check.sh"')
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.org.edit("kit/x-shell/component.toml", r'^kind = "check"$', 'kind = "script"')
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("kit/x-shell/component.toml", out)
        self.org.edit("kit/x-shell/component.toml", r'^kind = "script"$', 'kind = "check"\ndelivery = "scaffold"')
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("delivery: 'reference' was expected", out)

    def test_an_executable_check(self):
        self.own_check("x-shell", "")
        self.org.edit("kit/x-shell/component.toml", r'^run = "check.py"$', 'executable = ["check.sh"]\nrun = "check.sh"')
        self.org.write("kit/x-shell/check.sh", "#!/bin/sh\nprintf '{\"tool\": \"x-shell\", \"version\": \"0.0.0\", "
                       "\"command\": \"check\", \"target\": \"%s\", \"ok\": true, \"findings\": []}' \"$1\"\n")
        self.pin()
        manifest = json.loads((self.org.repos / "deploy-bot/external/handbook/manifest.json").read_text())
        self.assertIn("kit/x-shell/check.sh", manifest["executable"])
        _, data, findings, _ = self.audit("deploy-bot")
        self.assertIn({"component": "x-shell", "status": "passed"}, data["repositories"][0]["checks"], findings)

    def test_the_seed_check_runs_by_hand(self):
        repo = self.org.repos / "deploy-bot"
        result = subprocess.run([sys.executable, str(ROOT / "kit/agents-entry/check.py"), str(repo)],
                                capture_output=True, text=True)
        data = json.loads(result.stdout)
        self.assertEqual((result.returncode, data["ok"], data["tool"]), (0, True, "agents-entry"))
        self.assertEqual([f["where"] for f in data["findings"]], [".agents/handbook.md"])  # not applied yet
        result = subprocess.run([sys.executable, str(ROOT / "kit/agents-entry/check.py")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)


class MigrationTest(Case):
    def ids(self, text):
        path = self.org.root / "old-ids.txt"
        path.write_text(text)
        return path

    def migration_notes(self):
        self.org.write("CHANGELOG.md", "# Changelog\n\n## [1.0.0]\n\n### Migration\n\n- IDs: see the table.\n")

    def test_old_ids_are_kept_mapped_or_retired(self):
        self.migration_notes()
        self.org.edit("handbook.toml", r"^\[params\]$", '[[retired]]\nid = "X-OPS-2"\nreason = "The old server '
                      'room is gone, and with it the rule."\n\n[params]')
        listing = self.ids("# old IDs of the own handbook\nHW-1\nDOC-7\nOPS-2\nOPS-1 -> SEC-2, X-HW-1\nOPS-1\n")
        code, data = run_json(self, "check", self.org.profile, "--since", listing)
        self.assertEqual(code, 0, data)
        messages = [(f["level"], f["message"]) for f in data["findings"]]
        self.assertIn(("note", "4 old ID(s): 2 kept, 1 mapped, 1 retired"), messages)
        self.assertIn(("warning", "OPS-1 is listed twice (first on line 5)"), messages)
        new = {f["message"].split()[2] for f in data["findings"] if f["where"] == "rules"}
        self.assertNotIn("X-HW-1", new)
        self.assertNotIn("DOC-7", new)
        self.assertIn("AGT-4", new)

    def test_a_mapping_to_a_retired_rule_still_holds(self):
        self.migration_notes()
        listing = self.ids("OPS-4 -> REPO-4\nREPO-4\n")
        code, data = run_json(self, "check", self.org.profile, "--since", listing)
        self.assertEqual(code, 0, data)
        messages = [(f["level"], f["message"]) for f in data["findings"]]
        self.assertIn(("note", "OPS-4 is mapped to REPO-4, which is retired now"),
                      messages)
        self.assertIn(("note", "2 old ID(s): 0 kept, 1 mapped, 1 retired"), messages)

    def test_an_own_rule_beside_a_catalogue_rule_is_kept_and_the_release_is_a_major(self):
        self.migration_notes()
        self.org.write("rules/doc/X-DOC-7.de.md", (FIXTURE / "handbook/rules/hw/X-HW-1.de.md").read_text()
                       .replace('id = "X-HW-1"', 'id = "X-DOC-7"'))
        code, data = run_json(self, "check", self.org.profile, "--since", self.ids("DOC-7\nHW-1\n"))
        self.assertEqual(code, 0, data)
        new = {f["message"].split()[2] for f in data["findings"] if f["where"] == "rules"}
        self.assertFalse({"DOC-7", "X-DOC-7"} & new, new)
        self.org.write("VERSION", "1.1.0\n")
        self.org.write("CHANGELOG.md", "# Changelog\n\n## [1.1.0]\n\n### Migration\n\n- IDs.\n")
        code, data = run_json(self, "check", self.org.profile, "--since", self.ids("DOC-7\nHW-1\n"))
        self.assertEqual(code, 0, data)  # advice: the IDs change for every repository
        self.assertIn(("VERSION", "1.1.0 is no major version; the first release on the bases changes the IDs for "
                       "every repository"), [(f["where"], f["message"]) for f in data["findings"] if f["level"] == "warning"])

    def test_unknown_ids_are_errors_and_missing_migration_notes_warnings(self):
        listing = self.ids("OPS-9\nOPS-1 X-OPS-1\n")
        code, data = run_json(self, "build", self.org.profile, "--out", self.org.root / "dist", "--since", listing)
        self.assertEqual(code, 1, data)
        errors = [(f["where"], f["message"]) for f in data["findings"] if f["level"] == "error"]
        self.assertIn((f"{listing}:1", "the old ID OPS-9 is neither a rule of the handbook (as OPS-9 or X-OPS-9), "
                                       "nor mapped, nor retired"), errors)
        self.assertIn((f"{listing}:2", "OPS-1 is mapped to X-OPS-1, which is not a rule of this handbook"), errors)
        warnings = [(f["where"], f["message"]) for f in data["findings"] if f["level"] == "warning"]
        self.assertIn(("CHANGELOG.md", "the first release on the bases, 1.0.0, has no section '### Migration'"),
                      warnings)

    def test_a_retired_own_id_needs_no_rule_file(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[[retired]]\nid = "X-HW-1"\nreason = "Too short."\n\n[params]')
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("X-HW-1 is retired (Too short.) and never assigned again", out)
        self.assertIn("Give the rule in rules/hw/X-HW-1.de.md a new ID", out)
        self.assertNotIn("handbook.toml: retired X-HW-1: the reason", out)  # a short reason is enough
        self.org.edit("handbook.toml", r'^reason = "Too short."$', 'reason = " "')
        self.assertIn("handbook.toml: retired X-HW-1: the reason is empty", self.check()[1])


class RetiredRuleTest(Case):
    """An organisation that amended, explained or mapped a rule the catalogue retires (REPO-4 in 0.4.0)
    updates in a minor version: nothing of it becomes an error."""

    REASON = "AGT-1, AGT-3, DOC-6 and OSS-1 say each of its points in a better place."

    def test_an_amendment_of_a_retired_rule_is_a_note_and_left_out(self):
        self.org.write("amend/REPO-4.de.md", '+++\nrule = "REPO-4"\nshort = "Dazu eine CODEOWNERS-Datei."\n+++\n\n'
                       "Jedes Repository hat auch eine CODEOWNERS-Datei.\n")
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 0, data)
        [note] = [f for f in data["findings"] if f["where"] == "amend/REPO-4.de.md"]
        self.assertEqual(note["level"], "note")
        self.assertIn(f"REPO-4 is retired ({self.REASON}), so the entry does nothing and the build leaves it out",
                      note["message"])
        self.assertEqual(note["hint"], "Remove the file from amend/REPO-4.de.md.")
        dist = self.build()
        for rel in ("agents/handbook.md", "agents/repositories.md", "docs/repositories.md", "rules.json"):
            self.assertNotIn("CODEOWNERS", (dist / rel).read_text(), rel)
        self.assertNotIn("**REPO-4**", (dist / "agents/handbook.md").read_text())
        rules = json.loads((dist / "rules.json").read_text())
        self.assertNotIn("REPO-4", [rule["id"] for rule in rules["rules"]])
        self.assertIn("REPO-4", rules["retired"])

    def test_explanations_and_exceptions_of_a_retired_rule_are_notes(self):
        self.org.append("exceptions.toml", '\n[[explanation]]\nrule = "REPO-4"\nscope = "*"\n'
                        'reason = "Archived repositories keep their files."\nchecks = ["agents-entry"]\n'
                        '\n[[exception]]\nrule = "REPO-4"\nscope = ["website"]\nreason = "The old website has no '
                        'ignore file."\nexpires = 2025-12-31\n')
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 0, data)
        levels = {(f["where"], f["level"]) for f in data["findings"] if "REPO-4" in f["where"]}
        self.assertEqual(levels, {("exceptions.toml: explanation REPO-4", "note"),
                                  ("exceptions.toml: exception REPO-4", "note")})
        dist = self.build()
        self.assertNotIn("REPO-4", (dist / "docs/deviations.md").read_text())
        self.pin("website")
        code, data, findings, _ = self.audit("website", strict=True)
        self.assertFalse([f for f in findings if "REPO-4" in f[1] or "REPO-4" in f[2]], findings)


class CoreTest(Case):
    def core(self, settings):
        self.org.edit("handbook.toml", r"^\[params\]$", f"{settings}\n\n[params]")
        return (self.build() / "agents/handbook.md").read_text()

    def test_the_full_form_is_gone(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[settings.core]\nform = "full"\nexamples = false\n\n[params]')
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 1, data)
        self.assertTrue(any(f["where"] == "handbook.toml" and "form" in f["message"] for f in data["findings"]),
                        data["findings"])

    def test_budget(self):
        self.org.edit("handbook.toml", r"^\[params\]$", "[settings.core]\nmax_lines = 10\n\n[params]")
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 0, data)  # a budget is advice
        messages = [f["message"] for f in data["findings"] if f["where"] == "agents/handbook.md"
                    and f["level"] in ("warning", "note")]
        self.assertTrue(any(m.startswith("the agents' core has ") and "more than settings.core.max_lines (10)" in m
                            for m in messages), messages)
        self.org.edit("handbook.toml", r"^max_lines = 10$", "max_lines = 10000")
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 0, data)
        self.assertTrue(any(f["level"] == "note" and f["message"].endswith(" lines") for f in data["findings"]))
        # The budget's rendering reports no translation fallbacks of its own; the build reports them once.
        code, out, err = run("build", self.org.profile, "--out", self.org.root / "dist")
        self.assertEqual(code, 0, err)


class AudienceTest(Case):
    LEGEND = ('[settings.docs]\nemoji_style = "guided"\n[settings.docs.emoji]\nagents = "🤖"\nsecurity = "🔒"\n'
              'working = "🔁"\nrepositories = "🗂️"\ncode = "🧹"\n'
              'documentation = "📝"\ndependencies = "📦"\ngit = "🌿"\nhardware = "🖥️"\ndeviations = "🧭"\n'
              'exceptions = "⏳"\nexplanations = "💬"\nMUST = "❗"\nSHOULD = "👉"\nX-HW-1 = "🏷️"\n')

    def settings(self, text):
        self.org.edit("handbook.toml", r"^\[params\]$", f"{text}\n\n[params]")

    def test_guided_emojis_only_on_pages_for_people(self):
        self.settings(self.LEGEND)
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("0 warning(s)", out)
        dist = self.build()
        security = (dist / "docs/security.md").read_text()
        self.assertIn("\n# 🔒 Sicherheit und Daten\n", security)
        self.assertIn('<a id="sec-2"></a>\n\n## ❗ SEC-2 (MUST): ', security)
        self.assertIn("\n## 🏷️ X-HW-1 (SHOULD): ", (dist / "docs/hardware.md").read_text())
        deviations = (dist / "docs/deviations.md").read_text()
        self.assertIn("# 🧭 ", deviations)
        self.assertIn("## ⏳ Ausnahmen", deviations)
        for path in (dist / "agents").glob("*.md"):  # an emoji in a code span, as in DOC-3, is content
            self.assertEqual(handbook.emoji_lines(path.read_text()), [], path)
            self.assertNotIn("<a id=", path.read_text())

    def test_legend_problems(self):
        self.settings('[settings.docs]\nemoji_style = "guided"\n[settings.docs.emoji]\nweather = "☀️"\nagents = "AI"\n')
        code, out = self.check()
        self.assertEqual(code, 0, out)  # style, so warnings
        self.assertIn("warning: handbook.toml: settings.docs.emoji.weather: not an area with rules", out)
        self.assertIn("warning: handbook.toml: settings.docs.emoji.agents: 'AI' is not one emoji", out)
        self.assertRegex(out, r"emoji_style is guided, but the legend has no emoji for [^\n]*\bhardware\b")

    def test_one_emoji_is_one_grapheme(self):
        for value in ("🔒", "1️⃣", "🏷️", "👨\u200d👩\u200d👧", "🇩🇪", "👍🏽", "⏳"):
            self.assertRegex(value, handbook.ONE_EMOJI)
        for value in ("🔒🔒", "🔒!", "AI", "#", "🔒 ", "1"):
            self.assertNotRegex(value, handbook.ONE_EMOJI)
        self.settings('[settings.docs.emoji]\nagents = "🔒🔒"\nsecurity = "1️⃣"\n')
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("settings.docs.emoji.agents: '🔒🔒' is not one emoji", out)
        self.assertNotIn("settings.docs.emoji.security", out.split("is not used")[0])

    def test_unused_legend_and_emojis_in_own_texts(self):
        self.settings('[settings.docs.emoji]\nagents = "🤖"\n')
        self.org.edit("rules/hw/X-HW-1.de.md", r"^## Why$", "## Why\n\n🔧 Werkzeug.")
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("settings.docs.emoji is not used, because params.emoji_style is none", out)
        self.assertIn("warning: rules/hw/X-HW-1.de.md: holds an emoji in its Why section", out)

    def test_emojis_that_would_reach_the_files_for_agents_are_warnings(self):
        self.org.edit("rules/hw/X-HW-1.de.md", r"^## Rule$", "## Rule\n\n🔧 Werkzeug.")
        self.org.edit("handbook.toml", r'title = \{ en = "Hardware"', 'title = { en = "🖥️ Hardware"')
        self.org.edit("exceptions.toml", r"^reason = \"Decisions for the website", 'reason = "📌 Decisions for the website')
        self.org.edit("amend/DEP-1.de.md", r"^Example Co fasst", "📦 Example Co fasst")
        self.org.write("amend/DEP-1.fr.md", '+++\nrule = "DEP-1"\n+++\n\n🔄 Example Co regroupe les mises à jour.\n')
        self.org.write("locales/de.toml", 'core_rules = "➕ Regeln"\n')
        self.org.edit("translations/fr/doc/DOC-7.fr.md", r"^## Rule$", "## Rule\n\n📝 Note.")
        code, out = self.check()
        self.assertEqual(code, 0, out)  # style, so warnings; the files for agents keep working
        for where in ("rules/hw/X-HW-1.de.md", "handbook.toml: areas.X-HW", "exceptions.toml: explanation DOC-7",
                      "amend/DEP-1.de.md", "amend/DEP-1.fr.md", "locales/de.toml", "translations/fr/doc/DOC-7.fr.md"):
            self.assertIn(f"warning: {where}: holds an emoji, which the files for agents should not carry", out)

    def test_links_stay_as_written_for_agents(self):
        self.org.edit("rules/hw/X-HW-1.de.md", r"^## Rule$", "## Rule\n\nSiehe [die Regel](security.md#sec-2).")
        self.assertIn("[die Regel](security.md#sec-2)", (self.build() / "agents/hardware.md").read_text())
        self.settings('[settings.agents]\nlocal_links = "text"')
        code, data = run_json(self, "check", self.org.profile)
        self.assertEqual(code, 1, data)
        self.assertIn("handbook.toml", [f["where"] for f in data["findings"] if f["level"] == "error"])
        self.assertFalse(hasattr(handbook, "local_links_as_text"))


class FrictionTest(Case):
    def test_explained_rules_are_marked(self):
        self.org.append("exceptions.toml", '\n[[explanation]]\nrule = "GIT-1"\nscope = "*"\n'
                        'reason = "Commit messages follow the language of each team."\n')
        dist = self.build()
        core = (dist / "agents/handbook.md").read_text()
        self.assertIn("- **GIT-1** (begründete Abweichung für die ganze Organisation): ", core)
        for folder in ("agents", "docs"):
            self.assertIn("*Begründete Abweichung für die ganze Organisation: Commit messages follow the language of "
                          "each team.*", (dist / f"{folder}/git.md").read_text())

    def test_an_amendment_of_a_must_rule_may_add_obligations(self):
        self.org.write("amend/SEC-2.de.md", '+++\nrule = "SEC-2"\n+++\n\nAuch Testdaten aus Partnersystemen zählen dazu.\n')
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("note: amend/SEC-2.de.md: SEC-2 is a MUST rule: its amendment may only add obligations", out)

    def test_a_catalogue_component_is_deselected_for_the_organisation(self):
        self.org.append("handbook.toml", '\n[kit]\ndeselect = ["editorconfig"]\n')
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("kit.deselect: the catalogue component editorconfig is left out of the handbook", out)
        kit = json.loads((self.build() / "kit.json").read_text())
        self.assertNotIn("editorconfig", [c["id"] for c in kit["components"]])
        self.org.edit("handbook.toml", r'^deselect = \["editorconfig"\]$', 'deselect = ["x-device-register", "nothing"]')
        code, out = self.check()
        self.assertEqual(code, 0, out)  # it leaves nothing out, which breaks nothing
        self.assertIn("warning: handbook.toml: kit.deselect: x-device-register is not a component of the catalogue", out)
        self.assertIn("warning: handbook.toml: kit.deselect: nothing is not a component of the catalogue", out)

    def test_release_version_is_built_in(self):
        self.org.edit("kit/x-device-register/devices.md", r"\A", "Handbook {{release_version}}\n\n")
        dist = self.build()
        self.assertIn("Handbook 1.0.0", (dist / "kit/x-device-register/devices.md").read_text())
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nrelease_version = "9.9.9"')
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("params.release_version: a built-in parameter", out)


class InitFrictionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(__import__("tempfile").mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def init(self, folder, *extra):
        return run_json(self, "init", folder, "--name", "Example Co", "--licence", "LicenseRef-Example-Co",
                        "--copyright", "2026 Example Co", "--source", ROOT / "dist", *extra)

    def git(self, *args):
        subprocess.run(["git", *map(str, args)], check=True, capture_output=True)

    @unittest.skipUnless(shutil.which("git"), "needs git")
    def test_repository_name_from_the_remote_or_the_main_working_tree(self):
        main = self.tmp / "rules-repo"
        self.git("init", "-q", main)
        self.git("-C", main, "-c", "user.name=Example", "-c", "user.email=dev@example.com", "commit", "-q",
                 "--allow-empty", "-m", "start")
        worktree = self.tmp / "worktrees" / "pilot"
        self.git("-C", main, "worktree", "add", "-q", worktree)
        code, data = self.init(worktree, "--force")
        self.assertEqual(code, 0, data)
        self.assertEqual(tomllib.loads((worktree / "repository.toml").read_text())["name"], "rules-repo")
        self.git("-C", main, "remote", "add", "origin", "git@git.example.com:example-co/handbook.git")
        other = self.tmp / "worktrees" / "second"
        self.git("-C", main, "worktree", "add", "-q", other)
        code, data = self.init(other, "--force")
        self.assertEqual(tomllib.loads((other / "repository.toml").read_text())["name"], "handbook")
        self.assertIn("comes from the Git remote origin", " ".join(f["message"] for f in data["findings"]))
        third = self.tmp / "third"
        code, data = self.init(third, "--repository", "rules")
        self.assertEqual(tomllib.loads((third / "repository.toml").read_text())["name"], "rules")
        code, data = run_json(self, "init-repository", other, "--kind", "docs", "--visibility", "private")
        self.assertEqual(code, 0, data)

    def test_placeholder_licences(self):
        folder = self.tmp / "handbook"
        code, data = self.init(folder)
        text = (folder / "LICENSES/LicenseRef-Example-Co.txt").read_text()
        self.assertNotIn("spdx.org", text)
        self.assertIn("warning", [f["level"] for f in data["findings"] if f["where"] == "LICENSES/LicenseRef-Example-Co.txt"])
        (folder / "LICENSES/LicenseRef-Example-Co.txt").write_text("All rights reserved.\n")
        code, data = self.init(folder, "--force")
        self.assertEqual([f["level"] for f in data["findings"] if f["where"] == "LICENSES/LicenseRef-Example-Co.txt"],
                         ["note"])  # kept, and no warning about a placeholder
        self.assertIn("https://spdx.org/licenses/MIT.html", handbook.placeholder_licence("MIT"))

    def test_init_repository_follows_labels_and_scaffolds_of_the_release(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.write("locales/de.toml", 'agents_read = "Lies zuerst `.agents/handbook.md` und die Regel X-HW-1 '
                  '(Handbuch in `{folder}`)."\n')
        org.write("kit/x-agents/component.toml", 'id = "x-agents"\nkind = "template"\npack = "core"\n'
                  'description = "AGENTS.md of Example Co."\napplies_to = { kind = ["all"], visibility = ["all"] }\n'
                  'licence = "CC0-1.0"\ndelivery = "scaffold"\n\n[[targets]]\nsource = "AGENTS.md"\npath = "AGENTS.md"\n')
        org.write("kit/x-agents/AGENTS.md", "# AGENTS.md\n\nRead `.agents/handbook.md` first.\n")
        dist = org.root / "dist"
        code, _, err = run("build", org.profile, "--out", dist)
        self.assertEqual(code, 0, err)
        repo = self.tmp / "app"
        code, data = run_json(self, "init-repository", repo, "--kind", "code", "--visibility", "private",
                              "--source", dist)
        self.assertEqual(code, 0, data)
        self.assertFalse((repo / "AGENTS.md").exists())
        self.assertIn("left to the scaffold x-agents", " ".join(f["message"] for f in data["findings"]))
        org.write("kit/x-agents/component.toml", (org.profile / "kit/x-agents/component.toml").read_text()
                  .replace('kind = ["all"]', 'kind = ["data"]'))
        shutil.rmtree(dist)
        code, _, err = run("build", org.profile, "--out", dist)
        self.assertEqual(code, 0, err)
        other = self.tmp / "web"
        code, data = run_json(self, "init-repository", other, "--kind", "code", "--visibility", "private",
                              "--source", dist)
        self.assertIn("Lies zuerst `.agents/handbook.md` und die Regel X-HW-1 (Handbuch in `external/handbook/`).",
                      (other / "AGENTS.md").read_text())


if __name__ == "__main__":
    unittest.main()

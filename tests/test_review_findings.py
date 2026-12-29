"""Tests of the findings of the review of 2026-12-27: what the checks of the kit, the audit and build --check
missed, and the update service in repositories that steer live systems. Those of update are in
test_slimming.py."""

import base64
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

import test_handbook
import test_moves
from test_handbook import ROOT, Org, oc_release, run

BODY = base64.b64encode(b"".join(hashlib.sha256(bytes([n])).digest() for n in range(6))).decode()


def private_key(kind="OPENSSH ", body=BODY):
    """An invented private key; the header is put together here, so that no scanner takes this file for one."""
    lines = "\n".join(body[i:i + 70] for i in range(0, len(body), 70))
    return f"-----BEGIN {kind}PRIVATE KEY-----\n{lines}\n-----END {kind}PRIVATE KEY-----\n"


AGE_KEY = "# created: 2026-01-01T00:00:00Z\n# public key: age1example\n" + "AGE-SECRET-" + "KEY-1" + "Q" * 58 + "\n"


def tearDownModule():
    test_handbook.tearDownModule()  # every error the tests provoke carries a hint


def deny_rules():
    """The module of the check deny-rules."""
    spec = importlib.util.spec_from_file_location("deny_rules", ROOT / "kit/deny-rules/check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Case(unittest.TestCase):
    """A repository for the checks of the kit, run as the audit runs them."""

    setUp, write, check, release = (getattr(test_moves.ChecksTest, name) for name in ("setUp", "write", "check", "release"))

    def git(self, *args):
        subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def found(self, component, options=None):
        return [(f["level"], f["where"]) for f in self.check(component, options)]

    def pipe(self, rel):
        """A link in the repository to a pipe that nobody writes to."""
        pipe = Path(self.tmp.name) / "pipe"
        if not pipe.exists():
            os.mkfifo(pipe)
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to(pipe)
        return path


class SecretFilesTest(Case):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", self.repo], check=True)

    def test_private_keys_under_other_names(self):
        names = ["config/keys.txt", "deploy_key", "id_ed25519_deploy", "ssh_host_ed25519_key", "work.ppk"]
        for name in names[1:4]:
            self.write(name, private_key())
        self.write("config/keys.txt", AGE_KEY)
        self.write("work.ppk", "PuTTY-User-Key-File-3: ssh-ed25519\nPrivate-Lines: 1\nAAAA\n")
        self.assertEqual(self.found("no-secret-files"), [("error", name) for name in names])
        self.git("add", "-A")
        self.assertEqual(self.found("no-secret-files"), [("error", name) for name in names])

    def test_a_tracked_key_counts_as_the_index_holds_it(self):
        path = self.write("a.pem", private_key("RSA "))
        self.git("add", "a.pem")
        path.unlink()
        self.assertEqual(self.found("no-secret-files"), [("error", "a.pem")])
        path.write_text("-----BEGIN CERTIFICATE-----\n")
        self.assertEqual(self.found("no-secret-files"), [("error", "a.pem")])

    def test_a_key_that_git_encrypts_on_its_way_into_the_index_passes(self):
        self.git("config", "filter.vault.clean", "tr A-Za-z N-ZA-Mn-za-m")
        self.write(".gitattributes", "*.pem filter=vault\n")
        path = self.write("a.pem", private_key())
        self.git("add", "-A")
        self.assertEqual(self.found("no-secret-files"), [])
        self.write(".gitattributes", "")
        self.assertEqual(self.found("no-secret-files"), [("error", "a.pem")])
        path.unlink()

    def test_content_that_the_clone_lacks_does_not_pass(self):
        self.write("a.pem", private_key())
        self.write("b.txt", "text\n")
        self.git("add", "-A")
        sha = subprocess.run(["git", "-C", self.repo, "hash-object", "b.txt"], capture_output=True, text=True).stdout.strip()
        (self.repo / ".git/objects" / sha[:2] / sha[2:]).unlink()
        [lost, key] = self.check("no-secret-files")
        self.assertEqual((lost["level"], key["where"]), ("error", "a.pem"))
        self.assertIn("1 tracked file(s) could not be checked, because this clone lacks their content, such as b.txt",
                      lost["message"])

    def test_upper_case_and_long_files(self):
        for name in (".ENV", "A.PFX", "B.P12", "C.PEM"):
            self.write(name, private_key())
        self.write(".ENV.EXAMPLE", "TOKEN=\n")
        self.assertEqual(self.found("no-secret-files"), [("error", name) for name in (".ENV", "A.PFX", "B.P12", "C.PEM")])
        for name in ("Tests/a", "pkg/testing/b", "spec/c", "SPECS/d"):
            self.write(name, private_key())
        self.assertEqual([level for level, _ in self.found("no-secret-files")].count("note"), 4)
        for number in range(8):  # one took minutes when the pattern was tried from every line
            self.write(f"long/{number}", "-----BEGIN PRIVATE KEY-----" + "\n" * 65000)
        done = subprocess.run([sys.executable, "-I", "-B", ROOT / "kit/no-secret-files/check.py", self.repo],
                              capture_output=True, timeout=20)
        self.assertEqual(done.returncode, 1)

    def test_no_false_alarm(self):
        self.write("docs/keys.md", "# Keys\n\nA key starts like this:\n\n" + private_key())
        self.write("docs/header.txt", private_key(body="..."))
        self.write("docs/placeholder.txt", private_key(body="x" * 128))
        self.write("id_ed25519_deploy.pub", "ssh-ed25519 AAAA\n")
        self.write("id_mapping.py", '"""Maps IDs."""\n')
        self.write("ssh_host_ed25519_key", '{"data": "ENC[AES256_GCM,data:x]", "sops": {}}\n')  # encrypted with SOPS
        self.write("certs/key.p8", "")
        self.assertEqual(self.found("no-secret-files"), [])
        self.write("tests/fixtures/signer", private_key())  # made up for a test, as far as the check can tell
        self.assertEqual(self.found("no-secret-files"), [("note", "tests/fixtures/signer")])
        self.write("tests/fixtures/server.pem", private_key())  # its name says key, as before
        self.assertEqual(self.found("no-secret-files")[0], ("error", "tests/fixtures/server.pem"))

    def test_the_check_and_the_deny_rules_know_the_same_files(self):
        settings = json.loads((ROOT / "kit/claude-settings/settings.json").read_text())["permissions"]["deny"]
        patterns = [m[1] for m in (re.fullmatch(r"Read\(\*\*/(.+)\)", rule) for rule in settings) if m]
        for pattern in patterns:
            name = pattern.replace("*", "x")
            path = self.write(name, private_key())
            self.assertEqual(self.found("no-secret-files"), [("error", name)], pattern)
            path.unlink()
        text = (ROOT / "kit/no-secret-files/check.py").read_text()
        names = re.findall(r'"([^"]+)"', re.search(r"^PATTERNS = \((.*)\)$", text, re.M)[1])
        endings = re.search(r'^KEY_NAME = .*\\\.\((.*)\)"\)$', text, re.M)[1].split("|")
        self.assertGreater(len(names) + len(endings), 12)
        module = deny_rules()
        for name in [*names, *(f"*.{ending}" for ending in endings), "ssh_host_*_key"]:
            for tool in ("Read", "Edit"):
                self.assertTrue(any(module.covers(rule, f"{tool}(**/{name})") for rule in settings), name)


class DenyRulesTest(unittest.TestCase):
    def test_keys_in_the_home_folder_and_options_before_the_command(self):
        module = deny_rules()
        deny = json.loads((ROOT / "kit/claude-settings/settings.json").read_text())["permissions"]["deny"]

        def denied(rule):
            return any(module.covers(one, rule) for one in deny)

        for path in ("~/.ssh/id_ed25519", "~/.ssh/id_ed25519_sk", "~/.ssh/id_rsa_work", "~/.ssh/keys/id_rsa",
                     "~/.ssh/id_ed25519-work", "~/.ssh/deploy_key", "~/.ssh/server.pem",
                     "~/Library/Application Support/sops/age/keys.txt", "~/.config/sops/age/keys.txt"):
            self.assertTrue(denied(f"Read({path})") and denied(f"Edit({path})"), path)
        for path in ("~/.ssh/config", "~/.ssh/known_hosts", "~/.ssh/id_ed25519.pub", "~/.ssh/authorized_keys"):
            self.assertFalse(denied(f"Read({path})"), path)
        for command in ("sops -d x.yaml", "sops --input-type json -d x", "sops --config c.yaml decrypt x.yaml",
                        "sops --verbose exec-env x.yaml env", "sudo sops --verbose --decrypt x", "age -i key.txt -d x.age"):
            self.assertTrue(denied(f"Bash({command})"), command)
        for command in ('psql -c "select age - 1 from x" -d example', 'curl -H "Cache-Control: max age -1" -d x example.com',
                        "echo sops - then -d x"):
            self.assertFalse(denied(f"Bash({command})"), command)
        for command in ("sops encrypt x.yaml", "sops --config c.yaml updatekeys x.yaml", "age -r age1x -o x.age x",
                        "git commit -m 'docs: use sops to decrypt files'"):
            self.assertFalse(denied(f"Bash({command})"), command)
        self.assertLess(deny.index("Read(**/id_ed25519*)"), deny.index("Read(!**/*.pub)"))


class WorkflowTest(Case):
    GOOD = ("on:\n  pull_request:\npermissions:\n  contents: read\nconcurrency:\n  group: ci\njobs:\n  check:\n"
            "    timeout-minutes: 20\n    steps:\n      - run: scripts/check\n")

    def pins(self, text):
        self.write(".github/workflows/check.yml", text)
        return [(f["level"], f["message"].split(",")[0]) for f in self.check("workflow-pins")]

    def test_pull_request_target_is_an_error(self):
        self.assertEqual(self.pins(self.GOOD), [])
        for trigger in ("on: pull_request_target\n", "on: [push, pull_request_target]\n", "'on': { pull_request_target: {} }\n",
                        "on:\n- pull_request_target\n", "on:\n  # why\n  push:\n\n  pull_request_target:\n    types: [opened]\n"):
            self.assertEqual(self.pins(self.GOOD.replace("on:\n  pull_request:\n", trigger)),
                             [("error", "runs on pull_request_target")], trigger)
        self.assertEqual(self.pins(self.GOOD.replace("scripts/check", "echo pull_request_target")
                                   .replace("  pull_request:", "  pull_request: # no pull_request_target")), [])

    def test_all_rights_images_and_own_actions(self):
        self.assertEqual(self.pins(self.GOOD.replace("permissions:\n  contents: read", "permissions: write-all")),
                         [("error", "gives its token every right (write-all)")])
        step = self.GOOD.replace("- run: scripts/check", "- {}: {}")
        self.assertEqual(self.pins(step.format("uses ", "example-co/setup@v4")),
                         [("error", "uses example-co/setup@v4")])
        self.assertEqual(self.pins(step.format("uses", "docker://alpine:latest")),
                         [("error", "uses docker://alpine:latest")])
        self.assertEqual(self.pins(step.format("uses", "docker://alpine:3.22@sha256:" + "a" * 64)), [])
        self.pins(self.GOOD)
        self.write(".github/actions/setup/action.yml", "runs:\n  using: composite\n  steps:\n"
                   "    - uses: example-co/setup@v4\n")
        self.assertEqual(self.found("workflow-pins"), [("error", ".github/actions/setup/action.yml:4")])

    def gate(self, trigger):
        self.write("renovate.json", "{}")
        self.write(".github/workflows/check.yml", self.GOOD.replace("on:\n  pull_request:\n", trigger))
        return [(f["level"], f["aspect"]) for f in self.check("update-gate")]

    def test_pull_request_target_is_no_gate(self):
        self.assertEqual(self.gate("on: pull_request\n"), [])
        self.assertEqual(self.gate("on: pull_request_target\n"), [("error", "safety"), ("warning", "gate")])
        self.assertEqual(self.gate("on: [pull_request, pull_request_target]\n"), [("error", "safety")])

    def test_a_trigger_that_updates_do_not_pull_is_no_gate(self):
        missing = [("warning", "gate")]
        self.assertEqual(self.gate("on: { pull_request: { types: [labeled] } }\n"), missing)
        self.assertEqual(self.gate('on: { pull_request: { branches: ["release/**"] } }\n'), missing)
        self.assertEqual(self.gate("on: { pull_request: { branches-ignore: [main] } }\n"), missing)
        for other in ("release/1.2", "v*", "1.x", "v[0-9]+.*", "hotfix/**"):
            self.assertEqual(self.gate(f'on: {{ pull_request: {{ branches: ["{other}"] }} }}\n'), missing, other)
        self.assertEqual(self.gate("on: { pull_request: { types: [opened] } }\n"), [("error", "gate")])
        for trigger in ("types: [opened, synchronize, reopened]", "branches: [main]", 'branches: ["**"]',
                        "branches: [develop]", 'branches-ignore: ["release/**"]'):
            self.assertEqual(self.gate(f"on: {{ pull_request: {{ {trigger} }} }}\n"), [], trigger)

    def test_a_main_branch_with_another_name_is_checked(self):
        good = self.GOOD
        self.GOOD = good.replace("contents: read", "contents: write").replace("scripts/check", "echo ${{ secrets.TOKEN }}")
        defects = [("error", "safety"), ("error", "safety"), ("error", "gate")]
        for trigger in ("branches: [production]", 'branches: ["prod*"]', 'branches: ["release/**", stable]',
                        "branches-ignore: [main]", "branches-ignore: [main, master]"):
            found = self.gate(f"on: {{ pull_request: {{ {trigger} }} }}\n")
            self.assertEqual([item for item in found if item[0] == "error"], defects, trigger)
        release = 'on: { pull_request: { branches: ["release/**"] } }\n'
        self.assertEqual(self.gate(release), [("warning", "gate")])
        self.write(".git/refs/remotes/origin/HEAD", "ref: refs/remotes/origin/release/current\n")
        self.assertEqual(self.gate(release), defects)
        self.GOOD = good
        self.assertEqual(self.gate("on: { pull_request: { branches: [production] } }\n"), [])

    def test_text_is_no_trigger_and_no_key(self):
        text = ("on:\n  push:\n  workflow_dispatch:\n    inputs:\n      why:\n        description: >\n"
                "          pull_request_target: no\n        default: pull_request_target\n")
        block = "- run: |\n          permissions: write-all\n          uses: example-co/setup@v4\n\n          x"
        good = self.GOOD.replace("on:\n  pull_request:\n", text).replace("- run: scripts/check", block)
        self.assertEqual(self.pins(good), [])
        self.assertEqual(self.pins(good.replace(text, 'on: { push: { branches: [pull_request_target] }, '
                                                      'workflow_dispatch: { inputs: { a: { default: "pull_request_target" } } } }\n')), [])
        self.assertEqual(self.pins(good + "      - uses: example-co/setup@v5\n"),
                         [("error", "uses example-co/setup@v5")])  # after the text of the block

    def test_other_ways_to_write_a_key(self):
        for trigger in ("on: [\n  push,\n  pull_request_target\n]\n", "on: &t\n  pull_request_target:\n",
                        "on: &t pull_request_target\n", "on:\n  'pull_request_target':\n"):
            self.assertEqual(self.pins(self.GOOD.replace("on:\n  pull_request:\n", trigger)),
                             [("error", "runs on pull_request_target")], trigger)
        self.write(".github/workflows/check.yml", "\ufeff" + self.GOOD.replace("pull_request:", "pull_request_target:"))
        self.assertEqual(self.found("workflow-pins"), [("error", ".github/workflows/check.yml:2")])
        for rights in ("permissions:\n  write-all", "permissions: &p write-all", '"permissions": "write-all"'):
            self.assertEqual(self.pins(self.GOOD.replace("permissions:\n  contents: read", rights)),
                             [("error", "gives its token every right (write-all)")], rights)
        for step in ('- "uses": example-co/setup@v4', "- uses:\n          example-co/setup@v4", "- uses: &s example-co/setup@v4"):
            self.assertEqual(self.pins(self.GOOD.replace("- run: scripts/check", step)),
                             [("error", "uses example-co/setup@v4")], step)
        self.assertEqual(self.pins(self.GOOD.replace("- run: scripts/check", "- uses:\n          actions/checkout@" + "a" * 40)),
                         [("warning", "checks out with persist-credentials left on")])

    @unittest.skipUnless(os.name == "posix", "symbolic links")
    def test_a_linked_folder_of_actions_is_not_read(self):
        outside = Path(self.tmp.name) / "outside/setup"
        outside.mkdir(parents=True)
        (outside / "action.yml").write_text("runs:\n  steps:\n    - uses: example-co/setup@v4\n")
        self.pins(self.GOOD)
        actions = self.repo / ".github/actions"
        actions.symlink_to(outside.parent)
        self.assertEqual(self.found("workflow-pins"), [("warning", ".github/actions")])
        actions.unlink()
        actions.mkdir()
        (actions / "setup").symlink_to(outside)
        self.assertEqual(self.found("workflow-pins"), [("warning", ".github/actions/setup")])

    def test_data_nested_too_deeply(self):
        deep = "[" * 100000
        self.write("external/handbook/manifest.json", '{"name": "example-co/handbook", "version": "1.0.0"}')
        self.write("renovate.json", deep)
        self.write("repository.toml", f"x = {deep}")
        self.write("package.json", deep)
        self.write(".claude/settings.json", deep)
        for component in ("renovate-pin", "deny-rules", "update-gate"):
            self.assertEqual([level for level, _ in self.found(component)], ["warning"], component)

    def test_every_place_of_the_renovate_configuration(self):
        for name in (".github/renovate.json", "renovate.json5", ".renovaterc"):
            path = self.write(name, "{}")
            self.assertEqual(self.found("update-gate"), [("warning", ".github/workflows")], name)
            path.unlink()
        self.write("package.json", "{}")
        self.assertEqual(self.found("update-gate"), [])
        self.write("package.json", '{"renovate": {}}')
        self.assertEqual(self.found("update-gate"), [("warning", ".github/workflows")])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs named pipes")
    def test_checks_read_no_pipe(self):
        for name in ("flake.nix", "renovate.json", "repository.toml", ".claude/settings.json", "vendir.yml", "a.pem",
                     ".github/workflows/check.yml", ".github/actions/x/action.yml"):
            self.pipe(name)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.write("external/handbook/manifest.json", '{"name": "example-co/handbook", "version": "1.0.0"}')
        for component in ("workflow-pins", "update-gate", "renovate-pin", "deny-rules", "hooks-path", "no-secret-files",
                          "external-releases"):
            done = subprocess.run([sys.executable, "-I", "-B", ROOT / "kit" / component / "check.py", self.repo],
                                  capture_output=True, text=True, timeout=30)
            self.assertIn(done.returncode, (0, 1), component + done.stderr)


class HookTest(Case):
    def test_git_writes_reapply_itself(self):
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        message = self.write("MSG", 'Reapply "feat: add the export"\n\nThis reverts commit 1.\n')
        done = subprocess.run(["sh", ROOT / "kit/git-hooks/commit-msg", message], cwd=self.repo, capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr)


class LostManifestTest(Case):
    VENDIR = ("directories:\n  - path: external\n    contents:\n      - path: brand\n        git:\n"
              "          url: https://git.example.com/example-co/brand.git\n          ref: {ref}\n{more}")
    PART = "        includePaths:\n          - {}\n        newRootPath: {}\n"

    def lost(self, ref="v1.0.0", more=""):
        self.write("vendir.yml", self.VENDIR.format(ref=ref, more=more))
        return self.found("external-releases")

    def test_a_release_without_its_manifest(self):
        self.write("external/brand/logo/a.svg", "<svg/>\n")
        self.assertEqual(self.found("external-releases"), [])  # any folder
        self.assertEqual(self.lost(), [("warning", "external/brand/")])
        self.assertEqual(self.lost("main"), [])  # no release tag
        self.assertEqual(self.lost(more=self.PART.format("dist/**/*", "dist")), [("warning", "external/brand/")])
        self.assertEqual(self.lost(more=self.PART.format("dist/logo/**", "dist")), [("note", "external/brand/")])
        self.assertEqual(self.lost(more=self.PART.format("src/**/*", "src")), [("note", "external/brand/")])
        # A source that makes no such releases, said in vendir.yml.
        self.assertEqual(self.lost(more="        excludePaths:\n          - manifest.json\n"), [("note", "external/brand/")])

    def test_a_folder_of_vendir_yml_that_is_missing(self):
        self.assertEqual(self.lost("main"), [("warning", "external/brand/")])
        self.assertIn("is named in vendir.yml, but missing", self.check("external-releases")[0]["message"])

    def test_sha256sums_tell_that_a_manifest_was_there(self):
        dist = self.release("external/brand", {"logo/a.svg": "<svg/>\n"})
        oc_release.write_sha256sums(dist)
        self.assertEqual(self.found("external-releases"), [])
        (dist / "manifest.json").unlink()
        self.assertEqual(self.found("external-releases"), [("error", "external/brand/")])


class RenovateTest(unittest.TestCase):
    """The configuration of the update service with the pack reference, from build to audit."""

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "agents", "software", "reference"]')

    def repository(self, name, text, base="external/handbook"):
        """A repository of the organisation with the handbook and its kit."""
        repo = self.org.repos / name
        repo.mkdir(exist_ok=True)
        (repo / "repository.toml").write_text(f'name = "{name}"\n{text}')
        code, _, err = run("build", self.org.profile, "--out", repo / base)
        self.assertEqual(code, 0, err)
        code, out, _ = run("apply", repo)
        self.assertEqual(code, 0, out)
        return repo

    def audit(self, repo):
        """The messages of the audit about the configuration of the update service."""
        _, out, _ = run("audit", self.org.profile, repo, "--today", "2026-02-15", "--json")
        return [f for f in json.loads(out)["findings"] if f["where"].endswith("renovate.json") and f["level"] != "note"]

    def test_one_repository_extends_the_preset_where_it_is_built(self):
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nhandbook_dir = "dist/handbook/"')
        repo = self.repository("studio", 'kind = ["code", "docs"]\nvisibility = "private"\n', "dist/handbook")
        path = repo / "renovate.json"
        [preset] = json.loads(path.read_text())["extends"]
        inner = preset.partition("//")[2].partition("#")[0]
        self.assertTrue((repo / f"{inner}.json").is_file(), preset)
        self.assertEqual(self.audit(repo), [])
        path.write_text(path.read_text().replace("//dist/handbook/", "//dist/"))
        [finding] = self.audit(repo)
        self.assertIn("its release lies in dist/handbook/", finding["message"])
        self.assertIn(preset, finding["hint"])

    def test_live_systems_get_no_automatic_merging(self):
        kinds = 'kind = [{}]\nvisibility = "{}"\n'
        plain = json.loads((self.repository("app", kinds.format('"code"', "private")) / "renovate.json").read_text())
        self.assertNotIn("packageRules", plain)
        self.assertNotIn("lockFileMaintenance", plain)
        for visibility in ("private", "public"):
            repo = self.repository(f"hosts-{visibility}", kinds.format('"infra", "code"', visibility))
            config = json.loads((repo / "renovate.json").read_text())
            [rule] = config["packageRules"]
            self.assertEqual((rule["matchPackageNames"], rule["automerge"]), (["*"], False))
            self.assertEqual(config["lockFileMaintenance"]["schedule"], ["* 0-3 * * 1"])
            self.assertEqual("fetchChangeLogs" in config, visibility == "public")
            self.assertEqual(self.audit(repo), [])
        repo = self.org.repos / "hosts-private"
        settings, hosts = (json.loads((self.org.repos / name / ".claude/settings.json").read_text())["permissions"]
                           for name in ("app", "hosts-private"))
        self.assertEqual(hosts, {**settings, "ask": ["Bash(ssh *)", "Bash(scp *)", "Bash(rsync *)"]})
        later = {"matchPackageNames": ["example"], "automerge": True}
        for wrong in (plain, {**plain, "automerge": False}, {**config, "packageRules": [rule, later]},
                      {**config, "packageRules": [{**rule, "matchManagers": ["npm"]}]}):
            (repo / "renovate.json").write_text(json.dumps(wrong))
            [finding] = self.audit(repo)
            self.assertIn("lets updates merge themselves", finding["message"])
            self.assertIn("DEP-2", finding["message"])
        with open(repo / "repository.toml", "a", encoding="utf-8") as handle:
            handle.write('\n[[explanation]]\nrule = "DEP-2"\nreason = "Nothing here runs yet; it changes with the '
                         'first host."\nchecks = ["renovate-pin"]\n')
        self.assertEqual(self.audit(repo), [])

    def test_a_target_for_a_kind_beside_one_for_all(self):
        def check(*scopes):
            component = self.org.profile / "kit/x-preset"
            component.mkdir(parents=True, exist_ok=True)
            (component / "preset.json").write_text("{}\n")
            (component / "component.toml").write_text(
                'id = "x-preset"\nkind = "config"\npack = "reference"\ndescription = "A preset."\nlicence = "CC0-1.0"\n'
                'applies_to = { kind = ["all"], visibility = ["all"] }\ndelivery = "scaffold"\n'
                + "".join(f'\n[[targets]]\nsource = "preset.json"\npath = "x.json"\n{scope}' for scope in scopes))
            return run("check", self.org.profile)

        infra = 'kind = ["infra"]\n'
        self.assertEqual(check("", infra)[0], 0)
        # A repository may be of both kinds, so two such targets would compete.
        code, out, _ = check(infra, 'kind = ["data"]\n')
        self.assertEqual(code, 1)
        self.assertIn("target x.json is also a target of x-preset", out)

    def test_the_place_of_the_configuration(self):
        repo = self.repository("app", 'kind = ["code"]\nvisibility = "private"\n')
        (repo / ".github").mkdir(exist_ok=True)
        moved = repo / ".github/renovate.json"
        (repo / "renovate.json").rename(moved)
        self.assertEqual(self.audit(repo), [])
        moved.write_text("{ // a comment\n}\n")
        [finding] = self.audit(repo)
        self.assertIn("is no plain JSON", finding["message"])

    def decide(self, rules, **update):
        """What the package rules of the preset say about an update, for the matchers they use."""
        dates = {"$not($exists(releaseTimestamp))": lambda: "releaseTimestamp" not in update,
                 "$exists(currentVersionTimestamp)": lambda: "currentVersionTimestamp" in update}
        result = {}
        for rule in rules:
            matches = {
                "matchPackageNames": lambda names: "*" in names or update["package"] in names,
                "matchUpdateTypes": lambda types: update["type"] in types,
                "matchDatasources": lambda sources: update["source"] in sources,
                "matchManagers": lambda managers: update.get("manager") in managers,
                "matchJsonata": lambda expressions: any(dates[e]() for e in expressions),
            }
            if all(matches[key](value) for key, value in rule.items() if key.startswith("match")):
                result.update(rule)
        return result["automerge"], result.get("minimumReleaseAge"), result.get("groupSlug")

    def test_only_a_release_with_a_known_age_merges_itself(self):
        """The decisions agree with a lookup of Renovate 44.79.2 on an invented repository (2026-12-28)."""
        repo = self.repository("app", 'kind = ["code"]\nvisibility = "private"\n')
        preset = json.loads((repo / "external/handbook/kit/renovate-preset/default.json").read_text())
        rules, date = preset["packageRules"], "2026-12-01T00:00:00Z"
        self.assertEqual(rules[0]["minimumReleaseAgeBehaviour"], "timestamp-optional")  # nothing is held for ever
        action = {"package": "actions/checkout", "source": "github-tags"}
        image = {"package": "ghcr.io/example-co/app", "source": "docker"}
        routine, by_hand = (True, "3 days", "non-major"), (False, "3 days", "no-release-date")
        for expected, update in (
                (routine, {**action, "type": "minor", "releaseTimestamp": date}),
                (by_hand, {**action, "type": "digest", "currentVersionTimestamp": date}),  # a moved tag
                ((True, None, "non-major"), {**action, "type": "pinDigest"}),
                (by_hand, {**image, "type": "patch"}),
                (by_hand, {**image, "type": "digest"}),
                (routine, {"package": "alpine", "source": "docker", "type": "digest", "currentVersionTimestamp": date}),
                (routine, {"package": "vite", "source": "npm", "type": "patch", "releaseTimestamp": date}),
                ((False, None, "own-releases"), {"package": "example-co/handbook", "source": "git-refs", "type": "minor",
                                                 "manager": "vendir"})):
            self.assertEqual(self.decide(rules, **update), expected, update)
        self.assertFalse(self.decide(rules, package="vite", source="npm", type="major", releaseTimestamp=date)[0])
        self.assertIsNone(preset["vulnerabilityAlerts"]["minimumReleaseAge"])  # security fixes never wait


class ToolTest(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)
        self.repo = self.org.repos / "website"

    def test_a_manifest_that_is_no_text_does_not_stop_the_audit(self):
        code, _, err = run("build", self.org.profile, "--out", self.repo / "external/handbook")
        self.assertEqual(code, 0, err)
        (self.repo / "external/handbook/manifest.json").write_bytes(b'{"name": "\xff"}')
        code, out, _ = run("audit", self.org.profile, self.repo, self.org.repos / "deploy-bot", "--today", "2026-02-15",
                           "--json")
        self.assertEqual(code, 1)
        self.assertTrue(any("no readable manifest.json" in f["message"] for f in json.loads(out)["findings"]))

    def test_files_nested_too_deeply_do_not_stop_the_audit(self):
        code, _, err = run("build", self.org.profile, "--out", self.repo / "external/handbook")
        self.assertEqual(code, 0, err)
        for depth in (150, 3000, 100000):  # parsed, but too deep for a later step; and too deep to parse
            deep = "[" * depth + "]" * depth
            (self.repo / "external/handbook/manifest.json").write_text(f'{{"files": {{}}, "x": {deep}}}')
            (self.repo / "REUSE.toml").write_text(f"x = {deep}\n")
            (self.repo / "vendir.yml").write_text(f"directories: {deep}\n")
            for declaration in ('name = "website"\nkind = ["code"]\nvisibility = "public"\n', f"x = {deep}\n"):
                (self.repo / "repository.toml").write_text(declaration)
                code, out, _ = run("audit", self.org.profile, self.repo, "--today", "2026-02-15", "--json")
                self.assertEqual(code, 1, (depth, declaration[:20], out[-900:]))
                self.assertTrue(json.loads(out)["findings"])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs named pipes")
    def test_the_audit_reads_no_pipe(self):
        pipe = self.org.root / "pipe"
        os.mkfifo(pipe)
        code, _, err = run("build", self.org.profile, "--out", self.repo / "external/handbook")
        self.assertEqual(code, 0, err)
        (self.repo / "LICENSES").mkdir(exist_ok=True)
        manifest = self.repo / "external/handbook/manifest.json"
        manifest.unlink()
        manifest.symlink_to(pipe)
        (self.repo / "vendir.yml").write_text(
            "directories:\n  - path: external\n    contents:\n      - path: handbook\n        git:\n"
            "          url: https://git.example.com/example-co/handbook.git\n          ref: v1.0.0\n")
        command = [sys.executable, "-B", ROOT / "tools/handbook.py", "audit", self.org.profile, self.repo, "--today",
                   "2026-02-15", "--json"]
        done = subprocess.run(command, capture_output=True, text=True, timeout=60)
        self.assertIn("findings", json.loads(done.stdout))
        for name in ("vendir.yml", "REUSE.toml", "LICENSES/X.txt"):
            (self.repo / name).unlink(missing_ok=True)
            (self.repo / name).symlink_to(pipe)
        done = subprocess.run(command, capture_output=True, text=True, timeout=60)
        self.assertIn("findings", json.loads(done.stdout))
        (self.repo / "repository.toml").unlink()
        (self.repo / "repository.toml").symlink_to(pipe)
        done = subprocess.run(command, capture_output=True, text=True, timeout=60)
        self.assertIn("findings", json.loads(done.stdout))

    @unittest.skipUnless(os.name == "posix", "executable bits and symbolic links")
    def test_build_check_sees_a_lost_executable_bit_and_a_link(self):
        dist = self.org.profile / "dist"
        self.assertEqual(run("build", self.org.profile)[0], 0)
        self.assertEqual(run("build", self.org.profile, "--check")[0], 0)
        tool = dist / "tools/handbook.py"
        tool.chmod(0o644)
        code, _, err = run("build", self.org.profile, "--check")
        self.assertEqual(code, 1)
        self.assertIn("tools/handbook.py", err)
        tool.chmod(0o755)
        outside = self.org.root / "rules.json"
        (dist / "rules.json").rename(outside)
        (dist / "rules.json").symlink_to(outside)
        code, _, err = run("build", self.org.profile, "--check")
        self.assertEqual(code, 1)
        self.assertIn("rules.json", err)


if __name__ == "__main__":
    unittest.main()

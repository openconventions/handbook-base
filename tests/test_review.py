"""What the independent review of 0.7.0 found: silent losses, false hints and crashes on files that are not UTF-8."""

import re
import subprocess
import sys
import unittest

from test_handbook import Org, run, run_json
from handbook_tool import update as UPDATE  # noqa: E402 - test_handbook puts tools/ on the path


class Case(unittest.TestCase):
    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def check(self):
        code, out, _ = run("check", self.org.profile)
        return code, out


class LossTest(Case):
    def test_a_parameter_of_a_pack_that_is_not_adopted_is_named(self):
        self.org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "software"]')
        self.org.edit("exceptions.toml", r'^rule = "AGT-4"\nrevision = 6$', 'rule = "DOC-5"')
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("warning: handbook.toml: params.git_autonomy has no effect: it belongs to AGT-4, a rule of the "
                      "pack agents", out)

    def test_rules_that_moved_into_another_pack_are_named(self):
        before = [{"id": "AGT-4", "origin": "catalogue"}, {"id": "DOC-1", "origin": "catalogue"},
                  {"id": "X-HW-1", "origin": "own"}]
        [finding] = UPDATE.gone_rules(self.org.root / "base", before, [{"id": "DOC-1"}])
        self.assertEqual(finding.level, "warning")
        self.assertIn("the handbook loses AGT-4: they are now in the pack agents", finding.message)

    def test_an_unknown_parameter_in_a_page_is_named(self):
        self.org.write("pages/tools.md", "# Tools\n\nSee {{organisation_name}} and `${{ github.ref }}`.\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("warning: pages/tools.md: no parameter is named organisation_name", out)


class EncodingTest(Case):
    def test_a_file_in_another_encoding_is_a_finding(self):
        for rel in ("CHANGELOG.md", "VERSION", "locales/de.toml"):
            with self.subTest(rel):
                org = Org()
                self.addCleanup(org.cleanup)
                org.path(rel).write_bytes('changelog = "Änderungen"\n'.encode("cp1252"))
                code, out, err = run("check", org.profile)
                self.assertEqual(code, 1, out + err)
                self.assertIn(rel.rsplit("/", 1)[-1], out)
                self.assertNotIn("Traceback", err)


class RepositoryTest(Case):
    def setUp(self):
        super().setUp()
        self.repo = self.org.repos / "website"  # declared as public
        self.assertEqual(run("build", self.org.profile, "--out", self.repo / "external/handbook")[0], 0)

    def test_a_link_of_an_earlier_release_becomes_a_copy(self):
        config = self.repo / ".editorconfig"
        config.symlink_to("external/handbook/kit/editorconfig/editorconfig")
        self.assertIn("would copy: .editorconfig", run("apply", self.repo, "--check")[1])
        self.assertTrue(config.is_symlink())
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        self.assertFalse(config.is_symlink())
        self.assertIn("root = true", config.read_text())

    def test_a_link_of_a_component_that_does_not_apply_becomes_a_copy(self):
        declaration = self.repo / "repository.toml"
        declaration.write_text(re.sub(r"(?m)^kind = .*$", 'kind = ["docs"]', declaration.read_text()))
        config = self.repo / ".editorconfig"
        config.symlink_to("external/handbook/kit/editorconfig/editorconfig")
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        self.assertIn("skipped: editorconfig", out)
        self.assertFalse(config.is_symlink())
        self.assertIn("root = true", config.read_text())

    def test_apply_removes_only_dead_links_into_the_handbook(self):
        skills = self.repo / ".agents/skills"
        (skills / "old").mkdir(parents=True)
        dead, foreign = skills / "old/SKILL.md", self.repo / "foreign.md"
        dead.symlink_to("../../../external/handbook/skills/old/SKILL.md")
        foreign.symlink_to("elsewhere/gone.md")
        worktree = self.repo / ".claude/worktrees/other"
        worktree.mkdir(parents=True)
        (worktree / ".git").write_text("gitdir: elsewhere\n")
        (worktree / "gone.md").symlink_to("../../../external/handbook/gone.md")
        (self.org.root / "outside/deep").mkdir(parents=True)
        (self.repo / "out").symlink_to(self.org.root / "outside/deep")
        through = self.repo / "through.md"  # reads like the handbook, but leads elsewhere through the folder link
        through.symlink_to("out/../external/handbook/gone.md")
        self.assertIn("would remove: .agents/skills/old/SKILL.md", run("apply", self.repo, "--check")[1])
        self.assertTrue(dead.is_symlink())
        code, out, _ = run("apply", self.repo)
        self.assertEqual(code, 0, out)
        self.assertIn("removed: .agents/skills/old/SKILL.md", out)
        self.assertFalse(dead.parent.exists())
        for link in (foreign, through, worktree / "gone.md"):
            self.assertTrue(link.is_symlink(), link)

    def test_the_secret_check_passes_a_copy_without_git(self):
        check = self.repo / "external/handbook/kit/no-secret-files/check.py"
        # A repository above the temporary folder counts too, as it does for Git itself; an empty .git is none.
        outside = 2 if any((folder / ".git/HEAD").exists() for folder in self.repo.resolve().parents) else 0
        for git_folder, code in ((False, outside), (True, 2)):
            if git_folder:
                (self.repo / ".git").mkdir(exist_ok=True)
                (self.repo / ".git/HEAD").write_text("ref: refs/heads/main\n")
            for part in (self.repo, self.repo / "external"):
                done = subprocess.run([sys.executable, "-I", check, part], capture_output=True, text=True,
                                      env={"PATH": ""})
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)

    def test_a_private_handbook_in_a_public_repository_is_a_warning(self):
        code, data = run_json(self, "audit", self.org.profile, self.repo, "--today", "2026-02-15")
        found = [f for f in data["findings"] if "everyone can read it" in f["message"] or "jeder lesen" in f["message"]]
        self.assertEqual([f["level"] for f in found], ["warning"], data["findings"])
        self.org.edit("repository.toml", r'^visibility = .*$', 'visibility = "public"')
        code, data = run_json(self, "audit", self.org.profile, self.repo, "--today", "2026-02-15")
        self.assertFalse([f for f in data["findings"] if "jeder lesen" in f["message"]])


class CoreWithoutAgentsTest(unittest.TestCase):
    def test_a_handbook_for_people_still_links_its_core(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core"]')
        org.edit("handbook.toml", r"^git_autonomy = .*\n", "")
        org.path("amend/DEP-1.de.md").unlink()
        org.path("exceptions.toml").unlink()
        repo = org.repos / "website"
        code, out, err = run("build", org.profile, "--out", repo / "external/handbook")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(run("apply", repo)[0], 0)
        self.assertTrue((repo / ".agents/handbook.md").read_text())


if __name__ == "__main__":
    unittest.main()

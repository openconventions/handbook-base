"""Pages and the legend of the catalogue, built-in parameters, and defaults that follow from a parameter."""

import json
import re
import unittest

import test_handbook
from test_handbook import Org, run


def tearDownModule():
    test_handbook.tearDownModule()  # every error the tests provoke carries a hint


class CataloguePagesTest(unittest.TestCase):
    PAGE = '+++\npack = "{pack}"\n{param}+++\n\n# {title}\n\nAsk {{{{organisation}}}} at {{{{repositories}}}}/website.\n'

    def setUp(self):
        self.org = Org()
        self.addCleanup(self.org.cleanup)

    def page(self, name, pack="core", param="", title="Welcome"):
        self.org.write(f"base/catalog/pages/{name}.md", self.PAGE.format(pack=pack, param=param, title=title))

    def build(self):
        dist = self.org.root / "dist"
        code, out, err = run("build", self.org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        return dist

    def test_a_page_comes_with_its_pack_in_the_language_of_the_handbook(self):
        self.page("welcome.en")
        self.page("welcome.de", title="Willkommen")
        self.page("english-only.en")
        self.page("no-pack.en", pack="ui")
        dist = self.build()
        for folder in ("agents", "docs"):
            text = (dist / folder / "welcome.md").read_text()
            self.assertIn("# Willkommen", text)
            self.assertIn("Ask Example Co at https://git.example.com/example-co/website.", text)
        self.assertTrue((dist / "docs/english-only.md").is_file())
        self.assertFalse((dist / "docs/no-pack.md").exists())
        self.assertIn("[Willkommen](welcome.md)", (dist / "docs/handbook.md").read_text())

    def test_a_page_may_need_a_value_of_a_parameter(self):
        self.page("legend.en", param='param = { emoji_style = "guided" }\n')
        dist = self.build()
        self.assertFalse((dist / "docs/legend.md").exists())
        self.org.edit("handbook.toml", r"^\[params\]$", '[params]\nemoji_style = "guided"')
        self.assertEqual(run("build", self.org.profile, "--out", dist)[0], 0)
        self.assertTrue((dist / "docs/legend.md").is_file())

    def test_a_page_of_the_organisation_replaces_it(self):
        self.page("welcome.en")
        self.org.write("pages/welcome.md", "# Our welcome\n\nWritten by {{organisation}}.\n")
        text = (self.build() / "docs/welcome.md").read_text()
        self.assertIn("# Our welcome", text)
        self.assertIn("Written by Example Co.", text)
        self.assertNotIn("/website", text)

    def test_a_broken_page_is_an_error(self):
        self.org.write("base/catalog/pages/welcome.en.md", "# No front matter\n")
        code, out, _ = run("check", self.org.profile)
        self.assertEqual(code, 1, out)
        self.assertIn("catalog/pages/welcome.en.md", out)


class LegendTest(unittest.TestCase):
    def test_the_legend_of_the_catalogue_is_the_default(self):
        org = Org()
        self.addCleanup(org.cleanup)
        path = org.path("base/catalog/catalog.toml")
        text = re.sub(r"\n\[legend\]\n.*?(?=\n\[|\n# Areas)", "", path.read_text(), flags=re.S)
        path.write_text(text + '\n[legend]\nMUST = "❗"\nSHOULD = "👍"\nsecurity = "🔒"\nnowhere = "🧊"\n')
        org.edit("handbook.toml", r"^\[params\]$", '[settings.docs]\nemoji = { security = "🛡️" }\n\n[params]\nemoji_style = "guided"')
        dist = org.root / "dist"
        code, out, err = run("build", org.profile, "--out", dist)
        self.assertEqual(code, 0, err + out)
        self.assertTrue((dist / "docs/security.md").read_text().split("\n# ", 1)[1].startswith("🛡️ "))
        overview = (dist / "docs/handbook.md").read_text()
        self.assertIn("❗", overview)
        self.assertNotIn("🧊", overview)  # a place this handbook does not have
        self.assertNotIn("❗", (dist / "agents/security.md").read_text())


class DefaultWhenTest(unittest.TestCase):
    def test_the_triggers_follow_from_ci_runs(self):
        org = Org()
        self.addCleanup(org.cleanup)
        org.edit("handbook.toml", r"^packs = .*$", 'packs = ["core", "agents", "software", "release", "reference"]')
        dist = org.root / "dist"
        for value, trigger in (("every-change", "pull_request: {}"), ("releases-and-updates", 'branches: ["renovate/**"]')):
            org.edit("handbook.toml", r"^\[params\]$(\nci_runs = .*$)?", f'[params]\nci_runs = "{value}"')
            code, out, err = run("build", org.profile, "--out", dist)
            self.assertEqual(code, 0, err + out)
            workflow = next((dist / "kit/check-workflow").glob("*.yml")).read_text()
            self.assertIn(trigger, workflow.split("\npermissions:")[0])
        kit = json.loads((dist / "kit.json").read_text())
        self.assertIn("check-workflow", [c["id"] for c in kit["components"]])


if __name__ == "__main__":
    unittest.main()

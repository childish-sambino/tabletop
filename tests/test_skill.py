import re
import unittest

from tabletop import ROOT

SKILL = ROOT / "skills" / "tabletop"


class SkillTests(unittest.TestCase):
    def test_frontmatter_and_pointers(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
        self.assertTrue(m, "frontmatter needs name and description")
        self.assertEqual(m.group(1), "tabletop")
        for doc in ("design.md", "engine.md", "balance.md", "playtest.md", "content.md", "print.md"):
            self.assertTrue((SKILL / doc).exists(), doc)
            self.assertIn(doc, text)
        for tpl in re.findall(r"`templates/([\w.-]+)`", text):
            self.assertTrue((SKILL / "templates" / tpl).exists(), tpl)
        self.assertLessEqual(len(text.splitlines()), 120)


if __name__ == "__main__":
    unittest.main()

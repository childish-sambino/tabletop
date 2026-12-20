import tempfile
import unittest
from pathlib import Path

from tabletop.core import html_to_markdown, load_js_data, new_rng, roll, shuffle, strip_html


class CoreTests(unittest.TestCase):
    def test_forced_rolls_come_first_then_the_seed_decides(self):
        s = {"rng": new_rng(5)}
        s["rng"]["forced"] = [6, 1]
        self.assertEqual([roll(s), roll(s)], [6, 1])
        a = [roll(s) for _ in range(20)]
        s2 = {"rng": new_rng(5)}
        self.assertEqual([roll(s2) for _ in range(20)], a)

    def test_shuffle_replays_from_the_seed(self):
        s, t = {"rng": new_rng(9)}, {"rng": new_rng(9)}
        self.assertEqual(shuffle(s, list(range(10))), shuffle(t, list(range(10))))

    def test_load_js_data_needs_the_wrapper(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "cards.js"
            p.write_text('window.CARDS = {"a": [1, 2]};\n')
            self.assertEqual(load_js_data(p), {"a": [1, 2]})
            p.write_text('const CARDS = {"a": 1};\n')
            with self.assertRaisesRegex(ValueError, "cards.js"):
                load_js_data(p)

    def test_html_to_markdown_numbers_lists_and_nests(self):
        md = html_to_markdown(
            "<h2>Turn</h2><ol><li>Pit <b>now</b></li><li>Play<ul><li>cards</li><li>a move</li></ul></li></ol>"
            "<p>Done.<br>Really.</p><style>p{}</style>"
        )
        self.assertEqual(md, "## Turn\n\n1. Pit **now**\n2. Play\n   - cards\n   - a move\n\nDone.\nReally.\n")
        self.assertEqual(strip_html("a <b>b</b> &amp; c"), "a b & c")


if __name__ == "__main__":
    unittest.main()

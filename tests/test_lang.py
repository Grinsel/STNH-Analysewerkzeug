"""Tests für die Sprachen des Werkzeugs. Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import lang  # noqa: E402


class Languages(unittest.TestCase):
    def test_every_language_is_complete(self):
        for code, (name, answer, ratio, stripes) in lang.LANGUAGES.items():
            self.assertTrue(name and answer.startswith("auf "), code)
            self.assertGreater(ratio, 1)
        self.assertEqual(set(lang.LANGS), set(lang.ANSWER_IN))

    def test_every_text_is_translated(self):
        table = json.loads((ROOT / "sprachen.json").read_text(encoding="utf-8"))
        missing = [(c, de) for de, t in table.items() for c in lang.LANGS if c != "de" and not t.get(c)]
        self.assertEqual(missing, [])

    def test_flag_colours(self):
        self.assertEqual([lang._flag_colour("de", .5, y) for y in (.1, .5, .99, 1.0)],
                         [(0, 0, 0), (221, 0, 0), (255, 206, 0), (255, 206, 0)])
        self.assertEqual(lang._flag_colour("fi", 0, 0), (255, 255, 255))
        self.assertEqual(lang._flag_colour("en", .5, .5), (200, 16, 46))

    def test_numbers_follow_the_language(self):
        import benchreport
        import tables
        for code, want in (("de", ["18,6", "0,2", "20", "7"]), ("fi", ["18,6", "0,2", "20", "7"]), ("en", ["18.6", "0.2", "20", "7"])):
            with mock.patch.object(lang, "current", code):
                self.assertEqual([lang.num(18.63), lang.num(.2, None), lang.num(20, None), lang.num(7.4, 0)], want, code)
                self.assertEqual(benchreport._secs(3.25), "3.2 s" if code == "en" else "3,2 s")
                cells = [f"{lang.num(n)} GB" for n in (2.5, 18.6, 4.0, 17.9)]
                self.assertEqual([c[:-5] for c in sorted(cells, key=tables.value)], ["2", "4", "17", "18"], code)       # sortiert wie Zahlen

    def test_new_language_needs_one_line(self):
        entry = ("Русский", "auf Russisch", 1.5, ("#ffffff", "#0039a6", "#d52b1e"))
        with mock.patch.dict(lang.LANGUAGES, {"ru": entry}):
            self.assertEqual(lang._flag_colour("ru", .5, .5), (0, 57, 166))


if __name__ == "__main__":
    unittest.main()

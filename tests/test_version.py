"""Versionsnummer und Versionsgeschichte müssen zusammenpassen. Start: python -m unittest discover tests"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class Version(unittest.TestCase):
    def setUp(self):
        code = (ROOT / "gui.py").read_text(encoding="utf-8")       # nur lesen: gui.py importieren bräuchte Tkinter
        self.version = re.search(r'^VERSION = "([^"]+)"', code, re.M).group(1)
        self.history = json.loads((ROOT / "versionen.json").read_text(encoding="utf-8"))

    def test_number_has_three_parts(self):
        self.assertRegex(self.version, r"^\d+\.\d+\.\d+$")

    def test_newest_entry_is_current_version(self):
        self.assertEqual(self.history[0]["version"], self.version,
                         "VERSION in gui.py geändert? Dann gehört oben in versionen.json ein Eintrag dazu.")

    def test_newest_entry_in_all_languages(self):
        counts = {code: len(self.history[0].get(code, [])) for code in ("de", "en", "fi")}
        self.assertGreater(counts["de"], 0)
        self.assertEqual(len(set(counts.values())), 1, counts)

    def test_sorted_without_a_gap_and_version_two_starts_with_the_start_page(self):
        import newversion
        now = [v["version"] for v in self.history if re.fullmatch(r"\d+\.\d+\.\d+", v["version"])]
        two = now[:now.index("1.317.0")]
        self.assertEqual(two, sorted(set(two), key=newversion.order, reverse=True))
        self.assertEqual(two[-8:], list(newversion.RENAMED.values())[::-1])
        self.assertFalse(set(now) & set(newversion.RENAMED))                               # die kurzen alten Nummern stehen nur noch im Text
        for old, new in newversion.RENAMED.items():
            entry = next(v for v in self.history if v["version"] == new)
            self.assertTrue(all(entry[code][-1].endswith(f"{old}.") for code in ("de", "en", "fi")), old)
        self.assertLess(newversion.order("1.317.0"), newversion.order("1.318.0"))
        self.assertEqual(newversion.order("1.323.0"), newversion.order("2.5.0"))
        self.assertLess(newversion.order("1.323.0"), newversion.order("2.5.1"))


if __name__ == "__main__":
    unittest.main()

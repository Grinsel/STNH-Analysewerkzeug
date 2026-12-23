"""Versionsnummer und Versionsgeschichte müssen zusammenpassen. Start: python -m unittest discover tests"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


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


if __name__ == "__main__":
    unittest.main()

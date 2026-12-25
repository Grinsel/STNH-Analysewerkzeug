"""Genannte Stellen nachlesen (cited.py). Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cited  # noqa: E402
import localtools  # noqa: E402
from test_precheck import write  # noqa: E402


class Places(unittest.TestCase):
    def test_all_ways_to_write_it(self):
        for text in ("common/x/a.txt:12", "`common/x/a.txt`, Zeile 12", "common/x/a.txt (Zeile 12)", "in common\\x\\a.txt line 12", "Zeile 12 in `common/x/a.txt`", "mod/common/x/a.txt Zeile 12", "**common/x/a.txt** (line 12)"):
            self.assertEqual([(p.file, p.first, p.last) for p in cited.places(text)], [("common/x/a.txt", 12, 12)], text)
        self.assertEqual([(p.first, p.last) for p in cited.places("a.txt Zeilen 12–15; a.txt:13; a.txt:40")], [(12, 15), (40, 40)])
        self.assertEqual(cited.places("Version 1.2, Zeile 5. Siehe common/a.txt ohne Angabe"), [])
        self.assertEqual(cited.places("ap_mind_desc steht in common/ap_mind.txt:3")[0].names, ["ap_mind_desc"])


class Reading(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.mod, self.game = Path(tmp.name) / "m", Path(tmp.name) / "g"
        write(self.mod, "common/t.txt", "\n".join(f"line_nr_{n} = {{ x = {n} }}" for n in range(1, 41)))
        write(self.game, "common/v.txt", "defined_text = {\n\tname = GetMind\n}")
        write(self.game, "common/t.txt", "vom Grundspiel")
        write(self.mod, "localisation/german/a_l_german.yml", 'l_german:\n tr_a_delayed:0 "Drei"\n')
        write(Path(tmp.name), "geheim.txt", "nicht lesen")

    def read(self, text, **k):
        return cited.collect(text, self.mod, self.game, ["common/t.txt"], **k)

    def test_mod_first_then_the_base_game(self):
        text, wrong = self.read("line_nr_10 in common/t.txt:10, GetMind in common/v.txt Zeile 2, tr_a_delayed: localisation/german/a_l_german.yml:2")
        self.assertEqual(wrong, [])
        self.assertIn("- common/t.txt, Zeile 10 (Mod):\n      7 | line_nr_7 = { x = 7 }", text)
        self.assertIn("- common/v.txt, Zeile 2 (Grundspiel):", text)
        self.assertIn('| tr_a_delayed:0 "Drei"', text)
        self.assertNotIn("vom Grundspiel", text)
        self.assertNotIn("Dort steht etwas anderes", text)
        self.assertIn("common/t.txt, Zeile 5 (Mod)", self.read("t.txt Zeile 5")[0])           # ohne Ordner, aber eindeutig

    def test_what_is_not_there_is_said(self):
        text, wrong = self.read("common/t.txt:900 und common/fehlt.txt:3")
        self.assertEqual(wrong, ["In common/t.txt gibt es Zeile 900 nicht, die Datei hat 40.", "Die Datei common/fehlt.txt gibt es weder in der Mod noch im Grundspiel."])
        text, wrong = self.read("Der Eintrag line_nr_30 steht in common/t.txt:10")
        self.assertIn("Dort steht etwas anderes: Daneben nennt die Analyse line_nr_30. In dieser Datei steht line_nr_30 in Zeile 30.", text)
        self.assertEqual(wrong, [])                          # eine verrutschte Zeile macht die Ursache nicht falsch
        self.assertIn("kommt davon nichts vor", self.read("foo_bar_x, common/t.txt:10")[0])

    def test_never_outside_and_never_too_much(self):
        self.assertNotIn("nicht lesen", self.read("../geheim.txt:1 und common/../../geheim.txt:1")[0])
        text, _ = self.read(" ".join(f"common/t.txt:{n}" for n in range(1, 40, 8)), limit=500)
        self.assertLess(len(text), 1000)
        self.assertIn("aus Platzgründen", text)
        self.assertEqual(self.read("gar keine Stelle"), ("", []))

    def test_shortening_keeps_them(self):
        text, _ = self.read("common/t.txt:10")
        block = "\n### common/x.txt (Zeile 1, Treffer: k)\n```\n" + "a = 1\n" * 900 + "```"
        got = localtools.fit("REGELN" + block * 5 + text + "\nZu prüfende Analyse", 1500)
        self.assertIn("line_nr_10", got)


if __name__ == "__main__":
    unittest.main()

"""Prüfsteine (touchstones.py). Alles nachgebaut, keine Dateien der Mod. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import sweep  # noqa: E402
import touchstones as t  # noqa: E402
import verdicts  # noqa: E402
from appcase import AppCase  # noqa: E402
from sweepbase import MAYBE, Finding  # noqa: E402

STONE = t.Stone("Regel", "costs", ("Art",), (t.Must("a", "wrong = 1"), t.Must("b", "wrong = 1", "right = 1"), t.Must("twice", "wrong", file="common/x/2.txt"), t.Must("lost", "wrong")), ("good", "fine_mult"), "u")
LINES = {"common/x/1.txt": ["a = {", "  wrong = 1", "}", "b = { wrong = 1 right = 1 }", "twice = { }"], "common/x/2.txt": ["twice = { wrong = 1 }"], "events/e.txt": ["lost = { wrong = 1 }"]}


def finding(key, cause="u x", kind="Art", place="common/x/1.txt:1"):
    return Finding(kind, key, cause, "n", place=place, level=MAYBE)


class Stones(unittest.TestCase):
    def test_found_missed_and_fixed(self):
        r = t.measure(STONE, LINES, [finding("a")])
        self.assertEqual((r.hit, r.missed, r.fixed), (["a"], ["twice (2.txt)"], ["b", "lost"]))      # b ist behoben, lost gibt es nicht mehr
        self.assertEqual(t.measure(STONE, LINES, [finding("twice")]).missed, ["a", "twice (2.txt)"])      # die richtige Datei zählt
        r = t.measure(STONE, LINES, [finding("twice", place="common/x/2.txt:1"), finding("b")])
        self.assertEqual((r.hit, r.fixed), (["b", "twice (2.txt)"], ["lost"]))

    def test_wrong_and_new_ones(self):
        says = {"no": verdicts.NO, "yes": verdicts.YES}
        found = [finding("good"), finding("x", "u fine_mult"), finding("no"), finding("yes"), finding("yes"), finding("who"), finding("other", kind="andere Art"), finding("other", cause="anders")]
        r = t.measure(STONE, LINES, found, lambda f: says.get(f.key, ""))
        self.assertEqual((r.false, r.new, r.open), (["good", "x", "no"], ["yes"], ["who"]))
        text = t.report([r], "v1")
        self.assertTrue("falsche Treffer: good, x, no" in text and "hier behoben: b, lost" in text and "0 von 2" in text)

    def test_every_stone_belongs_to_a_rule(self):
        for s in t.STONES:
            self.assertIn(s.area, sweep.AREAS)
            self.assertTrue(set(s.kinds) <= set(sweep.AREAS[s.area].KINDS), s.rule)
            self.assertFalse({m.key for m in s.must} & set(s.never), s.rule)
        self.assertEqual([len(s.must) for s in t.STONES[:3]], [4, 6, 7])


class InTheTool(AppCase):
    def test_the_window(self):
        win = sweep.show(self.app)
        win.btn_stones.invoke()
        w, = [x for x in win.winfo_children() if isinstance(x, t.Window)]
        self.assertEqual(len(w.tree.get_children()), len(t.STONES) + 1)                        # dazu die Zeile für die Spielstände
        r = t.Result(t.STONES[0], hit=["a"], open=["neu"])
        w._done(object(), [r], "v9.9 (abcdef12)", "")
        self.assertEqual((w.tree.set("0", "open"), str(w.btn_copy.cget("state"))), ("1", "normal"))
        self.assertIn("noch ohne Urteil: neu", w.txt.get("1.0", "end"))
        win.btn_stones.invoke()                              # kein zweites Fenster
        self.assertEqual(sum(isinstance(x, t.Window) for x in win.winfo_children()), 1)


if __name__ == "__main__":
    unittest.main()

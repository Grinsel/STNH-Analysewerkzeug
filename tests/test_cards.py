"""Karten: vom Werkzeug über die lokale KI zu Claude (cards.py, sweep.py). Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cards  # noqa: E402
import sweep  # noqa: E402
import verdicts as v  # noqa: E402
from sweepbase import MAYBE, SURE, Finding, Item, World  # noqa: E402

LINES = ["# Kopf", "job_a = {", "  # Kommentar", "", "  produces = { food = 5 }", "}", "job_b = { produces = { energy = 1 } }"]


class Area:
    NAME, ENGLISH, KINDS, CHECKS, CONTEXT = "Probe", "Probe", ("Regel A", "Regel B"), {}, "Zusammenhang."
    found: list = []
    sure = classmethod(lambda cls, w: list(cls.found))
    tell = staticmethod(lambda w, t: f"Schlüssel: {t.key}")
    said = staticmethod(lambda w, lang, key: "")


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "common" / "pop_jobs").mkdir(parents=True)
        (self.root / "common" / "pop_jobs" / "00.txt").write_text("\ufeffjob_a = {\n\tproduces = { minerals = 5 }\n}\njob_c = { }\n", encoding="utf-8")
        rel = "common/pop_jobs/x.txt"
        self.w = World({k: Item(k, rel, a, b, [], k) for k, a, b in (("job_a", 2, 6), ("job_b", 7, 7))}, {}, {rel: LINES, "events/e.txt": [f"zeile_{n} = {n}" for n in range(1, 40)]}, {})
        self.w.shelf = cards.Shelf(self.root)
        self.state = sweep.State(self.root / "s.json")

    def check(self, *found):
        Area.found = list(found)
        self.state.checked(Area, self.w, "v1")
        return self.groups()

    def groups(self):
        return {g.cause: g for g in sweep.groups(Area, self.state)}

    def ask(self, answers: dict):
        """Die lokale KI, nachgebaut: Ursache -> Antwort."""
        for f in self.state.open_cards("m"):
            c = cards.load(f["card"])
            self.assertNotIn("job_c", cards.prompt("M", "Probe", "", c, ""))
            self.state.answered(f, cards.read(c, answers[f["cause"]], sweep.quoted), "m")
        return self.groups()


def finding(cause, key="job_a", kind="Regel A", **more):
    return Finding(kind, key, cause, "Der Name passt nicht", "e", level=MAYBE, **more)


class TheWay(Case):
    def test_all_three_steps(self):
        g = self.check(finding("eins"))["eins"]
        self.assertEqual((g.stage, g.trail, g.ready), ("vom Werkzeug gefunden", "vom Werkzeug gefunden", False))
        g = self.ask({"eins": 'P1 | ja | "food = 5" | es ist Nahrung'})["eins"]
        self.assertEqual((g.stage, g.says, g.ready), ("lokale KI: ja", "", False))            # ein Ja der kleinen KI gibt nichts frei
        self.assertIn("Die lokale KI sagt dazu „ja“: es ist Nahrung", asked := sweep.second_prompt(Area, self.w, [g]))
        self.assertIn("Beleg: steht im Code", asked)
        self.state.judged(sweep.second([g], "P1 | BESTÄTIGT | x.txt:5"))
        g = self.groups()["eins"]
        self.assertEqual((g.stage, g.trail, g.ready), ("bestätigt", "vom Werkzeug gefunden → lokale KI: ja → bestätigt (Claude)", True))

    def test_unclear_goes_on_no_is_folded_and_sampled(self):
        self.check(*(finding(f"n{i}") for i in range(4)), finding("u"), finding("anders", kind="Regel B"))
        got = self.ask({**{f"n{i}": 'P1 | nein | "food = 5" | passt' for i in range(4)}, "u": "**P1** | unklar | “produces” | steht nicht da", "anders": 'P1 | nein | "food = 5" | passt'})
        self.assertEqual((got["u"].stage, got["u"].folded, got["n0"].stage, got["n0"].folded), ("lokale KI: unklar", False, "lokale KI: nein", True))
        found = list(got.values())
        self.assertEqual([g.cause for g in cards.sample(found, [got["u"]])], ["n0", "n1"])      # nur dieselbe Regel, und höchstens zwei
        self.state.judged(sweep.second([got["n0"]], "P1 | BESTÄTIGT | doch"))
        got = self.groups()
        self.assertFalse(got["n0"].folded)
        self.assertEqual([g.cause for g in cards.sample(list(got.values()), [got["u"]])], ["n1"])

    def test_an_answer_without_a_quote_does_not_count(self):
        self.check(finding("eins"))
        for bad in ("P1 | ja | es ist so", 'P1 | ja | "steht nirgends" | x', "ja", "", 'P1 | vielleicht | "food = 5" | x', 'P1 | ja | "" | x'):
            self.state.sure[0].pop("local", None)
            g = self.ask({"eins": bad})["eins"]
            self.assertEqual((g.stage, g.local), ("vom Werkzeug gefunden", ""), bad)
        self.assertEqual((self.state.open_cards("m"), len(self.state.open_cards("anderes"))), ([], 1))      # dasselbe Modell fragt niemand zweimal

    def test_what_is_clear_skips_the_local_ai(self):
        self.check(finding("klar", clear=True), Finding("Regel A", "job_a", "sicher", "n", level=SURE))
        self.assertEqual(self.state.open_cards(), [])
        self.assertNotIn("card", next(f for f in self.state.sure if f["cause"] == "sicher"))

    def test_answers_stay_until_the_card_changes(self):
        self.check(finding("eins"))
        self.ask({"eins": 'P1 | ja | "food = 5" | x'})
        self.state = sweep.State(self.state.file)            # Neustart
        self.w.lines["common/pop_jobs/x.txt"] = ["# neu", *LINES]
        for t in self.w.items.values():
            t.line, t.end = t.line + 1, t.end + 1
        self.assertEqual(self.check(finding("eins"))["eins"].local, "ja")                      # nur verschoben
        self.w.lines["common/pop_jobs/x.txt"][5] = "  produces = { food = 6 }"
        self.assertEqual(self.check(finding("eins"))["eins"].local, "")


class TheCard(Case):
    def test_places_from_the_mod_and_the_game(self):
        c = cards.make(self.w, finding("x", place="events/e.txt:20"))
        self.assertEqual([(s.place, s.game) for s in c.spots], [("common/pop_jobs/x.txt:2", False), ("events/e.txt:20", False), ("common/pop_jobs/00.txt:1", True)])
        self.assertEqual(c.spots[0].text, "job_a = {\n  produces = { food = 5 }\n}")          # ohne Kommentare und leere Zeilen
        self.assertTrue("zeile_14 " in c.spots[1].text and "zeile_26 " in c.spots[1].text and "zeile_27" not in c.spots[1].text)
        self.assertIn("minerals = 5", c.spots[2].text)
        self.assertIn("Im Grundspiel wurde dazu nichts gefunden", cards.tell(cards.make(self.w, finding("x", key="job_b"))))
        self.assertEqual(cards.load(c.dump()), c)

    def test_a_save_needs_the_date_in_the_game(self):
        spot = [("Spielstand", "farmer: 0 von 100 besetzt", False)]
        for date in ("", "28.12.2026", "2152", "gestern"):
            with self.assertRaises(cards.Refused, msg=date):
                cards.make(self.w, finding("x", spots=spot, proof=cards.SAVE, date=date))
        for date in ("2152.01.01", "2152.01.01 bis 2162.01.01"):
            self.assertIn(f"Beleg: im Spielstand nachgezählt ({date})", cards.tell(cards.make(self.w, finding("x", spots=spot, proof=cards.SAVE, date=date))))
        g = self.check(finding("x", spots=spot, proof=cards.SAVE))["x"]                         # ohne Datum: keine Karte, keine Frage
        self.assertEqual((self.state.open_cards(), cards.load(g.rows[0].get("card"))), ([], None))

    def test_broken_state(self):
        for bad in (None, 5, {}, {"spots": 3}, {"rule": "r", "key": "k", "claim": "c", "question": "q", "spots": [{"x": 1}]}, {"rule": "r", "key": "k", "claim": "c", "question": "q", "spots": [], "proof": "geraten"}):
            self.assertIsNone(cards.load(bad))

    def test_long_entries_are_cut(self):
        text = cards.excerpt([f"zeile {n} " + "x" * 60 for n in range(500)], 1, 500)
        self.assertTrue(len(text) <= cards.CHARS + 2 and text.endswith("\n…"))


class Counting(unittest.TestCase):
    def test_per_rule_and_step(self):
        with tempfile.TemporaryDirectory() as d:
            book = v.Book(Path(d) / "u.json")
            for n, (local, says) in enumerate((("ja", v.YES), ("ja", v.NO), ("nein", v.YES), ("", v.YES))):
                book.add(v.Find("beta", "a", "Regel", f"u{n}", "m", v.OWN, local), v.CLAUDE, says, "x")
            book.add(v.Find("beta", "a", "Regel", "ki", "m", "modell"), v.CLAUDE, v.YES, "x")
            got = v.stages(v.Book(book.file), "beta", "a")
        self.assertEqual({k: (r.yes, r.no) for k, r in got.items() if k[1]}, {("lokale KI: ja", "Regel"): (1, 1), ("lokale KI: nein", "Regel"): (1, 0)})


if __name__ == "__main__":
    unittest.main()

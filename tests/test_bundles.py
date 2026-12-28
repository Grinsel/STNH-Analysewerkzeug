"""Vorschläge für Sammelfälle (bundles.py). Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bundles  # noqa: E402
import collect  # noqa: E402
import sweep  # noqa: E402
import traits  # noqa: E402
from appcase import AppCase  # noqa: E402


def group(cause, kind="Modifikator", place="common/traits/a.txt", level="Verdacht", says="", known=""):
    g = sweep.Group(level, kind, cause, known=known)
    r = {"key": cause, "name": "", "note": f"{cause} stimmt nicht", "english": f"`{cause}` is wrong", "place": f"{place}:3", "kind": kind, "cause": cause, "level": level, "found": {}}
    if says:
        r["claude"] = {"says": says, "why": "x"}
    g.rows.append(r)
    return g


def many():
    return [group("a", says="bestätigt"), group("b"), group("c", says="widerlegt"), group("d", says="bestätigt", known="Fall"), group("e", place="localisation/english/x.yml"), group("f", place="localisation/english/x.yml", level="sicher"),
            group("g", kind="Text"), group("h", kind="Gebäude"), group("i", kind="Gebäude")]


class Rules(unittest.TestCase):
    def test_same_kind_and_same_responsibility(self):
        got = bundles.propose(traits, many(), [], "beta")
        self.assertEqual([(b.kind, b.resp, [g.cause for g in b.found], [g.cause for g in b.inside]) for b in got],
                         [("Modifikator", "events/code", ["a", "b"], ["a"]), ("Modifikator", "loc", ["e", "f"], ["f"]), ("Gebäude", "events/code", ["h", "i"], [])])      # Widerlegtes, Bekanntes und Einzelnes fehlt
        self.assertEqual(len({b.title for b in got}), 3)
        self.assertTrue(got[0].title.endswith("(events/code)") and not got[2].title.endswith(")"))

    def test_same_text_in_german_waits_for_a_verdict(self):
        """Gleiche Wörter und Eigennamen sind kein Fehler. Fehlende Texte bleiben vorgewählt."""
        found = [group("englisch leader_trait_a", "Text", level="sicher"), group("englisch leader_trait_b", "Text", level="sicher", says="bestätigt"), group("deutsch fehlt x", "Text", level="sicher"), group("fehlt y", "Text", level="sicher")]
        b, = bundles.propose(traits, found, [], "beta")
        self.assertEqual([g.cause for g in b.inside], ["englisch leader_trait_b", "deutsch fehlt x", "fehlt y"])
        self.assertEqual([(g.ready, g.standing) for g in found[:1]], [(False, "noch nicht bestätigt")])
        for one in (sweep.draft(traits, found[0], "", "beta"), collect.draft(traits, found, "", "", "beta", "sweep")):
            self.assertEqual(one["proof"], "")
            self.assertIn("not confirmed yet", one["bugreport"]["txt"]["problem"])
        self.assertTrue(collect.draft(traits, found[1:], "", "", "beta", "sweep")["proof"])

    def test_merging_keeps_what_was_chosen(self):
        a, b, c = bundles.propose(traits, many(), [], "beta")
        b.title, b.own_title = "Meiner", True
        got = bundles.merge(traits, [a, b])
        self.assertEqual((got.title, len(got.found), [g.cause for g in got.inside], got.kind, got.resp), ("Meiner", 4, ["a", "f"], "Modifikator", ""))
        self.assertEqual(bundles.merge(traits, [a, c]).kind, "")


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.parent = sweep.show(self.app)
        self.assertIs(self.parent.area, traits)
        self.found = many()
        self.parent.found = self.found
        self.parent.regroup = lambda: None
        self.addCleanup(lambda: self.parent.winfo_exists() and self.parent.destroy())

    def cases(self):
        return {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in self.app.CASES.glob("*.json")}

    def open(self):
        w = bundles.Window(self.parent)
        self.app.update()
        return w

    def test_nothing_without_a_click(self):
        w = self.open()
        self.assertEqual(len(w.tree.get_children()), 3)
        self.assertEqual([w.rows.set(i, "in") for i in w.rows.get_children()], ["✓", ""])
        w.destroy()
        self.assertEqual(self.cases(), {})

    def test_taking_out_adding_and_creating(self):
        w = self.open()
        w.rows.selection_set("1")
        ev = type("E", (), {"keysym": "space", "x": 0, "y": 0})()
        w.toggle(ev)                                                                          # Unbestätigtes nur von Hand
        self.app.update()
        self.assertEqual([w.rows.set(i, "in") for i in w.rows.get_children()], ["✓", "✓"])
        w.rows.selection_set("0")
        w.toggle(ev)
        self.app.update()
        self.assertEqual(len(w.list[0].inside), 1)
        w.toggle(ev)
        w.var_title.set("Mein Titel")
        w.titled()
        w.go()
        (cid, d), = self.cases().items()
        self.assertEqual((d["title"], d["status"], d["auto"], sorted(d["log_ids"].values())), ("Mein Titel", "Entwurf", "sweep", ["a", "b"]))
        self.assertTrue(d["bugreport"]["vars"]["area"].startswith("events/code ("))
        self.assertIn("not confirmed yet", d["bugreport"]["txt"]["problem"])
        self.app.refresh_cases()
        self.assertTrue(next(c for c in self.app.known_cases if c.id == cid).held)            # Unbestätigtes darin: nicht zu melden
        self.assertEqual(len(w.tree.get_children()), 2)
        w.destroy()

    def test_an_existing_case_is_proposed(self):
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        old = [group("x"), group("y"), group("z")]
        f = app.CASES / "2026-12-01_100000.json"
        f.write_text(json.dumps(collect.draft(traits, old, "Alter Sammelfall", "", app.edition, "sweep")), encoding="utf-8")
        app.refresh_cases()
        w = self.open()
        self.assertEqual([b.case.id if b.case else "" for b in w.list], [f.stem, "", ""])     # andere Zuständigkeit oder Art: neuer Fall
        self.assertIn("Alter Sammelfall", w.tree.set("0", "to"))
        w.go()
        d = self.cases()
        self.assertEqual((list(d), sorted(d[f.stem]["log_ids"].values())), ([f.stem], ["a", "x", "y", "z"]))
        self.assertEqual(d[f.stem]["title"], "Alter Sammelfall")
        w.destroy()

    def test_a_case_that_names_the_same_entry(self):
        """Von Hand oder von Claude angelegt, seine Kennungen passen nicht zur Regel. Trotzdem soll keine doppelte Meldung entstehen."""
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        f = app.CASES / "2026-12-27_171302.json"
        f.write_text(json.dumps({"when": "2026-12-27 17:13", "title": "Doppelte Werte", "desc": "leader_trait_a hat den Wert zweimal", "status": "Entwurf"}), encoding="utf-8")
        app.refresh_cases()
        self.found[:] = [group("leader_trait_a", level="sicher"), group("leader_trait_b", level="sicher")]
        w = self.open()
        b, = w.list
        self.assertEqual(([g.cause for g in b.inside], b.maybe[0].id, [g.known for g in b.found]), (["leader_trait_b"], f.stem, ["", ""]))      # nicht vorgewählt, aber auch nicht bekannt
        self.assertEqual([w.rows.set(i, "there") for i in w.rows.get_children()], ["Doppelte Werte", ""])
        self.assertIn("Doppelte Werte", w.lbl_there.cget("text"))
        w.btn_there.invoke()
        self.assertEqual(app.case_id(create=False), f.stem)
        w.rows.selection_set("0")
        w.toggle(type("E", (), {"keysym": "space", "x": 0, "y": 0})())                        # wer nachgesehen hat, kann ihn dazunehmen
        self.assertEqual(len(b.inside), 2)
        w.destroy()

    def test_joined_by_hand(self):
        w = self.open()
        w.tree.selection_set("0", "1")
        self.app.update()
        self.assertEqual(str(w.btn_join.cget("state")), "normal")
        w.join()
        self.app.update()
        self.assertEqual([len(b.found) for b in w.list], [4, 2])
        w.go()
        self.assertEqual(sorted(next(iter(self.cases().values()))["log_ids"].values()), ["a", "f"])
        w.destroy()


if __name__ == "__main__":
    unittest.main()

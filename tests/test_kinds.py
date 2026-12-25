"""Vorlagen je Fehlerart (kinds.py). Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import kinds  # noqa: E402
import report as rp  # noqa: E402
from appcase import AppCase  # noqa: E402


class Rules(unittest.TestCase):
    def test_every_kind_is_complete(self):
        self.assertEqual(set(kinds.FIELDS) | {""}, set(kinds.NAMES))
        self.assertEqual(set(kinds.NEEDS), set(kinds.NAMES))

    def test_filled_is_never_hidden(self):
        every = {"title", "year", "gpu"}
        self.assertEqual(kinds.shown("text", {"year"}, every, False), {"title", "year"})
        self.assertEqual(kinds.shown("text", set(), every, True), every)
        self.assertEqual(kinds.shown("", set(), every, False), every)

    def test_hints_fit_the_kind(self):
        r = rp.Report(title="T", problem="P", mod_version="a", game_version="1")
        notes = lambda kind: cs.checklist(r, [], needs=kinds.NEEDS[kind])[1]
        self.assertEqual(notes("text"), ["Screenshot fehlt"])
        self.assertEqual(notes("balance"), ["Spielstand fehlt"])
        self.assertEqual([n.split(":")[0] for n in notes("crash")], ["Spielstand fehlt", "error.log fehlt", "Schritte zum Nachstellen fehlen"])
        self.assertEqual(notes(""), cs.checklist(r, [])[1])                     # ohne Fehlerart wie bisher


class InTheReport(AppCase):
    def visible(self):
        r = self.app.report_page
        return {k for fr, cells in r._cells if fr.winfo_manager() for k, parts in cells if all(w.winfo_manager() for w, _ in parts)}

    def test_fields_fold_and_come_back_in_order(self):
        r = self.app.report_page
        order = [[str(w) for w in fr.pack_slaves()] for fr, _ in r._cells]
        every = self.visible()
        self.assertEqual(every, set(r.vars))
        r.vars["year"].set("2250")
        r.set_kind("text")
        self.assertEqual(self.visible(), kinds.FIELDS["text"] | {"year"})
        self.assertIn("Weitere Felder", r.btn_fold.cget("text"))
        r.vars["year"].set("")
        self.assertIn("year", self.visible())                                   # verschwindet nicht beim Tippen
        r.vars["map"].set("3K Map")
        self.assertIn("map", self.visible())                                    # neu Ausgefülltes erscheint
        r._fold()
        self.assertEqual(self.visible(), every)
        r.set_kind("")
        self.assertEqual([[str(w) for w in fr.pack_slaves()] for fr, _ in r._cells], order)

    def test_kind_belongs_to_the_case(self):
        app, r = self.app, self.app.report_page
        r.set_kind("crash")
        self.assertTrue(app.autosave.dirty)
        self.assertIn("**Graphics:** Karte A", r.build().body())
        app.txt_desc.insert("1.0", "x")
        app.save_case()
        f = app.CASES / f"{app.case_id()}.json"
        app.new_case()
        self.assertEqual((r.kind, self.visible()), ("", set(r.vars)))
        app._load_case(f)
        self.assertEqual((r.kind, r._kind_boxes[0].get()), ("crash", "Absturz"))
        self.assertNotIn("empire", self.visible())
        d = json.loads(f.read_text(encoding="utf-8"))
        del d["bugreport"]["kind"], d["bugreport"]["hardware"]                  # Fall aus 1.51.1
        app.show_case(d, app.case_id())
        self.assertEqual((r.kind, self.visible()), ("", set(r.vars)))

    def test_text_bug_needs_no_graphics_card(self):
        r = self.app.report_page
        r.vars["title"].set("Wrong text after a crash")
        r.set_kind("text")
        self.assertNotIn("Graphics", r.build().body())


if __name__ == "__main__":
    unittest.main()

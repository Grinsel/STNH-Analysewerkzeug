"""Vorlagen je Fehlerart (kinds.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import fieldgrid  # noqa: E402
import kinds  # noqa: E402
import look  # noqa: E402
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


class Places(unittest.TestCase):
    def test_rows_are_filled(self):
        self.assertEqual(fieldgrid.place([3, 3, 1, 2], 3), [(0, 0, 3), (1, 0, 3), (2, 0, 1), (2, 1, 2)])
        self.assertEqual(fieldgrid.place([1, 1, 1, 1], 3), [(0, 0, 1), (0, 1, 1), (0, 2, 1), (1, 0, 3)])
        self.assertEqual(fieldgrid.place([1, 2], 2), [(0, 0, 2), (1, 0, 2)])     # sonst bliebe rechts daneben etwas frei
        self.assertEqual(fieldgrid.place([2, 1, 2], 1), [(0, 0, 1), (1, 0, 1), (2, 0, 1)])
        self.assertEqual(fieldgrid.place([], 3), [])


class InTheReport(AppCase):
    def visible(self):
        r = self.app.report_page
        return r.sheet.shown() - {"kind", "tags"}

    def places(self):
        r = self.app.report_page
        return {k: (c.grid_info()["row"], c.grid_info()["column"]) for k, (c, _) in r.sheet.cells.items() if c.winfo_manager()}

    def test_fields_fold_and_come_back_in_order(self):
        r = self.app.report_page
        order = self.places()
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
        self.assertEqual(self.places(), order)

    def test_blocks_and_columns(self):
        r = self.app.report_page
        self.assertEqual({k for _, keys in r.BLOCKS for k, _ in keys}, set(r.vars) | {"kind", "tags"})      # kein Feld fällt weg
        self.assertEqual(set(r.vars), {k for k, _ in r.FIELDS})
        r.set_kind("text")
        self.assertEqual([bool(box.winfo_manager()) for box, _, _ in r.sheet.blocks], [True, True, True, False])      # ein leerer Block verschwindet
        w = r.sheet
        with mock.patch.object(w, "winfo_width", lambda: 5000):
            w.layout()
            self.assertEqual(w.columns, 3)
        with mock.patch.object(w, "winfo_width", lambda: 60):
            w.layout()
            self.assertEqual((w.columns, {c for _, c in self.places().values()}), (1, {0}))

    def test_the_pc_folds_and_opens_when_something_is_missing(self):
        app, r = self.app, self.app.report_page
        own = {"system", "store", "game_mode", "gpu", "ram"}
        r.vars["system"].set("Windows 11")
        r.vars["game_mode"].set("multi")
        r.vars["title"].set("T")
        before = r.build().body()
        r.btn_pc.invoke()
        self.assertFalse(self.visible() & own)
        self.assertTrue(r.sheet.blocks[3][0].winfo_manager())                   # der Kopf bleibt stehen
        self.assertEqual((r.lbl_pc.cget("text"), app.cfg["fold_pc"]), (" · ".join(x for x in ("Windows 11", r.vars["store"].get(), "Mehrspieler") if x), True))
        self.assertEqual(r.build().body(), before)                              # zugeklappt geht alles genauso mit
        r.vars["game_mode"].set("")
        r.preview()
        self.assertTrue(own <= self.visible())
        self.assertIn("fehlt", r.lbl_pc.cget("text"))
        r.vars["game_mode"].set("single")
        r.preview()
        self.assertFalse(self.visible() & own)
        with mock.patch.object(r, "_hw_look"):
            r.vars["gpu"].set("")
            r.var_hw.set(True)
            r.preview()
            self.assertTrue(own <= self.visible())
            r.var_hw.set(False)
            r.preview()
        app.new_case()                                                          # gilt für alle Fälle
        r.vars["system"].set("Windows 11")
        r.vars["game_mode"].set("single")
        r.preview()
        self.assertFalse(self.visible() & own)
        r.btn_pc.invoke()
        self.assertTrue(own <= self.visible())
        self.assertFalse(app.cfg["fold_pc"])

    def test_tab_key_follows_the_eye(self):
        r = self.app.report_page
        for box, _, keys in r.sheet.blocks:
            self.assertEqual([str(x) for x in box.winfo_children()[1:]], [str(r.sheet.cells[k][0]) for k in keys])
            spot = [self.places()[k] for k in keys]
            self.assertEqual(spot, sorted(spot))

    def test_every_language_and_form_fits(self):
        app, r = self.app, self.app.report_page
        app.deiconify()
        app.main.select(app.page_rep)
        for form, code in ((look.ROUND, "fi"), (look.CLASSIC, "de"), (look.SQUARE, "en")):
            app.set_theme(form=form)
            app.set_language(code)
            for wide in (1150, 1900):
                app.geometry(f"{wide}x900")
                end = time.time() + .6
                while time.time() < end:
                    app.update()
                    time.sleep(.02)
                room = r.sheet.winfo_width()
                for k, (c, _) in r.sheet.cells.items():
                    self.assertLessEqual(c.winfo_rootx() + c.winfo_width() - r.sheet.winfo_rootx(), room + 1, (form, code, wide, k))
                    self.assertGreaterEqual(c.winfo_width() + 1, c.head.winfo_reqwidth(), (form, code, wide, k))
        app.set_language("de")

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

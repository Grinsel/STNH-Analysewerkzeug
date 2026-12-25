"""Titel eines Falls (bugsearch.guess_title, Feld in Schritt 1). Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bugsearch  # noqa: E402
from appcase import AppCase  # noqa: E402

READ = "— Aus Screenshot gelesen —\nEVENT-ID: STH_borg.1007\nTITEL: Die Trümmer.\nTEXT: Bla"


class Guess(unittest.TestCase):
    def test_order(self):
        for text, terms, want in (("Meine Zeile\nmehr\n\n" + READ, "", "Meine Zeile"), ("Auftrag: prüfe das\nMeine Zeile\n" + READ, "", "Meine Zeile"), (READ, "", "Die Trümmer"),
                                  (READ.replace("Die Trümmer.", "keine"), "", "STH_borg.1007"), ("— Aus Screenshot gelesen —\nTITEL:\nSCHLÜSSEL: pc_gas_giant", "", "pc_gas_giant"),
                                  ("", "STH_x.1", "STH_x.1"), ("", "", "25.12.2026 02:30"), ("x" * 200, "", "x" * 80)):
            with self.subTest(text[:40]):
                self.assertEqual(bugsearch.guess_title(text, terms, "25.12.2026 02:30"), want)


class Field(AppCase):
    def stored(self):
        app = self.app
        app.save_case()
        return json.loads((app.CASES / f"{app.case_id()}.json").read_text(encoding="utf-8"))

    def test_own_title_counts_everywhere(self):
        app = self.app
        app.txt_desc.insert("1.0", "Erste Zeile\n" + READ)
        self.assertEqual((app._case_title(), self.stored()["title"]), ("Erste Zeile", "Erste Zeile"))
        app._show_step()
        self.assertEqual(app.lbl_title.cget("text"), "Erste Zeile")
        app.ent_title.insert(0, "Mein Titel")
        self.assertEqual(app.report_page.vars["title"].get(), "Mein Titel")
        d = self.stored()
        self.assertEqual((d["title"], d["bugreport"]["vars"]["title"]), ("Mein Titel", "Mein Titel"))
        app.refresh_cases()
        self.assertEqual(app.known_cases[0].title, "Mein Titel")
        cid = app.case_id()
        app.new_case()
        self.assertEqual((app.ent_title.get(), app._case_title()), ("", "Fall"))
        app.open_case_file(app.CASES / f"{cid}.json")
        self.assertEqual(app.ent_title.get(), "Mein Titel")

    def test_only_a_date_and_no_name_for_the_debug_folder(self):
        app = self.app
        app._case_id = "2026-12-25_023015"
        self.assertEqual(app._case_title(), "25.12.2026 02:30")
        app.jlog("Schritt")
        self.assertTrue((app.journal.base / "2026-12-25_023015").is_dir())

    def test_title_alone_is_saved_by_itself(self):
        app = self.app
        app.ent_title.insert(0, "Nur ein Titel")
        self.assertTrue(app.autosave.dirty)
        self.assertTrue(app.has_content())
        app.autosave.flush()
        self.assertTrue((app.CASES / f"{app.case_id()}.json").is_file())

    def test_to_the_report_without_replacing_what_is_typed(self):
        app, r = self.app, self.app.report_page
        app._engines = (["m"], False)
        app.cmb_model.set("m")
        app.txt_desc.insert("1.0", "Erste Zeile\n" + READ)
        with mock.patch.object(r, "add_newest_save"), mock.patch.object(r, "translate") as translate:
            r.from_bugsearch()
            self.assertEqual((r.vars["title"].get(), "title" in r.typed()), ("Erste Zeile", False))
            translate.assert_called_with(own_title=False)
            r.vars["title"].set("Getippt")
            r.from_bugsearch()
            self.assertEqual(r.vars["title"].get(), "Getippt")
            translate.assert_called_with(own_title=True)
            app.new_case()
            app.case_id()
            r.from_bugsearch()
            self.assertEqual(r.vars["title"].get(), "")                                       # ein Datum ist kein Titel für das Forum


if __name__ == "__main__":
    unittest.main()

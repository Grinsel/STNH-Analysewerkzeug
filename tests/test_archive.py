"""Archivierte Fälle in „Meldungen“ (casespage.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gui  # noqa: E402
import settings  # noqa: E402
from appcase import AppCase  # noqa: E402


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        for cid, title, where in (("2026-12-01_100000", "Borg fehlt", ""), ("2026-12-02_100000", "Borg alt", "_archiv"), ("2026-12-03_100000", "Klingonen", "_archiv")):
            d = self.app.CASES / where
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{cid}.json").write_text(json.dumps({"when": "2026-12-01 10:00", "title": title, "desc": "x", "status": "Entwurf"}), encoding="utf-8")
        self.page = self.app.cases_page
        self.app.refresh_cases()
        self.page.fill()

    def rows(self):
        return len(self.page.tree.get_children())

    def test_hidden_but_never_kept_secret(self):
        page = self.page
        self.assertEqual((self.rows(), page.btn_away.cget("text")), (1, "2 im Archiv ausgeblendet, zeigen"))
        page.var_search.set("borg")
        self.assertEqual((self.rows(), page.btn_away.cget("text")), (1, "1 Treffer im Archiv zeigen"))
        page.btn_away.invoke()
        self.assertEqual((self.rows(), page.btn_away.cget("text")), (2, "Archiv wieder ausblenden"))
        page.var_search.set("")
        self.assertEqual(self.rows(), 3)
        page.btn_away.invoke()
        self.assertEqual(self.rows(), 1)
        self.assertEqual(gui.load_config().get("archive"), "hide")              # gilt nur bis zum nächsten Start

    def test_choice_in_the_settings_is_kept(self):
        w = settings.Settings(self.app)
        w.cmb_archive.current(1)
        w.cmb_archive.event_generate("<<ComboboxSelected>>")
        self.app.update_idletasks()
        self.assertEqual((self.rows(), self.page.btn_away.winfo_manager(), gui.load_config()["archive"]), (3, "", "show"))
        w.close()

    def test_the_rest_of_the_tool_still_knows_them(self):
        self.assertEqual(len(self.app.known_cases), 3)

    def test_archiving_says_where_it_went(self):
        self.page.archive([c for c in self.app.known_cases if not c.archived])
        self.assertEqual(self.rows(), 0)
        self.assertIn("Knopf rechts über der Tabelle", self.app.var_info.get())
        self.assertEqual(self.page.btn_away.cget("text"), "3 im Archiv ausgeblendet, zeigen")


class NewOnes(AppCase):
    """„Meldungen“ sieht nach, sobald das Fenster wieder nach vorn kommt."""

    def setUp(self):
        super().setUp()
        self.app.CASES.mkdir(exist_ok=True)
        for n in range(40):
            self.write(f"2026-12-01_1000{n:02}", f"Fall {n}")
        self.app.main.select(self.app.page_cases)
        self.app.update()

    def write(self, cid, title):
        (self.app.CASES / f"{cid}.json").write_text(json.dumps({"when": "2026-12-01 10:00", "title": title, "desc": "x", "status": "Entwurf"}), encoding="utf-8")

    def test_new_file_appears_and_the_view_stays(self):
        app, page = self.app, self.app.cases_page
        page.var_search.set("Fall")
        page.tree.selection_set("2026-12-01_100005")
        page.tree.yview_moveto(.5)
        top = page.tree.yview()[0]
        self.assertFalse(app.look_for_cases())                                  # nichts Neues, nichts passiert
        app.txt_desc.insert("1.0", "getippt")
        self.write("2026-12-02_100000", "Fall von der KI")
        self.write("2026-12-02_100001", "Anderes")
        self.assertTrue(app.look_for_cases())
        rows = page.tree.get_children()
        self.assertTrue("2026-12-02_100000" in rows and "2026-12-02_100001" not in rows)      # die Suche gilt weiter
        self.assertEqual((page.tree.selection(), page.var_search.get(), app.txt_desc.get("1.0", "end").strip()), (("2026-12-01_100005",), "Fall", "getippt"))
        self.assertAlmostEqual(page.tree.yview()[0], top, delta=.05)
        self.assertIn("2 neue Fälle", app.var_info.get())
        self.assertFalse(app.look_for_cases())

    def test_open_case_is_never_loaded_again(self):
        app = self.app
        f = app.CASES / "2026-12-01_100003.json"
        app._load_case(f)
        app.main.select(app.page_cases)
        app.update()
        app._set_text(app.txt_desc, "eben getippt")
        self.write(f.stem, "Von außen geändert")
        self.assertTrue(app.look_for_cases())
        self.assertEqual(app.txt_desc.get("1.0", "end").strip(), "eben getippt")

    def test_only_when_messages_are_open(self):
        app = self.app
        app.main.select(app.page_bug)
        app.update()
        self.write("2026-12-02_100000", "Neu")
        self.assertFalse(app.look_for_cases())

    def test_window_coming_to_the_front_is_enough(self):
        app = self.app
        self.write("2026-12-02_100000", "Neu")
        app.event_generate("<FocusIn>")
        end = time.time() + 3
        while "2026-12-02_100000" not in app.cases_page.tree.get_children() and time.time() < end:
            app.update()
            time.sleep(.02)
        self.assertIn("2026-12-02_100000", app.cases_page.tree.get_children())


if __name__ == "__main__":
    unittest.main()

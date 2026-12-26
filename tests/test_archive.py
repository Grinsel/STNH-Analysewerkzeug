"""Archivierte Fälle in „Meldungen“ (casespage.py). Start: python -m unittest discover tests"""
import json
import sys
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
            (d / f"{cid}.json").write_text(json.dumps({"when": "2026-12-01 10:00", "title": title, "desc": "x STH_borg.1007", "status": "Entwurf"}), encoding="utf-8")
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


if __name__ == "__main__":
    unittest.main()

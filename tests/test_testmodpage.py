"""Reiter „Testmod“: Schritte, Unterreiter, nichts Ungeändertes gilt als getestet. Start: python -m unittest discover tests"""
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

from appcase import AppCase  # noqa: E402

REL = "common/buildings/a.txt"


class Page(AppCase):
    def setUp(self):
        super().setUp()
        self.mod = Path(self.app.var_mod.get())
        (self.mod / REL).parent.mkdir(parents=True)
        (self.mod / REL).write_text("a = { b = 1 }\n", encoding="utf-8")
        self.page = self.app.testmod_page
        self.page.tm.setup()
        self.app.txt_desc.insert("1.0", "Fall")
        self.log = Path(self.app.cfg["log_dir"]) / "error.log"
        self.log.parent.mkdir(parents=True, exist_ok=True)

    def now(self):
        """Der Schritt, der hervorgehoben ist."""
        self.page.refresh()
        return self.page.heads[0].now

    def take(self):
        self.page.tm.add_file(self.mod / REL, case=self.app.case_id())
        return self.page.tm.root / REL

    def test_step_by_step(self):
        self.assertEqual(self.now(), 1)
        self.assertEqual((self.page.lbl_files.winfo_manager(), self.page.tree.master.winfo_manager()), ("grid", ""))      # leer: nur eine Zeile
        mine = self.take()
        self.assertEqual(self.now(), 2)
        self.assertEqual((self.page.lbl_files.winfo_manager(), self.page.tree.master.winfo_manager()), ("", "grid"))
        mine.write_text("a = { b = 2 }\n", encoding="utf-8")
        self.assertEqual(self.now(), 3)
        self.log.write_text("", encoding="utf-8")
        os.utime(self.log, (time.time() + 60, time.time() + 60))                              # das Spiel lief seitdem
        self.assertEqual(self.now(), 4)
        self.page.mark("ok")
        self.assertEqual(self.now(), 5)
        self.assertEqual((self.mod / REL).read_text(encoding="utf-8"), "a = { b = 1 }\n")      # das Original bleibt

    def test_nothing_changed_is_no_test(self):
        mine = self.take()
        self.page.refresh()
        self.assertEqual(str(self.page.btn_ok.cget("state")), "disabled")
        self.assertIn("nichts geändert", self.page.lbl_mark.cget("text"))
        self.page.tree.selection_set(REL)
        self.page.mark("ok")                                                                  # auch nicht auf anderem Weg
        self.assertEqual(self.page.tm.result("file", REL), "")
        mine.write_text("a = { b = 2 }\n", encoding="utf-8")
        self.page.look_again()                                                                # der Editor hat gespeichert
        self.assertEqual((str(self.page.btn_ok.cget("state")), self.page.tree.selection()), ("normal", (REL,)))
        self.assertIn("b = 2", self.page.txt_diff.get("1.0", "end"))
        self.page.mark("ok")
        self.assertEqual(self.page.tm.result("file", REL), "ok")

    def test_an_update_of_the_original_is_loud(self):
        self.take()
        self.page.refresh()
        self.assertEqual(self.page.lbl_old.winfo_manager(), "")
        (self.mod / REL).write_text("a = { b = 1 c = 3 }\n", encoding="utf-8")
        self.page.refresh()
        self.assertIn(REL, self.page.lbl_old.cget("text"))
        self.assertTrue(self.page.lbl_old.winfo_manager())

    def test_the_fitting_half_is_in_front(self):
        page, app = self.page, self.app
        page.refresh()
        self.assertEqual(page.nb.index("current"), 0)
        app._last_bug_analysis = "### Ursache\nx\n### Lösung\n**Fett** und `code`\n### Textänderungen\n"
        with mock.patch("bugsearch.parse_suggestions", lambda a: ([("german", "foo.t", "Neu")], [])):
            page.refresh()
            self.assertEqual(page.nb.index("current"), 1)
            self.assertEqual(page.txt_sol.get("1.0", "end").strip(), "Fett und code")
            page.nb.select(0)
            page.refresh()                                                                    # selbst gewählt: bleibt so
            self.assertEqual(page.nb.index("current"), 0)

    def test_the_new_game_is_mentioned(self):
        self.page.refresh()
        self.assertNotIn("neues Spiel", self.page.lbl_test.cget("text"))
        self.app.var_new_game.set(True)
        self.page.refresh()
        self.assertIn("neues Spiel", self.page.lbl_test.cget("text"))


if __name__ == "__main__":
    unittest.main()

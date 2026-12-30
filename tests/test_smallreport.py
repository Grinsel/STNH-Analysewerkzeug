"""Bugreport im kleinen Fenster: Der Text hat Vorrang (pages.ReportPage._share). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from tkinter import font as tkfont

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import look  # noqa: E402
import outlets  # noqa: E402
from appcase import AppCase  # noqa: E402


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(outlets.use, True)

    def settle(self):
        end = time.time() + .6
        while time.time() < end:
            self.app.update()
            time.sleep(.01)

    def lines(self, r):
        return r.txt_prev.winfo_height() / tkfont.Font(font=r.txt_prev.cget("font")).metrics("linespace")

    def test_at_least_eight_lines_in_the_smallest_window(self):
        app, r = self.app, self.app.report_page
        app.geometry("{}x{}".format(*app.minsize()))
        app.deiconify()
        app.main.select(app.page_rep)
        r.vars["title"].set("Event window shows no empire name")
        r._set(r.txt["problem"], "\n".join(f"{n}. step" for n in range(1, 30)))
        for form in (look.ROUND, look.CLASSIC):
            for on in (True, False):
                for status in ("Entwurf", "gemeldet"):
                    with self.subTest(form=form, discord=on, status=status):
                        app.set_theme(form=form)
                        app.use_discord(on)
                        r.set_status(status)
                        self.settle()
                        self.assertGreaterEqual(self.lines(r), 8)
                        end = app.winfo_rooty() + app.winfo_height()
                        out = [w for w in r.right_.grid_slaves() if w is not r.more]
                        self.assertTrue(all(w.winfo_rooty() + w.winfo_height() <= end for w in out))
                        if on:
                            self.assertTrue(r.btn_step.winfo_viewable())
                            self.assertGreaterEqual(r.btn_step.winfo_height(), r.btn_step.winfo_reqheight())
                        self.assertTrue(r.more.scrolls() or r.more.body.winfo_reqheight() <= r.more.canvas.winfo_height())      # nichts verschwindet, es rollt
                        self.assertGreater(r.more.canvas.winfo_height(), 40 * app.scale)

    def test_plenty_of_room_changes_nothing(self):
        app, r = self.app, self.app.report_page
        app.main.select(app.page_rep)
        app.use_discord(False)
        app.minsize(1, 1)
        app.geometry("1000x700")
        app.deiconify()
        self.settle()
        need = r.more.body.winfo_reqheight()
        self.assertLessEqual(r.more.canvas.winfo_height(), need + 1)


if __name__ == "__main__":
    unittest.main()

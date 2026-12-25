"""Fenster an ihrem Platz und Texte im eigenen Fenster (places.py). Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import places  # noqa: E402
from appcase import AppCase  # noqa: E402

MAIN, RIGHT = (0, 0, 1920, 1040, True), (1920, 0, 3840, 1040, False)


class Remember(AppCase):
    def open(self, monitors, size=(300, 200)):
        """Fenster öffnen; Ergebnis: verlangte Lage."""
        win, asked = tk.Toplevel(self.app), []
        with mock.patch.object(places.winhelp, "monitors", lambda: monitors), mock.patch.object(win, "geometry", lambda g=None: asked.append(g) if g else "300x200+0+0"):
            places.remember(self.app, win, "x", size)
        win.destroy()
        return asked[-1] if asked else ""

    def test_place_comes_back_or_goes_to_the_main_monitor(self):
        self.assertEqual(self.open([MAIN, RIGHT]), "300x200")                                 # erstes Mal
        self.app.cfg["windows"] = {"x": {"geometry": "500x400+2000+100", "zoomed": False}}
        self.assertEqual(self.open([MAIN, RIGHT]), "500x400+2000+100")
        self.assertEqual(self.open([MAIN]), "500x400+710+300")                                # zweiter Monitor fehlt
        self.assertEqual(self.app.cfg["windows"]["x"]["geometry"], "500x400+2000+100")        # der gemerkte Platz bleibt
        self.assertEqual(self.open([MAIN, RIGHT], None), "+2000+100")                         # nur die Stelle

    def test_broken_settings_do_no_harm(self):
        for bad in ("Unsinn", {"x": 5}, {"x": {"geometry": None}}, {"x": {"geometry": "abc"}}):
            self.app.cfg["windows"] = bad
            self.assertEqual(self.open([MAIN]), "300x200")

    def test_moving_is_written_down(self):
        win = tk.Toplevel(self.app)
        places.remember(self.app, win, "x", (300, 200))
        self.app.after(900, self.app.quit)
        self.app.mainloop()
        self.assertNotIn("x", self.app.cfg["windows"])                                        # nur geöffnet, nicht verschoben
        win.geometry("420x260+30+40")
        self.app.update()
        self.assertTrue(self.app.cfg["windows"]["x"]["geometry"].startswith("420x260+"))
        win.destroy()


class OwnWindow(AppCase):
    def test_shows_the_same_text_and_only_that(self):
        app, src = self.app, self.app.txt_bug_ai
        app._set_text(src, "eins")
        app.bug_nb.select(1)
        app.own_window()
        win, = app.mirrors.values()
        text = lambda: win.txt.get("1.0", "end-1c")
        self.assertEqual((text(), str(win.txt.cget("state")), win.title()), ("eins", "disabled", "KI-Analyse"))
        src.insert("end", " zwei")
        win.follow()
        self.assertEqual(text(), "eins zwei")
        app._set_text(src, "anderer Fall")
        win.follow()
        self.assertEqual(text(), "anderer Fall")
        app.own_window()
        self.assertEqual(len([w for w in app.winfo_children() if isinstance(w, places.Mirror)]), 1)
        win.destroy()
        self.assertNotIn(win.txt, app.texts)
        app.own_window()
        self.assertTrue(app.mirrors["own_analysis"].winfo_exists())

    def test_preview_of_the_report(self):
        app, r = self.app, self.app.report_page
        r.vars["title"].set("T")
        r._set(r.txt["problem"], "Something is wrong")
        r.preview()
        win = places.mirror(app, r.txt_prev, "own_preview", "Beitrag")
        self.assertIn("Something is wrong", win.txt.get("1.0", "end"))

    def test_tab_without_a_text(self):
        app = self.app
        app.bug_nb.select(app.bug_nb.index("end") - 1)
        app.own_window()
        self.assertEqual(app.mirrors, {})


if __name__ == "__main__":
    unittest.main()

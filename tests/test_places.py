"""Fenster an ihrem Platz und Texte im eigenen Fenster (places.py). Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import places  # noqa: E402
from appcase import AppCase  # noqa: E402

MAIN, RIGHT = (0, 0, 1920, 1040, True), (1920, 0, 3840, 1040, False)


WIDE, LEFT = (0, 0, 3840, 2052, True), (-3456, 0, 0, 1836, False)      # Spocks Bildschirme, Vergrößerung 2,472


def shape(geometry: str) -> tuple[int, ...]:
    return tuple(int(x) for x in places.SHAPE.fullmatch(geometry).groups())


def on(geometry: str, monitor) -> bool:
    """Liegt das Fenster ganz auf diesem Monitor?"""
    w, h, x, y = shape(geometry)
    return monitor[0] <= x and x + w <= monitor[2] and monitor[1] <= y and y + h <= monitor[3]


class Rules(unittest.TestCase):
    APP = SimpleNamespace(scale=2.472, natural=2.472)

    def back(self, geometry, zoomed, monitors, size=(3708, 2224), **more):
        return places.back(self.APP, {"geometry": geometry, "zoomed": zoomed, "scale": 2.472} | more, monitors, size)

    def test_a_maximised_window_comes_back_maximised(self):
        """Der Rand oben liegt bei einem maximierten Fenster außerhalb des Monitors: -41 beim Hauptfenster, -50 beim Testplan, -31 bei den Benchmarks."""
        for geometry, want in (("3840x2001+-2074+-41", LEFT), ("3840x2001+-20+-41", WIDE), ("3456x1785+-3476+-50", LEFT), ("3840x2001+0+-31", WIDE)):
            at, zoomed = self.back(geometry, True, [WIDE, LEFT])
            self.assertTrue(zoomed and on(at, want), (geometry, at))

    def test_the_monitor_itself_counts_more(self):
        at, zoomed = self.back("3840x2001+-2074+-41", True, [WIDE, LEFT], monitor=[0, 0, 3840, 2052])
        self.assertTrue(zoomed and on(at, WIDE), at)
        for gone in ([5, 5, 9, 9], "Unsinn", None, [], {}):
            at, _ = self.back("3840x2001+-2074+-41", True, [WIDE, LEFT], monitor=gone)
            self.assertTrue(on(at, LEFT), (gone, at))

    def test_without_its_monitor_it_goes_to_the_main_one(self):
        for monitors in ([WIDE], [MAIN]):
            at, zoomed = self.back("3456x1785+-3476+-41", True, monitors)
            self.assertTrue(zoomed and on(at, monitors[0]), at)
        self.assertEqual(self.back("800x600+5+5", True, []), ("800x600+5+5", True))      # Monitore unbekannt

    def test_nothing_is_larger_than_its_monitor(self):
        for geometry in ("5945x2113+0+5", "5945x2113+-3400+5", "9000x9000+-9000+0", "3000x3000+100+100", "4000x500+-3400+900"):
            for monitors in ([WIDE, LEFT], [WIDE], [MAIN, RIGHT]):
                w, h, x, y = shape(self.back(geometry, False, monitors)[0])
                self.assertTrue(any(w <= c - a and h <= d - b and a <= x + w // 2 < c for a, b, c, d, _ in monitors), (geometry, monitors, w, h, x, y))

    def test_a_window_that_fits_stays_where_it_was(self):
        self.assertEqual(self.back("800x600+-3000+200", False, [WIDE, LEFT]), ("800x600+-3000+200", False))
        self.assertEqual(self.back("800x600+3700+200", False, [WIDE, LEFT])[0], self.back("800x600+3700+200", False, [WIDE])[0])      # ragt heraus, Mitte fehlt

    def test_nothing_useful_kept(self):
        for bad in ("", "abc", None, 5):
            self.assertEqual(self.back(bad, True, [WIDE]), ("", False))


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

    def test_maximised_on_its_monitor(self):
        app = self.app
        for key in ("x", "main"):
            app.cfg["windows"] = {key: {"geometry": "1920x1010+1912+-41", "zoomed": True}}
            win, asked = tk.Toplevel(app), []
            with mock.patch.object(places.winhelp, "monitors", lambda: [MAIN, RIGHT]), mock.patch.object(win, "state", lambda s=None: asked.append(s) if s else "normal"), \
                    mock.patch.object(win, "geometry", lambda g=None: asked.append(g) if g else "300x200+0+0"):
                self.assertTrue(places.remember(app, win, key, (300, 200), first=key != "main"))
                app.after(200, app.quit)
                app.mainloop()
            self.assertTrue(on(asked[0], RIGHT) and asked[1] == "zoomed", asked)
            win.destroy()

    def test_too_large_gets_smaller(self):
        app = self.app
        win = tk.Toplevel(app)
        win.minsize(900, 700)
        win.geometry("900x700+0+0")
        app.update()
        with mock.patch.object(places.winhelp, "monitors", lambda: [(0, 0, 640, 480, True)]):
            places.fit(app, win)
        app.update()
        self.assertTrue(win.winfo_width() <= 640 and win.winfo_height() <= 480, win.geometry())
        win.destroy()

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_the_monitor_of_a_window(self):
        win = tk.Toplevel(self.app)
        win.geometry("300x200+10+10")
        self.app.update()
        self.assertEqual(places.winhelp.monitor_of(win), places.winhelp.monitors()[0])
        win.destroy()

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

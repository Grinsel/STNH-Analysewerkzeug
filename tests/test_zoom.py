"""Größe der Oberfläche (zoom.py). Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gui  # noqa: E402
import look  # noqa: E402
import zoom  # noqa: E402
from appcase import AppCase  # noqa: E402

MAIN, RIGHT = (0, 0, 1920, 1040, True), (1920, 0, 3840, 1040, False)


class Numbers(unittest.TestCase):
    def test_only_what_fits_on_the_screen(self):
        self.assertEqual(zoom.most((1920, 1040), 1), 150)
        self.assertEqual(zoom.most((1920, 1040), 1.25), 110)
        self.assertEqual(zoom.most((1920, 1040), 1.5), 100)
        self.assertEqual(zoom.most((800, 560), 1), 100)                         # die Größe von Windows geht immer
        self.assertEqual(zoom.most((3840, 2080), 1.5), 150)

    def test_kept_window_grows_and_stays_on_its_monitor(self):
        m = [MAIN, RIGHT]
        self.assertEqual(zoom.grown("800x600+100+50", 1, m), "800x600+100+50")
        self.assertEqual(zoom.grown("800x600+100+50", 1.25, m), "1000x750+100+50")
        self.assertEqual(zoom.grown("800x600+100+50", .8, m), "640x480+100+50")
        self.assertEqual(zoom.grown("1600x900+2200+100", 1.5, m), f"1920x{1040 - zoom.TITLE}+1920+0")
        self.assertEqual(zoom.grown("800x600-5+50", 2, m), "800x600-5+50")      # unbekannte Form: bleibt
        self.assertEqual(zoom.grown("", 2, m), "")
        self.assertEqual(zoom.grown("100x100+9000+0", 2, m), "200x200+9000+0")  # Monitor fehlt, das regelt places.place

    def test_new_start_is_only_the_tool_itself(self):
        with mock.patch.object(zoom.subprocess, "Popen") as go:
            zoom.again()
        self.assertEqual(go.call_args.args[0], [sys.executable, str(zoom.SCRIPT)])
        self.assertTrue(zoom.SCRIPT.is_file())


class Small(AppCase):
    def setUp(self):
        with mock.patch.dict(gui.DEFAULTS, zoom=80):
            super().setUp()
        self.addCleanup(lambda: self.app.tk.call("tk", "scaling", zoom._natural[0]))

    def test_everything_shrinks_together(self):
        app = self.app
        self.assertEqual(app.zoom, 80)
        self.assertAlmostEqual(app.scale / app.natural, .8, places=2)
        row = int(str(app.style.lookup("Treeview", "rowheight")))
        self.assertEqual(row, int(24 * app.scale))
        self.assertLess(tk.font.Font(app, ("Segoe UI", 20)).metrics("linespace"), 38 * app.natural * .9)
        app.tk.call("tk", "scaling", zoom._natural[0])                          # so macht es Tk, wenn man einen Monitor umsteckt
        zoom.hold(app)
        self.assertAlmostEqual(float(app.tk.call("tk", "scaling")), zoom._natural[0] * .8, places=2)

    def test_kept_places_know_their_size(self):
        app = self.app
        app.cfg["windows"] = {"x": {"geometry": "500x400+100+100", "zoomed": False}}      # aus der Zeit vor dieser Einstellung
        with mock.patch.object(gui.winhelp, "monitors", lambda: [MAIN]):
            win = tk.Toplevel(app)
            with mock.patch.object(win, "geometry") as asked:
                gui.places.remember(app, win, "x", (300, 200))
            win.destroy()
        w, h = asked.call_args.args[0].split("+")[0].split("x")
        self.assertEqual((int(w), int(h)), (round(500 * app.scale / app.natural), round(400 * app.scale / app.natural)))


class InTheTool(AppCase):
    def test_choose_and_start_again(self):
        app = self.app
        app.deiconify()
        with mock.patch.object(zoom, "most", lambda room, natural: 150):
            app.show_settings("look")
        w = app._settings
        app.update()
        self.assertEqual((w.cmb_zoom.get(), w.btn_again.winfo_manager()), ("100 %", ""))
        w.cmb_zoom.current(0)
        w.cmb_zoom.event_generate("<<ComboboxSelected>>")
        app.update()
        self.assertEqual((gui.load_config()["zoom"], w.btn_again.winfo_manager()), (80, "pack"))
        app._busy = True
        w._again()
        self.assertTrue(w.winfo_exists() and not app.restart)
        app.start_again()
        self.assertFalse(app.restart)
        app._busy = False
        with mock.patch.object(app, "_on_close") as closed:
            w._again()
        self.assertTrue(app.restart and closed.called and not w.winfo_exists())
        app.restart = False

    def test_the_settings_fit_on_every_allowed_screen(self):
        """Sonst käme man nicht mehr an die Einstellung heran. Die Zahlen stehen in zoom.NEED."""
        app = self.app
        app.deiconify()
        for form in look.FORMS:
            for code in ("de", "en", "fi"):
                app.set_theme(form=form)
                app.set_language(code)
                app.show_settings("look")
                app.update()
                w = app._settings
                w._zoomed()
                got = w.winfo_reqwidth() / app.scale, w.winfo_reqheight() / app.scale
                self.assertTrue(got[0] <= zoom.NEED[0] and got[1] <= zoom.NEED[1], (form, code, got))
                w.close()
        app.set_language("de")


if __name__ == "__main__":
    unittest.main()

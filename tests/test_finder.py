"""Die Suche oben im Fenster (finder.py). Start: python -m unittest discover tests"""
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import areas  # noqa: E402
import finder  # noqa: E402
import look  # noqa: E402
from appcase import AppCase  # noqa: E402


class Sizes(unittest.TestCase):
    def test_no_size_is_read_as_a_number(self):
        """Ab Tk 9 nennt cget Maße auch als „7c“. float() stolperte darüber, und die Fehlerbehandlung gab mitten in einer Analyse alles frei."""
        bad = [f"{f.name}:{n}" for f in Path(finder.__file__).parent.glob("*.py") for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
               if re.search(r"float\(str\([\w.]*cget\(|int\([\w.]*canvas\.cget\(", line)]
        self.assertEqual(bad, [])


class InTheTool(AppCase):
    def names(self, text):
        got = finder.find(self.app, text)
        return [r[0] for r in got] if isinstance(got, list) else got

    def test_every_place_is_found_by_its_name(self):
        app = self.app
        app.set_role("dev")                                  # „Aufgaben“ gibt es nur dort
        app.set_mode("experte")
        for s in app.spots:
            self.assertIn(s.key, self.names(s.name.lstrip("⚙＋💡🔄📊❓🛠🔬✅🎮🪐 ").split(" (")[0]) + [s.key] * (len(finder.find(app, s.name)) >= finder.MOST), s.name)
        self.assertEqual({i.key for a in areas.AREAS for i in a.items} - {s.key for s in app.spots}, set())

    def test_other_words_and_other_languages(self):
        app = self.app
        app.set_mode("experte")
        for text, key in (("großprüfung", "midas"), ("error.log", "log"), ("langsam", "plays"), ("schrift", ""), ("testplan", "plan"), ("übersetzung", "loc")):
            if key:
                self.assertIn(key, self.names(text), text)
        app.set_language("en")
        self.assertIn("plan", self.names("test plan"))
        app.set_language("de")
        self.assertIsInstance(self.names("gibtesnicht"), str)

    def test_go_there(self):
        app = self.app
        app.set_mode("experte")
        finder.go(app, "log")
        self.assertEqual(app.main.select(), str(app.page_log))
        with mock.patch.object(app, "show_testplan") as plan:
            finder.go(app, "plan")
        self.assertEqual(plan.call_count, 1)
        app.set_mode("fortgeschritten")
        with mock.patch("sweep.show") as sweep:
            finder.go(app, "midas")
        self.assertEqual((sweep.call_count, app.mode), (0, "fortgeschritten"))      # wechselt nie von selbst die Stufe
        self.assertIn("Experte", app.var_info.get())

    def test_own_cases(self):
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        (app.CASES / "2026-12-01_100001.json").write_text(json.dumps({"title": "Station baut Modul nicht", "desc": "STH_x.1", "status": "Entwurf"}), encoding="utf-8")
        app.refresh_cases()
        self.assertEqual(self.names("modul baut"), [finder.CASE + "2026-12-01_100001"])
        finder.go(app, finder.CASE + "2026-12-01_100001")
        self.assertEqual(app.case_id(), "2026-12-01_100001")

    def test_the_head_in_every_shape(self):
        app = self.app
        app.set_mode("experte")
        app.geometry("1000x680")
        app.deiconify()
        for form in (look.ROUND, look.SQUARE, look.CLASSIC, look.ROUND):
            app.set_theme(form=form)
            for _ in range(6):
                app.update()
            if form == look.CLASSIC:
                self.assertTrue(app.lbl_mod.winfo_ismapped())
            else:
                self.assertFalse(app.lbl_mod.winfo_ismapped())                                  # er ist auf dem Kopf gezeichnet
                self.assertEqual(app.header.itemcget("mod", "text"), app.lbl_mod.cget("text"))
                self.assertLessEqual(app.header.bbox("mod")[2], app.header.end)
            for w in (app.ent_find, app.btn_role, app.gears[0]):
                self.assertTrue(w.winfo_ismapped(), (form, w))
                self.assertLessEqual(w.winfo_rootx() + w.winfo_width(), app.winfo_rootx() + app.winfo_width() + 1, (form, w))
            self.assertLess(app.area_bar.winfo_y(), 80 * app.scale, form)

    def test_stars_and_gradient_reach_the_search(self):
        app, h = self.app, self.app.header
        app.set_mode("experte")
        app.set_theme("starnight", look.ROUND)
        app.deiconify()
        app.var_mod.set(self.mods["beta"])
        for size in ("1500x860", "1000x680"):
            app.geometry(size)
            for _ in range(8):
                app.update()
            free = [h.left, h.end]
            self.assertGreater(free[1] - free[0], 100 * app.scale, size)
            self.assertAlmostEqual(app.ent_find.winfo_rootx() - h.winfo_rootx(), h.end, delta=30 * app.scale)
            stars, text = [h.bbox(i) for i in h.find_withtag("star")], h.bbox("mod")
            self.assertGreaterEqual(len(stars), 8, size)
            self.assertTrue(all(free[0] - 2 <= x0 and x1 <= free[1] + 2 for x0, _, x1, _ in stars), (size, stars))
            self.assertFalse([b for b in stars if b[0] < text[2] and b[2] > text[0] and b[1] < text[3] and b[3] > text[1]], size)       # nie hinter Schrift
            shades = {h.itemcget(i, "fill") for i in h.find_all() if h.type(i) == "rectangle" and free[0] < h.coords(i)[0] < free[1]}
            self.assertGreater(len(shades), 20, size)

    def test_only_the_name_of_the_mod_is_a_link(self):
        app, h = self.app, self.app.header
        app.set_theme("starnight", look.ROUND)
        app.deiconify()
        for _ in range(8):
            app.update()
        x0, y0, x1, y1 = h.bbox("mod")
        with mock.patch.object(app, "show_settings") as opened:
            for x, want in ((min(x1 + 25, h.end - 3), 0), ((x0 + x1) // 2, 1)):
                h.event_generate("<Motion>", x=x, y=(y0 + y1) // 2)
                h.event_generate("<Button-1>", x=x, y=(y0 + y1) // 2)
                app.update()
                self.assertEqual(opened.call_count, want, x)

    def test_while_something_runs_the_stop_button_takes_the_place(self):
        app, h = self.app, self.app.header
        app.set_theme("starnight", look.ROUND)
        app.deiconify()
        app._set_busy(True, "Läuft")
        app.update()
        self.assertFalse(h.find_withtag("mod"))
        app._set_busy(False)
        app.update()
        self.assertTrue(h.find_withtag("mod"))

    def test_role_and_level(self):
        app = self.app
        app._fill_role()
        m = app.btn_role.menu
        labels = [m.entrycget(i, "label") for i in range(m.index("end") + 1) if m.type(i) == "radiobutton"]
        self.assertEqual(labels, ["Anfänger", "Fortgeschritten", "Experte", "Spieler", "Beta-Tester", "Entwickler"])
        m.invoke(1)
        self.assertEqual(app.mode, "fortgeschritten")
        app._fill_role()
        m.invoke(6)
        self.assertEqual(app.cfg["role"], "dev")
        self.assertIn("Entwickler · Fortgeschritten", app.btn_role.cget("text"))


if __name__ == "__main__":
    unittest.main()

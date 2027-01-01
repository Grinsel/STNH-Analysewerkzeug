"""Die Reiter oben: ziehen, schmaler werden, keiner geht verloren (tabstrip.py). Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import areas  # noqa: E402
import look  # noqa: E402
import tabstrip as ts  # noqa: E402
from appcase import AppCase  # noqa: E402

FULL, SMALL = [100, 120, 80, 140], [30, 30, 30, 30]


class Widths(unittest.TestCase):
    def test_room_for_all(self):
        self.assertEqual(ts.widths(FULL, SMALL, [0] * 4, 0, 500), FULL)
        self.assertEqual(ts.widths(FULL, SMALL, [150, 0, 0, 0], 0, 500), [150, 120, 80, 140])

    def test_from_behind_and_never_the_active_one(self):
        self.assertEqual(ts.widths(FULL, SMALL, [0] * 4, 0, 400), [100, 120, 80, 30])
        self.assertEqual(ts.widths(FULL, SMALL, [0] * 4, 3, 400), [100, 120, 30, 140])
        self.assertEqual(ts.widths(FULL, SMALL, [0] * 4, 1, 10), [30, 120, 30, 30])

    def test_own_widths(self):
        self.assertEqual(ts.widths(FULL, SMALL, [0, 40, 0, 0], 0, 500), [100, 40, 80, 140])      # selbst schmaler gezogen: nur das Symbol
        self.assertEqual(ts.widths(FULL, SMALL, [0, 40, 0, 0], 1, 500), [100, 120, 80, 140])      # aktiv zeigt er seinen ganzen Namen
        self.assertEqual(ts.widths(FULL, SMALL, [0, 5, 0, 0], 0, 500)[1], 30)
        self.assertEqual(ts.widths(FULL, SMALL, [200, 0, 0, 0], 1, 480), [140, 120, 80, 140])      # erst gibt nach, was breiter gezogen war


class InTheTool(AppCase):
    def settle(self):
        for _ in range(6):
            self.app.update()

    def open(self, wide=1000, mode="experte"):
        """Die obere Leiste, die Bereiche."""
        app = self.app
        app.set_mode(mode)
        app.geometry(f"{wide}x680")
        app.deiconify()
        self.settle()
        return app.area_bar

    def fine(self, strip, why):
        """Jeder Reiter ist da, der aktive mit ganzem Namen, die anderen mit Namen oder nur mit Symbol, nie abgeschnitten."""
        now = strip.book.select()
        for page in strip.shown():
            lbl, name = strip.labels[page], strip.name(page)
            text = str(lbl.cget("text"))
            self.assertTrue(lbl.winfo_ismapped(), (why, name))
            self.assertIn(text, (name, name.split(" ")[0]), why)
            if page == now:
                self.assertEqual(text, name, why)
                self.assertGreaterEqual(lbl.winfo_x(), 0, why)
                self.assertLessEqual(lbl.winfo_x() + lbl.winfo_width(), strip.winfo_width() + 1, why)
            plain, lines = name.partition(" ")[2], lbl._tip.text.split("\n")
            self.assertEqual((lines[0] == plain, len(lines)), (text != name, 1 if text == name else 2), why)      # der Name, wenn er abgeschnitten ist, und immer ein Satz dazu
            self.assertGreaterEqual(lbl.winfo_width() + 1, lbl.winfo_reqwidth(), (why, name))

    def test_every_tab_in_every_shape(self):
        app = self.app
        strip = self.open()
        for form in (look.ROUND, look.SQUARE, look.CLASSIC):
            app.set_theme(form=form)
            for code in ("de", "fi"):
                app.set_language(code)
                for page in strip.shown():
                    strip.book.select(page)
                    self.settle()
                    self.fine(strip, (form, code, strip.name(page)))
                    if app.strip.book.needed():                                  # die Einträge des Bereichs in der zweiten Zeile
                        self.assertTrue(app.strip.winfo_ismapped())
                        self.fine(app.strip, (form, code, "innen", strip.name(page)))
                    last = strip.labels[strip.shown()[-1]]
                    self.assertLessEqual(last.winfo_x() + last.winfo_width(), strip.winfo_width() + 1, (form, code))      # bei 1000 Breite passt es ohne Rollen
        app.set_language("de")

    def test_click_and_keys(self):
        strip = self.open()
        pages = strip.shown()
        strip.labels[pages[3]].event_generate("<ButtonPress-1>", x=5, y=5)
        self.settle()
        self.assertEqual(strip.book.select(), pages[3])
        strip.labels[pages[3]].focus_force()
        self.settle()
        strip.labels[pages[3]].event_generate("<Right>")
        self.settle()
        self.assertEqual(strip.book.select(), pages[4])
        self.assertEqual([int(str(strip.labels[p].cget("takefocus"))) for p in pages], [int(p == pages[4]) for p in pages])
        for _ in pages:
            strip._step(-1)
        self.assertEqual(strip.book.select(), pages[4])   # einmal ringsum

    def test_drag_keep_and_reset(self):
        app = self.app
        strip = self.open(1000, "fortgeschritten")
        page = strip.shown()[0]
        lbl = strip.labels[page]
        usual = lbl.winfo_width()
        edge = usual - 2
        lbl.event_generate("<ButtonPress-1>", x=edge, y=5, rootx=500, rooty=50)
        lbl.event_generate("<B1-Motion>", x=edge + 60, y=5, rootx=560, rooty=50)
        lbl.event_generate("<ButtonRelease-1>", x=edge + 60, y=5, rootx=560, rooty=50)
        self.settle()
        self.assertAlmostEqual(lbl.winfo_width(), usual + 60, delta=2)
        self.assertAlmostEqual(app.cfg[ts.KEY][page] * app.scale, usual + 60, delta=2)
        strip._back(type("E", (), {"widget": lbl, "x": lbl.winfo_width() - 1}), page)
        self.settle()
        self.assertEqual((lbl.winfo_width(), app.cfg[ts.KEY]), (usual, {}))
        other = next(p for p in reversed(strip.shown()) if p != strip.book.select())      # der offene zeigt immer seinen Namen
        strip._keep(other, 10)
        strip.layout()
        self.settle()
        self.assertEqual(str(strip.labels[other].cget("text")), strip.name(other).split(" ")[0])
        self.fine(strip, "schmal gezogen")

    def test_carry_an_area_to_another_place(self):
        app = self.app
        strip = self.open()
        first, *_, last = strip.shown()
        lbl, target = strip.labels[first], strip.labels[last]
        lbl.event_generate("<ButtonPress-1>", x=5, y=5, rootx=lbl.winfo_rootx() + 5, rooty=50)
        lbl.event_generate("<B1-Motion>", x=300, y=5, rootx=target.winfo_rootx() + target.winfo_width() - 4, rooty=50)
        lbl.event_generate("<ButtonRelease-1>", x=300, y=5, rootx=target.winfo_rootx(), rooty=50)
        self.settle()
        self.assertEqual(strip.shown()[-1], first)
        self.assertEqual(app.cfg[areas.ORDER][-1], first)
        self.assertGreater(lbl.winfo_x(), target.winfo_x())

    def test_every_page_is_reached_and_the_place_is_kept(self):
        app = self.app
        app.set_role("dev")                                                      # nur dann gibt es alle Seiten
        strip = self.open()
        for key, page in app.areas.pages.items():
            app.main.select(page)                                                # wie überall im Werkzeug
            self.settle()
            self.assertEqual(strip.book.select(), areas.of(key).key)
            self.assertEqual((app.strip.winfo_ismapped(), app.case_bar.winfo_ismapped()), (areas.of(key).key in ("cases", "check", "test", "versions"), areas.of(key).key == "case"))
            if app.strip.winfo_ismapped():
                self.assertEqual("selected" in app.strip.labels[key].state(), True)
        app.main.select(app.page_rep)
        self.settle()
        strip.book.select("cases")
        self.settle()
        app.set_role("tester")
        self.settle()
        self.assertEqual(app.strip.shown(), ["cases"])
        strip.book.select("case")
        self.settle()
        self.assertEqual(app.main.select(), str(app.page_rep))                   # dort, wo man war

    def test_no_page_changes_its_size_when_another_opens(self):
        """Sonst ordnet und malt sich jede Seite beim Wechsel mehrmals, auf einem großen Bildschirm dauerte das fast eine Sekunde."""
        app = self.app
        app.set_role("dev")
        self.open()
        for name in ("starnight", "light"):
            app.set_theme(name, "round" if name == "starnight" else "classic")
            sizes = set()
            for page in app.areas.pages.values():
                app.main.select(page)
                self.settle()
                sizes.add((app.hold.winfo_width(), app.hold.winfo_height()))
            self.assertEqual(len(sizes), 1, (name, sizes))

    def test_windows_and_the_way_to_more(self):
        app = self.app
        strip = self.open(1000, "fortgeschritten")
        self.assertEqual(strip.shown(), [a.key for a in areas.AREAS])            # in jeder Stufe dieselben Orte
        strip.book.select("check")
        self.settle()
        self.assertEqual(app.strip.shown(), ["log", areas.MORE])
        self.assertIn("MIDAS", app.strip.labels[areas.MORE]._tip.text)
        with mock.patch.object(app, "show_testplan") as plan:
            strip.book.select("test")                                            # hier gibt es ohne „Experte“ nur Fenster
        self.assertEqual(plan.call_count, 1)
        app.strip.book.select(areas.MORE)
        self.settle()
        self.assertEqual((app.mode, app.strip.shown()), ("experte", ["log", "loc", "audit", "midas"]))
        self.assertEqual(app.main.select(), str(app.page_log))                   # dieselbe Stelle, nur mit allem

    def test_wheel_when_not_even_the_symbols_fit(self):
        strip = self.open()
        strip.pack_forget()
        strip.place(x=0, y=0, width=260)
        self.settle()
        pages = strip.shown()
        strip.book.select(pages[-1])
        self.settle()
        self.fine(strip, "ganz schmal")
        before = strip.at
        self.assertGreater(before, 0)
        for _ in range(20):
            strip._wheel(type("E", (), {"delta": 120}), "")
        self.settle()
        self.assertEqual((strip.at, strip.labels[pages[0]].winfo_x()), (0, 0))
        for _ in range(20):
            strip._wheel(type("E", (), {"delta": -120}), "")
        self.settle()
        last = strip.labels[pages[-1]]
        self.assertLessEqual(last.winfo_x() + last.winfo_width(), 261)

    def test_broken_settings(self):
        strip = self.open()
        for bad in (None, [], {"case": "viel"}, {"case": -5}, {"case": True}, {"case": 10 ** 9}):
            self.app.cfg[ts.KEY] = bad
            strip.layout()
            self.settle()
            self.fine(strip, bad)


if __name__ == "__main__":
    unittest.main()

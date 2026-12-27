"""Waagerechter Rollbalken (widetable.py). Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
import unittest.mock
from pathlib import Path
from tkinter import ttk
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import widetable  # noqa: E402
from appcase import AppCase  # noqa: E402


class Share(unittest.TestCase):
    def test_everything_fits(self):
        got = widetable.share(1000, [(300, 100, 300), (60, 40, 0), (400, 200, 400)])
        self.assertEqual(got[1], 60)
        self.assertGreater(got[0], 300)
        self.assertLessEqual(sum(got), 1000)
        self.assertGreaterEqual(sum(got), 998)

    def test_last_column_gets_what_it_needs(self):
        self.assertEqual(widetable.share(600, [(300, 900, 300), (60, 40, 0), (400, 1500, 400)]), [300, 60, 1500])
        self.assertEqual(widetable.share(200, [(300, 90, 300), (110, 700, 0)]), [90, 700])

    def test_free_room_goes_to_cut_texts_first(self):
        self.assertEqual(widetable.share(1000, [(300, 500, 300), (100, 900, 0), (200, 100, 200)]), [500, 400, 100])


class InTheTool(AppCase):
    def make(self, width, *rows, **kw):
        w = tk.Toplevel(self.app)
        w.geometry(f"{width}x300")
        t = self.app._tree(w, (("name", "Titel", 200, True), ("n", "Texte", 50, False), ("why", "Grund", 200, True)), **kw)
        for r in rows:
            t.insert("", "end", values=r)
        self.settle(w, t)
        return w, t

    def settle(self, w, t):
        w.update()
        if t.wide._job:
            t.after_cancel(t.wide._job)
        t.wide.layout()
        w.update()

    def left(self, t):
        """So viele Pixel ist die Tabelle nach rechts gerollt."""
        return round(t.xview()[0] * sum(int(t.column(c, "width")) for c in t["columns"]))

    def test_tilting_the_wheel_moves_a_real_step(self):
        w, t = self.make(400, ("a", 1, "Ein sehr langer Grund. " * 40))
        step = round(widetable.TILT * self.app.scale)
        for turns, want in ((1, 1), (2, 3), (-1, 2)):
            t.event_generate("<Shift-MouseWheel>", delta=-120 * turns, x=20, y=60)
            w.update()
            self.assertAlmostEqual(self.left(t), want * step, delta=2)
        t.event_generate("<Shift-MouseWheel>", delta=120 * 50, x=20, y=60)
        w.update()
        self.assertEqual(t.xview()[0], 0)
        t.event_generate("<Shift-MouseWheel>", delta=-120 * 200, x=20, y=60)
        w.update()
        self.assertEqual(t.xview()[1], 1)

    def test_tilting_does_nothing_when_all_fits(self):
        w, t = self.make(700, ("a", 1, "kurz"))
        t.event_generate("<Shift-MouseWheel>", delta=-120, x=20, y=60)
        w.update()
        self.assertEqual(tuple(t.xview()), (0, 1))

    def test_turning_the_wheel_still_goes_down(self):
        w, t = self.make(400, *[("a", n, "Ein sehr langer Grund. " * 40) for n in range(80)])
        t.event_generate("<MouseWheel>", delta=-120, x=20, y=60)
        w.update()
        self.assertGreater(t.yview()[0], 0)
        self.assertEqual(t.xview()[0], 0)

    def test_small_steps_of_a_touchpad_count(self):
        self.assertEqual([widetable.pixels(d) for d in (-120, 120, -1, 1, 0)], [60, -60, 1, -1, 0])
        self.assertEqual(widetable.pixels(-120, 2.25), 135)

    def test_bar_only_when_something_does_not_fit(self):
        long = "Das ist ein sehr langer Grund, der nie und nimmer in ein schmales Fenster passt. " * 3
        w, t = self.make(700, ("a", 1, "kurz"))
        self.assertFalse(t.wide.bar.winfo_manager())
        row = t.insert("", "end", values=("b", 2, long))
        self.settle(w, t)
        self.assertTrue(t.wide.bar.winfo_manager())
        self.assertGreater(int(t.column("why", "width")), 1000)
        self.assertLess(t.xview()[1], 1)                     # es gibt wirklich etwas zu rollen
        t.xview_moveto(1)
        t.item(row, values=("b", 2, "kurz"))
        self.assertIsNotNone(t.wide._job)
        self.settle(w, t)
        self.assertFalse(t.wide.bar.winfo_manager())
        self.assertEqual(t.xview(), (0, 1))

    def test_reading_does_not_measure_again(self):
        _, t = self.make(700, ("a", 1, "kurz"))
        row = t.get_children()[0]
        t.item(row), t.item(row, "values"), t.set(row), t.set(row, "why")
        self.assertIsNone(t.wide._job)
        t.set(row, "why", "neu")
        self.assertIsNotNone(t.wide._job)

    def test_dragged_column_keeps_its_width(self):
        w, t = self.make(900, ("a" * 200, 1, "kurz"))
        with unittest.mock.patch.object(t, "identify_region", lambda x, y: "separator"):
            t.wide._press(SimpleNamespace(x=1, y=1))
        t.column("name", width=123)
        t.wide._release(None)
        self.settle(w, t)
        self.assertEqual(int(t.column("name", "width")), 123)

    def line(self, t, col="name"):
        """(x, y) einer Trennlinie, wo Tk sie zu fassen bekommt"""
        y = next(y for y in range(40) if t.identify_region(20, y) == "heading") + 3
        x = next(x for x in range(5, t.winfo_width()) if t.identify_region(x, y) == "separator" and t.table.column_at(x) == col)
        return x, y

    def test_double_click_on_the_line_fits_the_column(self):
        w, t = self.make(900, ("a" * 60, 1, "kurz"), name="probe")
        t.column("name", width=80)
        w.update()
        x, y = self.line(t)
        self.assertEqual(t.wide._double(SimpleNamespace(x=x, y=y)), "break")
        self.settle(w, t)
        self.assertEqual(int(t.column("name", "width")), t.wide.needs()["name"])
        self.assertIsNone(t.wide._double(SimpleNamespace(x=20, y=y + 40)))      # auf einer Zeile gehört der Doppelklick der Seite
        _, again = self.make(900, ("a", 1, "kurz"), name="probe")
        self.assertEqual(again.wide.own, {"name": t.wide.own["name"]})          # gemerkt, je Tabelle
        _, other = self.make(900, ("a", 1, "kurz"), name="andere")
        self.assertEqual(other.wide.own, {})
        t.wide.reset()
        self.assertEqual((t.wide.own, self.app.cfg["tables"]), ({}, {}))

    def test_line_is_easy_to_grab(self):
        w, t = self.make(900, ("a", 1, "kurz"))
        x, y = self.line(t)
        self.assertEqual(t.identify_region(x - 5, y), "heading")
        self.assertEqual(t.wide.edge(x - 5, y), x)
        self.assertIsNone(t.wide.edge(20, y))
        self.assertIsNone(t.wide.edge(x, y + 60))

    def test_heading_stands_above_its_cells(self):
        a = self.app
        for t in (a.tree, a.bug_tree, a.cases_page.tree, a.audit_page.tree, a.log_page.tree, a.deps_page.tree, a.news_page.tree):
            for c in t.table.cols:
                self.assertEqual(str(t.heading(c, "anchor")), str(t.column(c, "anchor")), (str(t), c))
        side = {c: str(a.cases_page.tree.column(c, "anchor")) for c in a.cases_page.tree["columns"]}
        self.assertEqual({c for c, s in side.items() if s == "center"}, {"status", "kind", "adds", "day", "link", "where", "repo", "who"})

    def test_menu_of_a_heading(self):
        _, t = self.make(900, ("a", 1, "kurz"))
        m = t.table.head_menu("name")
        self.assertEqual([m.entrycget(i, "label") for i in range(3)], ["Breite anpassen", "Alle Breiten anpassen", "Breiten zurücksetzen"])
        m.invoke(1)
        self.assertEqual(set(t.wide.own), {"name", "n", "why"})

    def test_typing_still_looks_in_the_main_column(self):
        _, t = self.make(700, ("zebra", 1, "x"), ("apfel", 2, "z"))
        self.assertEqual(t.table.main, "name")
        t.table.jump("z")
        self.assertEqual(t.set(t.selection()[0], "name"), "zebra")

    def test_every_list_but_the_test_plan(self):
        a = self.app
        for t in (a.tree, a.bug_tree, a.cases_page.tree, a.audit_page.tree, a.log_page.tree, a.deps_page.tree):
            self.assertTrue(hasattr(t, "wide"), t)
        self.assertFalse(hasattr(a._tree(ttk.Frame(a), (("x", "X", 50, True),), wide=False), "wide"))


if __name__ == "__main__":
    unittest.main()

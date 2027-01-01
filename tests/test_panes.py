"""Ziehbare Grenzen: Mindestgrößen, Mitgeschobenes kommt zurück. Start: python -m unittest discover tests"""
import sys
import time
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import font as tkfont
from tkinter import ttk

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import panes  # noqa: E402
from appcase import AppCase  # noqa: E402


class Reckoning(unittest.TestCase):
    def test_everything_fits(self):
        self.assertEqual(panes.settle([100, 200], [50, 50, 50], 400, 10), [100, 200])

    def test_a_dragged_sash_pushes_the_others_only_as_far_as_needed(self):
        self.assertEqual(panes.settle([300, 200], [50, 50, 50], 400, 10, 0), [280, 340])
        self.assertEqual(panes.settle([100, 5], [50, 50, 50], 400, 10, 1), [50, 110])
        self.assertEqual(panes.settle([150, 200], [50, 50, 50], 400, 10, 0), [150, 210])

    def test_always_the_least(self):
        for room in (150, 200, 401, 999):
            for a in range(-50, room + 60, 17):
                for b in range(-50, room + 60, 17):
                    for moved in (None, 0, 1):
                        x, y = panes.settle([a, b], [40, 50, 30], room, 6, moved)
                        self.assertTrue(x >= 40 and y - x - 6 >= 50 and room - y - 6 >= 30, (room, a, b, moved, x, y))

    def test_too_little_room_is_shared(self):
        self.assertEqual(panes.fair([100, 200, 100], 200), [50, 100, 50])
        x, y = panes.settle([500, 900], [100, 200, 100], 212, 6)
        self.assertEqual((x, y), (50, 156))


class Needs(AppCase):
    def test_counted_from_what_is_in_it(self):
        app = self.app
        box = ttk.Frame(app, padding=7)
        ttk.Label(box, text="Überschrift").pack(pady=(3, 4))
        row = ttk.Frame(box)
        row.pack(fill="x")
        ttk.Button(row, text="A").pack(side="left")
        ttk.Button(row, text="B").pack(side="right")
        t = tk.Text(box, height=12)
        t.pack(fill="both", expand=True)
        tree = ttk.Treeview(box, height=9)
        tree.pack()
        app.update_idletasks()
        line = tkfont.Font(font=t.cget("font")).metrics("linespace")
        high = int(float(str(ttk.Style(app).lookup("Treeview", "rowheight"))))
        for rows, lines in panes.STEPS:
            self.assertEqual(panes.need(box, rows, lines), box.winfo_reqheight() - (12 - lines) * line - (9 - rows) * high)
        self.assertEqual(panes.need(ttk.Frame(app, height=33)), 33)


class InTheTool(AppCase):
    def test_every_window_with_a_sash_keeps_its_parts(self):
        """Alle Seiten: Die Grenze ganz an beide Enden ziehen, danach ist jeder Teil noch da."""
        app = self.app
        app.geometry("980x700")         # passt auf den kleinen Bildschirm bei GitHub, sonst ändert sich die Breite mittendrin
        app.deiconify()
        app.show_step(2)
        app.update()
        found, todo = [], [app]
        while todo:
            w = todo.pop()
            todo += w.winfo_children()
            if isinstance(w, ttk.PanedWindow):
                found.append(w)
        self.assertGreater(len(found), 6)
        for pan in found:
            held = getattr(pan, "panes_kept", None)
            self.assertIsNotNone(held, pan)
            w = pan
            while w is not app:                              # die Seite nach vorn holen, auf der sie liegt
                book = w.master
                if isinstance(book, ttk.Notebook):
                    book.select(w)
                w = book
            seen, quiet, end = None, 0, time.time() + 8
            while (quiet < 5 or app._busy) and time.time() < end:           # bis Umbrüche und Spalten der Seite ihren Platz haben
                now = held.at(), held.room()
                quiet, seen = quiet + 1 if now == seen else 0, now
                for _ in range(5):
                    app.update()
                    time.sleep(.02)
            before = held.at()
            if not pan.winfo_viewable():
                continue
            for to in (5000, -5000):
                at = held.at()[0] + 1
                pt = lambda v: {"x": v, "y": 20} if held.flat else {"x": 20, "y": v}
                pan.event_generate("<ButtonPress-1>", time=1000 if to > 0 else 5000, **pt(at))      # weit auseinander, sonst wäre es ein Doppelklick
                pan.event_generate("<B1-Motion>", **pt(at + to))
                app.update()
                size = [p.winfo_width() if held.flat else p.winfo_height() for p in held.parts()]
                self.assertTrue(all(a >= b - 1 for a, b in zip(size, panes.fair(held.mins(), held.room() - held.thick() * len(held.at())))), (pan, to, size, held.mins()))
                pan.event_generate("<B1-Motion>", **pt(at))
                pan.event_generate("<ButtonRelease-1>", **pt(at))
                app.update()
                self.assertEqual(held.at(), before, (pan, to, held.room(), held.mins(), size, [p.winfo_reqwidth() for p in held.parts()]))


if __name__ == "__main__":
    unittest.main()

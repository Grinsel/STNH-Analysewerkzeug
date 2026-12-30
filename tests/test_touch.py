"""Mit dem Finger blättern (touch.py). Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import touch  # noqa: E402
from appcase import AppCase  # noqa: E402


class Swiping(AppCase):
    def setUp(self):
        super().setUp()
        self.win = tk.Toplevel(self.app)
        self.win.geometry("400x300+0+0")
        self.picked = []

    def drag(self, w, y0, y1, steps=6):
        w.event_generate("<ButtonPress-1>", x=60, y=y0)
        for n in range(1, steps + 1):
            w.event_generate("<B1-Motion>", x=60, y=y0 + (y1 - y0) * n // steps)
        w.event_generate("<ButtonRelease-1>", x=60, y=y1)
        self.app.update()

    def list(self):
        tree = self.app._tree(self.win, (("a", "Titel", 300, True),), sort=False)
        for g in range(6):
            tree.insert("", "end", iid=f"g{g}", values=(f"Gruppe {g}",), open=True)
            for n in range(20):
                tree.insert(f"g{g}", "end", iid=f"{g}.{n}", values=(f"Punkt {n}",))
        touch.Swipe(tree)
        self.app.update()
        tree.selection_set("0.1")
        self.app.update()
        tree.bind("<<TreeviewSelect>>", lambda e: self.picked.append(tree.selection()))
        return tree

    def test_swiping_the_list_selects_nothing(self):
        tree = self.list()
        self.drag(tree, 250, 100)
        self.assertGreater(tree.yview()[0], 0)
        self.assertEqual((tree.selection(), self.picked), (("0.1",), []))
        first = tree.identify_row(60)
        self.drag(tree, 100, 260)
        self.assertEqual(tree.yview()[0], 0)
        self.assertNotEqual(tree.identify_row(60), first)
        self.assertEqual(self.picked, [])

    def test_the_list_follows_the_finger(self):
        tree = self.list()
        row, high = tree.identify_row(250), tree.bbox("0.1")[3]
        self.drag(tree, 250, 250 - 5 * high)
        self.assertEqual(tree.identify_row(250 - 5 * high), row)

    def test_tapping_selects_also_with_a_shaky_finger(self):
        tree = self.list()
        x, y, w, h = tree.bbox("0.4")
        self.drag(tree, y + h // 2, y + h // 2 + 4)
        self.assertEqual((tree.selection(), self.picked), (("0.4",), [("0.4",)]))
        self.assertEqual(tree.yview()[0], 0)

    def test_double_click_still_folds(self):
        tree = self.list()
        x, y, w, h = tree.bbox("g0")
        for seq in ("<ButtonPress-1>", "<ButtonRelease-1>", "<ButtonPress-1>", "<ButtonRelease-1>"):
            tree.event_generate(seq, x=60, y=y + 5)
        self.app.update()
        self.assertFalse(tree.item("g0", "open"))

    def test_text_scrolls_with_the_finger_and_marks_with_the_mouse(self):
        t = self.app._textbox(self.win)
        t.master.pack(fill="both", expand=True)
        t.insert("1.0", "\n".join(f"Zeile {n}" for n in range(200)))
        t.see("1.0")
        touch.Swipe(t)
        self.app.update()
        self.addCleanup(self.app.texts.remove, t)
        with mock.patch.object(touch, "by_finger", lambda: True):
            self.drag(t, 250, 100)
            self.assertGreater(t.yview()[0], 0)
            self.assertEqual(t.tag_ranges("sel"), ())
        t.yview_moveto(0)
        self.app.update()
        with mock.patch.object(touch, "by_finger", lambda: False):
            self.drag(t, 100, 150)
        self.assertEqual(len(t.tag_ranges("sel")), 2)

    def test_the_test_plan_has_it_with_a_wide_bar(self):
        self.app.show_testplan()
        win = self.app._testplan
        self.assertEqual(len(win.swipes), 4)
        bars = [b for s in win.swipes if s is not win.panel.swipe for b in s.w.master.winfo_children() if isinstance(b, ttk.Scrollbar)]
        self.app.update()
        self.assertEqual({str(b.cget("style")) for b in bars}, {touch.BAR})
        win.geometry("620x900+0+0")
        win.deiconify()
        self.app.update()
        self.assertGreaterEqual(min(b.winfo_width() for b in bars), int(28 * self.app.scale))  # auch im schmalen Fenster ganz zu sehen
        self.assertGreaterEqual(min(b.winfo_reqwidth() for b in bars), int(28 * self.app.scale))


if __name__ == "__main__":
    unittest.main()

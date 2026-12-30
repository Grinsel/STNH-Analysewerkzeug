"""Mit Tab durch die Felder (tabkey.py). Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import tabkey  # noqa: E402
from appcase import AppCase  # noqa: E402


class Reading(unittest.TestCase):
    def names(self, *rows):
        return "".join(x[4] for x in tabkey.read([(*r[1:], r[0]) for r in rows]))

    def test_rows_then_columns(self):
        self.assertEqual(self.names(("c", 0, 30, 90, 40), ("b", 50, 0, 90, 20), ("a", 0, 2, 40, 18)), "abc")
        # links zwei Felder untereinander, rechts daneben ein hohes: erst die linke Spalte
        self.assertEqual(self.names(("c", 100, 0, 200, 90), ("b", 0, 50, 90, 90), ("a", 0, 0, 90, 40)), "abc")
        self.assertEqual(self.names(("b", 0, 19, 90, 40), ("a", 0, 0, 90, 21)), "ab")       # zwei Pixel Überlappung stören nicht
        self.assertEqual(self.names(), "")


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.app.deiconify()

    def seen(self, page) -> list:
        """Alle Felder zum Ausfüllen, die auf dieser Seite zu sehen sind."""
        out, todo = [], [page]
        while todo:
            w = todo.pop()
            todo += w.winfo_children()
            if isinstance(w, (tk.Text, ttk.Entry, ttk.Combobox)) and w.winfo_viewable() and "disabled" not in str(w.cget("state")):
                out.append(w)
        return out

    def walk(self, start):
        """Einmal rundherum, vor und zurück."""
        rows = tabkey.order(start)
        there, w = [], rows[0]
        for _ in rows:
            there.append(w)
            w = tabkey.go(w, 1)
        self.assertIs(w, rows[0])                                               # am Ende wieder vorn
        back = []
        for _ in rows:
            w = tabkey.go(w, -1)
            back.append(w)
        self.assertEqual(back[::-1], there)
        return there

    def test_every_field_at_every_level(self):
        app = self.app
        for mode in ("anfaenger", "fortgeschritten", "experte"):
            app.set_mode(mode)
            pages = [None] if mode == "anfaenger" else [app.page_bug, app.page_rep, app.page_cases]
            for page in pages:
                if page:
                    app.main.select(page)
                app.update()
                there = self.walk(app)
                self.assertEqual(len(there), len(set(there)))
                missing = [str(w) for w in self.seen(app) if w not in there]
                self.assertEqual(missing, [], (mode, page))

    def test_the_beginner_reads_from_top_to_bottom(self):
        app = self.app
        app.set_mode("anfaenger")
        app.update()
        b = app.beginner
        rows = [w for w in self.walk(app) if str(w).startswith(str(b.pages[0])) and isinstance(w, (tk.Text, ttk.Entry))]
        self.assertEqual(rows[:2], [b.needs["title"][1], b.txt])
        tops = [w.winfo_rooty() for w in rows]
        self.assertEqual(set(rows), set(self.seen(b.pages[0])))                 # je nach Höhe des Bildschirms passen nicht alle sechs hinein
        self.assertGreaterEqual(len(rows), 5)
        self.assertTrue(all(a <= b + 4 for a, b in zip(tops, tops[1:])), tops)
        self.assertLess(rows[2].winfo_rootx(), rows[3].winfo_rootx())

    def test_no_tab_in_the_text_but_in_the_editor(self):
        app = self.app
        app.set_mode("anfaenger")
        app.update()
        t = app.beginner.txt
        self.assertTrue(t.bind("<Tab>"))
        for state, stays in ((0, False), (1, False), (4, True)):                # Strg + Tab gehört den Reitern
            self.assertEqual(tabkey._move(SimpleNamespace(widget=t, state=state), 1) is None, stays)
        self.assertEqual(t.get("1.0", "end-1c"), "")
        self.assertNotIn("tabkey", (Path(tabkey.__file__).parent / "scriptedit.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

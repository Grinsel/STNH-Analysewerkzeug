"""Schilder und Marken laufen beim Rollen mit (skin.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from tkinter import ttk
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases  # noqa: E402
import look  # noqa: E402
import skin  # noqa: E402
from appcase import AppCase  # noqa: E402


class Fit(unittest.TestCase):
    def test_what_fits(self):
        for text, room, want in (("abc", 3, "abc"), ("abcdef", 4, "abc…"), ("ab cd", 4, "ab…"), ("abc", 1, ""), ("abc", 0, ""), ("", 5, "")):
            self.assertEqual(skin.fit(text, room, len), want, (text, room))


class InTheTool(AppCase):
    N = 90

    def setUp(self):
        super().setUp()
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        for n in range(self.N):
            d = {"when": "2026-12-10 12:00", "title": f"Fall {n} mit einem ziemlich langen Titel", "desc": "x", "status": cases.STATUS[n % len(cases.STATUS)], "verdict": ("BESTÄTIGT", "WIDERLEGT", "")[n % 3], "analysis": "x"}
            (app.CASES / f"2026-12-10_12{n // 60:02d}{n % 60:02d}.json").write_text(json.dumps(d), encoding="utf-8")
        app.set_mode("experte")
        app.geometry("1000x680")
        app.deiconify()
        app.main.select(app.page_cases)
        app.refresh_cases()
        self.page = app.cases_page
        self.page.fill()
        self.settle()

    def settle(self):
        for _ in range(6):
            self.app.update()
            time.sleep(.02)

    def painted(self):
        """Zeile -> (y in der Tabelle, Texte, Bilder), so wie gemalt."""
        sk, c = self.page.skin, self.page.skin.canvas
        out = {}
        for n, row in sk.rows.items():
            texts = [(c.itemcget(i, "text"), *c.coords(i), "pill" in c.gettags(i)) for i in c.find_withtag(f"r{n}") if c.type(i) == "text"]
            pics = [c.coords(i) for i in c.find_withtag(f"r{n}") if c.type(i) == "image"]
            out[row] = texts, pics
        return out

    def right(self, why):
        """Was gemalt ist, liegt genau dort, wo die Tabelle darunter dieselbe Zeile hat, und keine sichtbare Zeile fehlt."""
        sk, tree = self.page.skin, self.page.tree
        self.assertEqual(sk.off, "", why)
        got, top, left = self.painted(), sk.canvas.winfo_y(), sk.canvas.winfo_x()
        seen = [r for r in tree.get_children() if tree.bbox(r)]
        self.assertTrue(seen)
        for row in seen:
            self.assertIn(row, got, why)
            box = tree.bbox(row)
            texts, pics = got[row]
            self.assertTrue(texts, why)
            for text, x, y, _ in texts:
                self.assertTrue(box[1] <= y + top < box[1] + box[3], (why, row, text, y + top, box))
            status = next((t for t in texts if t[3]), None)
            if self.app.look.modern and look.pill(self.page.shown[row].status):
                cell = tree.bbox(row, "status")
                if cell and cell[0] >= 0:
                    self.assertTrue(status and pics, why)
                    self.assertTrue(cell[0] <= status[1] + left <= cell[0] + cell[2], why)
                    self.assertTrue(tree.set(row, "status").startswith(status[0].rstrip("… ▾")), why)      # immer auch ein Wort
            else:
                self.assertFalse(pics, why)

    def test_nothing_lags_behind_while_scrolling(self):
        app, tree, sk = self.app, self.page.tree, self.page.skin
        bar = next(w for w in tree.master.winfo_children() if isinstance(w, ttk.Scrollbar) and str(w.cget("orient")) == "vertical")
        moves = (lambda: sk.canvas.event_generate("<MouseWheel>", delta=-120, x=50, y=50), lambda: tree.yview_scroll(1, "pages"), lambda: tree.tk.call(*tree.tk.splitlist(bar.cget("command")), "moveto", .5), lambda: tree.see(tree.get_children()[-1]),
                 lambda: sk.canvas.event_generate("<MouseWheel>", delta=120, x=50, y=50), lambda: tree.yview_moveto(0))
        for form in (look.SQUARE, look.ROUND, look.CLASSIC):
            app.set_theme("starnight", form)
            self.settle()
            self.assertTrue(sk.canvas.winfo_ismapped())
            self.right((form, "vorher"))
            for n, move in enumerate(moves):
                before = tree.yview()
                move()
                app.update_idletasks()                       # so, wie es gleich danach zu sehen ist: Die Schilder sind da und liegen richtig
                self.assertNotEqual(tree.yview(), before, n)
                self.right((form, n))

    def test_mouse_reaches_the_table(self):
        app, tree, sk = self.app, self.page.tree, self.page.skin
        rows = tree.get_children()
        p = mock.patch.object(self.page, "pick_status")                       # ein Klick aufs Schild klappt ein echtes Menü auf, es hielte den Test an
        p.start()
        self.addCleanup(p.stop)
        at = lambda n: (60, tree.bbox(rows[n])[1] - sk.canvas.winfo_y() + 5)

        def click(n, state=0, seq="<ButtonPress-1>"):
            x, y = at(n)
            sk.canvas.event_generate(seq, x=x, y=y, state=state)
            sk.canvas.event_generate("<ButtonRelease-1>", x=x, y=y, state=state)
            app.update()
        click(2)
        self.assertEqual(tree.selection(), (rows[2],))
        self.assertIn(str(app.focus_get_safe()), ("None", str(tree)))      # den Fokus bekommt die Tabelle, nie die Fläche
        click(4, state=0x4)
        self.assertEqual(set(tree.selection()), {rows[2], rows[4]})
        click(6, state=0x1)
        self.assertIn(rows[5], tree.selection())
        back = sk._look["sel"]
        n = tree.get_children().index(rows[5])
        self.assertIn(back, [sk.canvas.itemcget(i, "fill") for i in sk.canvas.find_withtag(f"r{n}") if sk.canvas.type(i) == "rectangle"])
        menus = []
        with mock.patch.object(self.page, "_menu", menus.append):
            tree.bind("<Button-3>", self.page._menu)
            sk.canvas.event_generate("<ButtonPress-3>", x=60, y=at(1)[1])
        self.assertEqual(len(menus), 1)
        with mock.patch.object(self.page, "open_case") as opened:
            x, y = at(3)
            for t in (1000, 1050):
                sk.canvas.event_generate("<ButtonPress-1>", x=x, y=y, time=t)
                sk.canvas.event_generate("<ButtonRelease-1>", x=x, y=y, time=t + 10)
            app.update()
        opened.assert_called_once()

    def test_follows_every_change(self):
        app, page, tree = self.app, self.page, self.page.tree
        first = tree.get_children()[0]
        page.sort_by("status")
        self.settle()
        self.assertNotEqual(tree.get_children()[0], first)
        self.right("sortiert")
        page.var_search.set("Fall 7")
        self.settle()
        self.assertLess(len(tree.get_children()), 20)
        self.right("gesucht")
        page.var_search.set("gibt es nicht")
        self.settle()
        self.assertFalse(page.skin.canvas.winfo_ismapped())      # nichts da: Hinweise der Tabelle sind zu sehen
        page.var_search.set("")
        self.settle()
        self.right("wieder alle")
        tree.table.hide("kind", "plan")
        self.settle()
        self.right("Spalten ausgeblendet")
        tree.column("status", width=60)
        page.skin.later()
        self.settle()
        self.right("schmale Spalte")
        tree.table.move("status", len(tree.table.shown_cols()))
        self.settle()
        tree.xview_moveto(1)
        app.update_idletasks()
        self.right("nach rechts gerollt")
        for theme in ("light", "black"):
            app.set_theme(theme)
            self.settle()
            self.assertEqual(page.skin.canvas.cget("bg"), app.pal["field"])
            self.right(theme)

    def test_trouble_shows_the_plain_table(self):
        sk = self.page.skin
        with mock.patch.object(sk, "_columns", side_effect=RuntimeError("Probe")):
            sk.later()
            self.settle()
        self.assertEqual((sk.off, sk.canvas.winfo_ismapped()), ("Probe", 0))
        self.assertNotEqual(str(self.page.tree.cget("style")), skin.BARE)      # sonst stünde nichts in den Zellen
        self.page.fill()
        self.settle()
        self.assertTrue(self.page.tree.get_children())


if __name__ == "__main__":
    unittest.main()

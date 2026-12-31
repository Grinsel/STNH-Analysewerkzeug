"""Der senkrechte Rollbalken (bars.py) ist überall ganz zu sehen. Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bars  # noqa: E402
import look  # noqa: E402
from appcase import AppCase  # noqa: E402


def every(w):
    for c in w.winfo_children():
        yield c
        yield from every(c)


class Bars(AppCase):
    def show(self, w):
        """Alle Reiter nach vorn holen, in denen w steckt."""
        while w is not self.app:
            up = w.master
            if isinstance(up, ttk.Notebook) and str(w) in up.tabs():
                up.select(w)
            w = up

    def beside(self, w) -> "ttk.Scrollbar | None":
        return next((b for b in w.master.winfo_children() if isinstance(b, ttk.Scrollbar) and str(b.cget("orient")) == "vertical"), None)

    def test_every_table_in_every_tab_has_its_full_bar(self):
        app = self.app
        app.geometry("1000x660+0+0")
        app.deiconify()
        app.show_step(2)
        app.update()
        seen, wide = 0, round(bars.WIDE * app.scale)
        for form in (look.ROUND, look.CLASSIC):
            app.cfg["form"] = form
            app.apply_theme()
            for tree in [w for w in every(app) if isinstance(w, ttk.Treeview) and w.winfo_toplevel() is app]:
                self.show(tree)
                app.update()
                if not tree.winfo_ismapped():                                    # gehört zu einem Bereich, der gerade eingeklappt ist
                    continue
                bar = self.beside(tree)
                self.assertIsNotNone(bar, str(tree))
                seen += 1
                self.assertTrue(bar.winfo_ismapped(), str(tree))
                self.assertGreaterEqual(bar.winfo_width(), wide, str(tree))
                self.assertLessEqual(bar.winfo_x() + bar.winfo_width(), tree.master.winfo_width(), str(tree))
        self.assertGreater(seen, 12)

    def test_the_bar_comes_first_and_grows_with_the_scale(self):
        win = tk.Toplevel(self.app)
        self.addCleanup(win.destroy)
        fr = ttk.Frame(win)
        fr.pack(fill="both", expand=True)
        tree = ttk.Treeview(fr, columns=("a",), show="headings")
        tree.column("a", width=2000, stretch=False)
        bar = bars.upright(tree)
        win.geometry("200x200+0+0")
        self.app.update()
        self.assertEqual(bar.winfo_width(), bar.winfo_reqwidth())
        before = bar.winfo_reqwidth()
        self.app.scale *= 2
        self.app.look.apply()
        self.app.update()
        self.assertGreaterEqual(bar.winfo_reqwidth(), before * 2 - 4)
        self.assertNotEqual(str(self.app.style.lookup("Vertical.TScrollbar", "background")), self.app.pal["button"])


if __name__ == "__main__":
    unittest.main()

"""Linke Spalte der Fehlersuche (column.py): nichts abgeschnitten, Trennlinien, einklappen. Start: python -m unittest discover tests"""
import sys
import time
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import column  # noqa: E402
from appcase import AppCase  # noqa: E402


class Share(unittest.TestCase):
    def test_least_first_then_wishes_rest_to_the_last(self):
        self.assertEqual(column.share(100, [50, 60, 70], [80, 60, 70]), [50, 60, 70])        # zu wenig: es wird gerollt
        self.assertEqual(column.share(200, [50, 60, 70], [80, 60, 70]), [70, 60, 70])
        self.assertEqual(column.share(400, [50, 60, 70], [80, 60, 70]), [80, 60, 260])
        self.assertEqual(column.share(400, [50, 60, 70], [10, 60, 70]), [50, 60, 290])       # kleiner als nötig geht nicht


class Layout(AppCase):
    def size(self, w, h):
        app = self.app
        app.minsize(1, 1)
        app.maxsize(6000, 4000)
        app.geometry(f"{int(w * app.scale)}x{int(h * app.scale)}+0+0")
        app.deiconify()
        self.wait()

    def wait(self, seconds=0.4):
        end = time.time() + seconds
        while time.time() < end:
            self.app.update()
            time.sleep(0.01)
        while self.app.hold._job is not None:                                                 # beim Ziehen ordnet sich der Inhalt erst, wenn kurz Ruhe ist
            self.app.update()
            time.sleep(0.01)
            if self.app.hold._job is None:
                self.wait(seconds)

    def test_the_width_is_fixed_before_it_was_ever_seen(self):
        app = self.app
        for canvas, item in [(app.column.canvas, i) for i in app.column._items] + [(app.report_page.scroll.canvas, app.report_page.scroll.item)]:
            self.assertGreater(int(float(str(canvas.itemcget(item, "width")))), 100)

    def settled(self):
        """Höhe des ersten Teils, sobald sie sich nicht mehr ändert. Ein langsamer Rechner braucht dafür länger."""
        now, old, end = self.app.column.heights[0], None, time.time() + 10
        while now != old and time.time() < end:
            self.wait()
            old, now = now, self.app.column.heights[0]
        return now

    def picture(self):
        app = self.app
        app._auto_read = lambda *a: None
        file = Path(app.CASES).parent / "bild.png"
        img = tk.PhotoImage(master=app, width=800, height=500)
        img.put("#335577", to=(0, 0, 800, 500))
        img.write(str(file), format="png")
        app.set_image(file)

    def whole(self, w) -> bool:
        """Ist das Feld in voller Mindesthöhe zu sehen?"""
        top, low, need = w.winfo_rooty(), w.winfo_rooty() + w.winfo_height(), w.winfo_reqheight()
        while w.master:
            if not w.winfo_ismapped():
                return False
            w = w.master
            top, low = max(top, w.winfo_rooty()), min(low, w.winfo_rooty() + w.winfo_height())
        return low - top >= need

    def test_small_screen_with_a_picture(self):
        app = self.app
        self.picture()
        for w, h in ((1536, 820), (1920, 1032), (3840, 2001)):
            app.show_step(1)
            self.size(w, h)
            self.assertEqual([self.whole(x) for x in (app.txt_desc, app.btn_clip, app.btn_saves)], [True] * 3, (w, h))
            self.assertFalse(app.column.scrolls())
            self.assertTrue(app._hints_shown() and app._thumb_shown)                          # hier ist jetzt Platz für beides
            app.show_step(2)
            self.wait()
            self.assertEqual([self.whole(x) for x in (app.txt_task, app.bug_tree)], [True] * 2, (w, h))
            self.assertFalse(app.column.scrolls())

    def test_layout_never_ends_up_in_the_case(self):
        """Der gespeicherte Fall ist derselbe, ob die Spalte schon angeordnet wurde oder nicht."""
        app = self.app
        app.txt_desc.insert("1.0", "Fehler")
        before = app.case_data()
        self.size(1536, 820)
        app._fold("hints")
        after = app.case_data()
        self.assertEqual({k: v for k, v in after.items() if k != "when"}, {k: v for k, v in before.items() if k != "when"})

    def test_far_too_small_scrolls(self):
        app = self.app
        app.show_step(2)
        self.size(1100, 420)
        self.assertTrue(app.column.scrolls())
        app.column.canvas.yview_moveto(1)
        self.wait(0.1)
        self.assertTrue(self.whole(app.bug_tree))
        app.show_step(1)
        self.picture()
        self.size(1100, 330)
        app.column.canvas.yview_moveto(1)
        self.wait(0.1)
        app.column._wheel(SimpleNamespace(widget=app.btn_clip, num="??", delta=120))
        self.assertLess(app.column.canvas.yview()[1], 1)
        app.txt_desc.insert("1.0", "Zeile\n" * 40)
        app.txt_desc.update_idletasks()
        before = app.column.canvas.yview()
        app.column._wheel(SimpleNamespace(widget=app.txt_desc, num="??", delta=120))          # ein volles Feld rollt selbst
        self.assertEqual(app.column.canvas.yview(), before)

    def test_task_grows_and_shrinks(self):
        app = self.app
        app.show_step(2)
        self.size(1920, 1032)
        rows = lambda: int(app.txt_task.cget("height"))

        def until(n):                                        # ein ausgelasteter Rechner braucht länger
            for _ in range(25):
                self.wait(0.2)
                if rows() == n:
                    break
            self.assertEqual(rows(), n)
        self.assertEqual(rows(), 3)
        app.var_task.set("\n".join("abcdef"))
        until(6)
        app.var_task.set("x\n" * 50)
        until(10)
        app.var_task.set("kurz")
        until(3)

    def test_dragging_is_kept_and_double_click_resets(self):
        app, c = self.app, self.app.column
        self.size(1920, 1300)
        c._reset(0)                                                                            # derselbe Weg wie am Ende: Je nach Breite ist ein Hinweis eine Zeile länger
        was = self.settled()
        c._grab(SimpleNamespace(y_root=100), 0)
        c._drag(SimpleNamespace(y_root=40))
        c._drop(None)
        self.assertEqual((c.heights[0], app.cfg["bug_column"]), (was - 60, [was - 60, 0, 0, 0]))
        c._grab(SimpleNamespace(y_root=1000), 0)
        c._drag(SimpleNamespace(y_root=0))                                                    # nie kleiner als nötig
        c._drop(None)
        self.assertEqual(c.heights[0], c.parts[0].winfo_reqheight())
        c._reset(0)
        self.assertEqual((self.settled(), app.cfg["bug_column"]), (was, [0, 0, 0, 0]))

    def test_folding_by_hand_wins(self):
        app = self.app
        for step in (1, 2):
            app.show_step(step)
            self.size(1536, 820)
            self.wait(1)
            was = app._hints_shown()                                                          # was von selbst gilt
            app._fold("hints")
            self.assertEqual((app._hints_shown(), app.cfg["bug_fold"]), (not was, {"hints": not was}))
            self.wait(0.2)
            self.assertEqual(app._hints_shown(), not was)
            app._fold("hints")
            self.assertEqual((app._hints_shown(), app.cfg["bug_fold"]), (was, {}))

    def test_big_window_for_the_task(self):
        app = self.app
        app.var_task.set("eins")
        app.task_window()
        win = app._big["task"]
        t, = [x for x in app.texts if x.winfo_toplevel() is win]
        self.assertEqual(t.get("1.0", "end-1c"), "eins")
        t.insert("end", " zwei")
        app.update()
        self.assertEqual(app.var_task.get(), "eins zwei")
        app.var_task.set("drei")
        app.update()
        self.assertEqual(t.get("1.0", "end-1c"), "drei")
        app.task_window()
        self.assertIs(app._big["task"], win)
        win.destroy()
        app.update()
        self.assertEqual(app.var_task.get(), "drei")
        self.assertNotIn(t, app.texts)

    def test_broken_settings_do_no_harm(self):
        for bad in (None, "x", [1], [90, 90], [1, "a", 0, 0], [-5, 0, 0, 0], [True, 3.5, 0, 0]):      # zwei Zahlen: aus der Zeit, als alles auf einer Seite stand
            self.assertEqual(column.Column(self.app, 1.0, bad).drawn, [0] * 4)


if __name__ == "__main__":
    unittest.main()

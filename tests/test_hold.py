"""Der Inhalt des Hauptfensters bleibt beim schnellen Ziehen stehen (flow.Hold). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

from appcase import AppCase  # noqa: E402


class Drag(AppCase):
    def rest(self, end=2.0):
        until = time.time() + end
        while (self.app.hold._job is not None or self.app.main.winfo_width() != self.app.hold.winfo_width()) and time.time() < until:
            self.app.update()
            time.sleep(.01)

    def test_far_fewer_layouts_and_the_end_is_exact(self):
        app, h = self.app, self.app.hold
        app.deiconify()
        app.geometry("1100x700")
        self.rest()
        for page in (app.page_bug, app.page_rep, app.page_cases):
            app.main.select(page)
            self.rest()
            before = h.laid
            for n in range(40):
                app.geometry(f"{1100 + n * 8}x{700 + n * 4}")
                app.update()
            self.rest()
            self.assertLess(h.laid - before, 16)
            self.assertEqual((app.main.winfo_width(), app.main.winfo_height()), (h.winfo_width(), h.winfo_height()))
            app.geometry("1100x700")
            self.rest()

    def test_a_single_change_counts_at_once(self):
        app, h = self.app, self.app.hold
        app.deiconify()
        app.geometry("1100x700")
        self.rest()
        time.sleep(1.1)
        app.geometry("1300x760")
        app.update()
        self.assertEqual(app.main.winfo_width(), h.winfo_width())


if __name__ == "__main__":
    unittest.main()

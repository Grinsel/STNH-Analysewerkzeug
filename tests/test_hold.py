"""Der Inhalt des Hauptfensters bleibt beim schnellen Ziehen stehen (flow.Hold). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import flow  # noqa: E402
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


class Swing(AppCase):
    def test_a_bar_that_comes_and_goes_slowly_stays_in_the_end(self):
        """Mit Balken passt es, ohne nicht: Auf einem langsamen Rechner dauert jede Runde eine Drittelsekunde."""
        roll = flow.Scroll(self.app)
        now, got = 100.0, []
        with mock.patch.object(flow.time, "monotonic", side_effect=lambda: now):
            for _ in range(8):
                got.append(roll._swings((980, 474, 474)))
                now += .35
        self.assertEqual(got, [False] * 3 + [True] * 5)
        with mock.patch.object(flow.time, "monotonic", return_value=now + 60):
            self.assertFalse(roll._swings((980, 474, 474)))                      # später darf er wieder gehen
        roll.destroy()


if __name__ == "__main__":
    unittest.main()

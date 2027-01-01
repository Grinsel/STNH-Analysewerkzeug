"""Abgleichen üben, Hinweise an den Reitern und beim langen Drücken (practice.py, tabstrip.py, hints.py). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import hints  # noqa: E402
import practice  # noqa: E402
import tabstrip  # noqa: E402
from appcase import AppCase  # noqa: E402


class Practice(AppCase):
    def until(self, done):
        end = time.time() + 10
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(done())

    def files(self):
        base = self.app.CASES.parent
        return {str(f): f.read_bytes() for f in base.rglob("*") if f.is_file() and "debug" not in f.parts and f.name != "einstellungen.json"}

    def test_every_block_has_something_and_nothing_is_kept(self):
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        before, links = self.files(), dict(app.repo.links)
        with mock.patch("online.fetch", side_effect=AssertionError("Netz")), mock.patch("webbrowser.open", side_effect=AssertionError("Browser")):
            w = practice.Window(app)
            self.until(lambda: w.rows and not w.busy)
            self.assertEqual({k: p.n for k, p in w.parts.items()}, {"newer": 2, "new": 2, "talk": 1, "ask": 1, "lost": 0, "ahead": 1, "only": 1})
            w.adopt()
            self.assertEqual(w.parts["newer"].n, 0)
            w.undo()
            self.assertEqual(w.parts["newer"].n, 2)
            w.new.selection_set(w.new.get_children())
            w.take()
            self.until(lambda: not w.busy and w.parts["new"].n == 0)
            w.differs.selection_set(w.differs.get_children())
            app.update()
            w.btn_theirs.invoke()
            self.assertEqual(w.parts["ask"].n, 0)
            w.talk.selection_set(w.talk.get_children())
            app.update()
            w.hear()
            self.assertEqual(w.parts["talk"].n, 0)
            for go in (w.push, w.tell, w.tell_all, w.files, w.post, w.still, w.open_case):
                w.told.configure(text="")
                go()
                self.assertIn("Übung", w.told.cget("text"))
            folder = w.room.app_dir
            self.assertTrue(folder.is_dir())
            w.destroy()
        self.assertFalse(folder.exists())
        self.assertEqual((self.files(), app.repo.links, app.known_cases), (before, links, []))

    def test_every_tab_says_what_it_is_for(self):
        app = self.app
        app.set_mode("experte")
        app.deiconify()
        app.update()
        seen = set()
        for area in app.area_bar.shown():
            self.assertRegex(app.area_bar.labels[area]._tip.text.strip(), r"[.?]$", area)
        for page in app.areas.pages.values():
            app.main.select(page)
            app.update()
            if app.case_bar.winfo_ismapped():                                    # im Fall führt die Leiste links
                self.assertTrue(all(h._tip.text.endswith((".", "?")) for side in app.case_sides for h in side.heads.values()))
                seen |= {"Fehlersuche", "Bugreport"}
                continue
            for key in app.strip.shown():
                self.assertRegex(app.strip.labels[key]._tip.text.strip(), r"[.?]$", key)
                seen.add(app.strip._german(key))
        self.assertLessEqual(set(tabstrip.HINTS), seen)

    def test_a_long_touch_shows_the_hint_and_presses_nothing(self):
        app = self.app
        app.deiconify()
        app.main.select(app.page_cases)
        app.update()
        b = app.cases_page.btn_sync
        with mock.patch("reposync.Window", side_effect=AssertionError("gedrückt")), mock.patch.object(hints.Tip, "show") as shown:
            b.event_generate("<ButtonPress-3>")
            b.event_generate("<ButtonRelease-3>")
            app.update()
        self.assertTrue(shown.called)


if __name__ == "__main__":
    unittest.main()

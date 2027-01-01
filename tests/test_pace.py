"""Wechsel der Seiten messen, und nichts doppelt tun (pace.py, G337). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import flow  # noqa: E402
import look  # noqa: E402
import pace  # noqa: E402
from appcase import AppCase  # noqa: E402


class Turning(AppCase):
    def settle(self, seconds=.4):
        end = time.time() + seconds
        while time.time() < end:
            self.app.update()
            time.sleep(.01)

    def case(self, n, **more):
        f = self.app.CASES / f"2026-12-0{n}_100000.json"
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps({"title": f"Fall {n}", "desc": "x", "status": "gemeldet"} | more), encoding="utf-8")

    def test_a_slow_one_is_in_the_log(self):
        app, said = self.app, []
        app.deiconify()
        self.settle()
        with mock.patch.object(app.activity, "note", lambda kind, text="": said.append((kind, text))):
            with mock.patch.object(pace, "SLOW", 0):
                app.main.select(app.page_cases)
                self.settle()
            self.assertEqual(len([x for x in said if x[0] == "Wechsel" and x[1].startswith("📋 Meldungen: ")]), 1, said)
            said.clear()
            with mock.patch.object(pace, "SLOW", 10 ** 6):
                app.main.select(app.page_bug)
                self.settle()
            self.assertFalse([x for x in said if x[0] == "Wechsel"])
        self.assertEqual(app.pace.pages["📋 Meldungen"][0], 1)

    def test_only_the_page_that_opens_is_refreshed(self):
        app = self.app
        app.deiconify()
        self.settle()
        with mock.patch.object(app.testmod_page, "refresh") as test, mock.patch.object(app.text_page, "refresh") as text:
            app.main.select(app.page_news)
            self.settle()
            self.assertEqual((test.call_count, text.call_count), (0, 0))
            app.main.select(app.page_test)
            self.settle()
            self.assertEqual((test.call_count, text.call_count), (1, 0))

    def test_the_list_is_only_built_again_when_something_changed(self):
        app = self.app
        self.case(1)
        app.refresh_cases()
        app.deiconify()
        tree = app.cases_page.tree
        visits = lambda: (app.main.select(app.page_log), self.settle(.2), app.main.select(app.page_cases), self.settle(.2))
        visits()
        self.assertEqual(len(tree.get_children()), 1)
        with mock.patch.object(app.known, "all", wraps=app.known.all) as read, mock.patch.object(app.cases_page, "show_models", wraps=app.cases_page.show_models) as built:
            visits()
            self.assertEqual((read.call_count, built.call_count), (0, 0))
            self.case(2)                                     # von außen dazugekommen
            visits()
            self.assertEqual(len(tree.get_children()), 2)
            self.case(1, status="behoben")
            visits()
            self.assertIn("behoben", tree.set("2026-12-01_100000", "status"))
            app.repo.save()                                  # im Berichte-Repo hat sich etwas geändert
            n = built.call_count
            visits()
            self.assertEqual(built.call_count, n + 1)

    def test_the_start_page_keeps_its_cards(self):
        app = self.app
        app.deiconify()
        app.main.select(app.page_start)
        self.settle()
        cards = list(app.start_page.cards.values())
        app.start_page.fill()
        self.assertEqual(list(app.start_page.cards.values()), cards)
        self.case(1, title="Neuer Entwurf", status="Entwurf")
        app.refresh_cases()
        app.start_page.fill()
        self.assertNotEqual(list(app.start_page.cards.values()), cards)

    def test_big_frames_follow_the_theme(self):
        app = self.app
        for name in ("light", "starnight"):
            app.set_theme(name)
            self.assertEqual({str(w.cget("bg")) for w in flow.Back._all if w.winfo_exists() and w.winfo_toplevel() is app}, {app.pal["bg"]})
        app.set_theme("starnight", look.ROUND)
        self.assertEqual(str(app.style.lookup("Box.TFrame", "background")), app.pal["field"])      # die Mitte malt kein Bild mehr


if __name__ == "__main__":
    unittest.main()

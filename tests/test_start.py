"""Startseite (start.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import role  # noqa: E402
import start  # noqa: E402
from appcase import AppCase  # noqa: E402


class Rules(unittest.TestCase):
    def test_every_role_has_four_to_six_cards_that_exist(self):
        self.assertEqual(set(start.USUAL), set(role.ROLES))
        for who, keys in start.USUAL.items():
            self.assertTrue(3 <= len(keys) <= 6, who)
            self.assertLessEqual(set(keys), set(start.CARDS))

    def test_own_choice_and_broken_settings(self):
        cfg = {"role": "dev", start.KEY: {"dev": ["log", "gibtesnicht", "log", "midas"]}}
        self.assertEqual(start.chosen(cfg), ["log", "midas"])
        self.assertEqual(start.chosen(cfg, expert=False), ["log"])
        self.assertEqual(start.chosen(cfg | {"role": "player"}), list(start.USUAL["player"]))
        for bad in (None, [], {"dev": "log"}, {"dev": None}, 7):
            self.assertEqual(start.chosen({"role": "dev", start.KEY: bad}), list(start.USUAL["dev"]))
        self.assertEqual(start.chosen({"role": "dev", start.KEY: {"dev": []}}), [])      # alles abgewählt ist auch eine Wahl


class InTheTool(AppCase):
    def make(self, n, status, title="", **more):
        self.app.CASES.mkdir(exist_ok=True)
        (self.app.CASES / f"2026-12-0{n}_100000.json").write_text(json.dumps({"title": title or f"Fall {n}", "desc": "x", "status": status, "bugreport": {"vars": {}, "txt": {}}} | more), encoding="utf-8")

    def open(self, who="tester", mode="experte"):
        app = self.app
        app.cfg["role"] = who
        app.set_mode(mode)
        app.deiconify()
        app.main.select(app.page_start)
        for _ in range(4):
            app.update()
        return app.start_page

    def test_cards_per_role(self):
        for who in role.ROLES:
            p = self.open(who)
            p.fill()
            self.assertEqual(list(p.cards), list(start.USUAL[who]))
        self.assertIn("Woran", p.lbl.cget("text"))
        p = self.open("tester", "fortgeschritten")
        p.fill()
        self.assertNotIn("midas", p.cards)

    def test_every_card_goes_somewhere(self):
        app = self.app
        p = self.open()
        with mock.patch.object(app, "go_to") as go, mock.patch.object(app, "show_cases") as cases, mock.patch.object(app, "show_guide") as guide, mock.patch.object(app, "new_suggestion") as idea, \
                mock.patch.object(app.cases_page.btn_sync, "invoke"):
            for k in start.CARDS:
                start.Card(p.grid, app, k, "", lambda k=k: start.CARDS[k].go(app)).press()
        self.assertEqual(go.call_count + cases.call_count + guide.call_count + idea.call_count, len(start.CARDS))

    def test_beginners_have_the_same_places(self):
        app = self.app
        app.cfg["role"] = "tester"
        app.set_mode("anfaenger")
        app.deiconify()
        app.update()
        self.assertEqual((app.area_bar.shown(), app.area_bar.book.select()), (["start", "case", "cases"], "case"))
        self.assertTrue(app.beginner.winfo_ismapped() and app.ent_find.winfo_ismapped() and app.gears[0].winfo_ismapped())
        app.beginner.txt.insert("1.0", "Angefangener Text")
        for key in ("start", "cases", "case"):
            app.area_bar.book.select(key)
            app.update()
            self.assertEqual(app.area_bar.book.select(), key)
            self.assertEqual((bool(app.hold.winfo_ismapped()), app.beginner.listed), (key == "start", key == "cases") if key != "start" else (True, app.beginner.listed))
        self.assertIn("Angefangener Text", app.beginner.txt.get("1.0", "end"))       # unterwegs geht nichts verloren
        self.assertEqual(list(app.start_page.cards), list(start.USUAL["player"]))
        app.start_page.cards["mine"].press()
        app.update()
        self.assertEqual(app.area_bar.book.select(), "cases")
        app.go_to("log")
        self.assertIn("Fortgeschritten", app.var_info.get())
        self.assertEqual(app.mode, "anfaenger")
        app.set_mode("fortgeschritten")
        app.update()
        self.assertFalse(app.beginner.winfo_ismapped())

    def test_midas_with_one_click(self):
        p = self.open()
        with mock.patch("sweep.show") as show:
            p.cards["midas"].event_generate("<ButtonRelease-1>")
            self.app.update()
        self.assertEqual(show.call_count, 1)

    def test_what_waits_and_where_to_go_on(self):
        app = self.app
        for n, st in enumerate(("Entwurf", "bitte nachtesten", "in Entwicklung behoben", "Rückfrage"), 1):
            self.make(n, st)
        app.refresh_cases()
        waits = start.waiting(app)
        self.assertEqual([w[0] for w in waits], ["1 Rückfrage", "2 Berichte nachtesten"])
        waits[1][2]()
        self.assertEqual(app.main.select(), str(app.page_cases))
        self.assertEqual(len(app.cases_page.tree.get_children()), 2)
        on = start.going_on(app)
        self.assertEqual([x[0] for x in on], ["Fall 1"])
        on[0][2]()
        self.assertEqual(app.case_id(), "2026-12-01_100000")

    def test_no_number_without_knowing_it(self):
        app = self.app
        self.assertEqual((start._plan(app.app_dir, "beta"), start._midas(app.app_dir, "beta")), ("", ""))
        p = self.open()
        self.assertEqual(p.cards["plan"].said.cget("text"), start.CARDS["plan"].said)
        (app.app_dir / "testplan.json").write_text(json.dumps({"points": [{"title": "a", "state": "ok"}, {"title": "b"}]}), encoding="utf-8")
        p.fill()
        end = time.time() + 5
        while "1 von 2" not in p.cards["plan"].said.cget("text") and time.time() < end:
            app.update()
            time.sleep(.01)
        self.assertIn("1 von 2", p.cards["plan"].said.cget("text"))

    def test_adjust(self):
        app = self.app
        p = self.open()
        w = start.Adjust(app)
        w.vars["midas"].set(False)
        w.changed()
        self.assertNotIn("midas", p.cards)
        w.move("log", -1)
        self.assertEqual(list(p.cards)[:2], ["log", "report"])
        w.reset()
        self.assertEqual((list(p.cards), app.cfg[start.KEY]), (list(start.USUAL["tester"]), {}))
        w.destroy()


if __name__ == "__main__":
    unittest.main()

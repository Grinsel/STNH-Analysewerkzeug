"""Wirkt eine Änderung erst in einem neuen Spiel (newgame.py)? Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import modnews  # noqa: E402
import newgame as ng  # noqa: E402
import test_retest  # noqa: E402
from appcase import AppCase  # noqa: E402

MAP = """# Karte
static_galaxy_scenario = {
	name = "x"
	num_empires = { min = 0 max = 0 }
	supports_shape = ring
system = { id = "0" name = "Qo'nos" position = { x = { min = 1 max = 2 } y = 5 } initializer = klingon }
system=  { id="1" name = "" position = { x = 3 y = 4 } initializer = signum }
system = {
	id = "2" name = "Lang"
	position = { x = 7 y = 8 }
}
nebula = { name = "N" position = { x = 1 y = 1 } radius = 30 }
}
"""


class Rules(unittest.TestCase):
    def test_signs(self):
        for path, name, block, want in (("map/setup_scenarios/a.txt", "a", "", ng.SURE), ("prescripted_countries/a.txt", "a", "", ng.MAYBE), ("common/solar_system_initializers/x/a.txt", "a", "", ng.MAYBE),
                                        ("common/governments/civics/a.txt", "origin_a", "origin_a = { is_origin = yes }", ng.MAYBE), ("common/governments/civics/a.txt", "civic_a", "civic_a = { }", ""),
                                        ("events/a.txt", "a.1", "", ng.MAYBE), ("events/a.txt", "a.2", "", ""), ("common/buildings/a.txt", "a.1", "", "")):
            self.assertEqual(ng.need(path, name, block, start={"a.1"})[0], want, path)

    def test_only_what_runs_at_the_start_and_nowhere_else(self):
        actions = {"on_game_start": "on_game_start = { events = { a.1 a.5 } # a.9\n}", "on_yearly_pulse": "on_yearly_pulse = { random_events = { 10 = a.5 } }"}
        ev = lambda i, *calls: f"country_event = {{ id = {i} immediate = {{ " + " ".join(f"country_event = {{ id = {c} }}" for c in calls) + " } }"
        events = {"a.1": ev("a.1", "a.2", "a.3", "a.4"), "a.2": ev("a.2", "a.6"), "a.3": ev("a.3"), "a.4": ev("a.4", "a.7"), "a.5": ev("a.5"), "a.6": ev("a.6"), "a.7": ev("a.7"), "a.8": ev("a.8", "a.3"), "a.9": ev("a.9")}
        self.assertEqual(ng.start_events(actions, events, {"a.4"}), {"a.1", "a.2", "a.6"})      # a.3 ruft auch a.8, a.4 eine Entscheidung und a.7 nur a.4, a.5 jedes Jahr

    def test_map_in_short(self):
        new = MAP.replace("x = 3 y", "x = 9 y").replace("initializer = klingon", "initializer = other").replace("radius = 30", "radius = 40").replace('id = "2" name = "Lang"', 'id = "7" name = "Kurz"')
        short, text = ng.scenario(MAP, new)
        self.assertEqual(short, "Systeme neu: 1, Systeme entfernt: 1, Systeme verschoben: 1, Systeme sonst geändert: 1, andere Angaben: 2")
        for x in ("7 Kurz", "2 Lang", "1 signum", "0 Qo'nos", "radius = 40"):
            self.assertIn(x, text)
        self.assertEqual(ng.scenario(MAP, MAP.replace("# Karte", "# Neu").replace("system=  {", "system = {")), ("", ""))

    def test_what_developers_write_and_the_advice(self):
        self.assertTrue(all(ng.said(x) for x in ("Fix will require a new game", "needs a NEW SAVE", "dafür ein neues Spiel starten")))
        self.assertFalse(any(ng.said(x) for x in ("a new gameplay loop", "news", "the game is new")))
        self.assertEqual((ng.advice(False, "a", "b"), ng.advice(True, "b", "b")), ("", ""))
        self.assertIn("begann mit 7e555e79", ng.advice(True, "7e555e79", "f97c0bb9"))


@unittest.skipUnless(test_retest.shutil.which("git"), "git fehlt")
class Compared(unittest.TestCase):
    def test_maps_are_seen_and_told_in_short(self):
        class Small(test_retest.Retest):
            pass
        Small.setUpClass()
        self.addCleanup(Small.tearDownClass)
        for version, text in (("44444444", MAP), ("55555555", MAP.replace("x = 3 y", "x = 9 y"))):
            f = Small.dir / "map" / "setup_scenarios" / "a.txt"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
            Small.commit(version, test_retest.EVENTS.format(version), test_retest.LOC.format("neu", "x2"), "a = { b = 1 }\n")
        now, before = Small.repo.commits(2)
        got, files = modnews.compare(Small.repo, before[0], now[0], start=lambda: {"STH_a.1"})
        self.assertIn("map/setup_scenarios/a.txt", files)
        self.assertEqual({(c.kind, c.need) for c in got}, {("Karte", ng.SURE), ("Event", ng.MAYBE)})
        card = next(c for c in got if c.kind == "Karte")
        self.assertIn("Systeme verschoben (1): 1 signum", card.diff())
        self.assertIn(f"{ng.SURE}:", modnews.report(got, "a", "b"))


class InTheTool(AppCase):
    def test_the_tick_belongs_to_the_case(self):
        app = self.app
        app.txt_desc.insert("1.0", "Das System fehlt auf der Karte")
        app.report_page.set_status("gemeldet")
        app.report_page.vars["save_start_version"].set("7e555e79")
        app._dialog = [{"q": "Fix will require a new game", "art": "built", "date": "1.1.2026"}]
        app.save_case()
        cid = app.case_id()
        win = app.dev_talk()
        self.assertTrue(win.fresh.winfo_manager())
        app.new_case()
        win.set_new_game(True)                                                                # inzwischen ist ein anderer Fall offen
        self.assertFalse(app.var_new_game.get())
        self.assertFalse(win.fresh.winfo_manager())
        self.assertTrue(json.loads((app.CASES / f"{cid}.json").read_text(encoding="utf-8"))["new_game"])
        app.refresh_cases()
        page = app.cases_page
        page.fill()
        self.assertTrue(page.tree.set(cid, "status").startswith(ng.SIGN))
        page.tree.selection_set(cid)
        page._show_hint()
        self.assertIn("7e555e79", page.var_hint.get())
        page.open_case()
        self.assertTrue(app.var_new_game.get())
        self.assertIn("neues Spiel", app.report_page.lbl_new_game.cget("text"))
        win.close()

    def test_sign_above_the_comparison(self):
        page = self.app.news_page
        page.changes = [modnews.Change("Karte", "a.txt", "map/setup_scenarios/a.txt", "geändert", text="x", need=ng.SURE, why="Karte"), modnews.Change("Skript", "b", "common/b.txt", "neu")]
        page.show_need()
        page.fill()
        self.assertIn(ng.SURE, page.lbl_need.cget("text"))
        self.assertEqual([page.tree.set(i, "need") for i in page.tree.get_children()], ["Neues Spiel nötig (Karte)", ""])
        page.changes = page.changes[1:]
        page.show_need()
        self.assertEqual(page.lbl_need.winfo_manager(), "")


if __name__ == "__main__":
    unittest.main()

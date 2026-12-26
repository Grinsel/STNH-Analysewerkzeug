"""Lesen von der Seite des Berichte-Repos (online.py). Kein Test geht ins Internet. Start: python -m unittest discover tests"""
import io
import json
import sys
import tempfile
import time
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import online  # noqa: E402
import testplan as tp  # noqa: E402
from appcase import AppCase  # noqa: E402


def point(no, title, **more):
    return {"no": no, "title": title, "empire": "", "steps": "", "expect": "", "wrong": "", "results": [{"by": "tester2", "state": "bug", "note": "geheim"}]} | more


ROWS = [{"number": 10, "title": "Trade", "kind": "test plan", "closed": "", "edition": "beta", "mod_version": "7e555e79", "summary": "Trade was rebuilt.",
         "points": [point("1.1", "Trade route", empire="Ferengi", steps="Build two starbases.\nConnect them.", expect="a route appears", wrong="no route"), point("1.2", "Trade value")]},
        {"number": 11, "title": "Done", "kind": "test plan", "closed": "2026-12-20", "points": [point("1", "x")]},
        {"number": 12, "title": "War", "kind": "test plan", "closed": "", "points": [point("1.1", "Trade route", steps="Something else")]},
        {"number": 13, "title": "Bug", "kind": "bug", "closed": "", "points": []},
        {"number": 14, "title": "Broken", "kind": "test plan", "closed": "", "points": ["x", {"title": 5}, None]}]


class Rules(unittest.TestCase):
    def test_only_open_plans_with_points(self):
        self.assertEqual([r["number"] for r in online.plans(ROWS)], [12, 10])

    def test_points_fit_the_test_plan_and_results_stay_out(self):
        p = online.points(ROWS[0])[0]
        self.assertEqual((p["no"], p["title"], p["empire"], p["expect"], p["plan"], p["state"]), ("1.1", "Trade route", "Ferengi", "a route appears", "10", tp.OPEN))
        self.assertNotIn("geheim", json.dumps(online.points(ROWS[0])))

    def test_own_points_and_other_plans_never_change(self):
        with tempfile.TemporaryDirectory() as d:
            plan = tp.Plan(Path(d) / "testplan.json")
            mine = plan.add(no="1.1", title="Trade route", steps="Meins", note="n", state=tp.OK)
            for r in (ROWS[0], ROWS[2]):
                plan.merge(online.points(r), {})
            self.assertEqual((mine["steps"], len(plan.points)), ("Meins", 4))
            self.assertEqual([p["steps"] for p in plan.points if p["title"] == "Trade route"], ["Meins", "Build two starbases.\nConnect them.", "Something else"])
            plan.points[1].update(state=tp.BUG, note="kaputt")
            fresh = online.points(ROWS[0])
            fresh[0]["steps"] = "Neu beschrieben"
            self.assertEqual(plan.merge(fresh, {}), (0, 1))
            again = tp.Plan(plan.file).points[1]
            self.assertEqual((again["steps"], again["state"], again["note"], again["plan"]), ("Neu beschrieben", tp.BUG, "kaputt", "10"))

    def test_foreign_text_is_tamed(self):
        self.assertEqual(online.text("a\x00\x1b[31mb\r\nc"), "a[31mb\nc")
        self.assertLessEqual(len(online.text("x" * 99999)), online.LONG + 2)
        self.assertEqual(online.text({"a": 1}), "")

    def answer(self, data=b"", exc=None):
        opener = mock.Mock()
        opener.open.side_effect = exc
        if exc is None:
            opener.open.return_value = io.BytesIO(data)
        return mock.patch.object(online.urllib.request, "build_opener", return_value=opener), opener

    def test_reading(self):
        p, opener = self.answer(json.dumps([*ROWS, "x", {"number": True}, {}]).encode())
        with p:
            self.assertEqual(len(online.fetch()), 5)
        req = opener.open.call_args.args[0]
        self.assertEqual((req.full_url, dict(req.header_items())), ("https://spock55000.github.io/stnh-reports/index.json", {"User-agent": "ARGUS"}))      # keine Angaben über den Rechner

    def test_every_trouble_has_a_clear_message(self):
        for data, exc, want in ((b"", urllib.error.URLError("x"), "nicht zu erreichen"), (b"", TimeoutError(), "nicht zu erreichen"), (b"{", None, "nicht lesen"), (b"{}", None, "nicht lesen"),
                                (b"", urllib.error.HTTPError("u", 404, "x", {}, None), "404")):
            p, _ = self.answer(data, exc)
            with p, self.assertRaisesRegex(online.NotThere, want):
                online.fetch()
        p, _ = self.answer(b"x" * 11)
        with p, self.assertRaisesRegex(online.NotThere, "größer"):
            online.read("u:x", 10)

    def test_no_way_to_another_address(self):
        with self.assertRaises(online.NotThere):
            online._Stay().redirect_request(None, None, 302, "", {}, "https://example.com/x")


class Words(unittest.TestCase):
    def test_english_words_in_a_file(self):
        p, = tp.parse("[ ] 1.1 Trade\n    Do it\n    Expected: a route\n    Wrong: none\n    Empire: Ferengi\n    more")[0]
        self.assertEqual((p["steps"], p["expect"], p["wrong"], p["empire"]), ("Do it\nmore", "a route", "none", "Ferengi"))


class InTheTool(AppCase):
    def test_choose_look_and_take(self):
        app = self.app
        win = tp.Window(app, tp.Plan(app.CASES.parent / "testplan.json"))
        w = online.Plans(win, lambda: ROWS)
        end = time.time() + 5
        while not w.rows and time.time() < end:
            app.update()
            time.sleep(0.02)
        self.assertEqual(len(w.tree.get_children()), 2)
        w.tree.selection_set("1")
        w.look()
        self.assertIn("a route appears", w.txt.get("1.0", "end"))
        self.assertNotIn("geheim", w.txt.get("1.0", "end"))
        w.take()
        self.assertFalse(w.winfo_exists())
        self.assertEqual([p["title"] for p in win.plan.points], ["Trade route", "Trade value"])
        self.assertIn("2 neu", win.var_info.get())
        win.show(win.plan.points[0]["id"])
        self.assertIn("Plan 10 der Entwickler", win.txt.get("1.0", "end"))
        win.close()

    def test_nothing_there(self):
        win = tp.Window(self.app, tp.Plan(self.app.CASES.parent / "testplan.json"))
        w = online.Plans(win, lambda: [])
        w.fill([])
        self.assertIn("keine offenen Testpläne", w.lbl.cget("text"))
        self.assertEqual(str(w.btn.cget("state")), "disabled")
        w.destroy()
        win.close()


if __name__ == "__main__":
    unittest.main()

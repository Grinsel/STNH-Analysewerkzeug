"""Ein Bericht gegen eine Fassung, im eigenen Fenster (comparewin.py). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import comparewin as cw  # noqa: E402
import online  # noqa: E402
import role  # noqa: E402
import sides  # noqa: E402
import uptodate as up  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_sides import Temp, fill  # noqa: E402
from test_uptodate import report, version  # noqa: E402

SAME_EVENT = {"events/z.txt": "country_event = {\n\tid = STH_z.9\n}\n"}


class Beside(unittest.TestCase):
    def test_both_sides_have_the_same_number_of_lines(self):
        left, right = cw.beside("a\nb\nc\nd", "a\nx\ny\nc")
        self.assertEqual(left, [(" ", "a"), ("−", "b"), ("·", ""), (" ", "c"), ("−", "d")])
        self.assertEqual(right, [(" ", "a"), ("+", "x"), ("+", "y"), (" ", "c"), ("·", "")])
        self.assertEqual(cw.beside("", ""), ([], []))


class Places(Temp, unittest.TestCase):
    def test_changed_first_then_the_same_and_nothing_invented(self):
        d = self.folder()
        old, new = fill(d / "alt", "one", SAME_EVENT), fill(d / "neu", "two", SAME_EVENT)
        a, b = (sides.look([sides.Source(sides.BETA, p, name=p.name)])[0] for p in (old, new))
        judge = up.Judge([a, b], (b, b.stands()[0]))
        got = cw.places_(judge, (a, a.stands()[0]), {"sth_a.1", "sth_z.9", "sth_gone.7"})
        self.assertEqual([(p.name, p.state) for p in got], [("STH_a.1", "geändert"), ("STH_z.9", cw.SAME)])
        self.assertIn("one", got[0].old)
        self.assertIn("two", got[0].new)
        self.assertIn("STH_z.9", got[1].new)
        self.assertIn("+\ttitle = two", got[0].text())
        got = cw.places_(judge, (a, a.stands()[0]), set(), {"events/e.txt"})      # eine Fundstelle nennt nur die Datei
        self.assertEqual([p.name for p in got], ["STH_a.1"])


class InTheTool(Temp, AppCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(role.keep, {})
        self.d = self.folder()
        self.old, self.new = version(fill(self.d / "alt", "one", SAME_EVENT), "aaaa1111"), version(fill(self.d / "neu", "two", SAME_EVENT), "bbbb2222")
        import os
        os.utime(self.old / "interface" / "frontend.gui", (1_700_000_000, 1_700_000_000))
        self.kinds("beta")
        self.app.deiconify()

    def kinds(self, new: str):
        self.app.cfg.update(mod_beta="", mod_public="", dev_root="", release_root="", edition_of={}, mods=[{"path": str(self.old), "name": "alt", "kind": "beta"}, {"path": str(self.new), "name": "SecretDevRepo" if new == "dev" else "neu", "kind": new}])
        role.keep(self.app.cfg)

    def until(self, done):
        end = time.time() + 20
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(done())
        self.app.update()

    def open(self, r=None, **more):
        no = r["number"] if r else 0
        w = self.app.compare_at("Mein Fall", no=no, get=lambda: ([r], ""), **more)
        self.until(lambda: w._placed and not w.busy)
        return w

    def test_a_report_then_and_now(self):
        w, app = self.open(report(1, "STH_a.1 is broken, STH_z.9 too")), self.app
        self.assertEqual([w.pick[k].at.short for k in ("old", "new")], ["aaaa1111", "bbbb2222"])      # gemeldete gegen neueste, ohne Klick
        self.assertIn("#1 STH_a.1 is broken", w.lbl_title.cget("text"))
        self.assertEqual(w.lbl_result.cget("text"), "1 von 2 Stellen geändert")
        self.assertIn("nur das Spiel", w.lbl_more.cget("text"))
        self.assertEqual([w.tree.set(i, "mark") for i in w.tree.get_children()], ["✎", "="])
        self.assertIn("− \ttitle = one", w.txt["old"].get("1.0", "end"))
        self.assertIn("+ \ttitle = two", w.txt["new"].get("1.0", "end"))
        self.assertTrue(w.txt["new"].tag_ranges("+"))
        w.geometry("1200x760")
        self.until(lambda: w.wide)
        w.geometry("640x760")
        self.until(lambda: w.wide is False)
        w.btn_plan.invoke()
        w.btn_plan.invoke()
        self.assertEqual([(p["title"], p["steps"]) for p in app._testplan.plan.points], [("#1 STH_a.1 is broken, STH_z.9 too", "")])
        self.assertEqual(str(w.btn_state.cget("state")), "disabled")
        self.assertIn("keinen eigenen Fall", w.btn_state._tip.text)
        with mock.patch.object(app, "copy_str") as copied, mock.patch("comparewin.messagebox.askyesno", side_effect=AssertionError):
            w.btn_copy.invoke()
        self.assertIn("title = two", copied.call_args[0][0])
        w.destroy()

    def test_to_the_ai_asks_nothing_by_itself(self):
        app = self.app
        app.set_mode("experte")
        w = self.open(report(1, "STH_a.1 is broken"))
        self.assertTrue(w.btn_ai.winfo_manager())
        with mock.patch.object(app, "analyse_bug", side_effect=AssertionError("gefragt")):
            w.btn_ai.invoke()
        self.assertIn("title = two", app.var_task.get())
        self.assertIn("#1 STH_a.1", app.txt_desc.get("1.0", "end"))
        app.set_mode("fortgeschritten")
        w.look()
        self.assertFalse(w.btn_ai.winfo_manager())
        w.destroy()

    def test_development_state_stays_here(self):
        app = self.app
        app.set_mode("experte")
        self.kinds("dev")
        w = self.open(report(1, "STH_a.1 is broken"))
        self.assertNotEqual(w.pick["new"].source.key, sides.DEV)                 # nie von selbst
        w.pick["new"].set(next(s for s in w.book.sources if s.key == sides.DEV))
        w.run()
        self.until(lambda: w.got and not w.busy)
        self.assertFalse(w.btn_ai.winfo_manager())
        w.to_ai()
        self.assertEqual(app.var_task.get().strip(), "")
        with mock.patch("comparewin.messagebox.askyesno", return_value=False) as asked, mock.patch.object(app, "copy_str") as copied:
            w.btn_copy.invoke()
        self.assertTrue(asked.called)
        self.assertFalse(copied.called)
        w.btn_plan.invoke()
        plan = (app.CASES.parent / "testplan.json").read_text(encoding="utf-8")
        log = "".join(line for _, line in app.activity.since(0)[0])
        for word in ("SecretDevRepo", "bbbb2222", "title = two"):
            self.assertNotIn(word, plan)
            self.assertNotIn(word, log)
        w.destroy()

    def test_what_is_missing_is_said_with_a_way_on(self):
        w = self.open(report(2, "Something looks odd"))
        self.assertIn("nennt keine Stelle", w.lbl_result.cget("text"))
        self.assertIn("Fehlersuche", w.lbl_more.cget("text"))
        w.destroy()
        w = self.open(report(3, "STH_a.1 again", "dddd4444"))
        self.assertIn("dddd4444 liegt nicht auf deinem PC", w.lbl_result.cget("text"))
        w.pick["old"].set(next(s for s in w.book.sources if s.name == "alt"))
        w.pick["old"].chosen()
        self.until(lambda: w.got and not w.busy)
        w.destroy()
        w = self.open(report(4, "STH_a.1", "bbbb2222"))
        self.assertIn("derselbe Stand", w.lbl_result.cget("text"))
        w.destroy()

    def test_without_net_and_with_an_own_case(self):
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        f = app.CASES / "2026-12-01_100001.json"
        f.write_text('{"title": "Mein Fall", "desc": "x", "status": "gemeldet", "bugreport": {"vars": {"mod_version": "aaaa1111"}, "txt": {}}}', encoding="utf-8")
        app.refresh_cases()
        case = app.known_cases[0]
        self.assertEqual(cs.told_version(f), "aaaa1111")
        with mock.patch("comparewin.reposync.fetch", side_effect=online.NotThere("weg")):
            w = app.compare_at("Mein Fall", ("STH_a.1",), version=cs.told_version(f), case=case)
            self.until(lambda: w._placed and not w.busy)
        self.assertEqual(w.lbl_result.cget("text"), "1 Stelle geändert")
        w.fill_states()
        m = w.btn_state.menu
        m.invoke(next(i for i in range(m.index("end") + 1) if m.type(i) == "radiobutton" and m.entrycget(i, "label") == cs.with_forum("bitte nachtesten")))
        self.assertIn('"bitte nachtesten"', f.read_text(encoding="utf-8"))
        w.destroy()


if __name__ == "__main__":
    unittest.main()

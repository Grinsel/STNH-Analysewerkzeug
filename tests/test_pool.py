"""Testpool: wer testet welchen Punkt (pool.py). Start: python -m unittest discover tests"""
import json
import re
import sys
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import pool  # noqa: E402
import reposync  # noqa: E402
import signin  # noqa: E402
import testplan as tp  # noqa: E402
from online import NotThere  # noqa: E402
from appcase import AppCase, NoKey  # noqa: E402

TODAY = "2026-12-30"
# Wie das Berichte-Repo die Zeilen liest (tools/plans.py dort)
RESULT = re.compile(r"^[ \t]*[-*]?[ \t]*\**((?:[A-Za-z]{1,2})?\d+(?:\.\d+)*[a-z]?)[.):]*\**[ \t]*[:-]?[ \t]*\**(ok|bug|skip)\b\**[ \t]*[:,.-]*[ \t]*(.*)$", re.I)
POOL = re.compile(r"^[ \t]*[-*]?[ \t]*\**(taking|giving back|close|reopen|changed)\**[ \t]*:\**[ \t]*(\S.*)$", re.I)
MOD, REPORT, DAY = re.compile(r"\bmod[ \t:]+`?([0-9a-f]{6,12})\b", re.I), re.compile(r"(?<![\w/&])#(\d{1,6})\b"), re.compile(r"\b(20\d\d-[01]\d-[0-3]\d)\b")


def row(**more):
    p = lambda no, title, **x: {"no": no, "title": title, "empire": "", "steps": "Do it", "expect": "", "wrong": "", "takers": [], "results": [], "closed": ""} | x
    return {"number": 10, "kind": "test plan", "title": "New trade", "status": "open", "edition": "beta", "closed": "", "points": [
        p("1.1", "Frei"), p("1.2", "Vergeben", takers=[{"by": "Kira", "since": "2026-12-20", "last": "2026-12-29"}]), p("1.3", "Lange still", takers=[{"by": "Odo", "since": "2026-12-01", "last": "2026-12-16"}]),
        p("1.4", "Getestet", results=[{"by": "Kira", "state": "ok", "note": "", "date": "2026-12-28", "mod": "", "report": 0, "old": False}]),
        p("1.5", "Alt getestet", results=[{"by": "Kira", "state": "bug", "note": "x", "date": "2026-12-01", "mod": "", "report": 0, "old": True}]), p("1.6", "Zu", closed="2026-12-27"),
        p("1.7", "Meiner", takers=[{"by": "tester", "since": "2026-12-29", "last": "2026-12-29"}])]} | more


class Reckoning(unittest.TestCase):
    def test_who_has_what(self):
        got = {p.no: pool.state(p, "Tester", TODAY) for p in pool.points(row())}
        self.assertEqual({k: v.kind for k, v in got.items()}, {"1.1": pool.FREE, "1.2": pool.TESTING, "1.3": pool.FREE, "1.4": pool.DONE, "1.5": pool.FREE, "1.6": pool.CLOSED, "1.7": pool.TESTING})
        self.assertEqual((got["1.2"].testing, got["1.7"].testing, got["1.7"].mine, got["1.4"].results), ("Kira", "tester (du)", True, "✓ Kira"))
        self.assertEqual(pool.state(pool.points(row())[2], "", "2026-12-29").kind, pool.TESTING)      # 13 Tage: noch dabei

    def test_several_test_the_same_point(self):
        """Grinsel und Spock hatten denselben Punkt genommen, zu sehen war nur „du“ (G296)."""
        p = lambda takers=(), results=(): pool.points(row(points=[row()["points"][0] | {"takers": [{"by": n, "since": "2026-12-29", "last": "2026-12-29"} for n in takers],
                                                                                         "results": [{"by": n, "state": s, "note": f"Notiz {n}", "date": "2026-12-29", "mod": "7e555e79", "old": False} for n, s in results]}]))[0]
        x = pool.state(p(("Grinsel", "Spock")), "Spock", TODAY)
        self.assertEqual((x.kind, x.testing, x.others), (pool.TESTING, "Grinsel, Spock (du)", ("Grinsel",)))
        x = pool.state(p(("Spock",), (("Grinsel", "ok"),)), "Spock", TODAY)
        self.assertEqual((x.kind, x.testing, x.results, x.tested), (pool.TESTING, "Spock (du)", "✓ Grinsel", False))      # beides zugleich
        x = pool.state(p((), (("Grinsel", "ok"), ("Spock", "ok"))), "Spock", TODAY)
        self.assertEqual((x.kind, x.results, x.tested), (pool.DONE, "✓ Grinsel · ✓ Spock (du)", True))
        q = p((), (("Grinsel", "ok"), ("Spock", "bug")))
        self.assertEqual((pool.state(q, "Spock", TODAY).kind, pool.state(q, "", TODAY).results), (pool.APART, "✓ Grinsel · ✗ Spock"))
        self.assertEqual(pool.each(q), "✓ Grinsel, 29.12.2026, Mod 7e555e79: Notiz Grinsel\n✗ Spock, 29.12.2026, Mod 7e555e79: Notiz Spock")
        self.assertEqual(pool.state(p((), (("Grinsel", "ok"),)), "Spock", TODAY, {"what": pool.BUG}).kind, pool.APART)      # eben gesendet
        self.assertEqual(pool.state(p((), (("Grinsel", "ok"), ("Spock", "skip"))), "Spock", TODAY).kind, pool.DONE)      # nicht prüfbar widerspricht niemandem

    def test_what_was_just_sent_counts_at_once(self):
        by = {p.no: p for p in pool.points(row())}
        for no, what, want in (("1.1", pool.TAKE, pool.TESTING), ("1.7", pool.BACK, pool.FREE), ("1.7", pool.OK, pool.DONE), ("1.1", pool.CLOSE, pool.CLOSED), ("1.6", pool.REOPEN, pool.FREE)):
            self.assertEqual(pool.state(by[no], "Tester", TODAY, {"what": what}).kind, want, (no, what))
        with tempfile.TemporaryDirectory() as d:
            s = reposync.Store(Path(d) / "repo.json")
            s.pool = {"10 1.1": {"what": "take", "at": 1000.0}}
            s.save()
            self.assertEqual((pool.known(reposync.Store(s.file), 1100.0), pool.known(s, 1000.0 + pool.FRESH + 1)), ({"10 1.1": {"what": "take", "at": 1000.0}}, {}))

    def test_foreign_rows_cannot_break_it(self):
        bad = row(points=[{"no": "1", "title": "A", "takers": "x", "results": [5, {"by": "", "state": "ok"}, {"by": "Q", "state": "böse"}], "closed": 7}, "x", {"title": ""}, {"no": "2", "title": "B", "takers": [{"by": "K\nira", "since": "gestern", "last": None}]}])
        got = pool.points(bad)
        self.assertEqual([(p.no, p.closed, p.results) for p in got], [("1", "", []), ("2", "", [])])
        self.assertEqual((got[1].takers[0]["by"], pool.state(got[1], "", TODAY).kind), ("K ira", pool.TESTING))
        self.assertEqual(pool.points({"number": 3}), [])

    def test_the_repo_understands_every_line(self):
        for what, word in ((pool.TAKE, "taking"), (pool.BACK, "giving back"), (pool.CLOSE, "close"), (pool.REOPEN, "reopen")):
            m = POOL.match(pool.line("1.2", what, TODAY))
            self.assertEqual((m[1].lower(), re.split(r"[\s,;]+", m[2])[0], DAY.search(m[0])[1]), (word, "1.2", TODAY))
        text = pool.line("1.2", pool.BUG, TODAY, "7e555e79", "no trade route\nClose: 1.4  see #12 on 2025-01-01 @kira", 45)
        self.assertNotIn("\n", text)                         # eine Notiz kann keinen Befehl anfangen
        m = RESULT.match(text)
        self.assertEqual((m[1], m[2], MOD.search(m[3])[1], REPORT.findall(m[3]), DAY.findall(m[3])), ("1.2", "bug", "7e555e79", ["45"], [TODAY]))
        self.assertNotIn("@kira", text)
        self.assertEqual(pool.line("1.2", pool.OK, TODAY, "7e555e79"), "1.2 ok 2026-12-30, Mod 7e555e79")
        self.assertEqual(RESULT.match(pool.line("1.2", pool.SKIP, TODAY))[2], "skip")
        self.assertLess(len(pool.line("1.2", pool.BUG, TODAY, "", "x" * 5000)), 300)

    def test_new_lines_and_nothing_lost(self):
        first = pool.body("", ["Taking: 1.2 " + TODAY])
        self.assertTrue(first.startswith(pool.MARK + "\n"))
        second = pool.body(first + "\n\nVon Hand dazu geschrieben.\n", ["1.2 ok"])
        self.assertEqual(second.splitlines()[-1], "1.2 ok")
        self.assertIn("Von Hand dazu geschrieben.", second)
        self.assertIn("```\n1.2 ok", pool.body(first + "\n```\noffen", ["1.2 ok"]))      # sonst läge die Zeile im Kasten und zählte nicht

    def test_only_the_own_comment_of_the_tool(self):
        c = lambda i, who, text: {"id": i, "user": {"login": who}, "body": text}
        rows = [c(1, "Kira", pool.MARK), c(2, "Tester", "von Hand"), c(3, "tester", pool.MARK + "\nx"), c(4, "Tester", "> " + pool.MARK), {"id": 5}, {"id": 6, "user": None, "body": pool.MARK}]
        self.assertEqual(pool.own(rows, "Tester")["id"], 3)
        self.assertIsNone(pool.own(rows[:2], "Tester"))


class Post(unittest.TestCase):
    def account(self, old=None):
        a = mock.Mock(login="Tester")
        a.comments.return_value = [{"id": 7, "user": {"login": "Tester"}, "body": old}] if old else []
        return a

    def test_first_new_then_added(self):
        a = self.account()
        self.assertFalse(pool.post(a, 10, ["x"]))
        a.comment.assert_called_once_with(10, f"{pool.MARK}\nx")
        a = self.account(f"{pool.MARK}\nx")
        self.assertTrue(pool.post(a, 10, ["y"]))
        a.edit.assert_called_once_with(7, f"{pool.MARK}\nx\ny")
        a.comment.assert_not_called()

    def test_not_allowed_or_too_long(self):
        a = self.account(f"{pool.MARK}\nx")
        a.edit.side_effect = NotThere("403")
        self.assertFalse(pool.post(a, 10, ["y"]))            # dann eben ein neuer
        a.comment.assert_called_once_with(10, f"{pool.MARK}\ny")
        a = self.account(pool.MARK + "x" * pool.MOST)
        pool.post(a, 10, ["y"])
        a.edit.assert_not_called()
        a = self.account(f"{pool.MARK}\nx")
        a.edit.side_effect = signin.Unsure("?")              # vielleicht angekommen: nie noch einmal
        with self.assertRaises(signin.Unsure):
            pool.post(a, 10, ["y"])
        a.comment.assert_not_called()

    def test_the_request(self):
        account, sent = signin.Account(NoKey("x")), []
        account.vault.kept = {"token": "geheim", "until": 0, "refresh": "", "refresh_until": 0, "login": "Tester"}
        with mock.patch.object(signin, "send", lambda url, data=None, token="", **kw: (sent.append((url, data, kw)), (200, [] if kw.get("many") else {}))[1]):
            account.edit(7, "neu")
            self.assertEqual(account.comments(10), [])
        self.assertEqual(sent, [(signin.API + "/issues/comments/7", {"body": "neu"}, {"method": "PATCH"}), (signin.API + "/issues/10/comments?per_page=100&page=1", None, {"many": True})])


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        self.win = tp.Window(app, tp.Plan(app.CASES.parent / "testplan.json"))
        self.addCleanup(lambda: self.win.winfo_exists() and self.win.close())
        self.account = mock.Mock(login="Tester")
        self.account.comments.return_value = []
        self.account.trusted.return_value = False

    def wait(self, w):
        end = time.time() + 10
        self.app.update()
        while (w.busy or w.sending) and time.time() < end:
            self.app.update()
            time.sleep(.01)
        for _ in range(5):
            self.app.update()
        self.assertFalse(w.busy)

    def open(self, rows=None):
        w = pool.Window(self.win, lambda: rows or [row()], self.account)
        self.wait(w)
        self.addCleanup(lambda: w.winfo_exists() and w.destroy())
        return w

    def test_take_a_point(self):
        w = self.open()
        self.assertEqual(len(w.tree.get_children()), 7)
        self.assertEqual([b.winfo_manager() for b in (w.btns[pool.CLOSE], w.btns[pool.REOPEN])], ["", ""])      # nur fürs Team
        self.assertEqual(str(w.btn.cget("state")), "disabled")
        w.var_free.set(True)
        w.fill()
        self.assertEqual({w.tree.set(i, "no") for i in w.tree.get_children()}, {"1.1", "1.3", "1.5"})
        w.tree.selection_set("10 1.1")
        self.app.update()
        w.btns[pool.TAKE].invoke()
        self.assertIn("Taking: 1.1 ", w.box.get("1.0", "end"))
        with mock.patch.object(pool.messagebox, "askyesno", return_value=False):
            w.btn.invoke()
            self.wait(w)
        self.account.comment.assert_not_called()             # erst nach dem Ja
        with mock.patch.object(pool.messagebox, "askyesno", return_value=True) as asked:
            w.btn.invoke()
            self.wait(w)
        self.assertIn("Taking: 1.1 ", asked.call_args[0][1])
        self.assertEqual((self.account.comment.call_count, self.account.comment.call_args[0][0]), (1, 10))
        self.assertEqual([p["title"] for p in self.win.plan.points], ["Frei"])      # steht jetzt im eigenen Testplan
        w.var_free.set(False)
        w.fill()
        self.assertEqual((w.tree.set("10 1.1", "who"), w.tree.set("10 1.1", "state"), w.todo), ("Tester (du)", pool.TESTING, {}))
        w.close()

    def test_signing_out_is_far_from_the_other_buttons(self):
        w = self.open()
        w.deiconify()
        for _ in range(8):
            w.update()
        out = w.btn_sign
        self.assertLess(out.winfo_rootx() + out.winfo_width(), min(b.winfo_rootx() for b in (w.btn, *(x for x in w.btn.master.winfo_children() if x.cget("text") == "Schließen"))))
        w.close()

    def test_someone_began_in_the_meantime(self):
        """Vor dem Senden wird noch einmal nachgesehen. Es sagt es, hält aber nicht auf."""
        rows = [row()]
        w = self.open(rows)
        w.tree.selection_set("10 1.2")
        self.app.update()
        self.assertEqual(w.btns[pool.TAKE].cget("text"), "✋ Ich teste es auch")
        w.tree.selection_set("10 1.1")
        self.app.update()
        self.assertEqual(w.btns[pool.TAKE].cget("text"), "✋ Ich teste das")
        w.btns[pool.TAKE].invoke()
        points = [dict(p) for p in row()["points"]]
        points[0]["takers"] = [{"by": "Grinsel", "since": pool.Window.today(), "last": pool.Window.today()}]
        rows[:] = [row(points=points)]
        with mock.patch.object(pool.messagebox, "askyesno", return_value=True) as asked:
            w.btn.invoke()
            self.wait(w)
        self.assertIn("1.1: Grinsel", asked.call_args[0][1])
        self.assertEqual(self.account.comment.call_count, 1)
        w.close()

    def test_not_yet_tested_by_me(self):
        points = [dict(p) for p in row()["points"]]
        points[3]["results"] = points[3]["results"] + [{"by": "Tester", "state": "bug", "note": "Bei mir nicht", "date": "2026-12-29", "mod": "", "report": 0, "old": False}]
        w = self.open([row(points=points)])
        self.assertIn(pool.APART, w.tree.set("10 1.4", "state"))
        w.tree.selection_set("10 1.4")
        self.app.update()
        self.assertIn("Bei mir nicht", w.lbl_each.cget("text"))
        self.assertIn("kein Fehler", w.lbl_each.cget("text"))
        w.var_new.set(True)
        w.fill()
        self.assertEqual({w.tree.set(i, "no") for i in w.tree.get_children()}, {"1.1", "1.2", "1.3", "1.5", "1.7"})
        w.close()

    def test_empty_says_why(self):
        for rows in ([{"number": 1, "kind": "bug"}], [row(closed="2026-12-01")], [row(points=[])]):
            w = self.open(rows)
            self.assertTrue(w.none.winfo_manager() and w.btn_new.winfo_manager())
            self.assertIn("keinen offenen Testplan", w.lbl_none.cget("text"))
            with mock.patch.object(pool.webbrowser, "open") as opened:
                w.btn_new.invoke()
            opened.assert_called_once_with("https://spock55000.github.io/stnh-reports/plan.html")
            w.destroy()
        w = self.open([row(points=[row()["points"][1]])])
        self.assertFalse(w.none.winfo_manager())
        w.var_free.set(True)
        w.fill()
        self.assertTrue(w.none.winfo_manager())              # alles vergeben
        self.assertIn("kein Punkt frei", w.lbl_none.cget("text"))
        self.assertFalse(w.btn_new.winfo_manager())

    def test_a_point_from_a_report_leads_to_it(self):
        p = row()["points"][0]
        w = self.open([row(points=[p | {"steps": "Do it\nSee #10"}, p | {"no": "2", "steps": "Compare See #11 with #12"}])])
        self.assertEqual([w.tree.set(i, "report") for i in w.tree.get_children()], ["#10", ""])
        m = tk.Menu(self.app, tearoff=False)
        w.tree.table.extra(m, "10 1.1")
        with mock.patch("postlink.webbrowser.open") as opened:
            m.invoke(0)
        self.assertTrue(opened.call_args[0][0].endswith("/stnh-reports/issues/10"))

    def test_buttons_for_the_chosen_point(self):
        app, p = self.app, row()["points"][0]
        w = self.open([row(points=[p | {"steps": "Do it\nSee #35"}, p | {"no": "2"}])])
        state = lambda: [str(b.cget("state")) for b in w.ways.values()]
        self.assertEqual((state(), "genau einen" in w.lbl_way.cget("text")), (["disabled"] * 4, True))
        w.tree.selection_set("10 2")
        app.update()
        self.assertEqual((state(), w.ways["report"]._tip.text), (["disabled", "normal", "disabled", "disabled"], "Dieser Punkt stammt aus keinem Bericht."))
        w.tree.selection_set("10 1.1")
        app.update()
        self.assertEqual((state(), w.ways["case"]._tip.text), (["normal", "normal", "normal", "disabled"], "Du hast keinen Fall zu diesem Bericht."))
        f = app.CASES / "2026-12-01_100001.json"
        f.write_text(json.dumps({"title": "Meiner", "desc": "x", "status": "gemeldet", "report": "https://github.com/Spock55000/stnh-reports/issues/35", "sent": True}), encoding="utf-8")
        app.refresh_cases()
        w.look()
        self.assertEqual(state(), ["normal"] * 4)
        app.repo.listed = {10, 35}
        with mock.patch("postlink.webbrowser.open") as opened:
            w.ways["report"].invoke()
            w.ways["plan"].invoke()
        self.assertEqual([c.args[0].rpartition("/")[2] for c in opened.call_args_list], ["35.html", "10.html"])
        w.ways["case"].invoke()
        self.assertEqual(app.case_id(create=False), f.stem)

    def test_says_what_comes_next(self):
        w = self.open()
        self.assertEqual(w.lbl.cget("text"), "")
        w.tree.selection_set("10 1.1")
        self.app.update()
        w.btns[pool.TAKE].invoke()
        self.assertIn("Noch nicht gesendet", w.lbl.cget("text"))
        w.btn_none.invoke()
        self.assertEqual(w.lbl.cget("text"), "")
        w.btns[pool.TAKE].invoke()
        with mock.patch.object(pool.messagebox, "askyesno", return_value=True):
            w.btn.invoke()
            self.wait(w)
        self.assertIn("in deinem Testplan", w.lbl.cget("text"))
        w.tree.selection_set("10 1.2")
        self.app.update()
        self.assertIn("in deinem Testplan", w.lbl.cget("text"))      # bleibt stehen, bis etwas Neues ansteht
        w.btns[pool.TAKE].invoke()
        self.assertIn("Noch nicht gesendet", w.lbl.cget("text"))
        self.account.comment.side_effect = signin.Unsure("Vielleicht angekommen")
        with mock.patch.object(pool.messagebox, "askyesno", return_value=True):
            w.btn.invoke()
            self.wait(w)
        self.assertIn("Vielleicht angekommen", w.lbl.cget("text"))
        w.btn_none.invoke()
        w.close()

    def test_results_from_my_plan_go_out_once(self):
        app, plan = self.app, self.win.plan
        f = app.CASES / "2026-12-01_100001.json"
        f.write_text(json.dumps({"title": "Falle", "desc": "x", "status": "gemeldet", "report": "https://github.com/Spock55000/stnh-reports/issues/45", "sent": True}), encoding="utf-8")
        app.refresh_cases()
        for no, title, st, note, case in (("1.1", "Frei", tp.OK, "", ""), ("1.2", "Vergeben", tp.BUG, "route is missing", f.stem), ("1.4", "Getestet", tp.OPEN, "", "")):
            plan.add(no=no, title=title, plan="10", state=st, note=note, case=case)
        plan.add(no="1.3", title="Eigener Punkt", state=tp.OK)      # aus keinem Plan
        w = self.open()
        w.btn_mine.invoke()
        rows = w.box.get("1.0", "end").strip().splitlines()[1:]
        day, mod = w.today(), app.version
        self.assertEqual(mod, "aaaa1111")
        self.assertEqual(rows, [f"1.1 ok {day}, Mod {mod}", f"1.2 bug route is missing {day}, Mod {mod} #45"])
        self.account.comments.return_value = [{"id": 7, "user": {"login": "Tester"}, "body": pool.MARK + "\nTaking: 1.1"}]
        with mock.patch.object(pool.messagebox, "askyesno", return_value=True):
            w.btn.invoke()
            self.wait(w)
        self.account.edit.assert_called_once_with(7, pool.MARK + "\nTaking: 1.1\n" + "\n".join(rows))
        self.account.comment.assert_not_called()
        self.assertEqual((w.mine(), str(w.btn_mine.cget("state"))), ({}, "disabled"))
        plan.points[1]["note"] = "route is still missing"    # geändert: geht noch einmal
        self.assertEqual(set(w.mine()), {"10 1.2"})
        w.close()

    def test_a_failure_keeps_everything(self):
        self.account.comment.side_effect = signin.Unsure("Vielleicht angekommen")
        w = self.open()
        w.tree.selection_set("10 1.1")
        self.app.update()
        w.btns[pool.TAKE].invoke()
        with mock.patch.object(pool.messagebox, "askyesno", return_value=True):
            w.btn.invoke()
            self.wait(w)
        self.assertEqual((w.todo, self.app.repo.pool, self.win.plan.points), ({"10 1.1": pool.TAKE}, {}, []))
        self.assertIn("Vielleicht angekommen", str(w.lbl.cget("text")))
        w.close()                                            # die Rückfrage im Test sagt nein
        self.assertTrue(w.winfo_exists())
        w.btn_none.invoke()
        w.close()
        self.assertFalse(w.winfo_exists())

    def test_the_team_can_close(self):
        self.account.trusted.return_value = True
        w = self.open()
        end = time.time() + 5
        while not w.may and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(w.btns[pool.CLOSE].winfo_manager())
        w.tree.selection_set("10 1.4")
        self.app.update()
        w.btns[pool.CLOSE].invoke()
        self.assertIn("Close: 1.4", w.box.get("1.0", "end"))


if __name__ == "__main__":
    unittest.main()

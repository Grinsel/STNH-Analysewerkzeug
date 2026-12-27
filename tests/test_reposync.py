"""Abgleich mit dem Berichte-Repo (reposync.py). Kein Test geht ins Internet. Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import online  # noqa: E402
import pullcase  # noqa: E402
import activity  # noqa: E402
import reposync as rs  # noqa: E402
from appcase import AppCase  # noqa: E402

LINK = "https://discord.com/channels/1/"


def row(n, status="open", **more):
    return {"number": n, "kind": "bug", "title": f"Bericht {n}", "status": status, "discord": f"{LINK}{n}", "reporter": "Jemand", "edition": "beta", "mod_version": "7e555e79", "created": "2026-12-25",
            "history": [{"date": "2026-12-26", "status": status}]} | more


def case(i, status="gemeldet", link="", **more):
    return cs.Case(id=f"2026-12-01_10000{i}", title=f"Fall {i}", status=status, link=link, file=Path("faelle") / f"{i}.json", **more)


class Rules(unittest.TestCase):
    def test_the_further_one_is_proposed(self):
        for mine, theirs, want in (("angenommen", "gemeldet", rs.MINE), ("gemeldet", "behoben", rs.THEIRS), ("behoben", "so gewollt", ""), ("abgelehnt", "gemeldet", ""), ("Entwurf", "gemeldet", rs.THEIRS), ("gemeldet", "gemeldet", ""), (cs.RETEST, "in Entwicklung behoben", rs.MINE)):
            self.assertEqual(rs.further(mine, theirs), want, (mine, theirs))
        self.assertTrue(set(rs.WAY) - {""} <= set(cs.STATUS))

    def test_three_groups(self):
        rows = [row(1), row(2, "to be fixed"), row(3), row(9, kind="test plan"), row(8, discord=f"{LINK}88", recent_event="STH_borg.1007")]
        known = [case(1, link=f"{LINK}1"), case(2, link=f"{LINK}2/"), case(4, link=f"{LINK}4", names={"sth_borg.1007": "STH_borg.1007"}), case(5, "Entwurf"), case(6, kind="suggestion"),
                 cs.Case(id="x", status="behoben", file=Path("faelle/_archiv/x.json"))]
        got = rs.compare(rows, known)
        self.assertEqual(([(r["number"], like) for r, like in got.new], [(x.row["number"], x.mine, x.theirs, x.proposal) for x in got.differs]), ([(8, "Fall 4"), (3, "")], [(2, "gemeldet", "angenommen", rs.THEIRS)]))
        self.assertEqual(([(c.title, like) for c, like in got.only], got.rest, got.news), ([("Fall 4", "#8 Bericht 8")], 3, 3))

    def test_a_decision_holds_until_something_changes(self):
        known = [case(2, "angenommen", f"{LINK}2")]
        decided = {known[0].id: {"mine": "angenommen", "theirs": "gemeldet"}}
        self.assertEqual(rs.compare([row(2)], known, decided).differs, [])
        self.assertEqual(len(rs.compare([row(2, "fixed")], known, decided).differs), 1)
        known[0].status = "behoben"
        self.assertEqual(len(rs.compare([row(2)], known, decided).differs), 1)

    def test_both_sides_changed(self):
        known = [case(2, "angenommen", f"{LINK}2")]
        for before, want in (({}, False), ({known[0].id: {"mine": "gemeldet", "theirs": "gemeldet"}}, True), ({known[0].id: {"mine": "angenommen", "theirs": "gemeldet"}}, False)):
            self.assertEqual(rs.compare([row(2, "fixed")], known, {}, before).differs[0].both, want)

    def test_every_status_the_repo_listens_to(self):
        self.assertEqual({v.lower() for v in rs.SHOWN.values()} - {"open"}, set(pullcase.STATUS))
        self.assertTrue(all(pullcase.STATUS.get(v.lower(), "gemeldet") == k for k, v in rs.SHOWN.items()))

    def test_kept_between_two_starts(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "staende" / "repo.json"
            s = rs.Store(f)
            s.take([row(7, title="STH_borg.1007 broken")], "27.12.2026 10:00")
            s.decide("a", "gemeldet", "behoben")
            s = rs.Store(f)
            self.assertEqual((s.of(case(1, link=f"{LINK}7/"))["no"], s.of(case(1, link=f"{LINK}8")), s.when), (7, None, "27.12.2026 10:00"))
            self.assertEqual(s.decided, {"a": {"mine": "gemeldet", "theirs": "behoben"}})
            self.assertEqual(s.like({"sth_borg.1007"})["no"], 7)
            self.assertIsNone(s.like({"sth_borg.1007"}, f"{LINK}7"))            # das ist er selbst
            for broken in ("[]", "{", '{"links": 3, "decided": [1]}', '{"links": {"x": 1}}'):
                f.write_text(broken, encoding="utf-8")
                self.assertEqual(rs.Store(f).links, {})

    def test_foreign_rows_cannot_break_it(self):
        rows = [{"number": 5, "kind": "bug"}, row(6, reporter=["x"], history="x", created=5, title=None, recent_event={"a": 1})]
        self.assertEqual([r["number"] for r, _ in rs.compare(rows, []).new], [6, 5])
        self.assertEqual((rs.since(rows[1]), rs.day(5), rs.day("2026-12-26T19:43:18Z"), rs.day("x-y-z")), ("", "", "26.12.2026", ""))

    def test_age_of_the_page(self):
        def read(url, most, handler=None, heads=None):
            heads["Last-Modified"] = "Sat, 26 Dec 2026 19:48:52 GMT"
            return b"[]"
        with mock.patch.object(online, "read", read):
            rows, when = rs.fetch()
        self.assertEqual((rows, when[:10]), ([], "26.12.2026"))


class InTheTool(AppCase):
    def make(self, i, status, link):
        f = self.app.CASES / f"2026-12-01_10000{i}.json"
        self.app.CASES.mkdir(exist_ok=True)
        f.write_text(json.dumps({"title": f"Fall {i}", "desc": "x", "status": status, "link": link}), encoding="utf-8")
        return f

    def wait(self, ready):
        end = time.time() + 5
        while not ready() and time.time() < end:
            self.app._poll_once() if hasattr(self.app, "_poll_once") else self.app.update()
            time.sleep(.01)
        self.app.update()
        self.assertTrue(ready())

    def window(self, rows):
        self.app.refresh_cases()
        w = rs.Window(self.app, lambda: (rows, "27.12.2026 10:00"), mock.Mock(login=""))
        self.wait(lambda: not w.busy)
        return w

    def test_nothing_changes_without_a_click(self):
        f = self.make(2, "angenommen", f"{LINK}2")
        before = f.read_bytes()
        w = self.window([row(2), row(3)])
        self.assertEqual((len(w.new.get_children()), len(w.differs.get_children())), (1, 1))
        self.assertIn("2 Berichte, 1 neu, 1 mit anderem Status, 0 nur hier", "".join(line for _, line in self.app.activity.since(0)[0]))
        w.nb.select(0)
        w.nb.select(1)
        self.app.update()
        self.assertTrue(activity._where(w.pages[1]).endswith("Anderer Status (1)"), activity._where(w.pages[1]))      # im Protokoll stand nur „–“
        self.assertIn("(1)", w.nb.tab(0, "text"))
        self.assertEqual(f.read_bytes(), before)
        self.assertIn("(2)", self.app.cases_page.btn_sync.cget("text"))
        w.differs.selection_set("2026-12-01_100002")
        self.app.update()
        w.put_off()
        self.assertEqual((w.differs.get_children(), f.read_bytes()), ((), before))
        w.destroy()

    def test_status_from_the_repo_or_mine(self):
        a, b = self.make(2, "gemeldet", f"{LINK}2"), self.make(3, "angenommen", f"{LINK}3")
        w = self.window([row(2, "fixed"), row(3)])
        w.differs.selection_set("2026-12-01_100002")
        self.app.update()
        w.decide(rs.THEIRS)
        w.differs.selection_set("2026-12-01_100003")
        self.app.update()
        w.decide(rs.MINE)
        self.assertEqual([json.loads(f.read_text(encoding="utf-8"))["status"] for f in (a, b)], ["behoben", "angenommen"])
        self.assertEqual(w.differs.get_children(), ())
        w.load()
        self.wait(lambda: not w.busy)
        self.assertEqual(w.differs.get_children(), ())       # schon entschieden
        w.destroy()

    def account(self, may):
        a = mock.Mock(login="Tester")
        a.trusted.return_value = may
        return a

    def test_my_status_goes_there_only_with_rights_and_a_yes(self):
        self.make(2, "angenommen", f"{LINK}2")
        self.app.refresh_cases()
        for may in (False, True):
            a = self.account(may)
            w = rs.Window(self.app, lambda: ([row(2)], ""), a)
            self.wait(lambda: not w.busy and a.trusted.called)
            end = time.time() + .5
            while time.time() < end:
                self.app.update()
                time.sleep(.01)
            self.assertEqual(bool(w.btn_push.winfo_manager()), may)
            w.differs.selection_set("2026-12-01_100002")
            self.app.update()
            w.push()                                         # die Tests sagen Nein
            a.comment.assert_not_called()
            if may:
                self.assertIn("Status: To be Fixed", self.dialogs[-1]["message"])
                with mock.patch.object(rs.messagebox, "askyesno", lambda *x, **k: True):
                    w.push()
                self.wait(lambda: not w.busy)
                a.comment.assert_called_once_with(2, "Status: To be Fixed")
                self.assertEqual(w.differs.get_children(), ())
            w.destroy()

    def test_nobody_signed_in_is_not_asked(self):
        a = mock.Mock(login="")
        w = rs.Window(self.app, lambda: ([row(2)], ""), a)
        self.wait(lambda: not w.busy)
        a.trusted.assert_not_called()
        w.destroy()

    def test_several_at_once_and_the_name_stays_out_of_the_case(self):
        w = self.window([row(5, reporter="Geheimname"), row(6)])
        w.new.selection_set("5", "6")
        self.app.update()
        log = "".join(line for _, line in self.app.activity.since(0)[0])
        self.assertRegex(log, r"2 markiert: (?:5; 6|6; 5)  ")
        self.assertNotIn("› –", log)
        self.assertNotIn("Geheimname", log)
        self.assertNotIn("Bericht 5", log)
        w.take()
        self.wait(lambda: len(list(self.app.CASES.glob("*.json"))) == 2 and not w.busy)
        text = "".join(f.read_text(encoding="utf-8") for f in self.app.CASES.glob("*.json"))
        self.assertNotIn("Geheimname", text)
        self.assertEqual(w.new.get_children(), ())
        page = self.app.cases_page
        page.fill()
        self.assertEqual({(page.tree.set(i, "repo"), page.tree.set(i, "who")) for i in page.tree.get_children()}, {("#5", "Geheimname"), ("#6", "Jemand")})
        page.tree.table.pick("who", {"Geheimname"})
        self.assertEqual(len(page.tree.get_children()), 1)
        w.destroy()

    def test_own_cases_and_the_number(self):
        self.make(2, "gemeldet", f"{LINK}2")
        self.make(4, "gemeldet", f"{LINK}4")
        self.window([row(2)]).destroy()
        page = self.app.cases_page
        self.assertEqual({(page.tree.set(i, "repo"), page.tree.set(i, "who")) for i in page.tree.get_children()}, {("#2", "ich"), ("", "ich")})

    def test_warning_before_reporting(self):
        app = self.app
        app.repo.take([row(8, recent_event="STH_borg.1007")], "")
        app.txt_desc.insert("1.0", "STH_borg.1007 zeigt nichts")
        app.report_page.preview()
        self.assertIn("Nr. 8", app.report_page.lbl_check.cget("text"))

    def test_quiet_at_the_start(self):
        def nothing():
            raise online.NotThere("weg")
        self.assertFalse(self.app.cfg.get("repo_at_start"))  # zuerst aus
        rs.at_start(self.app, nothing)
        rs.at_start(self.app, lambda: ([row(1), row(2)], ""))
        self.wait(lambda: "(2)" in self.app.cases_page.btn_sync.cget("text"))
        self.assertEqual(self.dialogs, [])


if __name__ == "__main__":
    unittest.main()

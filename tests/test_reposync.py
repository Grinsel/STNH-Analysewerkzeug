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
import devtalk  # noqa: E402
import online  # noqa: E402
import pullcase  # noqa: E402
import activity  # noqa: E402
import reposync as rs  # noqa: E402
import suggest  # noqa: E402
import signin  # noqa: E402
import statuspush  # noqa: E402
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

    def test_a_suggestion_there_is_not_missing_here(self):
        known = [case(2, "so gewollt", f"{LINK}2"), case(3, "gemeldet", "", report=f"{pullcase.REPO}/issues/3"), case(4, "so gewollt", f"{LINK}4")]
        rows = [row(2, kind="suggestion"), row(3, kind="suggestion"), row(4), row(9, kind="suggestion")]
        got = rs.compare(rows, known, {f"{known[2].id} {rs.KIND}": {"mine": rs.SUGGESTION, "theirs": rs.BUG, "sent": rs.SENT}})      # Nr. 4 ist eben gekennzeichnet, die Seite zeigt es noch nicht
        self.assertEqual((got.new, got.differs, got.settled, got.only, got.soon), ([], [], [], [], 0))
        self.assertEqual(len(rs.compare(rows, known).differs), 1)

    def test_a_decision_holds_until_something_changes(self):
        known = [case(2, "angenommen", f"{LINK}2")]
        decided = {known[0].id: {"mine": "angenommen", "theirs": "gemeldet"}}
        self.assertEqual(rs.compare([row(2)], known, decided).differs, [])
        self.assertEqual(len(rs.compare([row(2)], known, decided).settled), 1)
        self.assertEqual(len(rs.compare([row(2)], known, {known[0].id: decided[known[0].id] | {"sent": rs.UNSURE}}).differs), 1)
        self.assertEqual(len(rs.compare([row(2, "fixed")], known, decided).differs), 1)
        known[0].status = "behoben"
        self.assertEqual(len(rs.compare([row(2)], known, decided).differs), 1)

    def test_both_sides_changed(self):
        known = [case(2, "angenommen", f"{LINK}2")]
        for before, want in (({}, False), ({known[0].id: {"mine": "gemeldet", "theirs": "gemeldet"}}, True), ({known[0].id: {"mine": "angenommen", "theirs": "gemeldet"}}, False)):
            got = rs.compare([row(2, "fixed")], known, {}, before)
            self.assertEqual((got.differs + got.newer)[0].both, want)

    def test_which_side_changed(self):
        """Grundlage ist der letzte gemeinsame Stand (G295)."""
        for mine, theirs, base, want in (("gemeldet", "fixed", ("gemeldet", "gemeldet"), "newer"), ("angenommen", None, ("gemeldet", "gemeldet"), "ahead"), ("angenommen", "fixed", ("gemeldet", "gemeldet"), "differs"), ("angenommen", "fixed", None, "differs")):
            known = [case(2, mine, f"{LINK}2")]
            rows = [row(2, theirs) if theirs else row(2)]
            got = rs.compare(rows, known, {}, {known[0].id: dict(zip(("mine", "theirs"), base))} if base else {})
            self.assertEqual({k: len(getattr(got, k)) for k in ("newer", "ahead", "differs")}, {"newer": 0, "ahead": 0, "differs": 0} | {want: 1}, (mine, theirs, base))

    def test_loading_twice_decides_nothing(self):
        """Bis 1.290 galt ein offener Unterschied nach dem zweiten Laden als gemeinsamer Stand."""
        with tempfile.TemporaryDirectory() as d:
            s = rs.Store(Path(d) / "repo.json")
            known = [case(2, "gemeldet", f"{LINK}2")]
            s.seen([row(2)], known)                                             # beide gleich
            for _ in range(3):
                s.seen([row(2, "fixed")], known)
                s = rs.Store(s.file)
                got = rs.compare([row(2, "fixed")], known, s.decided, s.base)
                self.assertEqual((len(got.newer), len(got.differs), s.last[known[0].id]["theirs"]), (1, 0, "behoben"))
            s.decide(known[0].id, "gemeldet", "behoben")                        # der Mensch behält seinen
            self.assertEqual(s.base[known[0].id], {"mine": "gemeldet", "theirs": "behoben"})
            self.assertEqual(len(rs.compare([row(2, "fixed")], known, s.decided, s.base).settled), 1)
            self.assertEqual(len(rs.compare([row(2, "to be fixed")], known, s.decided, s.base).newer), 1)

    def test_a_store_from_before(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "repo.json"
            f.write_text(json.dumps({"last": {"a": {"mine": "gemeldet", "theirs": "gemeldet"}, "b": {"mine": "gemeldet", "theirs": "behoben"}}}), encoding="utf-8")
            self.assertEqual(set(rs.Store(f).base), {"a"})                       # ein offener Unterschied war nie gemeinsam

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
            s.decide("a", "gemeldet", "behoben", rs.SENT)
            s.decide("a", "gemeldet", "behoben")                                # was hinausging, bleibt gemerkt
            self.assertEqual((s.told("a", "gemeldet", "behoben"), s.told("a", "bestätigt", "behoben"), s.told("b", "", "")), (rs.SENT, None, None))
            self.assertEqual(s.like({"sth_borg.1007"})["no"], 7)
            self.assertIsNone(s.like({"sth_borg.1007"}, f"{LINK}7"))            # das ist er selbst
            for broken in ("[]", "{", '{"links": 3, "decided": [1]}', '{"links": {"x": 1}}'):
                f.write_text(broken, encoding="utf-8")
                self.assertEqual(rs.Store(f).links, {})

    def test_foreign_rows_cannot_break_it(self):
        rows = [{"number": 5, "kind": "bug"}, row(6, reporter=["x"], history="x", created=5, title=None, recent_event={"a": 1})]
        self.assertEqual([r["number"] for r, _ in rs.compare(rows, []).new], [6, 5])
        self.assertEqual((rs.since(rows[1]), rs.day(5), rs.day("2026-12-26T19:43:18Z"), rs.day("x-y-z")), ("", "", "26.12.2026", ""))

    def test_answers_of_the_team(self):
        note = lambda text, by="Dev", team=True, date="2026-12-27": {"by": by, "team": team, "date": date, "text": text}
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.json"
            f.write_text(json.dumps({"dialog": [{"q": "Schon da,\n von Hand"}]}), encoding="utf-8")
            c = cs.Case(id="a", title="A", status="gemeldet", link=f"{LINK}2", file=f)
            notes = [note("Which year?", date="2026-12-26"), note("Which year?", date="2026-12-26"), note("Von einem anderen Tester", team=False), note("Eigener", "ICH"), note("x", "github-actions[bot]"), note("Status: Fixed in Dev\nKind: Bug"),
                     note("Schon da, von Hand"), note("Status: Rejected\nNot a bug"), {"by": 5, "team": True}, "x"]
            rows = [row(2, notes=notes), row(3, notes=[note("Kein Fall dazu")]), row(2, kind="test plan", notes=[note("1 ok")]), row(2, notes="kaputt")]
            got = rs.answers(rows, [c], set(), "ich")
            self.assertEqual([(a.text, a.who, a.day, a.art) for a in got], [("Status: Rejected\nNot a bug", "Dev", "27.12.2026", "idea"), ("Which year?", "Dev", "26.12.2026", "question")])
            self.assertEqual(len(rs.answers(rows, [c], {got[0].id}, "ich")), 1)
            self.assertEqual(len(rs.answers(rows, [c], set())), 3)              # ohne bekannten Namen ist der eigene dabei

    def test_age_of_the_page(self):
        def read(url, most, handler=None, heads=None):
            heads["Last-Modified"] = "Sat, 26 Dec 2026 19:48:52 GMT"
            return b"[]"
        with mock.patch.object(online, "read", read):
            rows, when = rs.fetch()
        self.assertEqual((rows, when[:10]), ([], "26.12.2026"))


class Ideas(unittest.TestCase):
    def test_comments_on_suggestions(self):
        note = lambda text, by="Dev": {"by": by, "team": True, "date": "2026-12-27", "text": text}
        idea = cs.Case(id="1v", title="Billiger bauen", status="gemeldet", link=f"{LINK}5", kind="suggestion", file=Path("gibt es nicht"))
        fault = cs.Case(id="2", title="Fall", status="so gewollt", link=f"{LINK}6", file=Path("gibt es nicht"))
        rows = [row(5, kind="suggestion", notes=[note("Good idea"), note("Mein eigener", "Ich")]), row(6, kind="suggestion", notes=[note("Makes sense")]), row(7, kind="suggestion", notes=[note("Kenne ich nicht")]),
                row(5, kind="test plan", notes=[note("1.2 ok")])]
        got = rs.answers(rows, [fault], set(), "ich", [idea])
        self.assertEqual({(a.text, a.case.id, a.idea) for a in got}, {("Good idea", "1v", True), ("Makes sense", "2", True)})
        self.assertEqual(rs.answers([row(5, notes=[note("x")])], [], set(), "", [idea]), [])      # als Fehler gemeldet gehört er nicht zu einem Vorschlag
        text = rs.why_none(rows, [fault], {a.id for a in got}, "ich", [idea])
        for part in ("Nachgesehen: 4 Kommentare", "Von dir selbst: 1.", "die nicht von hier sind: 1.", "nur ein Befehl: 2."):
            self.assertIn(part, text)


class FromDiscord(unittest.TestCase):
    def test_the_store_knows_which_reports_were_taken_over(self):
        with tempfile.TemporaryDirectory() as d:
            s = rs.Store(Path(d) / "x" / "repo.json")
            s.take([row(1) | {"bot": True}, row(2) | {"bot": False}, row(3) | {"bot": "true"}], "")
            self.assertEqual({v["no"]: v.get("bot") for v in rs.Store(s.file).links.values()}, {1: True, 2: None, 3: None})


class NoAnswers(unittest.TestCase):
    def test_an_empty_list_explains_itself(self):
        said = lambda by, team=True: {"by": by, "team": team, "text": "ok", "date": "2026-12-20"}
        self.assertIn("noch niemand aus dem Team", rs.why_none([row(1) | {"notes": [said("Jemand", False)]}], [], set()))
        text = rs.why_none([row(1) | {"kind": "bug", "notes": [said("Ich"), said("Chef")]}, row(2) | {"kind": "suggestion", "notes": [said("Chef")]}], [], set(), "ich")
        for part in ("Nachgesehen: 3 Kommentare", "Von dir selbst: 1.", "die nicht von hier sind: 2."):
            self.assertIn(part, text)
        self.assertNotIn("Schon im Verlauf", text)


class InTheTool(AppCase):
    def make(self, i, status, link):
        f = self.app.CASES / f"2026-12-01_10000{i}.json"
        self.app.CASES.mkdir(exist_ok=True)
        f.write_text(json.dumps({"title": f"Fall {i}", "desc": "x", "status": status, "link": link, "bugreport": {"vars": {"title": f"Fall {i}", "title_en": f"Bericht {i}"}, "txt": {}}}), encoding="utf-8")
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
        self.assertTrue(activity._where(w.pages[1]).endswith("Auf beiden Seiten anders"), activity._where(w.pages[1]))
        self.assertEqual((w.parts["ask"].open, w.parts["new"].btn.cget("text")), (True, "▸ Neue Berichte im Repo: 1"))      # was zu entscheiden ist, steht offen da
        self.assertFalse(w.blocks["own"].winfo_manager() or w.lbl_even.winfo_manager())         # leere Blöcke fehlen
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

    def test_newer_states_with_one_click_and_back(self):
        a, b, c = (self.make(n, "gemeldet", f"{LINK}{n}") for n in (2, 3, 4))
        self.window([row(2), row(3), row(4)]).destroy()                         # hier waren sich alle einig
        read = lambda: [json.loads(f.read_text(encoding="utf-8"))["status"] for f in (a, b, c)]
        c.write_text(c.read_text(encoding="utf-8").replace("gemeldet", "angenommen"), encoding="utf-8")
        w = self.window([row(2, "fixed"), row(3, "fixed"), row(4)])
        self.assertEqual((len(w.newer.get_children()), len(w.ahead.get_children()), len(w.differs.get_children()), read()), (2, 1, 0, ["gemeldet", "gemeldet", "angenommen"]))
        self.assertTrue(w.parts["newer"].open and w.blocks["own"].winfo_manager() and not w.parts["ahead"].open)
        before = json.loads(a.read_text(encoding="utf-8"))
        w.btn_adopt.invoke()
        self.assertEqual((read(), len(w.newer.get_children())), (["behoben", "behoben", "angenommen"], 0))
        after = json.loads(a.read_text(encoding="utf-8"))
        self.assertEqual({k: v for k, v in after.items() if k != "status"}, {k: v for k, v in before.items() if k != "status"})      # nur der Status
        self.assertIn("2 Stände", w.lbl_undo.cget("text"))
        w.btn_undo.invoke()
        self.assertEqual((read(), len(w.newer.get_children()), w.row_undo.winfo_manager()), (["gemeldet", "gemeldet", "angenommen"], 2, ""))
        w.destroy()

    def test_by_itself_only_when_switched_on(self):
        a = self.make(2, "gemeldet", f"{LINK}2")
        read = lambda: json.loads(a.read_text(encoding="utf-8"))["status"]
        self.window([row(2)]).destroy()
        self.app.cfg[rs.AUTO] = True
        w = self.window([row(2, "fixed")])
        self.assertEqual((read(), bool(w.row_undo.winfo_manager())), ("behoben", True))
        w.destroy()

    def test_all_the_same(self):
        self.make(2, "gemeldet", f"{LINK}2")
        w = self.window([row(2)])
        self.assertIn("Alles auf demselben Stand", w.lbl_even.cget("text"))
        self.assertFalse(any(b.winfo_manager() for b in w.blocks.values()))
        w.destroy()

    def account(self, may=True, fail=None):
        a = mock.Mock(login="Tester")
        a.trusted.return_value = may
        a.sent = []

        def comment(no, text):
            exc = (fail or {}).pop(no, None)
            if exc is None or isinstance(exc, signin.Unsure):
                a.sent.append((no, text))
            if exc:
                raise exc
        a.comment.side_effect = comment
        return a

    def three(self, a):
        """Drei Fälle mit anderem Status, alle markiert, das Fenster mit der Rückfrage ist offen."""
        for n in (2, 3, 4):
            self.make(n, "angenommen", f"{LINK}{n}")
        self.app.refresh_cases()
        w = rs.Window(self.app, lambda: ([row(n) for n in (2, 3, 4)], ""), a)
        self.wait(lambda: not w.busy)
        return w, self.push(w)

    def push(self, w):
        w.differs.selection_set(w.differs.get_children())
        self.app.update()
        self.assertEqual(str(w.btn_push.cget("state")), "normal")
        p = w.push()
        self.wait(lambda: not p.busy)
        return p

    def run_it(self, p):
        with mock.patch.object(statuspush, "PAUSE", 1):
            p.btn.invoke()
            self.wait(lambda: not p.running)

    def test_three_with_one_confirmation(self):
        a = self.account()
        w, p = self.three(a)
        self.assertEqual((len(p.tree.get_children()), a.sent), (3, []))         # erst der Klick schickt
        self.run_it(p)
        self.assertEqual(sorted(a.sent), [(n, "Status: To be Fixed") for n in (2, 3, 4)])
        self.assertEqual((w.differs.get_children(), str(p.btn.cget("state"))), ((), "disabled"))
        p.close()
        w.var_settled.set(True)
        w.fill()
        self.assertEqual({w.differs.set(i, "hint") for i in w.differs.get_children()}, {"schon abgeschickt"})
        w.destroy()

    def test_a_stop_in_the_middle_sends_nothing_twice(self):
        a = self.account(fail={3: online.NotThere("weg")})
        w, p = self.three(a)
        self.run_it(p)
        self.assertEqual([n for n, _ in a.sent], [4])                           # der neueste zuerst, bei 3 war Schluss
        for part in ("weg", "Schon draußen: #4", "#3, #2"):
            self.assertIn(part, p.lbl.cget("text"))
        self.run_it(p)
        self.assertEqual([n for n, _ in a.sent], [4, 3, 2])
        p.close()
        w.destroy()

    def test_unsure_is_asked_and_left_out(self):
        a = self.account(fail={3: signin.Unsure("unklar")})
        w, p = self.three(a)
        self.run_it(p)
        p.close()
        w.destroy()
        self.app.repo = rs.Store(self.app.repo.file)                            # auch nach einem Neustart
        w = rs.Window(self.app, lambda: ([row(n) for n in (2, 3, 4)], ""), a)
        self.wait(lambda: not w.busy)
        self.assertEqual(len(w.differs.get_children()), 2)
        p = self.push(w)
        p.btn.invoke()                                                          # die Tests brechen ab
        self.assertFalse(p.running)
        with mock.patch.object(statuspush.messagebox, "askyesnocancel", lambda *x, **k: False):
            self.run_it(p)
        self.assertEqual([n for n, _ in a.sent], [4, 3, 2])
        p.close()
        w.destroy()

    def test_kept_only_here_comes_back(self):
        a = self.account()
        self.make(2, "angenommen", f"{LINK}2")
        self.app.refresh_cases()
        w = rs.Window(self.app, lambda: ([row(2)], ""), a)
        self.wait(lambda: not w.busy)
        w.differs.selection_set(w.differs.get_children())
        self.app.update()
        w.decide(rs.MINE)
        self.assertIn("Im Repo hat sich nichts geändert", w.told.cget("text"))
        self.assertEqual((w.differs.get_children(), a.sent), ((), []))
        w.var_settled.set(True)
        w.fill()
        self.assertEqual(w.differs.set("2026-12-01_100002", "hint"), "nur hier behalten")
        p = self.push(w)
        self.run_it(p)
        self.assertEqual(a.sent, [(2, "Status: To be Fixed")])
        p.close()
        w.destroy()

    def test_the_reason_is_there(self):
        for a, want in ((mock.Mock(login=""), "Anmeldung bei GitHub"), (self.account(False), "Rechte")):
            w, p = self.three(a)
            self.assertIn(want, p.lbl.cget("text"))
            self.assertEqual((str(p.btn.cget("state")), str(p.btn_sign.cget("state"))), ("disabled", "normal"))
            w.look()
            self.assertEqual(bool(w.btn_push.winfo_manager()), not a.login)     # fest steht: keine Rechte. Dann ist der Knopf weg
            self.app.repo.rights.clear()
            a.comment.assert_not_called()
            p.close()
            w.destroy()

    def test_answers_go_into_the_history_once(self):
        app = self.app
        f, g = self.make(2, "gemeldet", f"{LINK}2"), self.make(3, "gemeldet", f"{LINK}3")
        app.refresh_cases()
        app._load_case(f)
        rows = [row(n, notes=[{"by": "Dev", "team": True, "date": "2026-12-26", "text": f"Fixed {n}"}, {"by": "Tester", "team": True, "date": "2026-12-27", "text": "Mein eigener"}]) for n in (2, 3)]
        w = rs.Window(app, lambda: (rows, ""), mock.Mock(login="Tester"))
        self.wait(lambda: not w.busy)
        self.assertEqual((len(w.talk.get_children()), w.parts["talk"].n), (2, 2))
        self.assertNotIn("dialog", json.loads(f.read_text(encoding="utf-8")))   # von selbst passiert nichts
        w.talk.selection_set(w.talk.get_children())
        app.update()
        self.assertIn("Fixed 2", w.box.get("1.0", "end"))
        w.hear()
        for x, n in ((f, 2), (g, 3)):
            d = json.loads(x.read_text(encoding="utf-8"))
            self.assertEqual(([(m["q"], m["who"], m["date"], m["art"]) for m in d["dialog"]], d["status"]), ([(f"Fixed {n}", "Dev", "26.12.2026", "built")], "gemeldet"))
        self.assertEqual((w.talk.get_children(), app.case_id()), ((), f.stem))
        w.destroy()
        app.repo = rs.Store(app.repo.file)                                      # nach einem Neustart, ohne Anmeldung
        w = self.window(rows)
        self.assertEqual(w.talk.get_children(), ())
        w.destroy()

    def test_an_answer_to_my_own_suggestion(self):
        app = self.app
        f = app.SUGGESTIONS / "2026-12-01_100001v.json"
        suggest.write(f, suggest.Suggestion(title="Billiger bauen", status="gemeldet", link=f"{LINK}5"))
        rows = [row(5, kind="suggestion", notes=[{"by": "Dev", "team": True, "date": "2026-12-26", "text": text} for text in ("Good idea", "Planned")])]
        w = self.window(rows)
        ids = w.talk.get_children()
        self.assertEqual([w.talk.set(i, "title") for i in ids], ["💡 Vorschlag: Billiger bauen"] * 2)
        w.talk.selection_set(ids[0])
        app.update()
        w.hear()
        self.assertEqual(len(suggest.read(f).talk), 1)
        app._suggestion = win = suggest.Window(app, app.SUGGESTIONS, f)      # jetzt ist er offen
        self.assertEqual((win.btn_talk.cget("text"), win.btn_talk.winfo_manager()), ("💬 Antworten (1)", "pack"))
        w.talk.selection_set(w.talk.get_children())
        app.update()
        w.hear()
        self.assertEqual(win.btn_talk.cget("text"), "💬 Antworten (2)")
        win.btn_talk.invoke()
        win.close()
        self.assertEqual({x["q"] for x in suggest.read(f).talk}, {"Good idea", "Planned"})
        self.assertEqual(w.talk.get_children(), ())
        w.destroy()

    def test_marked_as_a_suggestion_there(self):
        app = self.app
        f = self.make(2, "gemeldet", f"{LINK}2")
        app.repo.take([row(2)], "")
        app.refresh_cases()
        app._load_case(f)
        for may in (False, True):
            app.repo.rights.clear()
            a = self.account(may)
            with mock.patch.object(signin, "Account", lambda *x: a):
                w = app.dev_talk()
                app._set_text(w.boxes["q"], "This is a suggestion, not a bug.")
                w.cmb_art.current(list(devtalk.ARTS).index(devtalk.IDEA))
                w.show_status()
                self.wait(lambda: bool(app.repo.rights) and bool(w.row_kind.winfo_manager()) == may)
                self.assertEqual(bool(w.row_kind.winfo_manager()), may)          # ohne Rechte kein Knopf
                if may:
                    w.tell_kind()
                    p = next(x for x in w.winfo_children() if isinstance(x, statuspush.Window))
                    self.wait(lambda: not p.busy)
                    self.assertEqual(a.sent, [])
                    self.run_it(p)
                    self.assertEqual(a.sent, [(2, "Kind: Suggestion")])
                    self.assertFalse(w.row_kind.winfo_manager())                 # nicht noch einmal
                    p.close()
                w.close()
        w = rs.Window(app, lambda: ([row(2, kind="suggestion")], ""), a)
        self.wait(lambda: not w.busy)
        self.assertEqual((w.only.get_children(), w.new.get_children(), w.posts()), ((), (), []))
        w.destroy()
        app.cases_page.fill()
        self.assertEqual(app.cases_page.tree.set(f.stem, "repo"), "#2")
        r = app.report_page
        r.set_status("so gewollt")
        self.assertFalse(r.btn_status.winfo_manager())                          # sein Status zählt dort anders

    def test_in_the_bug_report(self):
        app, r = self.app, self.app.report_page
        f = self.make(2, "gemeldet", f"{LINK}2")
        app.repo.take([row(2)], "")
        app.refresh_cases()
        app._load_case(f)
        r.show_repo()
        self.assertFalse(r.btn_status.winfo_manager())
        for may in (False, True):                                               # ohne Rechte dort gibt es den Knopf nicht
            app.repo.rights.clear()
            r.ask_rights_again()
            with mock.patch.object(signin, "Account", lambda *x, may=may: self.account(may)):
                r.set_status("angenommen")
                self.wait(lambda: bool(app.repo.rights) and r._may == may)
            self.assertEqual(bool(r.btn_status.winfo_manager()), may)
        self.assertIn("gemeldet", r.lbl_repo.cget("text"))
        a = self.account()
        with mock.patch.object(statuspush.signin, "Account", lambda: a):
            r.btn_status.invoke()
        p = next(x for x in app.winfo_children() if isinstance(x, statuspush.Window))
        self.wait(lambda: not p.busy)
        self.assertEqual(a.sent, [])
        self.run_it(p)
        self.assertEqual(a.sent, [(2, "Status: To be Fixed")])
        self.assertFalse(r.btn_status.winfo_manager())
        p.close()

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
        rs.at_start(self.app, nothing)
        rs.at_start(self.app, lambda: ([row(1), row(2)], ""))
        self.wait(lambda: "(2)" in self.app.cases_page.btn_sync.cget("text"))
        self.assertEqual(self.dialogs, [])


if __name__ == "__main__":
    unittest.main()

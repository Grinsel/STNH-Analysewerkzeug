"""Im Berichte-Repo gelöschte Berichte (vanished.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import attach  # noqa: E402
import gui  # noqa: E402
import cases as cs  # noqa: E402
import followup  # noqa: E402
import myreports  # noqa: E402
import online  # noqa: E402
import pullcase  # noqa: E402
import reposync as rs  # noqa: E402
import statuspush  # noqa: E402
import tellrepo  # noqa: E402
import vanished as v  # noqa: E402
import whose  # noqa: E402
from appcase import AppCase  # noqa: E402

URL, POST = pullcase.REPO + "/issues/", "https://discord.com/channels/1/2"


def row(n, **more):
    return {"number": n, "kind": "bug", "title": f"Bericht {n}", "status": "open", "reporter": "Tester", "url": URL + str(n), "discord": ""} | more


def case(i, report="", link="", **more):
    return cs.Case(id=str(i), title=f"Fall {i}", status="gemeldet", link=link, report=report, file=Path("x"), **more)


class Reckoning(unittest.TestCase):
    def test_who_is_suspected(self):
        known = [case(1, URL + "5"), case(2, URL + "9"), case(3, "", URL + "6"), case(4, "", POST), case(5, URL + "7"), case(6, URL + "4", kind="suggestion")]
        got = lambda rows, last=None: [(x.case.id, x.no) for x in v.suspects(rows, known, last or {})]
        self.assertEqual(got([row(7), row(8)]), [("1", 5), ("3", 6)])                      # 9 kann eben erst dazugekommen sein
        self.assertEqual(got([row(7), row(8)], {"2": {}}), [("1", 5), ("2", 9), ("3", 6)])      # stand aber schon einmal darin
        self.assertEqual(got([row(7), row(20, kind="test plan")]), [("1", 5), ("2", 9), ("3", 6)])      # Nummern gibt es nur einmal
        self.assertEqual(got([], {"1": {}, "2": {}}), [])                                   # eine leere Liste sagt gar nichts

    def test_only_410_means_deleted(self):
        for code, want in ((410, True), (200, False), (404, None), (403, None), (429, None), (500, None), (301, None)):
            self.assertIs(v.check(5, lambda no, code=code: code), want, code)

        def broken(no):
            raise online.NotThere("kein Internet")
        self.assertIsNone(v.check(5, broken))

    def test_what_is_kept_in_mind(self):
        a, b = case(1, URL + "5"), case(2, URL + "6")
        m = v.Memory({})
        m.learn([(v.Lost(a, 5, False), None), (v.Lost(b, 6, False), True)], [a, b], {9})
        self.assertEqual([(x.no, x.sure) for x in m.open([a, b])], [(5, False), (6, True)])
        self.assertEqual(m.numbers(), {6})                   # ein Verdacht hält nichts auf
        m.learn([(v.Lost(b, 6, False), None)], [a, b], {9})
        self.assertEqual(m.numbers(), {6})                   # einmal sicher bleibt sicher, auch ohne Internet
        m.keep("2")
        self.assertEqual([x.no for x in m.open([a, b])], [5])
        m.learn([(v.Lost(b, 6, False), True)], [a, b], {9})
        self.assertEqual(([x.no for x in m.open([a, b])], m.numbers()), ([5], {6}))      # „So lassen“ fragt nicht noch einmal, hinaus geht trotzdem nichts
        m.learn([(v.Lost(a, 5, False), False)], [a, b], {9})
        self.assertEqual(m.open([a, b]), [])                 # es gibt ihn doch
        m.learn([], [a, b], {6, 9})
        self.assertEqual(m.rows, {})                         # wieder in der Liste

    def test_broken_file(self):
        for bad in (None, [], "x", {"1": 5, "2": {"no": "5", "how": "sure"}, "3": {"no": 5, "how": "x"}}):
            self.assertEqual(v.Memory(bad).rows, {})
        with tempfile.TemporaryDirectory() as d:
            s = rs.Store(Path(d) / "repo.json")
            s.gone.rows["1"] = {"no": 5, "how": v.SURE, "sure": True}
            s.save()
            self.assertEqual(rs.Store(s.file).gone.numbers(), {5})

    def test_asks_only_a_few_and_never_twice(self):
        known = [case(i, URL + str(i)) for i in range(1, 31)]
        store, asked = mock.Mock(last={}, gone=v.Memory({"3": {"no": 3, "how": v.SURE, "sure": True}})), []
        got = v.look(store, [row(99)], known, lambda no: asked.append(no) or None)
        self.assertEqual((len(asked), 3 in asked, len(got)), (v.MOST, False, 30))

    def test_compare_has_its_own_group(self):
        a, b = case(1, URL + "5"), case(2, URL + "90")
        self.assertEqual(rs.compare([row(7)], [a, b]).soon, 2)
        m = v.Memory({"1": {"no": 5, "how": v.GUESS}})
        self.assertEqual(rs.compare([row(7)], [a, b], gone=m).soon, 1)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.app.app_dir = self.app.CASES.parent
        self.asked = []

    def make(self, i, report="", link="", **more):
        f = self.app.CASES / f"2026-12-01_10000{i}.json"
        self.app.CASES.mkdir(exist_ok=True)
        f.write_text(json.dumps({"title": f"Fall {i}", "desc": "x", "status": "gemeldet", "link": link, "report": report, "sent": bool(report), "bugreport": {"vars": {"title": f"Fall {i}"}, "txt": {}}} | more), encoding="utf-8")
        self.app.refresh_cases()
        return f

    def read(self, f):
        return json.loads(f.read_text(encoding="utf-8"))

    def wait(self, done):
        end = time.time() + 10
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(done())

    def window(self, rows, answer=True):
        w = rs.Window(self.app, lambda: (rows, ""), mock.Mock(login=""), ask=lambda no: self.asked.append(no) or answer)
        for _ in range(3):
            self.wait(lambda: not w.busy)
        self.addCleanup(lambda: w.winfo_exists() and w.destroy())
        return w

    def test_the_group_and_letting_go(self):
        f, g = self.make(1, URL + "5"), self.make(2, URL + "6", POST)
        w = self.window([row(9)])
        self.assertEqual((sorted(self.asked), bool(w.parts["lost"].winfo_manager()), len(w.lost.rows)), ([5, 6], True, 2))
        self.assertEqual({x.case.id: x.sure for x in w.lost.rows}, {f.stem: True, g.stem: True})
        before = f.read_bytes(), g.read_bytes()
        self.assertEqual(before, (f.read_bytes(), g.read_bytes()))      # von selbst ändert sich nichts
        self.assertEqual(str(w.lost.tree.cget("selectmode")), "browse")
        for x in (f, g):
            w.lost.tree.selection_set(x.stem)
            self.app.update()
            w.lost.btns[0].invoke()
        d, e = self.read(f), self.read(g)
        self.assertEqual((d["status"], d["link"], d.get("report", "")), ("Entwurf", "", ""))
        self.assertEqual((e["status"], e["link"], e.get("report", "")), ("gemeldet", POST, ""))      # in Discord gilt er weiter
        self.assertFalse(w.parts["lost"].winfo_manager())
        self.assertEqual(self.app.repo.gone.rows, {})

    def test_the_case_too(self):
        f, g, h = self.make(1, URL + "5"), self.make(2, URL + "6", POST), self.make(3, URL + "7")
        w, asked, binned = self.window([row(9)]), [], []

        def ask(title, text, **more):
            asked.append((text, more["default"]))
            return self.yes
        with mock.patch.object(v.messagebox, "askyesno", ask), mock.patch.object(gui.winhelp, "recycle", lambda files: binned.append(files[0]) or files[0].unlink() or True):
            for x, self.yes in ((f, False), (g, True)):
                w.lost.tree.selection_set(x.stem)
                self.app.update()
                w.lost.btns[0].invoke()
            self.assertEqual(([d for _, d in asked], ["Discord" in t for t, _ in asked]), (["no", "no"], [False, True]))
            self.assertEqual((binned, f.is_file(), self.read(f)["status"]), ([g], True, "Entwurf"))
            self.app._load_case(h)                           # derselbe Weg im offenen Fall
            self.assertTrue(whose.undo(self.app))
        self.assertEqual((binned, len(asked), self.app.case_id(create=False)), ([g, h], 4, ""))

    def test_leave_it_and_the_bin(self):
        f, g = self.make(1, URL + "5"), self.make(2, URL + "6")
        w = self.window([row(9)])
        w.lost.tree.selection_set(f.stem)
        self.app.update()
        w.lost.btns[2].invoke()
        self.assertEqual([x.case.id for x in w.lost.rows], [g.stem])
        w.destroy()
        w = self.window([row(9)])
        self.assertEqual([x.case.id for x in w.lost.rows], [g.stem])      # fragt nicht noch einmal
        w.lost.tree.selection_set(g.stem)
        self.app.update()
        w.lost.btns[3].invoke()
        self.assertTrue(g.is_file())                         # die Rückfrage im Test sagt nein
        with mock.patch.object(v.messagebox, "askyesno", return_value=True), mock.patch.object(self.app, "delete_cases") as gone:
            w.lost.btns[3].invoke()
        self.assertEqual([c.id for c in gone.call_args.args[0]], [g.stem])

    def test_report_again_shows_the_preview(self):
        f = self.make(1, URL + "5", POST)
        w = self.window([row(9)])
        w.lost.tree.selection_set(f.stem)
        self.app.update()
        with mock.patch.object(tellrepo, "show") as shown:
            w.lost.btns[1].invoke()
        shown.assert_called_once_with(self.app)
        self.assertEqual((self.app.case_id(), self.app._report, self.app.report_page._saved_link), (f.stem, "", POST))

    def test_not_sure_without_an_answer(self):
        f = self.make(1, URL + "5")
        w = self.window([row(9)], answer=None)
        self.assertEqual([(x.no, x.sure) for x in w.lost.rows], [(5, False)])
        w.lost.tree.selection_set(f.stem)
        self.app.update()
        self.assertIn("nicht bestätigt", str(w.lost.lbl.cget("text")))
        self.assertFalse(v.gone(self.app, 5))
        w.destroy()
        w = self.window([row(9)], answer=False)
        self.assertEqual(w.lost.rows, [])
        w.destroy()
        self.asked.clear()
        w = self.window([])                                  # leere Liste: nie „gelöscht“
        self.assertEqual((w.lost.rows, self.asked), ([], []))

    def test_many_at_once_only_warn(self):
        for i in range(1, 8):
            self.make(i, URL + str(i))
        w = self.window([row(90)])
        self.assertIn("Auf einmal fehlen 7", str(w.lost.many.cget("text")))
        self.assertTrue(w.lost.many.winfo_manager())

    def test_nothing_goes_there_any_more(self):
        app = self.app
        f = self.make(1, URL + "5", POST)
        app._load_case(f)
        page = app.report_page
        app.repo.links = {(URL + "5").lower(): {"no": 5, "who": "Tester", "title": "Fall 1", "names": [], "status": "gemeldet", "kind": "bug"}}
        self.assertIsNotNone(statuspush.pending(app, f.stem, "behoben", 5))
        self.assertIsNotNone(statuspush.idea(app, f.stem, "x", 5))
        app.repo.gone.rows = {f.stem: {"no": 5, "how": v.SURE, "sure": True}}
        self.assertIsNone(statuspush.pending(app, f.stem, "behoben", 5))
        self.assertIsNone(statuspush.idea(app, f.stem, "x", 5))
        page._repo_shown = ()
        page.show_repo()
        self.assertIn("gelöscht", str(page.lbl_repo.cget("text")))
        self.assertEqual([bool(b.winfo_manager()) for b in (*page.btns_there, page.btn_undo)], [False, True, True])
        account = mock.Mock(login="Tester")
        w = followup.Window(app, f.stem, account)
        with mock.patch.object(type(w), "text", lambda s: "Neu"), mock.patch.object(type(w), "keep", lambda s: True), mock.patch.object(followup.messagebox, "askyesno", lambda title, *a, **k: title == "Vom Bericht lösen"):
            w.send()
        account.comment.assert_not_called()
        self.assertEqual(str(w.lbl.cget("text")), v.WHY)
        w.destroy()
        with mock.patch.object(whose.messagebox, "askyesno", lambda title, *a, **k: title == "Vom Bericht lösen"):
            page.btn_undo.invoke()
        self.assertEqual((app._report, page._saved_link, page.status), ("", POST, "gemeldet"))

    def test_files_stay_here(self):
        app = self.app
        f = self.make(1, URL + "5", due={"no": 5, "names": ["a.png"], "folder": "", "done": False})
        app.repo.gone.rows = {f.stem: {"no": 5, "how": v.SURE, "sure": True}}
        w = attach.Window(app, app, mock.Mock(login=""))
        app.update()
        self.assertEqual((w.chosen(), str(w.btn_folder.cget("state")), str(w.lbl.cget("text"))), ([f.stem], "disabled", v.WHY))
        w.destroy()

    def test_my_reports_say_so(self):
        self.assertEqual(myreports.where(case(1, URL + "5"), 5, True), "im Repo gelöscht")
        self.assertEqual(myreports.where(case(1, URL + "5", POST), 5), "Discord + Berichte-Repo Nr. 5")

    def test_a_case_only_in_the_repo_has_its_line(self):
        app = self.app
        app._load_case(self.make(1, URL + "5"))
        page = app.report_page
        page.show_repo()                                     # sonst kommt es mit dem nächsten Blick auf die Uhr
        self.assertIn("Im Berichte-Repo (Nr. 5)", str(page.lbl_repo.cget("text")))
        self.assertEqual([bool(b.winfo_manager()) for b in (page.row_repo, *page.btns_there, page.btn_undo)], [True, True, False, True])

    def test_quietly_at_the_start(self):
        f = self.make(1, URL + "5")
        v.at_start(self.app, [row(9)], lambda no: True)
        self.wait(lambda: self.app.repo.gone.rows)
        self.assertEqual(self.app.repo.gone.rows[f.stem]["how"], v.SURE)


if __name__ == "__main__":
    unittest.main()

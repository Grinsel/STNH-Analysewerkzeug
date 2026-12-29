"""Mehrere Fälle ins Berichte-Repo melden (reportmany.py, casereport.py). Kein Test geht ins Internet. Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import casereport  # noqa: E402
import reportmany as rm  # noqa: E402
import reposync  # noqa: E402
import signin  # noqa: E402
import tellrepo  # noqa: E402
from appcase import AppCase  # noqa: E402
from online import NotThere  # noqa: E402

POST = "https://discord.com/channels/1/90{}"


class Repo:
    """Das Berichte-Repo, nur im Speicher."""
    login = "Tester"

    def __init__(self):
        self.rows, self.comments, self.fail, self.rights, self.looked = [], [], {}, False, 0

    def issues(self):
        self.looked += 1
        return list(self.rows)

    def trusted(self):
        return self.rights

    def report(self, head, text):
        exc = self.fail.pop(len(self.rows), None)
        if exc and not isinstance(exc, signin.Unsure):
            raise exc
        self.rows.append({"number": 100 + len(self.rows), "title": head, "body": text})
        if exc:                                              # angekommen, aber die Antwort ging verloren
            raise exc
        return self.rows[-1]["number"]

    def comment(self, no, text):
        self.comments.append((no, text))


class Many(AppCase):
    def setUp(self):
        super().setUp()
        self.repo = Repo()
        p = mock.patch.object(rm, "PAUSE", 1)
        p.start()
        self.addCleanup(p.stop)

    def case(self, n, status="gemeldet", link=None, problem="1. Start", **more):
        self.app.CASES.mkdir(exist_ok=True)
        f = self.app.CASES / f"2026-12-01_10000{n}.json"
        f.write_text(json.dumps({"when": "2026-12-01 10:00", "title": f"Case {n}", "desc": "x", "status": status, "link": POST.format(n) if link is None else link,
                                 "bugreport": {"edition": "beta", "vars": {"title": f"Case {n}", "mod_version": "f97c0bb9"}, "txt": {"problem": problem}}} | more), encoding="utf-8")
        self.app.refresh_cases()
        return f

    def saved(self, n):
        return json.loads((self.app.CASES / f"2026-12-01_10000{n}.json").read_text(encoding="utf-8"))

    def wait(self, ready):
        end = time.time() + 10
        while not ready() and time.time() < end:
            self.app.update()
            time.sleep(.005)
        self.app.update()
        self.assertTrue(ready())

    def window(self):
        w = rm.Window(self.app, self.app, rm.fitting(self.app.known_cases), self.repo)
        w.parent = mock.Mock()
        self.wait(lambda: not w.busy)
        return w

    def run_it(self, w):
        w.btn.invoke()
        self.wait(lambda: not w.running)

    def test_the_same_text_on_both_ways(self):
        app = self.app
        folder = app.CASES.parent / "quelle"
        folder.mkdir()
        with zipfile.ZipFile(folder / "a.sav", "w") as z:                       # füllt in der Oberfläche sonst Reich und Jahr nach
            z.writestr("meta", 'version="v4.6"\nname="Undine"\ndate="2250.01.01"\n')
            z.writestr("gamestate", "x")
        said = "Der Schlüssel foo_bar_x fehlt in der Datei a.yml und wird nie gesetzt"
        full = {"edition": "beta", "kind": "", "tested": True, "saves": [str(folder / "a.sav")], "shots": [], "vars": {"title": "Eigener Titel", "title_en": "Own title", "mod_version": "f97c0bb9", "game_version": "v4.6.2", "game_mode": "multi", "system": "Windows 11", "store": "Steam",
                "map": "3K Map", "what_where": "events/a.txt:5", "save_start_version": "7e555e79", "recent_event": "STH_a.1", "gpu": "Karte", "ram": "32 GB"},
                "txt": {"summary": "Short", "problem": "1. Look at `x_y`\n2. Status: fixed", "cause": said, "fix": r"See C:\Users\Kirk\a.txt"}}
        for n, (rep, more) in enumerate(((full, {"analysis": said, "result": "unklar"}), (full | {"hardware": True, "tags": ["Bug", "Event"], "saves": []}, {}), (full | {"kind": "crash", "tested": False}, {}),
                                         ({"vars": {"title": "Nur das"}, "txt": {}}, {"desc": "Absturz beim Start"}), (full | {"save_links": {str(folder / "a.sav"): POST.format(8)}}, {}))):
            f = self.case(n, bugreport=rep, **more)
            r, tags, link = casereport.from_case(app, f.stem, json.loads(f.read_text(encoding="utf-8")))
            app._load_case(f)
            page = app.report_page
            self.assertEqual((tellrepo.title(r), tellrepo.body(r, tags, link)), (tellrepo.title(page.build()), tellrepo.body(page.build(), page.chosen_tags(), page.link)), n)
        self.assertNotIn("### Year", tellrepo.body(r, tags, link))              # was im gemeldeten Fall leer ist, bleibt leer
        self.assertFalse(app.report_page.auto.get("year") and app.report_page.vars["year"].get())

    def test_who_is_missing(self):
        for n, more in enumerate(({}, {"status": "Entwurf"}, {"link": ""}, {"link": tellrepo.pullcase.REPO + "/issues/5"}, {"report": tellrepo.pullcase.REPO + "/issues/6"}, {"status": "bestätigt"})):
            self.case(n, **more)
        self.assertEqual(sorted(c.id[-1] for c in rm.fitting(self.app.known_cases)), ["0", "5"])

    def test_one_after_the_other_and_nothing_twice(self):
        for n in range(4):
            self.case(n)
        self.repo.rows.append({"number": 7, "title": "Case 2", "body": f"<!-- report x -->\n### Discord\n\n{POST.format(2)}\n"})      # vom Import angelegt
        self.app._load_case(self.app.CASES / "2026-12-01_100001.json")
        self.app.txt_desc.insert("end", " eben getippt")
        w = self.window()
        self.assertIn("4 öffentlich", w.btn.cget("text"))
        self.assertEqual(len(self.repo.rows), 1)                                # noch nichts öffentlich
        w.tree.selection_set("0")
        self.app.update()
        self.assertIn("### Discord", w.box.get("1.0", "end"))
        self.run_it(w)
        self.assertEqual((len(self.repo.rows), self.repo.looked), (4, 4))
        self.assertEqual(self.saved(2)["report"], tellrepo.pullcase.REPO + "/issues/7")
        self.assertEqual({self.saved(n)["link"] for n in range(4)}, {POST.format(n) for n in range(4)})
        self.assertIn("eben getippt", self.saved(1)["desc"])
        self.assertEqual((self.app._report, self.app.case_id()), (self.saved(1)["report"], "2026-12-01_100001"))
        w.close()
        self.assertEqual(self.window().items, [])                               # ein zweiter Lauf hat nichts zu tun
        for n in range(4):                                                      # selbst wenn die Adressen verloren gingen
            f = self.app.CASES / f"2026-12-01_10000{n}.json"
            self.app.new_case(keep=False)
            f.write_text(json.dumps({k: v for k, v in self.saved(n).items() if k != "report"}), encoding="utf-8")
        self.app.refresh_cases()
        self.run_it(self.window())
        self.assertEqual(len(self.repo.rows), 4)

    def test_broken_off_in_the_middle(self):
        for n in range(4):
            self.case(n)
        self.repo.fail = {1: signin.Unsure("keine Antwort")}
        w = self.window()
        self.run_it(w)
        self.assertIn("unklar", w.lbl.cget("text"))
        self.assertEqual([bool(self.saved(n).get("report")) for n in range(4)].count(True), 1)
        self.assertEqual(len(self.repo.rows), 2)
        self.run_it(w)                                                          # zuerst nachsehen, dann weiter
        self.assertEqual((len(self.repo.rows), len({r["title"] for r in self.repo.rows})), (4, 4))
        self.assertTrue(all(self.saved(n)["report"] for n in range(4)))
        w.close()

    def test_without_the_list_nothing_is_sent(self):
        self.case(0)
        w = self.window()
        with mock.patch.object(self.repo, "issues", side_effect=NotThere("weg")):
            self.run_it(w)
        self.assertEqual((self.repo.rows, "weg" in w.lbl.cget("text"), "report" in self.saved(0)), ([], True, False))
        w.close()

    def test_one_that_is_refused_does_not_stop_the_others(self):
        for n in range(3):
            self.case(n)
        self.repo.fail = {0: signin.Refused("zu lang")}
        w = self.window()
        self.run_it(w)
        self.assertEqual((len(self.repo.rows), [x.state for x in w.items].count("nicht angenommen")), (2, 1))
        w.close()

    def test_stop_and_go_on(self):
        for n in range(3):
            self.case(n)
        w = self.window()
        real = self.repo.report
        with mock.patch.object(self.repo, "report", lambda *a: (setattr(w, "halt", True), real(*a))[1]):
            self.run_it(w)
        self.assertEqual(len(self.repo.rows), 1)
        self.assertIn("2 öffentlich", w.btn.cget("text"))
        self.run_it(w)
        self.assertEqual(len(self.repo.rows), 3)
        w.close()

    def test_hints_are_not_preselected(self):
        self.case(0, problem="Der Name ist nicht da und das ist ein Fehler")
        self.case(1, problem="")
        self.case(2, problem="Kirk was here")
        self.case(3)
        self.app.repo.links = {"x": {"no": 55, "names": ["sth_borg.7"]}}
        self.case(4, problem="STH_borg.7 is empty")
        with mock.patch.object(rm.cs, "me", lambda: "Kirk"):
            w = self.window()
        got = {x.case.id[-1]: (x.on, x.stop, " ".join(x.hints)) for x in w.items}
        self.assertEqual({k: v[:2] for k, v in got.items()}, {"0": (False, False), "1": (False, True), "2": (False, False), "3": (True, False), "4": (False, False)})
        for k, word in (("0", "deutsch"), ("1", "Problem"), ("2", "Benutzername"), ("4", "Nr. 55")):
            self.assertIn(word, got[k][2])
        row = str(next(i for i, x in enumerate(w.items) if x.case.id[-1] == "1"))
        w.toggle(row)                                                           # ohne Pflichtfeld geht es gar nicht
        self.assertIn("1 öffentlich", w.btn.cget("text"))
        w.close()

    def test_status_goes_along_with_rights(self):
        self.case(0, status="bestätigt")
        self.case(1)
        self.repo.rights = True
        w = self.window()
        self.assertTrue(w.chk_status.winfo_manager())
        self.run_it(w)
        self.assertEqual([x for _, x in self.repo.comments], ["Status: Confirmed"])
        self.assertNotIn("Case 0", "".join(line for _, line in self.app.activity.since(0)[0] if "Berichte-Repo" in line))
        w.close()

    def test_from_the_overview(self):
        self.case(0)
        self.case(1, link="")
        self.case(2, report=tellrepo.pullcase.REPO + "/issues/9")
        w = reposync.Window(self.app, lambda: ([], ""), self.repo)
        self.wait(lambda: not w.busy)
        self.assertEqual((len(w.data.only), w.data.soon, str(w.btn_all.cget("state"))), (2, 1, "normal"))      # Nr. 9 zeigt die Seite nur noch nicht
        w.btn_all.invoke()
        m, = [x for x in w.winfo_children() if isinstance(x, rm.Window)]
        self.assertEqual(len(m.items), 1)
        self.wait(lambda: not m.busy)
        self.run_it(m)
        self.assertEqual(len(w.data.only), 1)
        m.close()
        w.destroy()


if __name__ == "__main__":
    unittest.main()

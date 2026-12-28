"""Nachtest ohne KI (retested.py). Nichts geht ins Internet. Start: python -m unittest discover tests"""
import json
import re
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import followup  # noqa: E402
import retested as rt  # noqa: E402
import signin  # noqa: E402
from appcase import AppCase, NoKey  # noqa: E402

AGAIN = re.compile(r"^[ \t]*\**(works now|still there)\b\**[ \t.:,!-]*(?:in[ \t]+)?`?([0-9a-f]{6,12}\b)?", re.I | re.M)      # so sucht das Berichte-Repo (tools/build.py)
POST, REPORT = "https://discord.com/channels/1/2/3", "https://github.com/Spock55000/stnh-reports/issues/12"
MAPS = ["1400+ Map", "3K Map"]


def row(where, works, new=True):
    return {"map": where, "new_game": new, "works": works}


class Rules(unittest.TestCase):
    def test_the_reply(self):
        rows = [row("1400+ Map", False), row("3K Map", True)]
        text = rt.message("f97c0bb9", rows, "The Xindi are missing from the start.")
        self.assertEqual(text, "Retested:\nworks now in f97c0bb9: 3K Map, new game\nstill there in f97c0bb9: 1400+ Map, new game\nNew: The Xindi are missing from the start.")
        self.assertEqual(AGAIN.findall(text), [("works now", "f97c0bb9"), ("still there", "f97c0bb9")])
        self.assertEqual(rt.message("f97c0bb9", [row("", True, False)]), "Retested:\nworks now in f97c0bb9")
        text = rt.message("f97c0bb9", rows, "Still there on Monday\nworks now on Tuesday")       # was jemand frei schreibt, zählt nie als Ergebnis
        self.assertEqual(len(AGAIN.findall(text)), 2)

    def test_status_afterwards(self):
        good, bad = [row("a", True)], [row("a", True), row("b", False)]
        for now, rows, want in (("gemeldet", good, cs.TESTED), (cs.RETEST, good, cs.TESTED), ("behoben", good, "behoben"), ("so gewollt", good, "so gewollt"), (cs.RETEST, bad, "bestätigt"), (cs.TESTED, bad, "bestätigt"),
                                ("behoben", bad, "bestätigt"), ("gemeldet", bad, "gemeldet"), ("angenommen", bad, "angenommen")):
            self.assertEqual(rt.outcome(now, "v2", rows), want, (now, rows))
        before = [row("b", False) | {"version": "v2"}]
        self.assertEqual(rt.outcome("gemeldet", "v2", good, before), "gemeldet")                  # dieselbe Beta, andere Karte: noch kaputt
        self.assertEqual(rt.outcome("gemeldet", "v3", good, before), cs.TESTED)
        self.assertEqual(rt.outcome("gemeldet", "v2", [row("B", True)], before), cs.TESTED)

    def test_what_is_missing(self):
        done = [row("3k map", False) | {"version": "v2"}]
        self.assertEqual((rt.left(done, "v2", "", MAPS), rt.left(done, "v3", "", MAPS)), (["1400+ Map"], ["1400+ Map", "3k map"]))
        self.assertEqual((rt.left([], "v2", "", MAPS), rt.left([], "v2", "Eigene", MAPS)), ([], [*MAPS, "Eigene"]))

    def test_old_and_broken_cases(self):
        self.assertEqual([rt.clean(x) for x in (None, [1, {}, {"works": "ja"}])], [[], []])
        self.assertEqual(rt.for_ai([]), "")
        got = rt.for_ai(rt.clean([{"works": False, "version": "v2", "day": "27.12.2026", "map": "3K Map", "new": "Xindi\nfehlen"}]))
        self.assertIn("v2, 3K Map: Problem weiterhin vorhanden. Neu: Xindi fehlen", got)


class Window(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        self.file = app.CASES / "2026-12-20_100000.json"
        self.file.write_text(json.dumps({"when": "2026-12-20 10:00", "title": "Xindi fehlen", "desc": "Alt", "status": cs.RETEST, "link": POST, "report": REPORT, "bugreport": {"vars": {"title": "Xindi fehlen", "map": "3K Map"}}}), encoding="utf-8")
        app.refresh_cases()
        app._load_case(self.file)
        p = mock.patch.object(app, "run_ai", side_effect=AssertionError("KI"))      # ein Nachtest startet nie eine
        p.start()
        self.addCleanup(p.stop)

    def saved(self):
        return json.loads(self.file.read_text(encoding="utf-8"))

    def open(self, **k):
        w = rt.show(self.app, self.file.stem, **k)
        w.var_version.set("f97c0bb9")
        return w

    def two(self, w):
        w.rows[0].var_new.set(True)
        w.rows[0].var_works.set("yes")
        w.btn_more.invoke()
        w.rows[1].var_map.set("1400+ Map")
        w.rows[1].var_new.set(True)
        w.rows[1].var_works.set("no")
        self.app._set_text(w.txt, "The Xindi are missing from the start.")
        w.follow()

    def test_two_maps_make_one_reply(self):
        w = self.open()
        self.assertEqual((w.rows[0].var_map.get(), str(w.btn_put.cget("state"))), ("3K Map", "disabled"))
        self.two(w)
        self.assertIn("„bestätigt“", w.lbl_next.cget("text"))
        self.assertNotIn("retests", self.saved())                                               # noch nichts eingetragen
        w.btns[0].invoke()
        self.assertEqual(self.app.clipboard_get(), "Retested:\nworks now in f97c0bb9: 3K Map, new game\nstill there in f97c0bb9: 1400+ Map, new game\nNew: The Xindi are missing from the start.")
        d = self.saved()
        self.assertEqual((d["status"], d["retested"], [(x["map"], x["works"]) for x in d["retests"]], d["desc"], d["link"]), ("bestätigt", "f97c0bb9", [("3K Map", True), ("1400+ Map", False)], "Alt", POST))
        x, = d["adds"]
        self.assertEqual((x["by"], x["copied"], x["forum"], x["text"]), (rt.BY, True, False, self.app.clipboard_get()))
        w.btns[0].invoke()                                                                      # noch einmal kopieren trägt nichts doppelt ein
        self.assertEqual((len(self.saved()["retests"]), len(self.saved()["adds"]), self.app.report_page.status), (2, 1, "bestätigt"))
        self.assertIn("with borders", w.lbl_left.cget("text"))
        app, page = self.app, self.app.cases_page                                               # überall ein Nachtest, nirgends eine Nachmeldung
        app.report_page.show_after()
        page.fill()
        self.assertEqual((page.tree.set(self.file.stem, "adds"), app.report_page.lbl_add.cget("text"), app.report_page.btn_add.cget("text")), ("🔁 1 offen", "1 Nachtest ist noch nicht weitergegeben.", followup.BUTTON))
        for want, rows in ((followup.TEST_OPEN, (self.file.stem,)), (followup.OPEN, ())):
            page.cmb.current(page.filters.index(want))
            page.fill()
            self.assertEqual(page.tree.get_children(), rows)
        page.cmb.current(0)
        page.fill()
        other = followup.show(app, self.file.stem)
        self.assertEqual([other.tree.set(i, "kind") for i in other.tree.get_children()], ["Nachtest"])
        other.close()
        w.var_forum.set(True)
        w.ticked()
        self.assertTrue(self.saved()["adds"][0]["forum"])
        page.fill()
        self.assertEqual((page.tree.set(self.file.stem, "adds"), page._parts(page.app.known_cases[0], "adds")), ("🔁 1", [followup.GONE]))
        w.close()
        self.assertFalse(self.dialogs)
        self.assertIn("3K Map", rt.for_ai(self.app._retests))

    def test_nothing_without_a_result_and_a_question_before_closing(self):
        w = self.open()
        w.btn_more.invoke()
        w.rows[0].var_works.set("yes")
        w.follow()
        self.assertFalse(w.record())                                                            # der zweiten Karte fehlt das Ergebnis
        w.close()                                                                               # die Tests brechen die Frage ab
        self.assertTrue(w.winfo_exists() and "noch nicht eingetragen" in self.dialogs[-1]["message"])
        with mock.patch.object(rt.messagebox, "askyesnocancel", lambda *a, **k: False):
            w.close()
        self.assertFalse(w.winfo_exists())
        self.assertEqual((self.saved()["status"], "retests" in self.saved()), (cs.RETEST, False))

    def test_only_someone_with_rights_sets_the_status_there(self):
        for rights in (True, False):
            self.app.report_page.set_status(cs.RETEST)
            sent, account = [], signin.Account(NoKey("Test"))
            account.vault.kept = {"token": "x", "login": "Tester"}

            def ask(s, url, data=None):
                if data is None:
                    return {"permissions": {"triage": rights}}
                sent.append(data["body"])
                return {}
            with mock.patch.object(signin.Account, "ask", ask), mock.patch.object(followup.messagebox, "askyesno", lambda *a, **k: True):
                w = rt.Window(self.app, self.file.stem, account)
                w.var_version.set("f97c0bb9")
                self.wait(lambda: not w.busy)
                w.rows[0].var_works.set("yes")
                self.app._set_text(w.txt, "Status: Fixed")
                w.follow()
                self.app._set_text(w.box, w.text() + "\nStatus: Fixed")
                w.look()
                self.assertEqual("Tester Says Fixed" in w.lbl_next.cget("text"), rights)
                w.btn_repo.invoke()
                self.wait(lambda: not w.busy)
                w.close()
            body, = sent
            self.assertEqual([x for x in body.splitlines() if x.startswith("Status:")], ["Status: Tester Says Fixed"] * rights)
            self.assertTrue(self.saved()["adds"][-1]["repo"])
            self.assertEqual(self.saved()["status"], cs.TESTED)

    def wait(self, ready):
        end = time.time() + 10
        while not ready() and time.time() < end:
            self.app.update()
            time.sleep(0.01)
        self.assertTrue(ready())

    def test_from_the_list_and_deleting_one(self):
        app, page = self.app, self.app.cases_page
        app.new_case()
        page.fill()
        page.tree.selection_set(self.file.stem)
        page._show_bar()
        self.assertEqual(str(page.btn_again.cget("state")), "normal")
        w = page.tested()
        w.var_version.set("f97c0bb9")
        self.two(w)
        self.assertTrue(w.record())
        self.assertEqual((self.saved()["status"], app.case_id(create=False)), ("bestätigt", ""))
        w.tree.selection_set("0")
        with mock.patch.object(rt.messagebox, "askyesno", lambda *a, **k: True):
            w.drop()
        self.assertEqual([x["map"] for x in self.saved()["retests"]], ["1400+ Map"])
        self.assertEqual(self.saved()["status"], "bestätigt")
        w.close()


if __name__ == "__main__":
    unittest.main()

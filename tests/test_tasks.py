"""„Aufgaben“ für Entwickler (tasks.py). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import areas  # noqa: E402
import cases as cs  # noqa: E402
import online  # noqa: E402
import pullcase  # noqa: E402
import role  # noqa: E402
import signin  # noqa: E402
import tasks  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_statusnow import GitHub  # noqa: E402

TAKE = {"by": "Kira", "team": True, "date": "2026-12-20", "text": "Status: To be Fixed\n\nI am working on this."}


def bug(n, status="open", **more):
    return {"number": n, "title": f"Example {n}", "kind": "bug", "status": status, "tags": ["Bug", "Event"], "notes": [], "again": [], "too": 0, "closed": "", "created": f"2026-12-{n:02}", "where": "", "cause": "", "files": [], "reporter": "Tester"} | more


class Reading(unittest.TestCase):
    def test_area_and_weight(self):
        self.assertEqual([tasks.area({"tags": t}) for t in (["Bug", "Event"], ["Event", "Crash"], ["Bug"], None, [3])], ["Event", "Crash", tasks.OTHER, tasks.OTHER, tasks.OTHER])
        still = [{"by": "a", "works": False}, {"by": "a", "works": False}, {"by": "b", "works": True}, 7]
        self.assertEqual([tasks.weight(r) for r in (bug(1), bug(1, too=2), bug(1, again=still), bug(1, tags=["Crash"]), bug(1, too="9"), bug(1, too=True))], [0, 2, 1, 1000, 0, 0])
        self.assertEqual((tasks.heavy(bug(1)), tasks.heavy(bug(1, tags=["Crash"], too=1))), ("", "💥 Absturz · +1 auch betroffen"))

    def test_who_works_on_it(self):
        mine = lambda status, *n: tasks.taker(bug(1, status, notes=list(n)))
        self.assertEqual(mine("to be fixed", TAKE), "Kira")
        self.assertEqual(mine("fixed in dev", TAKE, {"by": "Odo", "team": True, "text": "Status: Fixed in Dev"}), "Odo")
        self.assertEqual(mine("to be fixed", TAKE, {"by": "Odo", "team": True, "text": "nice"}), "Kira")
        self.assertEqual(mine("confirmed", TAKE), "")                                     # wieder frei
        self.assertEqual(mine("to be fixed", TAKE | {"team": False}), "")                 # nur das Team kann übernehmen
        self.assertEqual(mine("to be fixed", TAKE, {"by": "Odo", "team": True, "text": "Status: Confirmed"}), "")      # danach hat es jemand anders gesetzt, von wem, ist nicht bekannt
        self.assertEqual([tasks.taker(bug(1, "to be fixed", notes=x)) for x in (None, "x", [1, {"text": 3}])], ["", "", ""])

    def test_places_in_the_code(self):
        r = bug(1, where="common/traits/a.txt, events/STH_b.txt", cause="- `events/STH_b.txt`, line 12: wrong\n- common/x.txt lines 7 to 9\n- localisation/english/c_l_english.yml:44 and ../common/../../secret.txt", problem="see common/x.txt")
        self.assertEqual(tasks.spots(r), ["common/traits/a.txt", "events/STH_b.txt:12", "common/x.txt:7", "localisation/english/c_l_english.yml:44"])
        self.assertEqual([tasks.spots(bug(1, where=x)) for x in ("", None, 5, "somewhere in the menu")], [[]] * 4)

    def test_what_comes_first_in_a_report(self):
        r = bug(1, problem="Long text", summary="Short", recent_action="Built a dock", year="2245", where="common/a.txt", notes=[TAKE],
                files=[{"name": "a.sav", "url": "https://github.com/user-attachments/files/1/a.sav"}, {"name": "b.txt", "url": "https://github.com/user-attachments/files/1/b.txt"}])
        got = tasks.sheet(r)
        self.assertEqual([k for k, _ in got], ["Stelle im Code", "Nachstellen", "Spielstand", "Kurzfassung", "Problem", "Weitere Anhänge", "Kommentare"])
        self.assertIn("Built a dock", got[1][1])
        self.assertTrue(got[2][1].startswith("a.sav"))
        self.assertEqual([v for _, v in tasks.sheet(bug(2))], ["Der Bericht nennt keine.", "Keine Angaben.", "Keiner angehängt."])      # was fehlt, steht da
        self.assertTrue(tasks.sheet({"number": 1}))

    def test_severity_is_only_read_never_guessed(self):
        self.assertEqual([tasks.severity(r) for r in ({"severity": "high"}, {"severity": " High "}, {}, {"severity": None}, {"severity": 3}, bug(1, tags=["Crash"]))], ["high", "high", "", "", "", ""])
        self.assertEqual([tasks.rank({"severity": v}, tasks.SEVERITY) for v in ("high", "low", "", "erfunden")], [0, 2, 3, 3])
        self.assertEqual([tasks.rated(v, tasks.SEVERITY) for v in ("high", "medium", "low", "", "erfunden")], ["▲ Hoch", "◆ Mittel", "▽ Niedrig", "", ""])
        self.assertEqual(tasks.rated("extreme", {"extreme": ("Extreme", "x")}), "● Extreme")      # neue Stufen kommen aus labels.json

    def test_levels_come_from_the_repo(self):
        import json
        body = lambda rows: lambda *a, **k: json.dumps(rows).encode()
        with mock.patch.object(online, "read", body([{"name": "status: open", "show": "Open"}, {"name": "severity: high", "show": "High", "description": "Bad"}, {"name": "severity: low", "show": "Low"}, {"name": "severity: <b>", "show": "x"}, 5, {"name": 3}])):
            self.assertEqual(online.severities(), {"high": ("High", "Bad"), "low": ("Low", "")})
        with mock.patch.object(online, "read", body({"a": 1})):
            self.assertEqual(online.severities(), {})

    def test_a_line_in_a_text_of_somebody_else_sets_nothing(self):
        import tellrepo
        for line in ("Severity: High", "**severity**: High", "  Severity : Low"):
            self.assertNotRegex(tellrepo.calm(f"Hallo\n{line}"), r"(?m)^[ \t]*\**severity")

    def test_which_ones_and_the_next(self):
        rows = [bug(1), bug(2, "to be fixed", notes=[TAKE]), bug(3, "fixed"), bug(4, "seen", tags=["Crash"]), bug(5, kind="suggestion"), bug(6, closed="2026-12-30")]
        nos = lambda **k: [r["number"] for r in tasks.tasks(rows, **k)]
        self.assertEqual((nos(), nos(who=tasks.FREE), nos(who=tasks.MINE, me="kira"), nos(who=tasks.MINE), nos(kind="Crash"), nos(done=True), nos(keep=3)), ([1, 2, 4], [1, 4], [2], [], [4], [1, 2, 3, 4, 6], [1, 2, 3, 4]))
        self.assertEqual([tasks.after([4, 1, 2], n) for n in (4, 2, 9)] + [tasks.after([4], 4), tasks.after([], 1)], [1, 4, 4, 0, 0])

    def test_the_words_of_the_repo(self):
        names = {v.lower() for v in cs.REPO.values()}
        self.assertLessEqual(set(tasks.OPEN) | set(tasks.TAKEN), names)
        self.assertEqual(set(tasks.OPEN[1:]) - set(pullcase.STATUS), set())


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.rows = [bug(1), bug(2, "to be fixed", notes=[TAKE]), bug(3, tags=["Crash"], where="common/a.txt, line 5")]
        p = mock.patch.object(tasks, "fetch", lambda: (self.rows, "31.12.2026"))
        p.start()
        self.addCleanup(p.stop)
        self.github = GitHub(login="Dev")
        self.app.tasks_page.account = self.github

    def wait(self, done, seconds=8):
        end = time.time() + seconds
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(done())

    def open(self):
        app, page = self.app, self.app.tasks_page
        app.set_role(role.DEV)
        app.deiconify()
        app.go_to("tasks")
        self.wait(lambda: page.tree.get_children() and not page.busy)
        app.update()
        return page

    def test_only_for_developers(self):
        app = self.app
        state = lambda: str(app.main.tab(app.page_tasks, "state"))
        app.set_role(role.TESTER)
        self.assertEqual(state(), "hidden")
        self.assertEqual([i.key for i in app.areas.inside(areas.of("cases"))], ["cases"])
        self.assertEqual(app.areas.lacks(areas.of("cases")), [])                          # auch kein Hinweis „Mehr in Experte“
        app.go_to("cases")
        self.assertFalse(app.strip.winfo_manager())
        page = self.open()
        self.assertEqual((state(), app.main.select(), app.strip.winfo_manager()), ("normal", str(app.page_tasks), "pack"))
        for mode in ("fortgeschritten", "experte"):
            app.set_mode(mode)
            self.assertEqual(state(), "normal")
        app.set_role(role.PLAYER)
        self.assertEqual((state(), app.main.select()), ("hidden", str(app.page_cases)))
        self.assertTrue(page.winfo_exists())

    def test_crash_first_and_one_after_the_other(self):
        page = self.open()
        self.assertEqual((page.tree.get_children(), page.now), (("3", "1", "2"), 3))
        text = page.txt.get("1.0", "end")
        self.assertTrue(text.startswith("Stelle im Code\ncommon/a.txt:5"), text[:80])
        seen = [page.now]
        for _ in range(3):
            page.btn_next.invoke()
            seen.append(page.now)
        self.assertEqual(seen, [3, 1, 2, 3])
        self.assertEqual(self.github.sent, [])                                            # Ansehen schreibt nichts

    def test_take_finish_and_go_on(self):
        page = self.open()
        self.assertEqual(page.btn_take.cget("text"), "🙋 Übernehme ich")
        page.btn_take.invoke()
        self.wait(lambda: not page.busy)
        self.assertEqual(self.github.sent, [(3, "Status: To be Fixed\n\nI am working on this.")])
        self.assertEqual((tasks.taker(page.row), page.btn_take.cget("text"), str(page.btn_done.cget("style"))), ("Dev", "↩ Wieder freigeben", "Accent.TButton"))
        self.rows = [bug(1), bug(2, "to be fixed", notes=[TAKE]), bug(3, tags=["Crash"])]      # die Liste im Netz weiß es noch nicht
        page.load()
        self.wait(lambda: not page.busy)
        self.assertEqual(tasks.taker(page.row), "Dev")
        page.btn_done.invoke()
        self.wait(lambda: not page.busy)
        self.assertEqual(self.github.sent[-1], (3, "Status: Fixed in Dev"))
        self.assertIn("3", page.tree.get_children())                                      # bleibt stehen, bis man weitergeht
        page.btn_next.invoke()
        self.assertEqual((page.now, page.tree.get_children()), (1, ("1", "2")))

    def test_give_back_and_undo(self):
        page = self.open()
        page.btn_take.invoke()
        self.wait(lambda: not page.busy)
        page.btn_take.invoke()
        self.wait(lambda: not page.busy)
        self.assertTrue(self.github.sent[-1][1].startswith("Status: Confirmed"))
        self.assertEqual(tasks.taker(page.row), "")
        self.assertTrue(self.app.note_seen.winfo_exists())
        page._undo(3, "gemeldet")
        self.wait(lambda: not page.busy)
        self.assertEqual(self.github.sent[-1], (3, "Status: Open"))

    def test_the_worst_first_and_not_rated_last(self):
        self.rows = [bug(1), bug(2, severity="low"), bug(3, severity="high"), bug(4, tags=["Crash"]), bug(5, severity="medium")]
        page = self.open()
        self.assertEqual(page.tree.get_children(), ("3", "5", "2", "4", "1"))
        table = page.tree.table
        for want in (("3", "5", "2"), ("2", "5", "3")):                                     # leer steht in beiden Richtungen unten
            table.click("severity")                                                         # einmal: das Schlimmste oben, noch einmal: unten
            self.wait(lambda: page.tree.get_children()[:3] == want)
        table.keys = []
        table.pick("severity", {"▲ Hoch"})
        self.wait(lambda: page.tree.get_children() == ("3",))

    def test_rate_a_report(self):
        page = self.open()
        page._fill_rank()
        m = page.btn_rank.menu
        names = [m.entrycget(i, "label").partition(":")[0] for i in range(m.index("end") + 1) if m.type(i) == "radiobutton"]
        self.assertEqual(names, ["▲ Hoch", "◆ Mittel", "▽ Niedrig", "Nicht eingeschätzt"])
        with mock.patch("tkinter.messagebox.askyesno", side_effect=AssertionError("ohne Rückfrage")):
            m.invoke(1)
        self.wait(lambda: not page.busy)
        self.assertEqual(self.github.sent, [(3, "Severity: Medium")])
        self.assertEqual((tasks.severity(page.row), page.row["status"], page.tree.set("3", "severity"), page.btn_rank.cget("text")), ("medium", "open", "◆ Mittel", "Schwere: ◆ Mittel"))
        self.rows = [bug(1), bug(3, tags=["Crash"])]                                       # die Liste im Netz weiß es noch nicht
        page.load()
        self.wait(lambda: not page.busy)
        self.assertEqual(tasks.severity(page.row), "medium")
        page.rate("medium")                                                                # steht schon da
        page.rate("erfunden")
        page.rate("")
        self.wait(lambda: not page.busy)
        self.assertEqual(self.github.sent[1:], [(3, "Severity: None")])

    def test_no_rights_no_severity(self):
        page = self.open()
        self.github.may = False
        page.rate("high")
        self.wait(lambda: not page.busy)
        self.assertEqual((self.github.sent, tasks.severity(page.row)), ([], ""))
        self.assertIn("Rechte", page.lbl.cget("text"))

    def test_somebody_else_has_it(self):
        page = self.open()
        page.tree.selection_set("2")
        self.app.update()
        self.assertEqual((page.now, tasks.taker(page.row)), (2, "Kira"))
        with mock.patch("tkinter.messagebox.askyesno", return_value=False) as asked:
            page.btn_take.invoke()
        self.assertEqual((asked.call_count, self.github.sent), (1, []))
        self.assertIn("Kira", asked.call_args[0][1])

    def test_two_take_the_same_one(self):
        """Die Liste ist ein paar Minuten alt, inzwischen hat Kira ihn."""
        page = self.open()
        self.github.label = "status: to be fixed"
        page.btn_take.invoke()
        self.wait(lambda: not page.busy)
        self.assertEqual(self.github.sent, [])
        self.assertIn("Kira war schneller", page.lbl.cget("text"))
        self.assertEqual((page.row["status"], tasks.taker(page.row)), ("to be fixed", "Kira"))
        with mock.patch("tkinter.messagebox.askyesno", return_value=True) as asked:            # wer es trotzdem will, wird gefragt
            page.btn_take.invoke()
        self.wait(lambda: not page.busy)
        self.assertEqual((asked.call_count, len(self.github.sent)), (1, 1))

    def test_what_is_fixed_is_not_given_back(self):
        """„Wieder freigeben“ stellte einen behobenen Bericht zurück auf „Confirmed“."""
        page = self.open()
        page.btn_take.invoke()
        self.wait(lambda: not page.busy)
        self.assertTrue(page.btn_take.cget("text").startswith("↩"))
        page.row["status"] = "fixed in dev"
        page.look()
        self.assertFalse(page.btn_take.cget("text").startswith("↩"))

    def test_a_double_click_sends_once(self):
        page = self.open()
        real = self.github.comment
        with mock.patch.object(self.github, "comment", lambda no, text: (time.sleep(.3), real(no, text))):
            page.btn_take.invoke()
            page.btn_take.invoke()
            page.btn_done.invoke()
            page.rate("high")
            self.wait(lambda: not page.busy)
        self.assertEqual(len(self.github.sent), 1)

    def test_closing_and_asking_need_a_word(self):
        page = self.open()
        with mock.patch("tkinter.messagebox.askyesno", return_value=False) as asked:
            page.btn_not.invoke()
        with mock.patch.object(tasks.statusnow, "ask", return_value=None):
            page.btn_ask.invoke()
        self.assertEqual((asked.call_count, self.github.sent), (1, []))
        with mock.patch.object(tasks.statusnow, "ask", return_value="Which map?"):
            page.btn_ask.invoke()
        self.wait(lambda: not page.busy)
        self.assertEqual(self.github.sent, [(3, "Status: Question\n\nWhich map?")])

    def test_without_sign_in_or_rights_nothing_goes_out(self):
        self.github.login = ""
        page = self.open()
        self.assertEqual({str(b.cget("state")) for b in page.btns}, {"disabled"})
        self.assertTrue(page.line.winfo_ismapped())                                       # dort geht das Anmelden
        self.assertEqual(str(page.btn_next.cget("state")), "normal")
        self.github.login, self.github.may = "Dev", False
        page.look()
        page.btn_take.invoke()
        self.wait(lambda: not page.busy)
        self.assertEqual((self.github.sent, page.row["status"]), ([], "open"))
        self.assertIn("Rechte", page.lbl.cget("text"))

    def test_no_net_and_strange_rows(self):
        def none():
            raise online.NotThere("Kein Netz")
        page = self.open()
        with mock.patch.object(tasks, "fetch", none):
            page.load()
            self.wait(lambda: not page.busy)
        self.assertEqual((page.lbl.cget("text"), len(page.tree.get_children())), ("Kein Netz", 3))      # was da war, bleibt
        self.rows = [{"number": 9, "kind": "bug", "status": 5, "tags": "x", "notes": 3, "title": None}, {"number": 8, "kind": "bug", "status": "open", "problem": ["x"]}]
        page.load()
        self.wait(lambda: not page.busy)
        self.assertEqual(page.tree.get_children(), ("8",))

    def test_from_the_start_page(self):
        app = self.app
        page = self.open()
        app.go_to("start")
        app.start_page.fill()
        self.assertEqual(app.start_page.sentence("next"), "3 offene Berichte")
        app.start_page.cards["next"].press()
        self.assertEqual(app.main.select(), str(app.page_tasks))
        self.github.login = "Kira"
        app.show_tasks(tasks.MINE)
        self.assertEqual(page.tree.get_children(), ("2",))
        app.show_tasks(status="open")
        self.wait(lambda: set(page.tree.get_children()) == {"3", "1"})

    def test_the_trial_with_its_own_level(self):
        app = self.app
        app.set_role(role.TESTER)
        labels = lambda: (app._fill_role(), [app.btn_role.menu.entrycget(i, "label") for i in range(app.btn_role.menu.index("end") + 1) if app.btn_role.menu.type(i) == "radiobutton"])[1]
        self.assertEqual(labels().count("Entwickler"), 1)                                 # von selbst aus
        app.set_option(role.LEVEL, True)
        self.assertEqual(labels()[:4], ["Anfänger", "Fortgeschritten", "Experte", "Entwickler"])
        app.set_mode("fortgeschritten")
        app.choose_level(role.DEV)
        self.assertEqual((role.of(app.cfg), app.mode, app.btn_role.cget("text"), str(app.main.tab(app.page_tasks, "state"))), (role.DEV, "experte", "👤 Entwickler", "normal"))
        app.choose_level("fortgeschritten")
        self.assertEqual((role.of(app.cfg), app.mode), (role.TESTER, "fortgeschritten"))
        app.set_role(role.DEV)                                                            # wer es wirklich ist, bleibt es in den anderen Stufen
        app.choose_level("anfaenger")
        self.assertEqual(role.of(app.cfg), role.DEV)


class Account(unittest.TestCase):
    def test_only_the_known_way_out(self):
        """Geschrieben wird nur über statusnow.send, und nie etwas anderes als ein Kommentar."""
        src = Path(tasks.__file__).read_text(encoding="utf-8")
        self.assertEqual([w for w in (".comment(", ".ask(f", "urlopen", "rewrite(", ".report(\"") if w in src], [])
        self.assertTrue(signin.API.endswith("/stnh-reports"))


if __name__ == "__main__":
    unittest.main()

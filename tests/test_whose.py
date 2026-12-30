"""Ein Link zu einem fremden Beitrag (whose.py, tellrepo.py). Kein Test geht ins Internet und keiner meldet wirklich etwas. Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import outlets  # noqa: E402
import pullcase  # noqa: E402
import signin  # noqa: E402
import statuspush  # noqa: E402
import tellrepo as t  # noqa: E402
import whose  # noqa: E402
from appcase import AppCase  # noqa: E402

POST = "https://discord.com/channels/1/222"
URL = pullcase.REPO + "/issues/"


def alien(**more):
    return {"number": 73, "title": "[Bug] Other thing broken", "user": {"login": "Someone"}, "body": f"### Discord\n\n{POST}\n"} | more


class Words(unittest.TestCase):
    def test_alike(self):
        for a, b, same in (("[Bug] Borg text missing", "borg  text, missing!", True), ("Borg text", "Borg texts", False), ("", "", False), ("[Bug]", "[Bug]", False), ("Fehler Ä", "[UI] fehler ä", True)):
            self.assertEqual(whose.alike(a, b), same, (a, b))

    def test_another_title_creates_nothing(self):
        account = mock.Mock()
        account.issues.return_value = [alien()]
        with self.assertRaises(t.Taken) as got:
            t.post(account, "[Bug] Mine", "b", POST)
        account.report.assert_not_called()
        self.assertEqual((got.exception.no, got.exception.who), (73, "Someone"))
        self.assertEqual(t.post(account, "[Bug] other thing broken", "b", POST), (73, False))        # derselbe Titel: schon gemeldet, wie bisher
        account.issues.return_value = [alien(title=None, user=None)]                                  # unvollständige Antwort: lieber fragen
        with self.assertRaises(t.Taken):
            t.post(account, "[Bug] Mine", "b", POST)

    def test_the_own_report_counts_more_than_the_post(self):
        def case(link, report):
            return SimpleNamespace(kind="", link=link, report=report)
        row = {"number": 73, "discord": POST}
        with mock.patch.object(pullcase, "link_of", lambda r: POST):
            mine, legacy = case(POST, URL + "80"), case(POST, "")
            self.assertIsNone(pullcase.same(row, [mine]))
            self.assertIs(pullcase.same(row, [mine, legacy]), legacy)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app, r = self.app, self.app.report_page
        app.app_dir = app.CASES.parent
        app.txt_desc.insert("1.0", "STH_borg.7 shows nothing")
        r.vars["title"].set("Borg text missing")
        r.vars["mod_version"].set("7e555e79")
        r._set(r.txt["problem"], "1. Start")
        for name, new in (("open", lambda *a: None),):
            p = mock.patch.object(t.webbrowser, name, new)
            p.start()
            self.addCleanup(p.stop)
        self.sent, self.comments = [], []
        self.account = signin.Account(SimpleNamespace(read=lambda: {"token": "x", "until": 0, "refresh": "", "refresh_until": 0, "login": "Tester"}, write=lambda d: None, drop=lambda: None))
        self.account.report = lambda head, body: self.sent.append((head, body)) or 90
        self.account.issues = lambda: [alien()]
        self.account.trusted = lambda: True                                     # auch mit Rechten geht nichts an den fremden
        self.account.comment = lambda no, text: self.comments.append((no, text))
        r.var_link.set(POST)
        r.link_entered()

    def wait(self, w):
        end = time.time() + 5
        while w.busy and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.app.update()

    def know(self, title="[Bug] Other thing broken", who="Someone"):
        """Wie nach einem Abgleich."""
        row = {"no": 73, "who": who, "title": title, "names": [], "status": "Open", "kind": "bug"}
        self.app.repo.links = {POST: row, (URL + "73").lower(): row}

    def asked(self):
        w = t.Window(self.app, self.account)
        self.wait(w)
        w.send()
        self.wait(w)
        self.assertTrue(w.row_taken.winfo_manager())
        self.assertIn("73", w.lbl_taken.cget("text"))
        self.assertNotIn("Gemeldet als", w.lbl.cget("text"))
        self.assertEqual((self.sent, self.app._report, self.app._sent, str(w.btn.cget("state"))), ([], "", False, "disabled"))
        return w

    def offers(self):
        app = self.app
        app.report_page.set_status("so gewollt")
        case = app.case_id()
        no = 73
        return statuspush.pending(app, case, "so gewollt", no), statuspush.idea(app, case, "x", no)

    def test_belongs_to_it(self):
        w = self.asked()
        w.btns_taken[whose.SAME].invoke()
        self.assertEqual((self.sent, self.app._report, self.app._sent, self.app._belongs), ([], URL + "73", False, whose.OTHER))
        self.assertIn("kein eigener Bericht", w.lbl.cget("text"))
        self.assertFalse(w.btn.winfo_manager())
        w.close()
        self.know()
        self.assertEqual((self.offers(), self.comments), ((None, None), []))
        c = next(c for c in self.app.known_cases if c.id == self.app.case_id())
        self.assertEqual((c.belongs, c.sent), (whose.OTHER, False))
        with mock.patch.object(whose.messagebox, "askyesno", lambda *a, **k: True):
            self.app.report_page.btn_undo.invoke()                              # und wieder gelöst
        self.assertEqual((self.app._report, self.app._belongs, self.app.report_page.link, self.app.report_page.status), ("", "", "", "Entwurf"))

    def test_wrong_link(self):
        w = self.asked()
        w.btns_taken[whose.WRONG].invoke()
        r = self.app.report_page
        self.assertEqual((self.sent, w.winfo_exists(), r.link, r.status, self.app._report), ([], 0, "", "Entwurf", ""))
        self.know()
        self.assertEqual(self.comments, [])
        self.assertIsNone(whose.strange(self.app, self.app.case_id()))

    def test_a_report_of_ones_own(self):
        w = self.asked()
        w.btns_taken[whose.NEW].invoke()
        self.wait(w)
        (_, body), = self.sent
        self.assertNotIn("discord.com", body)                                   # sonst gäbe es im Repo zwei zum selben Beitrag
        app = self.app
        self.assertEqual((app._report, app._sent, app._belongs, app.report_page.link), (URL + "90", True, whose.OWN, URL + "90"))
        self.assertEqual([no for no, _ in self.comments if no != 90], [])
        w.close()
        self.know()
        self.assertIsNone(whose.strange(app, app.case_id()))

    def test_a_case_from_before(self):
        """So stand es bei Grinsel: Die fremde Nummer galt als selbst gemeldet."""
        app = self.app
        app._report, app._sent = URL + "73", True
        self.know()
        self.assertEqual(self.offers(), (None, None))
        app.report_page.show_after()
        self.assertTrue(app.report_page.row_whose.winfo_manager())
        app.report_page.row_whose.btns[whose.OWN].invoke()                      # der Mensch weiß es besser: ab jetzt wie immer
        self.assertFalse(app.report_page.row_whose.winfo_manager())
        self.assertEqual([bool(x) for x in self.offers()], [True, True])

    def test_own_and_fetched_reports_stay_as_they_were(self):
        app = self.app
        app._report = URL + "73"
        self.know()
        self.assertTrue(self.offers()[0])                                       # geholt: So setzt ein Entwickler den Status
        app._sent = True
        self.know(title="Borg text missing")
        self.assertTrue(self.offers()[0])
        self.know()
        app.repo.links[POST]["names"] = ["sth_borg.7"]                             # derselbe Schlüssel, anderer Titel
        self.assertTrue(self.offers()[0])
        app.repo.me = "Someone"
        self.know(title="Titel dort geändert")
        self.assertTrue(self.offers()[0])

    def test_my_name_in_discord(self):
        """Übernommene Berichte nennen den Namen aus Discord, nicht das Konto bei GitHub."""
        app = self.app
        self.know()
        app.save_case()
        case = app.case_id()
        self.assertIsNotNone(whose.strange(app, case))
        row = app.repo.links[POST]
        for nick, bot, mine in (("  someone ", True, True), ("someone", None, False), ("Anders", True, False), ("", True, False), (None, True, False)):
            app.cfg[whose.NICK] = nick
            row["bot"] = bot
            self.assertEqual(whose.strange(app, case) is None, mine, (nick, bot))
        row["who"], app.cfg[whose.NICK] = "", ""
        self.assertIsNotNone(whose.strange(app, case))       # beide leer heißt nicht gleich
        app.show_settings("cases")
        win = app._settings
        win.var_nick.set("  Some   One ")
        win.close()
        self.assertEqual(app.cfg[whose.NICK], "Some One")

    def test_warns_when_the_link_is_entered(self):
        app = self.app
        self.know()
        app.set_mode("anfaenger")
        app.beginner.go(3)
        app.beginner._tick()
        self.assertTrue(app.beginner.row_whose.winfo_manager())
        self.assertNotIn("Gemeldet", app.beginner.lbl_done.cget("text"))
        with mock.patch.object(t.signin, "Account", lambda *a: self.account):
            app.beginner.finish()                                               # fragt gleich, ohne erst zu senden
        w = app._tellrepo
        self.assertTrue(w.row_taken.winfo_manager())
        w.close()
        app.beginner.row_whose.btns[whose.WRONG].invoke()
        self.assertFalse(app.beginner.row_whose.winfo_manager())
        self.assertEqual(app.report_page.link, "")

    def test_the_question_comes_with_and_without_discord(self):
        """Issue #323: Ohne Discord hing die Zeile an einem ausgeblendeten Feld, und das Werkzeug stürzte ab."""
        app = self.app
        self.addCleanup(outlets.use, True)
        self.know()
        app._report, app._sent = URL + "73", True
        for on in (True, False, True):
            app.use_discord(on)
            for mode in ("anfaenger", "fortgeschritten", "experte", "anfaenger"):
                app.set_mode(mode)
                for known in (True, False, True):            # kommt, geht, kommt
                    app.repo.links = {}
                    if known:
                        self.know()
                    if mode == "anfaenger":
                        for step in range(4):
                            app.beginner.go(step)
                            app.beginner._tick()
                        row = app.beginner.row_whose
                    else:
                        app.report_page._repo_shown = ()
                        app.report_page.show_after()
                        row = app.report_page.row_whose
                    self.assertEqual(bool(row.winfo_manager()), known, (on, mode))
        b = app.beginner
        app.use_discord(False)
        b._tick()
        there = b.row_whose.master.pack_slaves()
        self.assertLess(there.index(b.row_whose), there.index(b.btn_tell))      # über dem Knopf zum Melden

    def test_another_link_drops_the_old_report(self):
        app, r = self.app, self.app.report_page
        app._report, app._belongs = URL + "73", whose.OTHER
        r.var_link.set("https://discord.com/channels/1/999")
        r.link_entered()
        self.assertEqual((app._report, app._belongs), ("", ""))
        app._report, app._sent = URL + "80", True                               # der eigene bleibt, wenn nur der Link berichtigt wird
        r.var_link.set("https://discord.com/channels/1/998")
        r.link_entered()
        self.assertEqual((app._report, app._sent), (URL + "80", True))

    def test_saved_and_loaded(self):
        app = self.app
        app._report, app._belongs = URL + "73", whose.OTHER
        app.save_case()
        f = app.CASES / f"{app.case_id()}.json"
        app.new_case()
        self.assertEqual(app._belongs, "")
        app._load_case(f)
        self.assertEqual(app._belongs, whose.OTHER)
        self.assertEqual(cs.write_fields(f, belongs="unsinn"), True)
        app._load_case(f)
        self.assertEqual(app._belongs, "")

    def test_without_discord(self):
        """Ein Anfänger meldet nur ins Berichte-Repo."""
        app, r = self.app, self.app.report_page
        whose.settle(app, whose.WRONG)
        app.set_mode("anfaenger")
        app.beginner.go(3)
        with mock.patch.object(t.signin, "Account", lambda *a: self.account):
            w = t.show(app)
        self.wait(w)
        w.btn.invoke()
        self.wait(w)
        self.assertEqual((len(self.sent), r.link, app._belongs, r.status), (1, URL + "90", whose.OWN, "gemeldet"))
        w.close()


if __name__ == "__main__":
    unittest.main()

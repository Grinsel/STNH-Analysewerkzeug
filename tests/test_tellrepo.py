"""Ins Berichte-Repo melden (signin.py, tellrepo.py). Kein Test geht ins Internet und keiner meldet wirklich etwas. Start: python -m unittest discover tests"""
import json
import os
import socket
import sys
import time
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import report as rp  # noqa: E402
import signin  # noqa: E402
import signwin  # noqa: E402
import tellrepo as t  # noqa: E402
from appcase import AppCase  # noqa: E402
from online import NotThere  # noqa: E402


class Memory(signin.Vault):
    """Anmeldespeicher nur für den Test."""

    def __init__(self, d=None):
        self.kept = d

    def read(self):
        return self.kept

    def write(self, d):
        self.kept = d

    def drop(self):
        self.kept = None


IN = {"token": "ghu_geheim", "until": 0, "refresh": "", "refresh_until": 0, "login": "Tester"}


class Signing(unittest.TestCase):
    def answers(self, *got):
        asked = []

        def send(url, data=None, token="", form=False):
            asked.append((url, data, token))
            x = got[len(asked) - 1]
            if isinstance(x, Exception):
                raise x
            return x
        p = mock.patch.object(signin, "send", send)
        p.start()
        self.addCleanup(p.stop)
        return asked

    def test_waits_as_long_as_github_says(self):
        asked = self.answers((200, {"device_code": "d", "user_code": "AB12-CD34", "verification_uri": "https://boese.example", "interval": 5, "expires_in": 900}), (200, {"error": "authorization_pending"}), (200, {"error": "slow_down"}),
                             (200, {"access_token": "ghu_x", "expires_in": 28800, "refresh_token": "ghr_x", "refresh_token_expires_in": 100}))
        started, slept = signin.begin(), []
        got = signin.wait(started, lambda: False, slept.append)
        self.assertEqual((started["code"], slept, got["token"], got["refresh"]), ("AB12-CD34", [5, 5, 10], "ghu_x", "ghr_x"))
        self.assertNotIn("secret", json.dumps([d for _, d, _ in asked]))
        self.assertEqual(signin.PLACE, "https://github.com/login/device")       # nie die Adresse aus der Antwort

    def test_says_why_it_does_not_work(self):
        self.answers((200, {"error": "device_flow_disabled"}))
        with self.assertRaisesRegex(NotThere, "Enable Device Flow"):
            signin.begin()
        for why, want in (("access_denied", "abgelehnt"), ("expired_token", "abgelaufen"), ("neu", "nicht angenommen")):
            self.answers((200, {"error": why}))
            with self.assertRaisesRegex(NotThere, want):
                signin.wait({"device": "d", "every": 5, "until": time.time() + 99}, lambda: False, lambda s: None)
        with self.assertRaisesRegex(NotThere, "abgebrochen"):
            signin.wait({"device": "d", "every": 5, "until": time.time() + 99}, lambda: True, lambda s: None)

    def test_old_access_is_renewed_or_dropped(self):
        a = signin.Account(Memory(IN | {"until": time.time() - 1, "refresh": "ghr_1", "refresh_until": time.time() + 99}))
        asked = self.answers((200, {"access_token": "ghu_neu", "expires_in": 28800, "refresh_token": "ghr_2"}), (201, {"number": 7}))
        self.assertEqual(a.report("t", "b"), 7)
        self.assertEqual((asked[1][2], a.vault.kept["refresh"], a.login), ("ghu_neu", "ghr_2", "Tester"))
        a = signin.Account(Memory(IN | {"until": time.time() - 1}))
        self.answers()
        with self.assertRaises(signin.SignIn):
            a.report("t", "b")
        self.assertEqual(a.login, "")

    def test_every_answer_has_words_and_no_access_in_them(self):
        for code, want in ((403, "Issues: Read and write"), (404, "installiert"), (410, "abgeschaltet"), (422, "zu lang"), (500, "500")):
            self.answers((code, {"message": "ghu_geheim"}))
            with self.assertRaisesRegex(NotThere, want) as got:
                signin.Account(Memory(dict(IN))).report("t", "b")
            self.assertNotIn("ghu_", str(got.exception))
        a = signin.Account(Memory(dict(IN)))
        self.answers((401, {}))
        with self.assertRaises(signin.SignIn):
            a.report("t", "b")
        self.assertIsNone(a.vault.kept)
        for far in ("https://api.github.com/user/repos", signin.API + "x/issues", signin.TOOL_API + "/../../x", "https://boese.example/" + signin.TOOL_API):
            with self.assertRaisesRegex(NotThere, "keinem der beiden"):
                signin.Account(Memory(dict(IN))).ask(far)                          # der Zugang geht nirgends sonst hin
        self.answers((404, {}), (201, {"number": 5}))
        with self.assertRaises(signin.Closed):
            signin.Account(Memory(dict(IN))).report("t", "b", signin.TOOL_API)
        self.assertEqual(signin.Account(Memory(dict(IN))).report("t", "b", signin.TOOL_API), 5)

    def test_unsure_when_the_answer_is_lost(self):
        for exc, sure in ((TimeoutError(), False), (urllib.error.URLError(TimeoutError()), False), (ConnectionResetError(), False), (urllib.error.URLError(socket.gaierror()), True), (urllib.error.URLError(ConnectionRefusedError()), True)):
            opener = mock.Mock()
            opener.open.side_effect = exc
            with mock.patch.object(signin.urllib.request, "build_opener", lambda *a: opener):
                with self.assertRaises(NotThere) as got:
                    signin.send(signin.API + "/issues", {"title": "x"}, "ghu_geheim")
                self.assertEqual(isinstance(got.exception, signin.Unsure), not sure, exc)
                with self.assertRaises(NotThere) as got:
                    signin.send(signin.ME)
                self.assertNotIsInstance(got.exception, signin.Unsure)

    @unittest.skipUnless(sys.platform == "win32" and os.environ.get("GITHUB_ACTIONS"), "schreibt in den Anmeldespeicher, darum nur auf GitHub")
    def test_the_real_vault_of_windows(self):
        with mock.patch.object(signin, "TARGET", "ARGUS (STNH) Test"):
            signin.Vault().write(IN)
            self.assertEqual(signin.Vault().read(), IN)
            signin.Vault().drop()
            self.assertIsNone(signin.Vault().read())


class TheText(unittest.TestCase):
    def report(self, **more):
        return rp.Report(**({"title": "Borg text missing", "mod_version": "7e555e79", "edition": "beta", "game_version": "v4.6.2", "game_mode": "single", "system": "Windows 11", "problem": "1. Start\n2. Look", "cause": "line 4", "fix": "Add it"} | more))

    def heads(self, text):
        import re
        return {k: v.strip() for k, v in zip(*[iter(re.split(r"^### (.+)$", text, flags=re.M)[1:])] * 2)}

    def test_no_line_begins_like_a_field_or_an_order(self):
        """Leerraum am Anfang verbarg das vorher, und zweimal angewendet kam etwas anderes heraus."""
        for space in ("", " ", "\t", "   ", "\xa0", "\u3000", "\u2028", "\x85", "\x1f", "\ufeff"):
            for line in ("### Cause", "# Problem ##", "Status: fixed", "**Tags**: a", "fixed in : 1.2"):
                for x in (space + line, f"a\n{space}{line}\n\nb", f"a\r\n\r\n{space}{line}"):
                    got = t.calm(x)
                    self.assertEqual(t.calm(got), got, repr(x))
                    self.assertNotRegex(got, r"(?im)^\W*?#{1,6}\s|^[\s*]*(status|tags|fixed in)", repr(x))
        self.assertIn("@<!-- -->name", t.calm("`@name"))      # ein einzelnes ` ist noch kein Code
        self.assertEqual(t.calm("`@name` bleibt"), "`@name` bleibt")

    def test_same_headings_as_the_form(self):
        got = self.heads(t.body(self.report(), ["Bug", "Event"], "https://discord.com/channels/1/2"))
        self.assertEqual((got["Mod version"], got["Stellaris version"], got["Tags"], got["OS"], got["Game mode"], got["Save game"], got["Discord"]),
                         ("7e555e79 (beta)", "4.6.2", "Bug, Event", "Windows", "Singleplayer", "not available", "https://discord.com/channels/1/2"))
        self.assertEqual((got["Summary"], got["Suggested fix"]), ("Borg text missing", "Not tested in-game.\n\nAdd it"))
        self.assertTrue(set(got) <= {"Mod version", "Stellaris version", "Tags", "Summary", "Problem", "What / Where", "Game mode", "OS", "Store", "Graphics card", "RAM", "Map", "Empire", "Year", "Recent action", "Recent event", "Cause", "Suggested fix", "Save game",
                                     "Mod version at the start of the save game", "Discord"})
        self.assertNotIn("Year", got)                        # leere Felder fehlen
        got = self.heads(t.body(self.report(gpu="NVIDIA GeForce RTX 4070, driver 566.14", ram="32 GB"), []))
        self.assertEqual((got["Graphics card"], got["RAM"]), ("NVIDIA GeForce RTX 4070, driver 566.14", "32 GB"))

    def test_text_gives_no_orders_to_the_repo(self):
        text = t.body(self.report(problem="### Cause\nfalsch\nStatus: fixed\n**Fixed in:** 1\nFrag @jemand, nicht `@x_amt`\n<!-- report 1 -->", edition="public"), ["Bug"])
        self.assertEqual(self.heads(text)["Cause"], "line 4")
        for bad in ("\nStatus: fixed", "\n**Fixed in:**", " @jemand", "<!-- report"):
            self.assertNotIn(bad, text)
        self.assertTrue("`@x_amt`" in text and "(release)" in text)

    def test_long_and_missing(self):
        self.assertLess(len(t.body(self.report(problem="x " * 90000), [])), 65536)
        self.assertEqual(t.missing(rp.Report()), ["Titel", "Problem", "Mod-Version"])
        with mock.patch.object(t.cs, "me", lambda: "Muster"):
            self.assertTrue(t.named("von muster geprüft") and not t.named("Mustermann"))


class NoDoubles(unittest.TestCase):
    POST = "https://discord.com/channels/1/222"

    def issue(self, no, link, **more):
        return {"number": no, "body": f"### Summary\n\nx\n\n### Discord\n\n{link}\n"} | more

    def test_the_same_post_in_every_spelling(self):
        for link in (self.POST, self.POST + "/", "https://ptb.discord.com/channels/1/222", "https://discordapp.com/channels/1/222/222"):
            self.assertEqual(t.posted([self.issue(5, link)], self.POST), 5, link)
            self.assertIn("### Discord\n\nhttps://discord.com/channels/1/222", t.body(rp.Report(title="x"), [], link))      # so sucht der Import im Repo
        for link in ("https://discord.com/channels/1/223", "https://discord.com/channels/2/222", "https://discord.com/channels/1/222/7", "https://boese.example/channels/1/222", ""):
            self.assertEqual(t.posted([self.issue(5, link)], self.POST), 0, link)
        self.assertEqual(t.posted([{"number": 5, "body": None}, {"number": 6, "body": f"### Problem\n\n{self.POST}"}, self.issue(7, self.POST).copy() | {"body": f"<!-- report 3 -->\n### Discord\r\n\r\n{self.POST}\r\n"}], self.POST), 7)

    def test_all_pages_or_nothing(self):
        account, asked = signin.Account(Memory(dict(IN))), []
        pages = [[{"number": n, "body": ""} for n in range(100)], [self.issue(500, self.POST), {"number": 501, "pull_request": {}}, {"number": "x"}, 3]]

        def send(url, data=None, token="", form=False, many=False):
            asked.append((url, data, many))
            return 200, pages[len(asked) - 1]
        with mock.patch.object(signin, "send", send):
            got = account.issues()
        self.assertEqual((len(got), got[-1]["number"], len(asked)), (101, 500, 2))
        self.assertTrue(all("state=all" in u and d is None and many for u, d, many in asked))
        for answer in ((200, {}), (500, {})):                # abgeschnitten oder Fehler
            with mock.patch.object(signin, "send", lambda *a, **k: answer), self.assertRaises(NotThere):
                account.issues()

    def test_nothing_is_reported_without_looking_first(self):
        account = mock.Mock()
        account.issues.side_effect = NotThere("weg")
        with self.assertRaises(NotThere):
            t.post(account, "a", "b", self.POST)
        account.report.assert_not_called()
        account.issues.side_effect, account.issues.return_value, account.report.return_value = None, [self.issue(9, self.POST, title="[Bug] A")], 10
        self.assertEqual(t.post(account, "a", "b", self.POST), (9, False))
        account.report.assert_not_called()
        self.assertEqual(t.post(account, "a", "b", ""), (10, True))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app, r = self.app, self.app.report_page
        app.app_dir = app.CASES.parent
        app.txt_desc.insert("1.0", "STH_borg.7 shows nothing")
        r.vars["title"].set("Borg text missing")
        r.vars["mod_version"].set("7e555e79")
        r._set(r.txt["problem"], "1. Start")
        self.opened = []
        p = mock.patch.object(t.webbrowser, "open", self.opened.append)
        p.start()
        self.addCleanup(p.stop)
        self.sent = []
        self.account = signin.Account(Memory(dict(IN)))
        self.account.report = lambda head, body: self.sent.append((head, body)) or 77
        self.issues, self.comments = [], []
        self.account.issues = lambda: self.issues
        self.account.trusted = lambda: False
        self.account.comment = lambda no, text: self.comments.append((no, text))

    def wait(self, w):
        end = time.time() + 5
        while w.busy and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.app.update()

    def saved(self):
        return json.loads((self.app.CASES / f"{self.app.case_id()}.json").read_text(encoding="utf-8"))

    def test_what_is_shown_is_what_is_sent(self):
        w = t.Window(self.app, self.account)
        shown = w.box.get("1.0", "end-1c")
        self.assertEqual((self.sent, self.opened), ([], []))                    # noch nichts öffentlich
        w.send()
        self.wait(w)
        (head, body), = self.sent
        self.assertEqual(f"{head}\n\n{body}", shown)
        d = self.saved()
        self.assertEqual((d["status"], d["link"], d["report"], d["sent"]), ("gemeldet", t.pullcase.REPO + "/issues/77", t.pullcase.REPO + "/issues/77", True))
        self.assertEqual(self.opened, [t.pullcase.REPO + "/issues/77"])
        self.assertNotIn("ghu_", json.dumps(d) + json.dumps(self.app.cfg))
        page = self.app.cases_page
        page.fill()
        self.assertEqual(page.tree.set(self.app.case_id(), "who"), "ich")
        w.send()                                                                # noch einmal: Die Tests sagen Nein
        self.assertEqual((len(self.sent), "steht schon im Repo" in self.dialogs[-1]["message"]), (1, True))
        w.close()

    POST = "https://discord.com/channels/1/2/3"

    def beginner(self):
        app = self.app
        app.set_mode("anfaenger")
        app.beginner.go(3)
        return app.beginner

    def last(self):
        w = self.app._tellrepo
        self.wait(w)
        return w

    def test_a_beginner_without_rights_reports(self):
        app, b = self.app, self.beginner()
        self.assertTrue(app.var_repo_too.get() and b.chk_repo.winfo_manager())  # vorgewählt
        b.finish()
        self.assertIn("Link", b.lbl_link.cget("text"))
        self.assertIsNone(getattr(app, "_tellrepo", None))
        app.report_page.var_link.set(self.POST)
        with mock.patch.object(t.signin, "Account", lambda *a: self.account):
            b.finish()
            w = self.last()
            before = self.saved()
            self.assertEqual((before["status"], before["link"], self.sent), ("gemeldet", self.POST, []))      # Discord ist fertig, hinaus ging noch nichts
            self.assertFalse(w.chk_status.winfo_manager())                      # braucht Rechte, darum nicht zu sehen
            w.close()
            self.assertEqual((self.saved(), self.sent), (before, []))           # abgebrochen: Der Fall ist unverändert
            b.finish()
            w = self.last()
            w.btn.invoke()
            self.wait(w)
            self.assertEqual((len(self.sent), self.comments, self.saved()["report"]), (1, [], t.pullcase.REPO + "/issues/77"))
            w.close()
            b.finish()                                                          # steht schon dort: kein zweites Mal
            self.assertFalse(w.winfo_exists())
        b._tick()
        self.assertIn("Nr. 77", b.lbl_done.cget("text"))

    def test_without_an_account_is_asked_once(self):
        app, b = self.app, self.beginner()
        app.report_page.var_link.set(self.POST)
        with mock.patch.object(t.signin, "Account", lambda *a, real=signin.Account: real(Memory())):
            b.finish()
            w = self.last()
            self.assertTrue(w.lbl_about.winfo_manager() and w.btn_without.winfo_manager())
            self.assertEqual(str(w.btn.cget("state")), "disabled")
            w.btn_without.invoke()
            self.assertEqual((app.cfg["repo_too"], app.var_repo_too.get(), w.winfo_exists()), (False, False, 0))
            b.finish()
            self.assertIs(app._tellrepo, w)                                     # keine neue
        self.assertEqual((self.saved()["status"], self.sent), ("gemeldet", []))

    def test_the_form_when_it_fails(self):
        for exc, form in ((NotThere("GitHub erlaubt das nicht."), True), (signin.Unsure("unklar"), False)):
            self.account.report = mock.Mock(side_effect=exc)
            w = t.Window(self.app, self.account, closing=True)
            w.send()
            self.wait(w)
            self.assertEqual(bool(w.btn_form.winfo_manager()), form)
            if form:
                w.btn_form.invoke()
                self.assertTrue(self.opened[-1].startswith(t.pullcase.REPO + "/issues/new?template=bug_report.yml&title=%5BBug%5D%20Borg"))
                self.assertIn("1. Start", self.app.clipboard_get())
            w.close()

    def test_which_files_are_still_missing(self):
        folder = self.app.app_dir / "quelle"
        folder.mkdir()
        for name in ("a.sav", "liste.csv", "bild.png"):
            (folder / name).write_bytes(b"x")
        r = self.app.report_page
        r.saves, r.files, r.shots = [folder / "a.sav"], [folder / "liste.csv"], [folder / "bild.png"]
        w = t.Window(self.app, self.account)
        self.wait(w)
        self.assertEqual((w.files(), w.choice), (3, None))                      # ohne gh keine Auswahl der Bilder, alles wie bisher
        w.sending = True
        w.close()                                                               # während des Meldens bleibt es offen
        self.assertTrue(w.winfo_exists())
        w.sending = False
        shown = []
        with mock.patch.object(r, "_open", shown.append):
            w.send()
            self.wait(w)
            text = w.box.get("1.0", "end-1c")
            self.assertRegex(text, r"(?m)^\d\. a\.sav   \(zuerst über die Seite\)$")      # kein echter Spielstand: hier nicht bereinigt
            self.assertRegex(text, r"(?m)^\d\. liste\.csv$")
            self.assertRegex(text, r"(?m)^\d\. picture_1\.png$")
            self.assertEqual((self.opened, shown), ([], []))                     # erst auf Klick
            for b in w.todo.winfo_children()[:3]:
                b.invoke()
        self.assertEqual((len(shown), self.opened), (1, [t.attach.PAGE, t.pullcase.REPO + "/issues/77"]))
        self.assertTrue((shown[0] / "a.sav").is_file())
        self.assertEqual((self.saved()["due"]["no"], len(self.saved()["due"]["names"]), self.saved()["due"]["done"]), (77, 3, False))
        w.chk_done.invoke()
        self.assertTrue(self.saved()["due"]["done"])
        w.close()

    def test_pictures_go_along_when_gh_can(self):
        folder = self.app.app_dir / "quelle"
        folder.mkdir()
        for name in ("a.png", "b.png"):
            (folder / name).write_bytes(name.encode())
        self.app.report_page.shots = [folder / "a.png", folder / "b.png"]
        self.account.may_push, sent = lambda: True, []
        for fails in ("", "kaputt"):
            self.app._report, self.sent[:] = "", []
            cli = mock.Mock(can=lambda: True, send=lambda no, pics, key: sent.append((no, [p.read_bytes() for p in pics], key)) or fails)
            with mock.patch.object(t.attach, "Cli", lambda: cli):
                w = t.Window(self.app, self.account)
            self.wait(w)
            w.choice.vars[folder / "b.png"].set(False)
            with mock.patch.object(t.messagebox, "askyesno", lambda *a, **k: True):
                w.send()
            self.wait(w)
            self.assertEqual(sent[-1], (77, [b"a.png"], "ghu_geheim"))
            self.assertEqual(self.saved().get("due", {}).get("names", []), ["picture_1.png"] if fails else [])      # klappt es nicht, steht es in der Liste. Abgewähltes nie
            self.assertEqual("kaputt" in w.lbl_warn.cget("text"), bool(fails))
            w.close()

    def test_signing_in_and_out(self):
        self.account.vault.kept = None
        w = t.Window(self.app, self.account)
        self.assertEqual(str(w.btn.cget("state")), "disabled")
        with mock.patch.object(signin, "begin", lambda: {"code": "AB12-CD34"}), mock.patch.object(signin, "wait", lambda started, stopped: dict(IN)), mock.patch.object(signin, "send", lambda *a, **k: (200, {"login": "Tester"})):
            w.sign()
            end = time.time() + 5
            while not self.account.login and time.time() < end:
                self.app.update()
                time.sleep(.01)
            self.wait(w)
        self.assertEqual((w.lbl_code.cget("text"), str(w.btn.cget("state"))), ("AB12-CD34", "normal"))
        with mock.patch.object(signwin.messagebox, "askyesno", return_value=False):
            w.sign()
        self.assertTrue(w.account.login)                     # ohne Ja bleibt man angemeldet
        self.assertEqual((w.btn_sign.cget("text"), w.btn_sign.pack_info()["side"]), ("Von GitHub abmelden", "left"))
        with mock.patch.object(signwin.messagebox, "askyesno", return_value=True):
            w.sign()
        self.assertEqual((self.account.vault.kept, str(w.btn.cget("state"))), (None, "disabled"))
        w.close()

    def test_reported_link_in_discord_stays(self):
        r = self.app.report_page
        r.var_link.set("https://discord.com/channels/1/2")
        r.link_entered()
        w = t.Window(self.app, self.account)
        w.send()
        self.wait(w)
        d = self.saved()
        self.assertEqual((d["link"], d["report"]), ("https://discord.com/channels/1/2", t.pullcase.REPO + "/issues/77"))
        w.close()

    def linked(self, status=""):
        r = self.app.report_page
        r.var_link.set("https://discord.com/channels/1/2")
        r.link_entered()
        if status:
            r.set_status(status)
        r.show_after()
        return r

    def test_two_clicks_after_the_link(self):
        r = self.app.report_page
        r.show_after()
        self.assertFalse(r.row_repo.winfo_manager())
        r = self.linked()
        self.assertTrue(r.row_repo.winfo_manager() and r.btn_repo.winfo_manager())
        self.assertFalse([w for w in self.app.winfo_children() if isinstance(w, t.Window)])      # nichts springt auf
        with mock.patch.object(signin, "Account", lambda: self.account):
            r.btn_repo.invoke()
        w = self.app._tellrepo
        w.btn.invoke()
        self.wait(w)
        r.show_after()
        self.assertIn("Nr. 77", r.lbl_repo.cget("text"))
        self.assertEqual([b.winfo_manager() for b in (r.btn_repo, *r.btns_there)], ["", "pack", "pack"])
        w.close()
        f = self.app.CASES / f"{self.app.case_id()}.json"
        self.app.new_case()
        r.show_after()
        self.assertFalse(r.row_repo.winfo_manager())
        self.app._load_case(f)                                                  # wie nach einem Neustart
        r.show_after()
        self.assertIn("Nr. 77", r.lbl_repo.cget("text"))
        self.assertEqual(r.link, "https://discord.com/channels/1/2")

    def test_only_a_link_to_the_repo_has_its_line_too(self):
        r = self.app.report_page
        r.var_link.set(t.pullcase.REPO + "/issues/5")
        r.link_entered()
        r.show_after()
        self.assertTrue(r.row_repo.winfo_manager())
        self.assertEqual([bool(b.winfo_manager()) for b in r.btns_there], [True, False])      # kein Beitrag im Forum

    def test_already_there_from_the_import(self):
        self.linked()
        self.issues.append({"number": 31, "title": "Borg text missing", "body": "<!-- report x -->\n### Discord\n\nhttps://discord.com/channels/1/2\n"})
        w = t.Window(self.app, self.account)
        w.send()
        self.wait(w)
        self.assertEqual((self.sent, self.saved()["report"], self.saved()["link"]), ([], t.pullcase.REPO + "/issues/31", "https://discord.com/channels/1/2"))
        self.assertIn("kein zweiter", w.lbl.cget("text"))
        w.close()

    def test_the_status_goes_along_only_with_rights(self):
        for rights in (False, True):
            self.sent.clear()
            self.app._report = ""
            self.linked("bestätigt")
            self.account.trusted = lambda: rights
            w = t.Window(self.app, self.account)
            self.wait(w)
            self.assertEqual(bool(w.chk_status.winfo_manager()), rights)
            w.send()
            self.wait(w)
            self.assertEqual((len(self.sent), self.comments), (1, [(77, "Status: Confirmed")] * rights))
            self.assertEqual(self.saved()["status"], "bestätigt")
            w.close()


if __name__ == "__main__":
    unittest.main()

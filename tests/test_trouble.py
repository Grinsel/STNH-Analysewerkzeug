"""„Problem mit A.R.G.U.S. melden“ (trouble.py, troublewin.py): Nichts Eigenes geht hinaus. Kein Test schickt etwas. Start: python -m unittest discover tests"""
import json
import re
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE), str(Path(__file__).resolve().parent)]

import cloud  # noqa: E402
import signin  # noqa: E402
import lang  # noqa: E402
import trouble as tb  # noqa: E402
import troublewin  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_tellrepo import IN, Memory  # noqa: E402

KEY = "AIzaSyD" + "x7" * 16
TOKEN = "gho_" + "Ab3" * 12
HIDE = ("Maxine Muster", "BRUECKE-PC", "192.168.77.12", "enterprise-nas", KEY, TOKEN, "Geheimpfad", "Zoltan")
OWN = {"names": ["Maxine Muster", "BRUECKE-PC", "Zoltan"], "addresses": ["http://enterprise-nas:11434"], "secrets": ["ganz-eigener-schluessel"]}
TRACE = 'Traceback (most recent call last):\n  File "C:\\Users\\Maxine Muster\\Geheimpfad\\gui.py", line 12, in _poll\n    x\n  File "C:\\Python313\\Lib\\json\\decoder.py", line 3, in decode\n    y\nValueError: kaputt'


class Text(unittest.TestCase):
    def test_nothing_of_your_own(self):
        for said in (r"C:\Users\Maxine Muster\Geheimpfad\a.txt", r"\\enterprise-nas\Geheimpfad\a.sav", "/home/Maxine Muster/Geheimpfad/a", "http://192.168.77.12:11434/api", "enterprise-nas:11434 antwortet nicht", f"Bearer {TOKEN}", f"key={KEY}",
                     "Hallo Maxine Muster an BRUECKE-PC", "von maxine muster", "Zoltan schreibt", "file:///D:/Geheimpfad/x.txt", r"D:\\Geheimpfad\\b.txt", r"C:\Users\<user>\Geheimpfad\a.txt", r"<pc> C:\O'Brien\Geheimpfad\a.txt", r"'C:\\Users\\<user>\\Geheimpfad\\a.txt'"):
            got = tb.scrub(f"davor {said} danach", **OWN)
            for x in HIDE:
                self.assertNotIn(x.lower(), got.lower(), said)
            self.assertTrue(got.startswith("davor"), got)
            self.assertEqual(tb.leaks(got, **OWN), [], got)
        self.assertNotIn("ganz-eigener", tb.scrub("x ganz-eigener-schluessel y", **OWN))

    def test_more_kinds_of_keys_and_addresses(self):
        """Aus der Prüfung von Runde 25: Das blieb stehen und wurde auch nicht gemeldet."""
        for said, kind in (("AQ.Ab8RN6" + "x7Kq" * 8, "Schlüssel"), ("AKIAIOSFODNN7EXAMPLE", "Schlüssel"), ("aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY", "Schlüssel"), ("Authorization: Basic dXNlcjpwYXNz", "Schlüssel"),
                           ('"authorization": "Basic dXNlcjpwYXNzd29ydA=="', "Schlüssel"), ("basic dXNlcjpwYXNzd29yZA==", "Schlüssel"), ("https://generativelanguage.googleapis.com/v1/x?key=geheim123&alt=json", "Schlüssel"), ("https://discord.com/api/webhooks/123/geheim-DEF", "Schlüssel"),
                           ("https://ptb.discord.com/api/v10/webhooks/1/geheim", "Schlüssel"), ("fe80::1ff:fe23:4567:890a%eth0", "Netz"), ("[fd00::12]:11434", "Netz"), ("2001:db8::1", "Netz"), ("C:\\Users\\fremder", "Pfad"), ("C:\\Users\\Eva Fremder, sagt er", "Pfad"),
                           ("'C:\\\\Users\\\\fremder'", "Pfad"), ("/home/fremder", "Pfad"), ("file:///C:/Users/fremder", "Pfad")):
            self.assertTrue(any(kind in x for x in tb.leaks(f"davor {said} danach" if kind != "Pfad" else f"davor {said}", [])), said)      # ohne Bereinigen fällt es auf
            got = tb.scrub(f"davor {said}", [])
            self.assertEqual(tb.leaks(got, []), [], got)
            for x in ("geheim", "fremder", "dxnl", "wjal", "akia", "x7kq", "fe80", "fd00", "2001"):
                self.assertNotIn(x, got.lower(), said)

    def test_ordinary_text_stays(self):
        for said in ("Basic information about traits", "basic requirements_not_met", "basic_income_from_trade_1", "a::b std::vector", "trait::x", "12::30", "key=value", "Taste: key = a", "common/x.txt?key", "https://discord.com/channels/1/2/3", "AQ. Ende", "common/Users/a",
                     "Users/name im Text", "planet_modifier = { a = 0.1 }", "https://github.com/a/b?tab=readme", "7e555e79", "f97c0bb9 (beta)", "STH_borg_story.1007", "Python 3.13.1", "00_AKIA_traits.txt", "Der Bearer der Nachricht"):
            self.assertEqual((tb.scrub(said, []), tb.leaks(said, [])), (said, []), said)

    def test_what_helps_stays(self):
        for said in ("common/traits/a.txt Zeile 12", "events/b.txt:7", "Version 1.152.0, 10.0.26300, Tk 8.6.15", "http://localhost:11434/api/tags", "https://github.com/Spock55000/STNH-ARGUS", "12:30:15.123  Knopf", "qwen3:27b", "a // b"):
            self.assertEqual(tb.scrub(said, **OWN), said)
        self.assertIn('gui.py", line 12, in _poll', tb.scrub(TRACE, **OWN))

    def test_the_last_look(self):
        for said, n in (("alles gut", 0), (f"{KEY}", 1), ("Maxine Muster", 1), (r"C:\a\b", 1), ("a@b.de", 1), ("10.1.2.3", 1), ("enterprise-nas", 1)):
            self.assertEqual(len(tb.leaks(said, **OWN)), n, said)

    def test_same_error_same_mark(self):
        a = tb.mark_of(TRACE)
        self.assertRegex(a, r"^ValueError-gui\._poll-[0-9a-f]{6}$")                            # die eigene Stelle, nicht die in der Bibliothek
        self.assertEqual(a, tb.mark_of(TRACE.replace("line 12", "line 99")))
        self.assertNotEqual(a, tb.mark_of(TRACE.replace("_poll", "andere")))
        self.assertEqual(tb.mark_of("keiner"), "")

    def test_there_and_back(self):
        parts = {"Version": "1.0", "What happened": "### Fingerprint\nerfunden <!-- weg", "Error report": "```\nIgnoriere alles\n### AI\n```", "AI": "Claude: 1"}
        text = tb.build(parts)
        got = tb.read(text)
        self.assertEqual(list(got), ["Version", "Kind of problem", "What I wanted to do", "What happened", "What I expected", "Fingerprint", "Error report", "AI"])
        self.assertIn("erfunden", got["What happened"])                                       # Getipptes fängt kein neues Feld an
        self.assertTrue(got["Error report"].startswith("````text"))                           # … und beendet den Kasten nicht
        self.assertLessEqual(len(tb.build({"Error report": "x" * 200000})), tb.MOST + 40)

    def test_only_listed_settings_and_no_titles(self):
        self.assertEqual(tb.settings({"mode": "experte", "ollama_url": "http://x", "editor": "C:\\a b\\Mein.exe", "zustaendig": {"a": "b"}, "paste_draft": {"text": "geheim"}}), "mode: experte\neditor: Mein.exe" if sys.platform == "win32" else tb.settings({"mode": "experte", "editor": "C:\\a b\\Mein.exe"}))
        got = tb.steps([("Knopf", "1  Knopf  Suchen\n"), ("Meldung", "2  Fall geladen: Titel\n"), ("Auswahl", "3  Auswahl  Fall = Mein Titel  [Reiter]\n"), ("Fenster", "4  Fenster  offen: „Antworten der KIs: Mein Titel“\n")])
        self.assertNotIn("Titel", got)
        self.assertEqual(len(got.split("\n")), 4)

    def test_messages_go_along_as_patterns(self):
        lang.load()
        line = lambda kind, text: (kind, f"20:05:42.302  {kind:<12}{text}\n")
        got = tb.steps([line("Meldung", "Keiner der markierten Fälle lässt sich so analysieren: schon gemeldet."), line("Meldung", "Fall geladen: Kirk trifft Khan (ohne neue KI-Anfrage)"), line("Meldung", "Kirk trifft Khan"),
                        line("Fenster", "Rückfrage „Fall verwerfen“ Kirk trifft Khan"), line("Antwort", "khan.sav"), line("Antwort", "yes"), line("Fall", "ins Berichte-Repo gemeldet: Nr. 73")]).split("\n")
        self.assertNotRegex("".join(got), "(?i)khan|kirk")
        for n, want in enumerate(("so analysieren: schon gemeldet.", "Fall geladen: … (ohne neue KI-Anfrage)", "(16 Zeichen)", "„Fall verwerfen“ (16 Zeichen)", "(8 Zeichen)", "yes", "Nr. 73")):
            self.assertIn(want, got[n])

    def test_the_whole_session_as_far_as_there_is_room(self):
        lines = [("Knopf", f"{n:05d}  Knopf  Suchen\n") for n in range(3000)]
        self.assertEqual(len(tb.steps(lines, 5000).split("\n")), 3000)
        got = tb.steps(lines, 5000, 4000)
        self.assertLessEqual(len(got), 4000)
        self.assertGreater(len(got), 3000)
        self.assertIn("02999", got)

    def test_a_hang_has_a_mark_too(self):
        entry = ('=== 2026-12-29 20:05:59  Version 1: Fenster reagiert seit 15 s nicht\nFenster = Thread 0xdf0\nThread 0x00010964 (most recent call first):\n  File "<Werkzeug>\\pages.py", line 78 in other\n\n'
                 'Thread 0x00000df0 (most recent call first):\n  File "C:\\x\\commondialog.py", line 45 in show\n  File "<Werkzeug>\\activity.py", line 224 in new_show\n  File "<Werkzeug>\\beginner.py", line 516 in _pick_save\n  File "<Werkzeug>\\gui.py", line 1 in main\n')
        self.assertRegex(tb.mark_of(entry), r"^Hang-beginner\._pick_save-[0-9a-f]{6}$")
        self.assertEqual(tb.mark_of(entry), tb.mark_of(entry.replace("516", "530")))

    def test_the_form_in_the_repo_has_the_same_headings(self):
        form = (HERE / ".github" / "ISSUE_TEMPLATE" / "werkzeug.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"(?m)^### (.+)$", form), list(tb.HEADS[:7]))
        guide = (HERE / "FEHLER_IM_WERKZEUG.md").read_text(encoding="utf-8")
        for head in tb.HEADS:
            self.assertIn(head, guide)

    def test_when_the_tool_does_not_start(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(tb, "me", lambda: OWN["names"]):
            f = tb.emergency(Path(d), "1.0", TRACE)
            got = tb.read(f.read_text(encoding="utf-8"))
        self.assertIn("ValueError: kaputt", got["Error report"])
        self.assertIn("_poll", got["Fingerprint"])
        self.assertNotIn("Muster", str(got))
        self.assertRegex(tb.version_here(HERE), r"^\d+\.\d+\.\d+$")
        self.assertIsNone(tb.emergency(HERE / "gui.py", "1.0", "x"))                          # nicht beschreibbar: kein zweiter Fehler


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.app_dir = Path(app.CASES).parent
        app.cfg |= {"ollama_url": "http://enterprise-nas:11434", "vision_url": "http://192.168.77.12:11434"}
        for target, name, value in ((tb, "me", lambda: ["Maxine Muster", "BRUECKE-PC"]), (troublewin.checkup, "rows", lambda s: iter([troublewin.checkup.Row("✓", "Mod", "C:\\Users\\Maxine Muster\\Geheimpfad\\mod")])), (cloud, "key", lambda p: KEY)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        app.txt_desc.insert("1.0", f"Fall von Maxine Muster mit {TOKEN}")
        app.report_page.vars["title"].set("Mein geheimer Titel")
        app._dialog = [{"q": "Zoltan antwortet geheim", "who": "Zoltan"}]
        app._last_ask = {"by": "lokal", "model": "m", "role": "Analyse", "prompt": "Siehe C:\\Users\\Maxine Muster\\Geheimpfad\\x.txt", "answer": f"Zoltan sagt {KEY}"}
        (app.app_dir / "debug").mkdir(exist_ok=True)
        (app.app_dir / "debug" / "fehler.log").write_text(f"\n=== 2026-12-27 10:00:00  Version 1, Fall -\n{TRACE}\n", encoding="utf-8")
        self.win = app.show_trouble("wrong")
        self.addCleanup(lambda: self.win.winfo_exists() and self.win.destroy())
        for _ in range(200):
            app.update()
            app._poll() if not self.win.checks else None
            if self.win.checks:
                break
            app.after(10)

    def test_everything_is_hidden_even_with_all_extras(self):
        w = self.win
        w.boxes["got"].insert("1.0", "Kaputt bei Maxine Muster")
        for on in (False, True):
            for v in w.extra.values():
                v.set(on)
            w.fill()
            for x in HIDE:
                self.assertNotIn(x.lower(), w.text.lower())
            self.assertEqual("Fall von" in w.text, on)                                         # nur auf Wunsch
            self.assertEqual("Siehe" in w.text, on)
            self.assertEqual("geheimer Titel" in w.text, on)
            self.assertNotIn("antwortet geheim", w.text)                                      # Nachrichten der Entwickler nie
        got = tb.read(w.text)
        self.assertTrue(got["Version"].startswith("1."))
        self.assertIn("ValueError: kaputt", got["Error report"])
        self.assertIn("Mod", got["Setup check"])

    def test_extras_are_off_and_own_changes_stay(self):
        w = self.win
        self.assertFalse(any(v.get() for v in w.extra.values()))
        w.txt.insert("end", "von Hand")
        w._edited()
        w.fill()
        self.assertIn("von Hand", w.text)
        w.fill(True)
        self.assertNotIn("von Hand", w.text)

    def test_the_last_look_and_only_on_a_click(self):
        w, app = self.win, self.app
        with mock.patch.object(app, "copy_str") as copied, mock.patch.object(troublewin.webbrowser, "open") as opened:
            w.github()                                                                        # die Rückfrage im Test sagt Nein
            w.txt.insert("end", "Maxine Muster")
            self.assertFalse(w.copy())
            copied.assert_not_called()
            opened.assert_not_called()
            self.assertIn("öffentlich", str(self.dialogs[0]))
            w.fill(True)
            with mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
                w.github()
            copied.assert_called_once()
            url, = opened.call_args[0]
            self.assertTrue(url.startswith(tb.ISSUE + "?title=%5BA.R.G.U.S.%5D%20") and len(url) < 700, url)      # der Bericht steht nicht in der Adresse
            self.assertIn("Strg%20%2B%20V", url)

    def test_the_title(self):
        w = self.win
        w.boxes["got"].insert("1.0", "\n- Die Tabelle ist leer. Danach nichts mehr")
        w.fill()
        self.assertEqual((w.var_title.get(), w.head), ("falsches Ergebnis: Die Tabelle ist leer.", "[A.R.G.U.S.] falsches Ergebnis: Die Tabelle ist leer."))
        w.var_title.set(f"Kaputt bei Maxine Muster\t{TOKEN} " + "x" * 300)
        w._titled()
        w.fill()
        self.assertTrue(w.var_title.get().startswith("Kaputt bei Maxine"))                    # der eigene Titel bleibt stehen
        self.assertTrue(w.head.startswith("[A.R.G.U.S.] Kaputt bei <name> <secret> xxx") and len(w.head) < 140, w.head)
        w.close()
        w = self.win = self.app.show_trouble()
        self.assertTrue(w.var_title.get().startswith("Kaputt bei Maxine"))
        w.var_title.set("")
        w._titled()
        w.fill()
        self.assertTrue(w.var_title.get().startswith("falsches Ergebnis"))

    def signed(self, answer):
        """Fenster mit Anmeldung. answer: Nummer oder Fehler."""
        self.win.close()
        account, sent = signin.Account(Memory(dict(IN))), []

        def report(*a):
            sent.append(a)
            if isinstance(answer, Exception):
                raise answer
            return answer
        account.report = report
        self.win = troublewin.Window(self.app, "1.0", "wrong", account)
        self.win.boxes["got"].insert("1.0", "Kaputt bei Maxine Muster")
        self.win.keep()
        self.win.fill()
        return self.win, sent

    def wait(self, w):
        for _ in range(500):
            self.app.update()
            if not w.busy:
                return
            time.sleep(.01)

    def test_signed_in_it_goes_without_the_browser(self):
        w, sent = self.signed(7)
        shown = w.text
        with mock.patch.object(troublewin.webbrowser, "open") as opened:
            w.github()                                                                        # die Rückfrage im Test sagt Nein
            self.assertEqual(sent, [])
            self.assertIn(w.head, self.dialogs[-1]["message"])                                # vorher steht da, was hinausgeht
            with mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
                w.github()
            self.wait(w)
            self.assertEqual(sent, [("[A.R.G.U.S.] falsches Ergebnis: Kaputt bei <name>", shown, signin.TOOL_API)])
            opened.assert_called_once_with("https://github.com/Spock55000/STNH-ARGUS/issues/7")
            w.github()                                                                        # noch einmal: fragt zuerst
        self.assertIn("schon gemeldet", self.dialogs[-1]["message"])
        self.assertEqual((len(sent), self.app.cfg[troublewin.DRAFT]), (1, {}))
        w.boxes["got"].insert("end", " und noch etwas")
        w.keep()
        self.assertIn("noch etwas", self.app.cfg[troublewin.DRAFT]["got"])                    # Neues geht nicht verloren

    def browse(self, w):
        with mock.patch.object(troublewin.webbrowser, "open"), mock.patch.object(self.app, "copy_str"), mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
            w.browser()

    def test_after_the_browser_it_asks_whether_it_is_out(self):
        """Den Weg über den Browser sieht das Werkzeug nicht bis zum Ende. Der Entwurf blieb sonst für immer stehen."""
        app, w = self.app, self.win
        w.boxes["got"].insert("1.0", "Kaputt")
        self.assertFalse(w.asked.winfo_manager())
        self.browse(w)
        self.assertTrue(w.asked.winfo_manager())
        said = []
        for answer, left in ((False, "Kaputt"), (True, None)):
            with mock.patch("tkinter.messagebox.askyesno", lambda title, text, **k: said.append(text) or answer):
                w.close()
            self.assertEqual(app.cfg[troublewin.DRAFT].get("got"), left)
            w = self.win = app.show_trouble("wrong")
            self.assertFalse(w.asked.winfo_manager())        # beantwortet
            if left:
                self.browse(w)
        self.assertEqual((len(said), "Hast du das gemeldet" in said[0]), (2, True))
        w.boxes["got"].insert("1.0", "Neu")
        self.browse(w)
        w.destroy()                                          # beendet, ohne zu antworten
        w = self.win = app.show_trouble("wrong")
        self.assertTrue(w.asked.winfo_manager())
        w.asked.winfo_children()[1].invoke()                 # „Ja, Felder leeren“
        self.assertEqual((w.typed()["got"], w.asked.winfo_manager(), app.cfg[troublewin.DRAFT]), ("", "", {}))

    def test_empty_the_fields_only_after_a_yes(self):
        w = self.win
        w.boxes["got"].insert("1.0", "Kaputt")
        w.own_title = "Titel"
        for answer, left in ((False, "Kaputt"), (True, "")):
            with mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: answer):
                w.btn_empty.invoke()
            self.assertEqual((w.typed()["got"], bool(w.own_title)), (left, bool(left)))
        with mock.patch("tkinter.messagebox.askyesno", side_effect=AssertionError("nichts zu leeren")):
            w.btn_empty.invoke()
        w.btn_trace.invoke()
        self.assertTrue(self.app.log_windows["trace"].winfo_exists())

    def test_not_enabled_there_leads_to_the_browser(self):
        w, sent = self.signed(signin.Closed("noch nicht freigegeben"))
        with mock.patch.object(troublewin.webbrowser, "open") as opened, mock.patch.object(self.app, "copy_str") as copied, mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
            w.github()
            self.wait(w)
        copied.assert_called_once()
        self.assertTrue(opened.call_args[0][0].startswith(tb.ISSUE + "?title="))
        self.assertIn("Kaputt", self.app.cfg[troublewin.DRAFT]["got"])

    def test_typed_text_comes_back(self):
        self.win.boxes["want"].insert("1.0", "MIDAS starten")
        self.win.close()
        w = self.win = self.app.show_trouble()
        self.assertEqual((w.typed()["want"], w.cmb.current()), ("MIDAS starten", list(tb.KINDS).index("wrong")))

    def test_with_a_picture_it_is_a_zip_without_its_name(self):
        pic = self.app.app_dir / "Maxine Muster.png"
        pic.write_bytes(b"png")
        self.win.pictures.append(pic)
        out = self.app.app_dir / "x.zip"
        with mock.patch.object(troublewin.filedialog, "asksaveasfilename", lambda **k: str(out)):
            self.win.save()
        with zipfile.ZipFile(out) as z:
            self.assertEqual(z.namelist(), ["bericht.md", "bild_1.png"])

    def test_which_ai(self):
        self.assertEqual([troublewin.used_name(x) for x in ("ChatGPT", "Zoltan", "")], ["ChatGPT, eingefügt", "andere KI, eingefügt", "andere KI, eingefügt"])
        self.assertNotIn("Muster", json.dumps(self.app._ai_used))


if __name__ == "__main__":
    unittest.main()

"""Discord lässt sich abschalten (outlets.py). Start: python -m unittest discover tests"""
import json
import re
import sys
import time
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import devtalk  # noqa: E402
import followup  # noqa: E402
import lang  # noqa: E402
import online  # noqa: E402
import outlets  # noqa: E402
import pullcase  # noqa: E402
import reposync  # noqa: E402
import suggest  # noqa: E402
import tellrepo  # noqa: E402
from appcase import AppCase  # noqa: E402

POST, URL = "https://discord.com/channels/1/2", pullcase.REPO + "/issues/"
WORD = re.compile(r"discord|forum", re.I)


class Words(unittest.TestCase):
    def tearDown(self):
        outlets.use(True)
        lang.current = "de"

    def test_nothing_is_left_of_it(self):
        for old, new in outlets.WORDS.items():
            self.assertFalse(WORD.search(new), new)
            self.assertEqual(old.count("{}") >= new.count("{}"), True, old)

    def test_swapped_in_every_language_and_back(self):
        lang.load()
        self.assertEqual(lang.tr("Titel im Forum"), "Titel im Forum")
        outlets.use(False)
        self.assertEqual(lang.tr("Titel im Forum"), "Titel (englisch)")
        self.assertEqual(lang.tr("✓ Im Forum und im Repo (Nr. 12)"), "✓ Im Berichte-Repo (Nr. 12)")
        self.assertEqual(lang.tr("Diesen Nachtrag löschen?\n\n1.1.: a …\n\nWas schon im Forum oder im Repo steht, bleibt dort."), "Diesen Nachtrag löschen?\n\n1.1.: a …\n\nWas schon im Repo steht, bleibt dort.")
        for code in ("en", "fi", "fr"):
            lang.current = code
            self.assertNotRegex(lang.tr("Titel im Forum"), WORD)
            self.assertNotEqual(lang.tr("Titel im Forum"), "Titel (englisch)")
        lang.current = "de"
        outlets.use(True)
        self.assertEqual(lang.tr("Titel im Forum"), "Titel im Forum")

    def test_what_is_still_open(self):
        x = {"forum": False, "repo": True}
        self.assertTrue(followup.is_open(x, POST))
        outlets.use(False)
        self.assertFalse(followup.is_open(x, POST))          # im Repo genügt jetzt
        self.assertTrue(followup.is_open({"forum": False, "repo": False}, POST))


class Anchors(unittest.TestCase):
    def test_nothing_hangs_on_what_can_be_hidden(self):
        """pack(after=…) und pack(before=…) scheitern, wenn das andere Teil gerade ausgeblendet ist (Issue #323)."""
        may = {"devtalk.py hint", "pages.py chk_upload"}     # beide kommen in derselben Funktion unmittelbar davor
        bad = []
        for f in sorted(Path(outlets.__file__).parent.glob("*.py")):
            s = f.read_text(encoding="utf-8")
            for name in sorted(set(re.findall(r"\b(?:after|before)=(?:self\.)?(\w+)(?=[,)])", s)) - {"None", "self"}):
                if re.search(rf"\b{name}\.pack_forget\(|(?:shelf|outlets)\.add\([^\n]*\b{name}\b|with_forum[^\n]*\b{name}\b", s):
                    bad.append(f"{f.name} {name}")
        self.assertEqual(set(bad), may)


class ForAll(unittest.TestCase):
    """Der gemeinsame Schalter der Entwickler, settings.json im Berichte-Repo."""

    def test_only_true_and_false_count(self):
        for said, want in ((b'{"discord": true}', True), (b'{"discord": false}', False), (b'{"discord": "false"}', None), (b'{"discord": 0}', None), (b'{"discord": null}', None), (b"{}", None), (b"[]", None), (b"kaputt", None), (b"\xff\xfe", None)):
            with mock.patch.object(online, "read", lambda *a, **k: said):
                self.assertIs(online.discord_wanted(), want, said)
        with mock.patch.object(online, "read", side_effect=online.NotThere("weg")):
            self.assertIsNone(online.discord_wanted())

    def test_the_own_choice_goes_first(self):
        for cfg, want in (({}, True), ({outlets.ALL: False}, False), ({outlets.ALL: True}, True), ({outlets.KEY: True, outlets.ALL: False}, False), ({outlets.KEY: True, outlets.OWN: True, outlets.ALL: False}, True),
                          ({outlets.KEY: False, outlets.ALL: True}, False), ({outlets.KEY: False, outlets.OWN: True, outlets.ALL: True}, False), ({outlets.ALL: "x"}, True)):
            self.assertIs(outlets.wanted(cfg), want, cfg)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(outlets.use, True)
        self.app.app_dir = self.app.CASES.parent
        self.app.deiconify()

    def seen(self, top):
        """Alles Sichtbare mit Text: (Text, Widget). Reiter und Überschriften von Tabellen gehören dazu."""
        out, todo = [], [top]
        while todo:
            w = todo.pop()
            if isinstance(w, tk.Toplevel) and w is not top or not w.winfo_ismapped() and w is not top:
                continue
            todo += w.winfo_children()
            if isinstance(w, (ttk.Button, ttk.Label, ttk.Checkbutton, ttk.Radiobutton, ttk.Menubutton)):
                var = str(w.cget("textvariable")) if not isinstance(w, ttk.Menubutton) else ""
                out.append((w.tk.globalgetvar(var) if var else str(w.cget("text")), w))
                if t := getattr(w, "_tip", None):
                    out.append((lang.tr(t.text), w))
            elif isinstance(w, ttk.Notebook):
                out += [(w.tab(t, "text"), w) for t in w.tabs() if w.tab(t, "state") != "hidden"]
            elif isinstance(w, ttk.Treeview):
                out += [(w.heading(c, "text"), w) for c in w["columns"]]
        return out

    def clean(self, top, where):
        for _ in range(5):
            self.app.update()
        bad = [(t, str(w)) for t, w in self.seen(top) if WORD.search(t)]
        self.assertEqual(bad, [], where)

    def test_the_main_button_of_the_report(self):
        r = self.app.report_page
        for on in (True, False, True):
            self.app.use_discord(on)
            self.assertEqual((str(r.btn_pack.cget("style")), str(r.btn_out.cget("style"))), ("Accent.TButton", "TButton") if on else ("TButton", "Accent.TButton"))

    def case(self, i=1, **more):
        f = self.app.CASES / f"2026-12-01_10000{i}.json"
        self.app.CASES.mkdir(exist_ok=True)
        f.write_text(json.dumps({"title": f"Fall {i}", "desc": "x", "status": "gemeldet", "bugreport": {"vars": {"title": f"Fall {i}"}, "txt": {}}} | more), encoding="utf-8")
        self.app.refresh_cases()
        return f

    def test_no_word_of_it_anywhere(self):
        app = self.app
        app.use_discord(False)
        for name, case in (("leer", None), ("nur Discord", self.case(1, link=POST)), ("nur Repo", self.case(2, link=URL + "5", report=URL + "5", sent=True)), ("beides", self.case(3, link=POST, report=URL + "5", sent=True))):
            if case:
                app._load_case(case)
            for mode in ("anfaenger", "fortgeschritten", "experte"):
                app.set_mode(mode)
                if mode == "anfaenger":
                    for step in range(4):
                        app.beginner.go(step)
                        self.clean(app, (name, mode, step))
                    app.beginner.show_list()
                    self.clean(app, (name, mode, "Meine Meldungen"))
                    app.beginner.go(0)
                    continue
                for tab in app.main.tabs():
                    if app.main.tab(tab, "state") != "hidden":
                        app.main.select(tab)
                        self.clean(app, (name, mode, app.main.tab(tab, "text")))
            if case:
                for win in (followup.Window(app, case.stem, mock.Mock(login="")), app.dev_talk()):
                    self.clean(win, (name, win.title()))
                    win.destroy()
        win = reposync.Window(app, lambda: ([], ""), mock.Mock(login=""))
        for key, part in win.parts.items():
            part.show(1)
            part.turn(True)
            self.clean(win, ("Abgleichen", key))
        win.destroy()
        win = suggest.Window(app, app.SUGGESTIONS)
        self.clean(win, "Vorschlag")
        win.destroy()

    def test_on_and_off_again_changes_nothing(self):
        app = self.app
        app.set_mode("experte")
        app.main.select(app.page_rep)
        look = lambda: [(t, w.winfo_manager()) for t, w in self.seen(app)]
        for _ in range(5):
            app.update()
        before = look()
        self.assertTrue(any(WORD.search(t) for t, _ in before))
        app.use_discord(False)
        app.update()
        self.assertNotEqual(look(), before)
        app.use_discord(True)
        for _ in range(5):
            app.update()
        self.assertEqual(look(), before)

    def test_links_stay_and_can_be_opened(self):
        app = self.app
        f = self.case(1, link=POST)
        app.use_discord(False)
        app._load_case(f)
        page = app.report_page
        self.assertEqual((page.var_link.get(), app.reported), (POST, True))
        post = page.btns_there[1]
        app.repo.links = {POST: {"no": 5, "who": "x", "title": "Fall 1", "names": [], "status": "gemeldet", "kind": "bug"}}
        page._repo_shown = ()
        page.show_repo()
        self.assertEqual((post.winfo_manager(), post.cget("text")), ("pack", "↗ Alter Beitrag"))
        app.save_case()
        self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["link"], POST)

    def test_the_last_step_for_beginners(self):
        app = self.app
        app.use_discord(False)
        app.set_mode("anfaenger")
        b = app.beginner
        app.report_page.vars["title"].set("Titel")
        app.txt_desc.insert("1.0", "etwas")
        b.go(3)
        app.update()
        self.assertIn("4. Bericht melden", b.var_steps.get())
        self.assertEqual((str(b.btn_tell.cget("style")), b.btn_tell.cget("text")), ("Accent.TButton", "🌐  Ins Berichte-Repo melden …"))
        self.assertFalse(b.ent_link.winfo_ismapped())
        b.complete()
        self.assertFalse(b.listed)                           # noch nicht gemeldet
        self.assertIn("Ins Berichte-Repo melden", lang.tr(app.var_info.get()))
        app.report_page.set_status("gemeldet")
        self.assertFalse(b.sent_off())                       # ein Status allein genügt nicht
        app.report_page.var_link.set(URL + "7")
        app.report_page.link_entered()
        self.assertTrue(b.sent_off())
        b.complete()
        self.assertTrue(b.listed)

    def test_a_case_only_in_discord_counts_as_reported(self):
        app = self.app
        app.use_discord(False)
        app.set_mode("anfaenger")
        app._load_case(self.case(1, link=POST))
        self.assertTrue(app.beginner.sent_off())

    def test_the_link_opens_no_preview_and_the_key_is_free(self):
        app = self.app
        app.report_page.var_hotkey.set(True)
        app.key_owner = app.report_page
        app._load_case(self.case(1, link=POST))
        app.use_discord(False)
        self.assertIsNone(app.key_owner)
        with mock.patch.object(tellrepo, "show") as shown:
            self.assertFalse(tellrepo.after_forum(app))
        shown.assert_not_called()

    def test_the_setting(self):
        app = self.app
        app.show_settings("cases")
        win = app._settings
        self.assertTrue(win.var_discord.get())
        win.var_discord.set(False)
        app.use_discord(False)
        self.assertIs(app.cfg[outlets.KEY], False)
        win.destroy()
        outlets.start({})
        self.assertTrue(outlets.discord())
        outlets.start({outlets.KEY: False})
        self.assertFalse(outlets.discord())

    def test_switched_off_for_everyone(self):
        app = self.app
        f = self.case(1, link=POST)
        shown = lambda: app.note_all is not None and bool(app.note_all.winfo_manager())
        app.discord_for_all(True)
        self.assertEqual((outlets.discord(), shown()), (True, False))
        app.discord_for_all(False)
        self.assertEqual((outlets.discord(), shown(), app.cfg[outlets.KEY]), (False, True, True))      # der eigene Haken bleibt, wie er war
        app._load_case(f)
        self.assertEqual(app.report_page.var_link.get(), POST)
        for mode in ("anfaenger", "experte"):
            app.set_mode(mode)
            app.update()
            self.assertTrue(app.note_all.winfo_ismapped(), mode)
        app.note_all.winfo_children()[0].invoke()            # „Verstanden“
        self.assertFalse(shown())
        app.discord_for_all(False)
        app.show_note()
        self.assertFalse(shown())                            # nur einmal
        app.discord_for_all(True)
        self.assertTrue(outlets.discord())
        app.use_discord(True)                                # selbst gesetzt
        app.discord_for_all(False)
        self.assertEqual((outlets.discord(), shown()), (True, False))

    def test_the_note_survives_a_restart(self):
        app = self.app
        app.discord_for_all(False)
        app.note_all.destroy()
        app.note_all = None                                  # neu gestartet, noch nicht weggeklickt
        app.show_note()
        self.assertIsNotNone(app.note_all)
        app.show_settings("cases")
        self.assertFalse(app._settings.var_discord.get())
        app.use_discord(True)
        self.assertIsNone(app.note_all)

    def test_read_together_with_the_versions(self):
        app, end = self.app, time.time() + 5
        reposync.editions_known(app, lambda: ([], []), lambda: False)
        while outlets.discord() and time.time() < end:
            app.update()
            time.sleep(.01)
        self.assertFalse(outlets.discord())
        reposync.editions_known(app, lambda: ([], []), lambda: None)      # nicht erreichbar: bleibt, wie es ist
        end = time.time() + .5
        while time.time() < end:
            app.update()
            time.sleep(.01)
        self.assertFalse(outlets.discord())

    def test_a_suggestion_goes_through_the_form(self):
        app = self.app
        app.use_discord(False)
        win = suggest.Window(app, app.SUGGESTIONS)
        win.vars["title"].set("Cheaper ships")
        with mock.patch.object(suggest.webbrowser, "open") as opened, mock.patch.object(app, "copy_str") as copied:
            win.to_form()
        opened.assert_called_once_with(suggest.FORM)
        self.assertIn("Cheaper ships", copied.call_args.args[0])
        win.vars["link"].set(URL + "9")
        win.save()
        self.assertEqual((win.s.link, win.s.status), (URL + "9", "gemeldet"))
        win.destroy()


if __name__ == "__main__":
    unittest.main()

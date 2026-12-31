"""Stufen (level.py): KI, Testmod und Prüfungen am Code gibt es nur in „Experte“. Start: python -m unittest discover tests"""
import json
import sys
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import checkup  # noqa: E402
import digest  # noqa: E402
import flow  # noqa: E402
import followup  # noqa: E402
import gui  # noqa: E402
import level  # noqa: E402
import settings  # noqa: E402
import steps  # noqa: E402
from appcase import AppCase  # noqa: E402

LOW = ("anfaenger", "fortgeschritten")


class Rules(unittest.TestCase):
    def test_steps_without_ai(self):
        for asked, want in (((False, False, False), 1), ((True, False, False), 3), ((True, True, False), 5), ((True, True, True), 5)):
            self.assertEqual(steps.next_step(*asked, ai=False), want)
        self.assertEqual((steps.next_step(True, False, False, True, ai=False), steps.next_step(True, True, False, reported=True, ai=False), steps.next_step(True, True, False)), (3, 6, 4))

    def test_the_check_leaves_ollama_and_claude_alone(self):
        s = checkup.Setup({"ollama_url": "http://localhost:1"}, "m", Path("."), Path("faelle"), "", True, [("Gemini", True)], True, [], ai=False)
        with mock.patch.object(checkup, "tags", side_effect=AssertionError("Ollama gefragt")):
            names = [r.name for part in (checkup.models, checkup.rest) for r in part(s)]
        self.assertFalse(set(names) & {"Ollama", "Claude Code", "Gemini", "Bildmodell"})


class Names(unittest.TestCase):
    def test_nobody_overwrites_the_inside_of_tk(self):
        """Eine eigene Methode namens _setup oder _root ersetzt die von tkinter, und das Fenster geht nicht mehr auf."""
        bad = []
        for f in Path(gui.__file__).parent.glob("*.py"):
            for name, c in vars(sys.modules.get(f.stem)).items() if f.stem in sys.modules else ():
                if isinstance(c, type) and issubclass(c, tk.Misc) and c.__module__ == f.stem:
                    inside = {k for x in c.__mro__ if x.__module__.startswith("tkinter") for k in vars(x) if k.startswith("_") and not k.startswith("__")}
                    bad += [f"{f.stem}.{name}.{k}" for k in vars(c) if k in inside]
        self.assertEqual(bad, ["scriptedit.Window._do"])     # die braucht tkinter an einem Fenster nicht


class Levels(AppCase):
    def seen(self, w: tk.Widget) -> bool:
        """Zu sehen, wenn das Fenster offen wäre: weder ausgeblendet noch auf einem verborgenen Reiter."""
        app = self.app
        while w is not app:
            up = w.master
            if isinstance(up, flow.Flow):
                if w in {x for g in up.groups if up.off & set(g) for x in g}:
                    return False
            elif isinstance(up, gui.ttk.Notebook):
                if str(up.tab(w, "state")) == "hidden":
                    return False
            elif not w.winfo_manager():
                return False
            w = up
        return True

    def table(self) -> dict:
        """Dieselbe Tabelle steht im Brief der dreißigsten Runde: Teil -> (Fortgeschritten, Experte). Den Anfänger-Modus füllt sein eigenes Fenster."""
        a, r, c = self.app, self.app.report_page, self.app.cases_page
        both = {"Fehlersuche": a.btn_bugsearch, "Bugreport": r.btn_step, "Meldungen": c.tree, "Log-Fehler": a.log_page.btn, "Mod-Versionen": a.news_page.btn, "Spielstände auswerten": a.btn_saves, "Ähnliche Fehler": a.btn_similar,
                "Abgleichen": c.btn_sync, "Nachmeldung": c.btn_add, "Nachgetestet": c.btn_again, "Entwickler": c.btn_talk, "Zusammenlegen": c.btn_merge, "Mehr zum Fall": a.case_bar.btn_more}
        top = {"Lokal analysieren": a.btn_bug_local, "Mit Claude analysieren": a.btn_bug_claude, "KI-Antwort einfügen": a.btn_paste, "Gegenprüfung": a.cmb_reviewer, "Rückfrage an Claude": a.btn_ask, "Bild lesen": a.btn_read_img, "Auftrag an die KI": a.txt_task,
               "Felder ins Englische": r.btn_tr, "Modell": a.cmb_model, "Ollama unten": a.lbl_ollama, "Claude unten": a.lbl_claude, "Mehrere lokal": c.btn_many_local, "Mehrere mit Claude": c.btn_many_claude, "Vorsortieren": c.btn_triage,
               "Lokalisierung": a.btn_scan, "Events & Flags und MIDAS": a.audit_page.btn, "Texte & Vorschau": a.text_page.btn, "Testmod": a.page_test}
        return {k: (w, True, True) for k, w in both.items()} | {k: (w, False, True) for k, w in top.items()}

    def test_every_level_shows_what_the_table_says(self):
        app = self.app
        app.show_step(2)
        app.set_option("ai_set_open", True)
        app.shelf.look(app.box_ai_set)
        parts, order = self.table(), {str(w.master): [str(x) for x in w.master.pack_slaves()] for w in app.shelf.parts if not isinstance(w.master, flow.Flow)}
        for mode in ("fortgeschritten", "experte", "anfaenger", "fortgeschritten", "anfaenger", "experte"):
            app.set_mode(mode)
            app.update()
            for name, (w, plain, expert) in parts.items():
                with self.subTest(mode=mode, part=name):
                    self.assertEqual(self.seen(w), {"anfaenger": False, "fortgeschritten": plain, "experte": expert}[mode])
            self.assertEqual(bool(app.beginner.winfo_manager()), mode == "anfaenger")
            if mode != "anfaenger":
                self.assertEqual(bool(app.report_page.lbl_english.winfo_manager()), mode != "experte")
        self.assertEqual({str(w.master): [str(x) for x in w.master.pack_slaves()] for w in app.shelf.parts if not isinstance(w.master, flow.Flow)}, order)      # alles wieder an seinem Platz

    def test_nobody_is_asked_below_expert(self):
        app, r = self.app, self.app.report_page
        app._engines, app._abilities = (["m"], True), {}
        app.cmb_model.set("m")
        app.txt_desc.insert("1.0", "foo_bar_x fehlt")
        app._bug_ctx_text = "x"
        app.txt_ask.insert("1.0", "Warum?")
        r._set(r.txt["problem"], "Das ist kaputt")
        pic = app.CASES.parent / "bild.png"
        pic.write_bytes(b"x")
        app.set_image(pic, auto_read=False)

        def never(*a, **k):
            raise AssertionError("KI gefragt")
        named = [(app, "_run_ollama"), (app, "_run_claude"), (app, "_run_cloud"), (app, "_run_ollama_vision"), (app, "_start_ollama"), (gui, "ollama_models"), (gui, "find_claude"), (gui.subprocess, "Popen"), (gui.pages.english, "ask")]
        for target, name in named:
            p = mock.patch.object(target, name, never)
            p.start()
            self.addCleanup(p.stop)
        for mode in LOW:
            app.set_mode(mode)
            app.refresh_engines()
            app._auto_read([pic])
            for act in (lambda: app.analyse_bug("ollama"), lambda: app.analyse_bug("claude"), lambda: app.analyse_bug("copy"), app.ask_claude, app.read_image, r.translate, app.translate_comments, r.from_bugsearch, lambda: app.text_page.open_key("k"),
                        lambda: app.run_ai("ollama", "x", app.txt_bug_ai, app.badge_bug, never), lambda: app.cases_page.analyse("claude")):
                act()                                                                         # die Tests sagen Nein zum Umschalten
                app.update()
            self.assertEqual((app.mode, app._busy, app.engine_ready("ollama"), app.engine_ready("claude")), (mode, False, False, False))
            with self.assertRaises(level.Stopped):
                level.check(app)
        self.assertTrue(any("Experte" in str(d.get("message")) for d in self.dialogs))        # und jeder Weg dorthin wird angeboten

    def test_a_yes_switches_and_goes_on(self):
        app = self.app
        app.set_mode("fortgeschritten")
        with mock.patch.object(level.messagebox, "askyesno", lambda *a, **k: True):
            app.text_page.open_key("k")
        self.assertEqual((app.mode, app.main.select()), ("experte", str(app.page_text)))

    def test_an_analysis_stays_and_a_run_goes_on(self):
        app = self.app
        app.set_mode("fortgeschritten")
        page = app.txt_bug_ai.master
        self.assertEqual(str(app.bug_nb.tab(page, "state")), "hidden")
        app._set_text(app.txt_bug_ai, "### Ursache\nx")
        app._ai_tabs()
        self.assertEqual(str(app.bug_nb.tab(page, "state")), "normal")
        app._busy = True                                                                      # begonnen in „Experte“, dann umgeschaltet
        level.check(app)
        app._busy = False

    def test_cases_are_the_same_in_every_level(self):
        app, got = self.app, []
        app.txt_desc.insert("1.0", "foo_bar_x fehlt")
        app.report_page.vars["title"].set("T")
        app._last_bug_analysis = "### Ursache\nx"
        app._set_text(app.txt_bug_ai, "Verlauf")
        app.save_case()
        f = app.CASES / f"{app.case_id()}.json"
        for mode in (*LOW, "experte"):
            app.set_mode(mode)
            app._load_case(f)
            app.save_case()
            got.append({k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if k != "when"})
        self.assertEqual(got[0], got[1])
        self.assertEqual(got[1], got[2])
        self.assertEqual(got[2]["analysis"], "### Ursache\nx")

    def test_windows_without_ai(self):
        app = self.app
        app.set_mode("fortgeschritten")
        app.txt_desc.insert("1.0", "x")
        app.report_page.set_status("gemeldet")
        w = settings.Settings(app)
        self.assertNotIn("ai", w.pages)
        w.open("about")
        self.assertEqual(w.nav.size(), len(settings.PAGES) - 1)
        w.close()
        p = digest.ToSuggestion(app)
        self.assertFalse(any(b.winfo_manager() for b in p.btns.values()))
        self.assertTrue(p.btn_plain.winfo_manager())
        p.close()
        t = app.dev_talk()
        self.assertFalse(t.btn_ask.winfo_manager())
        t.close()
        n = followup.Window(app, app.case_id())
        self.assertFalse(n.btn_tr.winfo_manager())
        n.close()

    def test_moved_is_told_once(self):
        app = self.app
        app.cfg["levels_told"] = False
        app.set_mode("fortgeschritten")
        level.moved(app)
        self.assertIn("umgezogen", self.dialogs[-1]["message"])
        self.assertEqual((app.mode, app.cfg["levels_told"]), ("fortgeschritten", True))
        n = len(self.dialogs)
        app.set_mode("experte")
        level.moved(app)
        self.assertEqual(len(self.dialogs), n)                                                # wer „Experte“ hat, merkt nichts


if __name__ == "__main__":
    unittest.main()

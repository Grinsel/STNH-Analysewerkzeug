"""Kein getippter Text geht verloren, nichts landet im falschen Fall (caseflow.py). Start: python -m unittest discover tests"""
import json
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import english  # noqa: E402
import gui  # noqa: E402
import precheck  # noqa: E402
from appcase import AppCase  # noqa: E402

CAUSE = "### Ursache\nZeile 1 in common/a.txt\n### Lösung\nx\n### Discord (English)\nEnglish text"


class Flow(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app._engines, app._abilities = (["m"], True), {}
        app.cmb_model.set("m")
        (Path(self.mods["beta"]) / "common").mkdir()
        (Path(self.mods["beta"]) / "common" / "a.txt").write_text("foo_bar_x = {\n\ta = 1\n}\n", encoding="utf-8")
        self.go, self.asked = threading.Event(), threading.Event()
        self.addCleanup(self.go.set)
        for target, name, value in ((app, "_run_ollama", self.answer), (app, "_run_claude", self.answer), (app, "_ollama_unload", lambda *a: None),
                                    (gui, "find_claude", lambda: ["claude"]), (gui, "stellaris_running", lambda: False),
                                    *((gui.messagebox, n, self.no_dialog) for n in ("showinfo", "showerror", "askyesno"))):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        app.var_review.set(False)

    def no_dialog(self, *a, **k):
        raise AssertionError(f"Fenster wartet auf einen Klick: {a}")

    def answer(self, prompt, *rest):
        self.app.q.put(("ai_chunk", "erster Teil "))
        self.asked.set()
        self.go.wait(20)
        self.app.q.put(("ai_chunk", "zweiter Teil"))
        return CAUSE

    def wait(self, until):
        """Echte Ereignisschleife statt update(): Der Hintergrund spricht mit der Oberfläche."""
        end = time.time() + 20

        def poll():
            if until() or time.time() > end:
                self.app.quit()
            else:
                self.app.after(10, poll)
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(until(), "nicht fertig geworden")

    def case(self, text):
        self.app.new_case()
        self.app.txt_desc.insert("1.0", text)
        self.app.save_case()
        return self.app.case_id()

    def saved(self, cid):
        return json.loads((self.app.CASES / f"{cid}.json").read_text(encoding="utf-8"))

    def files(self):
        return sorted(f.stem for f in self.app.CASES.glob("*.json"))

    def desc(self):
        return self.app.txt_desc.get("1.0", "end").strip()

    # ---------- Laden ----------
    def test_load_keeps_the_open_case_and_takes_the_chosen_one(self):
        ids = [self.case(f"Fall {n}") for n in range(3)]
        app = self.app
        app.txt_desc.insert("end", " und mehr")
        app.report_page.txt["problem"].insert("1.0", "fertiger Bericht")
        app.cmb_cases.current([f.stem for f in app._case_files].index(ids[0]))      # Speichern schiebt den offenen nach oben
        app.load_case()
        self.assertEqual((app.case_id(), self.desc()), (ids[0], "Fall 0"))
        got = self.saved(ids[2])
        self.assertEqual((got["desc"], got["bugreport"]["txt"]["problem"]), ("Fall 2 und mehr", "fertiger Bericht"))
        self.assertEqual(self.saved(ids[1])["desc"], "Fall 1")

    def test_load_the_same_case_loses_nothing(self):
        cid, app = self.case("Fall"), self.app
        app.report_page.txt["cause"].insert("1.0", "getippte Ursache")
        app.cmb_cases.current([f.stem for f in app._case_files].index(cid))
        app.load_case()
        self.assertEqual((app.case_id(), app.report_page.txt["cause"].get("1.0", "end").strip()), (cid, "getippte Ursache"))

    # ---------- Antworten ----------
    def start(self, engine="ollama"):
        a, app = self.case("Fall A foo_bar_x falsch"), self.app
        app._bug_ctx_text = f"{precheck.HEAD}\n## Skript\ncommon/a.txt"
        app.analyse_bug(engine)
        self.wait(self.asked.is_set)
        return a

    def test_analysis_goes_to_its_case(self):
        a, app = self.start("claude"), self.app
        app.new_case()
        app.txt_desc.insert("1.0", "Fall B, noch nicht gespeichert")
        app.txt_desc.mark_set("insert", "1.4")
        app.report_page.vars["title"].set("Titel B")
        b = app.case_id(create=False)
        self.assertEqual(b, "")
        self.go.set()
        self.wait(lambda: not app._busy)
        got = self.saved(a)
        self.assertEqual((got["desc"], got["analysis"], got["result"], got["ai"]), ("Fall A foo_bar_x falsch", CAUSE, "Claude", "erster Teil zweiter Teil"))
        self.assertIn("English text", got["report_en"])
        self.assertEqual((self.desc(), app.txt_desc.index("insert"), app.report_page.vars["title"].get(), app.txt_bug_ai.get("1.0", "end").strip(), app._last_bug_analysis,
                          app._result), ("Fall B, noch nicht gespeichert", "1.4", "Titel B", "", "", ""))
        self.assertIn("Fall A", app.var_info.get())
        app.keep_case()
        self.assertEqual((self.saved(app.case_id())["analysis"], self.saved(app.case_id())["verdict"]), ("", ""))

    def test_going_back_shows_the_answer_so_far(self):
        a, app = self.start(), self.app
        self.wait(lambda: app._ai_text)                      # die Oberfläche holt sich die Antwort alle 0,1 Sekunden ab
        self.case("Fall B")
        app._load_case(app.CASES / f"{a}.json")
        self.assertEqual(app.txt_bug_ai.get("1.0", "end").strip(), "erster Teil")
        self.go.set()
        self.wait(lambda: not app._busy)
        self.assertEqual((app.case_id(), app._last_bug_analysis, self.saved(a)["ai"]), (a, CAUSE, "erster Teil zweiter Teil"))

    def test_answer_for_archived_and_deleted_case(self):
        for how in ("archiv", "weg"):
            with self.subTest(how):
                self.go.clear(), self.asked.clear()
                a, app = self.start(), self.app
                f = app.CASES / f"{a}.json"
                b = self.case("Fall B")
                if how == "archiv":
                    app.to_archive([f])
                else:
                    f.unlink()
                self.go.set()
                self.wait(lambda: not app._busy)
                self.assertFalse(f.exists())
                self.assertEqual((app.case_id(), self.desc()), (b, "Fall B"))
                if how == "archiv":
                    self.assertEqual(json.loads((app.CASES / "_archiv" / f.name).read_text(encoding="utf-8"))["analysis"], CAUSE)

    # ---------- neben der übrigen Arbeit ----------
    TALK = "### Erklärung\nStimmt so.\n### Antwort (English)\nConfirmed."

    def reported(self, text, question=""):
        """Gemeldeter Fall, auf Wunsch mit einer Nachricht vom Entwickler, die Claude gerade prüft."""
        cid, app = self.case(text), self.app
        app._bug_ctx_text = "x"
        app.report_page.set_status("gemeldet")
        app.save_case()
        if question:
            w = app.dev_talk()
            app._set_text(w.boxes["q"], question)
            w.ask()
            self.wait(self.asked.is_set)
            self.assertTrue(app._busy and not app.locked)
        return cid

    def talk(self, cid):
        return self.saved(cid)["dialog"]

    def open(self, cid):
        page = self.app.cases_page
        page.fill()
        page.tree.selection_set(cid)
        page.open_case()
        self.assertEqual(self.app.case_id(create=False), cid)

    def test_the_next_answer_while_claude_checks(self):
        app = self.app
        b = self.reported("Fall B")
        self.answer_with(self.TALK)
        a = self.reported("Fall A", "Why is that?")
        self.assertIn("weiterarbeiten", app._devtalk.lbl.cget("text"))
        self.open(b)
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "Which year?")
        w.keep()
        w.set_status("bestätigt")
        app.txt_desc.insert("end-1c", ", ergänzt")
        w.ask()                                                                 # immer nur eine Anfrage, mit Grund
        self.assertIn("Fall A", w.lbl.cget("text"))
        app._set_text(w.boxes["answer"], "Gerade getippt")
        self.go.set()
        self.wait(lambda: not app._busy)
        self.assertEqual((app.case_id(), self.desc(), app.report_page.status, w.typed()["answer"]), (b, "Fall B, ergänzt", "bestätigt", "Gerade getippt"))
        w.close()
        app.save_case()
        (x,), (y,) = self.talk(a), self.talk(b)
        self.assertEqual((x["q"], x["explain"], x["answer"]), ("Why is that?", "Stimmt so.", "Confirmed."))
        self.assertEqual((y["q"], y["explain"], y["answer"]), ("Which year?", "", "Gerade getippt"))
        self.assertEqual([(self.saved(c)["desc"], self.saved(c)["status"]) for c in (a, b)], [("Fall A", "gemeldet"), ("Fall B, ergänzt", "bestätigt")])
        self.assertIn("Fall A", app.var_info.get())
        self.assertIsNone(app._beside)

    def answer_with(self, text):
        def answer(prompt, *rest):
            self.asked.set()
            self.go.wait(20)
            return text
        p = mock.patch.object(self.app, "_run_claude", answer)
        p.start()
        self.addCleanup(p.stop)

    def test_the_button_leads_back_and_a_new_window_keeps_the_answer(self):
        app = self.app
        b = self.reported("Fall B")
        self.answer_with(self.TALK)
        a = self.reported("Fall A", "Why?")
        self.open(b)
        app.dev_talk()                                                          # das Fenster zu Fall A ist damit zu
        self.assertTrue(app.btn_side.winfo_manager())
        app.btn_side.invoke()
        w = app._devtalk
        self.assertEqual((app.case_id(), w.case, app.btn_cancel.cget("text")), (a, a, "⏹ Abbrechen"))
        self.go.set()
        self.wait(lambda: not app._busy)
        self.wait(lambda: w.items[0]["answer"])
        w.close()                                                               # speichert, was es kennt
        self.assertEqual(self.talk(a)[0]["answer"], "Confirmed.")
        self.assertFalse(app.btn_side.winfo_manager())

    def test_the_answer_is_not_lost_with_the_case(self):
        app = self.app
        for how, said in (("archiv", "Archiv"), ("weg", "Debug-Ordner")):
            with self.subTest(how):
                self.go.clear(), self.asked.clear()
                b = self.reported("Fall B")
                self.answer_with(self.TALK)
                a = self.reported("Fall A", "Why?")
                app._devtalk.close()
                self.open(b)
                f = app.CASES / f"{a}.json"
                app.to_archive([f]) if how == "archiv" else f.unlink()
                self.go.set()
                self.wait(lambda: not app._busy)
                self.assertEqual((app.case_id(), app._beside, f.exists()), (b, None, False))
                self.assertIn(said, app.var_info.get())
                if how == "archiv":
                    self.assertEqual(json.loads((app.CASES / "_archiv" / f.name).read_text(encoding="utf-8"))["dialog"][0]["answer"], "Confirmed.")
                else:
                    self.assertTrue([p for p in app.journal.case_dir(a).glob("*antwort_ohne_fall.txt") if "Confirmed." in p.read_text(encoding="utf-8")])

    def test_cancel_and_failure_free_the_tool(self):
        app = self.app
        self.answer_with(self.TALK)
        self.reported("Fall A", "Why?")
        app.cancel()
        self.assertEqual((app._busy, app._beside, "MIDAS" in app.var_info.get()), (False, None, False))
        self.go.set()
        self.asked.clear()

        def broken(*a):
            self.asked.set()
            raise RuntimeError("kaputt")
        with mock.patch.object(app, "_run_claude", broken), mock.patch.object(gui.messagebox, "showerror") as shown:
            w = app._devtalk
            w.ask()
            self.wait(lambda: not app._busy)
        self.assertTrue(shown.called)
        self.assertIsNone(app._beside)

    def test_the_analysis_by_claude_too(self):
        app = self.app
        b = self.case("Fall B")
        a = self.start("claude")
        self.assertFalse(app.locked)
        self.open(b)
        app.txt_desc.insert("end-1c", " mehr")
        app.analyse_bug("claude")
        self.assertIn("Fall A", app.var_info.get())
        self.go.set()
        self.wait(lambda: not app._busy)
        self.assertEqual((app.case_id(), self.desc(), app._last_bug_analysis, self.saved(a)["analysis"]), (b, "Fall B mehr", "", CAUSE))

    def test_search_goes_to_its_case(self):
        a, app = self.case("foo_bar_x ist falsch"), self.app
        app.start_bug_search()
        app.new_case()
        app.txt_desc.insert("1.0", "Fall B")
        self.wait(lambda: not app._busy)
        self.assertIn("foo_bar_x", self.saved(a)["ctx"])
        self.assertEqual((self.desc(), app._bug_ctx_text, app.bug_hits), ("Fall B", "", []))

    def test_a_new_question_is_not_wiped(self):
        a, app = self.case("Fall A"), self.app
        app._bug_ctx_text = "x"
        app.txt_ask.insert("1.0", "Frage 1")
        app.ask_claude()
        self.wait(self.asked.is_set)
        app._set_text(app.txt_ask, "Frage 2")
        self.go.set()
        self.wait(lambda: not app._busy)
        self.assertEqual((app.txt_ask.get("1.0", "end").strip(), self.saved(a)["analysis"]), ("Frage 2", CAUSE))

    # ---------- Übersetzung ----------
    def translate(self, out, during):
        app, asked = self.app, threading.Event()

        class Reply:
            __enter__ = lambda s: s
            __exit__ = lambda s, *a: None
            read = lambda s: json.dumps({"message": {"content": json.dumps(out)}}).encode()

        def urlopen(*a, **k):
            asked.set()
            self.go.wait(20)
            return Reply()
        with mock.patch.object(english.urllib.request, "urlopen", urlopen):
            app.report_page.translate()
            self.wait(asked.is_set)
            during()
            self.go.set()
            self.wait(lambda: str(app.report_page.btn_tr.cget("state")) == "normal")

    def test_translation_goes_to_its_case(self):
        a, app = self.case("Fall A"), self.app
        app.report_page._set(app.report_page.txt["problem"], "Der Name fehlt")

        def during():
            self.case("Fall B")
            app.report_page._set(app.report_page.txt["problem"], "Problem von B")
        self.translate({"problem": "The name is missing"}, during)
        self.assertEqual(self.saved(a)["bugreport"]["txt"]["problem"], "The name is missing")
        self.assertEqual(app.report_page.txt["problem"].get("1.0", "end").strip(), "Problem von B")
        self.assertEqual(str(app.report_page.btn_undo_tr.cget("state")), "disabled")            # sonst käme das Deutsche von A nach B
        app.open_case_file(app.CASES / f"{a}.json")
        app.report_page.undo_translation()
        self.assertEqual(app.report_page.txt["problem"].get("1.0", "end").strip(), "Der Name fehlt")

    def test_translation_leaves_what_was_changed_meanwhile(self):
        a, app = self.case("Fall A"), self.app
        app.report_page._set(app.report_page.txt["problem"], "Der Name fehlt")
        app.report_page._set(app.report_page.txt["cause"], "Die Ursache ist klar")
        self.translate({"problem": "The name is missing", "cause": "The cause is clear"},
                       lambda: app.report_page.txt["cause"].insert("end", ", und zwar so"))
        txt = self.saved(a)["bugreport"]["txt"]                                                  # von selbst gespeichert
        self.assertEqual((txt["problem"], txt["cause"]), ("The name is missing", "Die Ursache ist klar, und zwar so"))

    # ---------- has_content ----------
    def test_every_field_counts(self):
        app, r = self.app, self.app.report_page
        fields = [("Feld " + k, lambda k=k: r.vars[k].set("multi" if k == "game_mode" else "eigener Wert")) for k in r.vars]
        fields += [("Text " + k, lambda k=k: r.txt[k].insert("1.0", "x")) for k in r.txt]
        fields += [("Auftrag", lambda: app.var_task.set("prüfe das")), ("Suchbegriffe", lambda: app.var_terms.set("eigene"))]
        for name, fill in fields:
            with self.subTest(name):
                app.new_case(keep=False)
                self.assertFalse(app.has_content())
                fill()
                self.assertTrue(app.has_content())
                before = len(self.files())
                app.new_case()
                self.assertEqual(len(self.files()), before + 1)

    def test_prefilled_does_not_count(self):
        app, r = self.app, self.app.report_page
        r.vars["map"].set("1400+ Map")
        r.vars["empire"].set("Reich")
        app.new_case()
        r.fill_auto()
        self.assertEqual(r.vars["map"].get(), "1400+ Map")                                       # bleibt für den nächsten Bericht stehen
        self.assertTrue(r.vars["mod_version"].get() and r.vars["system"].get())
        n = len(self.files())
        self.assertFalse(app.has_content())
        app.autosave.look(), app.autosave.look()
        app.new_case()
        self.assertEqual(len(self.files()), n)

    # ---------- von selbst speichern ----------
    def test_saves_shortly_after_typing(self):
        app = self.app
        app.txt_desc.insert("1.0", "getippt")
        app.autosave.look()
        self.assertEqual(self.files(), [])                                                       # tippt vielleicht noch
        app.autosave.look()
        self.assertEqual(self.saved(app.case_id())["desc"], "getippt")
        app.report_page.txt["fix"].insert("1.0", "Lösung")
        app.autosave.look(), app.autosave.look()
        self.assertEqual(self.saved(app.case_id())["bugreport"]["txt"]["fix"], "Lösung")
        app.txt_desc.delete("1.0", "end"), app.report_page.txt["fix"].delete("1.0", "end")       # auch Löschen ist eine Eingabe
        app.autosave.look(), app.autosave.look()
        self.assertEqual(self.saved(app.case_id())["desc"], "")

    def test_runs_by_itself(self):
        self.app.txt_desc.insert("1.0", "getippt")
        self.wait(self.files)

    def test_looking_at_a_case_does_not_save_it(self):
        a, app = self.case("Fall A"), self.app
        self.case("Fall B")
        app._load_case(app.CASES / f"{a}.json")
        stamp = (app.CASES / f"{a}.json").stat().st_mtime_ns
        app.report_page.fill_auto()
        app.autosave.look(), app.autosave.look()
        self.assertEqual((app.CASES / f"{a}.json").stat().st_mtime_ns, stamp)

    def test_clear_button_does_not_save_the_empty_report(self):
        a, app = self.case("Fall A"), self.app
        app.report_page.txt["problem"].insert("1.0", "gerade getippt")
        app.report_page.clear_clicked()
        app.autosave.look(), app.autosave.look()
        self.assertEqual(self.saved(a)["bugreport"]["txt"]["problem"], "gerade getippt")

    def test_beginner_typing_is_saved(self):
        app = self.app
        app.set_mode("anfaenger")
        app.beginner.txt.insert("1.0", "Window is empty")
        app.autosave.look(), app.autosave.look()
        self.assertEqual(self.saved(app.case_id())["desc"], "Window is empty")
        self.assertEqual(app.beginner.txt.get("1.0", "end").strip(), "Window is empty")

    def test_transfer_from_search_is_saved(self):
        a, app = self.case("Fall A"), self.app
        app._engines = ([], False)
        with mock.patch.object(app.report_page, "add_newest_save"):
            app.report_page.from_bugsearch()
        self.assertEqual(self.saved(a)["bugreport"]["txt"]["problem"], "Fall A")

    def test_undo_does_not_fetch_the_other_case(self):
        a, app = self.case("Fall A"), self.app
        self.case("Fall B")
        app._load_case(app.CASES / f"{a}.json")
        with self.assertRaises(gui.tk.TclError):
            app.txt_desc.edit_undo()


if __name__ == "__main__":
    unittest.main()

"""Große Fälle in mehreren Schritten (stages.py). Start: python -m unittest discover tests"""
import json
import re
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import batch  # noqa: E402
import bugsearch  # noqa: E402
import chain  # noqa: E402
import gui  # noqa: E402
import precheck  # noqa: E402
import scanner  # noqa: E402
import stages  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_precheck import loc, write  # noqa: E402

GOOD = "### Ursache\nGrund {0}, events/x.txt Zeile 1\n### Lösung\nFix {0}\n### Textänderungen\nDE KEY_{0}: \"neu {0}\"\n### Dateien\nDATEI: events/x.txt\n"
GAP = "### Belege fehlen\n- Es fehlt: alles"


class Parts(unittest.TestCase):
    def test_points(self):
        for desc, task, want in (("", "Bitte prüfen:\n1. Knopf\n2) Fragezeichen\n   im Titel\n(3) Texte", ["Knopf", "Fragezeichen im Titel", "Texte"]), ("", "Warum ist das so? Wo fehlt es? Prüfe auch die Farben dort.", ["Warum ist das so?", "Wo fehlt es?", "Prüfe auch die Farben dort."]),
                                 ("STH_x.1\n- Knopf zu breit\n- Text fehlt\n\n— Aus Screenshot gelesen —\nTEXT: - a\n- b", "", ["Knopf zu breit", "Text fehlt"]), ("Auftrag: 1. nur das\nText", "", []), ("", "Prüfe die Datei\nund sag Bescheid dazu", []),
                                 ("", "Der erste Punkt hier\nDer zweite Punkt hier\nDer dritte Punkt hier", ["Der erste Punkt hier", "Der zweite Punkt hier", "Der dritte Punkt hier"]), ("ein Fehler", "eine Frage?", [])):
            self.assertEqual(stages.points(desc, task), want, (desc, task))
        many = stages.points("", "\n".join(f"{n}. Punkt {n}" for n in range(1, 20)))
        self.assertEqual((len(many), "Punkt 19" in many[-1]), (stages.MOST, True))            # nichts fällt weg

    def test_what_is_done_stays(self):
        old = {"about": ["d", "1. a\n2. b"], "steps": [{"text": "a", "answer": "x", "state": stages.DONE}, {"text": "b", "answer": "", "state": ""}]}
        self.assertIs(stages.fresh("d", "1. a\n2. b", old), old)
        self.assertEqual(stages.next_step(old), 1)
        new = stages.fresh("d", "1. c\n2. a", old)
        self.assertEqual([s["answer"] for s in new["steps"]], ["", "x"])
        self.assertEqual([s["answer"] for s in stages.fresh("d", "1. a\n2. b", old | {"done": True})["steps"]], ["", ""])

    def test_joining_keeps_everything(self):
        steps = [{"text": "eins", "answer": GOOD.format(1), "state": stages.DONE}, {"text": "zwei", "answer": GAP, "state": stages.UNCLEAR}, {"text": "drei", "answer": GOOD.format(3), "state": stages.DONE}]
        asked = []
        got = stages.join("d", steps, lambda p: asked.append(p) or "### Ursache\nZusammen, events/x.txt Zeile 1\n### Lösung\nAlles\n### Textänderungen\nerfunden\n### Kurzfassung (English)\nShort\n### Discord (English)\nPost")
        self.assertIn("Punkt 2: zwei\nunklar geblieben", asked[0])
        part = stages.sections(got)
        self.assertEqual(part["Ursache"], "Zusammen, events/x.txt Zeile 1\n\n**Unklar geblieben:**\n- Punkt 2: zwei")
        self.assertEqual((part["Textänderungen"], part["Dateien"]), ('DE KEY_1: "neu 1"\nDE KEY_3: "neu 3"', "DATEI: events/x.txt"))
        self.assertEqual(bugsearch.parse_suggestions(got)[0], [("german", "KEY_1", "neu 1"), ("german", "KEY_3", "neu 3")])
        self.assertEqual((gui.split_answer(got)[1], bugsearch.missing_evidence(got)), ("Post", ""))
        plain = stages.join("d", steps, lambda p: "weiß nicht")                               # unbrauchbar zusammengefasst
        self.assertIn("Punkt 1: eins**\nGrund 1", plain)
        self.assertIn("Punkt 3: drei**\nFix 3", plain)
        self.assertIn("Es fehlt", bugsearch.missing_evidence(stages.join("d", steps[1:2], None)))

    def test_step_prompt(self):
        full, part = (bugsearch.build_bug_prompt("Text fehlt", "CTX", False, task="t", look=True, part=p) for p in (False, True))
        self.assertIn("### Discord (English)", full)
        self.assertNotIn("Discord-Bugforum", part)
        self.assertTrue(part.rstrip().endswith("sonst: keine)"))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        mod = Path(app.CASES).parent / "m"
        write(mod, "common/a.txt", "foo_bar_x = {\n\ta = 1\n}")
        write(mod, "events/x.txt", "country_event = {\n\tid = STH_x.1\n\ttitle = STH_x.1.t\n\tdesc = STH_x.1.d\n}")
        loc(mod, "x", "english", **{"STH_x.1.t": "Button label", "STH_x.1.d": "Question mark"})
        loc(mod, "x", "german", **{"STH_x.1.t": "Knopfbeschriftung", "STH_x.1.d": "Fragezeichen"})
        app.var_mod.set(str(mod))
        app.index = app.search = None
        app._engines, app._abilities = (["m"], True), {}
        app.cmb_model.set("m")
        app.var_review.set(False)
        self.asked, self.stop = [], 99
        for target, name, value in ((app, "_run_ollama", self.ollama), (app, "_run_claude", mock.Mock(side_effect=AssertionError)), (app, "_ollama_unload", lambda *a: None), (gui, "stellaris_running", lambda: False),
                                    (gui.messagebox, "showerror", lambda *a, **k: None)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        app.txt_desc.insert("1.0", "STH_x.1 sieht falsch aus, der Text fehlt")
        app.var_task.set("1. Knopfbeschriftung zu breit\n2. Fragezeichen im Text\n3. Farbe fehlt")
        app.start_bug_search()
        self.wait(lambda: not app._busy)

    def ollama(self, prompt, *a):
        if prompt.startswith(stages.MARK):
            self.asked.append("Summe")
            return "### Ursache\nBeides, events/x.txt Zeile 1\n### Lösung\nx\n### Discord (English)\nPost"
        if not (m := re.search(r"Schritt (\d+) von", prompt)):
            self.asked.append("klein")
            return GOOD.format(0)
        n = int(m[1])
        self.asked.append(n)
        self.prompt = prompt
        if len(self.asked) >= self.stop:
            raise RuntimeError("Strom weg")
        return GAP if n == 2 else GOOD.format(n)

    def wait(self, until):
        end = time.time() + 30

        def poll():
            self.app.after(10, poll) if not until() and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(until())
        self.app.update()

    def window(self):
        self.app.analyse_bug("ollama")
        return next(w for w in reversed(self.app.winfo_children()) if isinstance(w, stages.Window))

    def saved(self):
        return json.loads((self.app.CASES / f"{self.app.case_id()}.json").read_text(encoding="utf-8"))

    def test_all_steps_and_the_summary(self):
        app, w = self.app, self.window()
        self.assertEqual((self.asked, len(w.rows)), ([], 3))                                  # erst ansehen
        w.rows[2][0].set(False)
        w.count()
        self.assertIn("2 Schritte", w.btn.cget("text"))
        w.start()
        self.wait(lambda: not app._busy)
        self.assertEqual(self.asked, [1, 2, "Summe"])
        self.assertIn("Fragezeichen", self.prompt)
        self.assertNotIn("Knopfbeschriftung\"", self.prompt)                                  # der Text des anderen Punkts bleibt weg
        self.assertIn("1 weitere Texte passen nicht", self.prompt)
        self.assertIn("Unklar geblieben:**\n- Punkt 2: Fragezeichen", app._last_bug_analysis)
        self.assertIn('DE KEY_1: "neu 1"', app._last_bug_analysis)
        d = self.saved()
        self.assertEqual(([s["state"] for s in d["stages"]["steps"]], d["stages"]["done"]), (["fertig", "unklar"], True))
        self.assertFalse(app.txt_bug_en.get("1.0", "end").strip() == "")

    def test_goes_on_after_a_crash_and_a_restart(self):
        app, w = self.app, self.window()
        self.stop = 3
        w.rows[2][1].set("Farbe geändert")
        w.start()
        self.wait(lambda: not app._busy)
        f = app.CASES / f"{app.case_id()}.json"
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual([bool(s["answer"]) for s in d["stages"]["steps"]], [True, True, False])
        app.new_case()
        self.assertEqual(app._stages, {})
        app._load_case(f)
        app.search = app.index = None                        # wie nach einem Neustart
        self.asked, self.stop = [], 99
        w = self.window()
        self.assertIn("Weiter bei Schritt 3 von 3", w.btn.cget("text"))
        self.assertEqual(w.rows[2][1].get(), "Farbe geändert")
        w.start()
        self.wait(lambda: not app._busy)
        self.assertEqual(self.asked, [3, "Summe"])
        self.assertIn("Grund 1", app.txt_bug_ai.get("1.0", "end"))                            # die früheren Ergebnisse stehen wieder da

    def test_changed_restart_and_all_at_once(self):
        app, w = self.app, self.window()
        self.stop = 2
        w.start()
        self.wait(lambda: not app._busy)
        w = self.window()
        w.rows[0][1].set("anders gefragt")
        self.assertEqual([bool(s["answer"]) for s in w.chosen()], [False] * 3)
        w.rows[0][1].set("Knopfbeschriftung zu breit")
        self.assertIn("Weiter bei Schritt 2", w.btn.cget("text"))
        w.restart()
        self.assertIn("3 Schritte analysieren", w.btn.cget("text"))
        with mock.patch.object(app, "run_ai") as run:
            w.leave(None)
        self.assertNotIn("Schritt 1 von", run.call_args[0][1])
        self.assertIn("### Discord (English)", run.call_args[0][1])

    def test_result_goes_to_its_case(self):
        app = self.app
        self.window().start()
        first = app.case_id()
        app.new_case()
        app.txt_desc.insert("1.0", "anderer Fall")
        self.wait(lambda: not app._busy)
        self.assertEqual((app._stages, app.txt_desc.get("1.0", "end").strip()), ({}, "anderer Fall"))
        d = json.loads((app.CASES / f"{first}.json").read_text(encoding="utf-8"))
        self.assertTrue(d["stages"]["done"] and "Beides" in d["analysis"])

    def series(self, start=lambda w: w.start()):
        """Reihe über „Meldungen“ starten. Ergebnis: Rückfrage davor oder None."""
        app = self.app
        app.save_case()
        first = app.case_id()
        app.new_case()
        app.txt_desc.insert("1.0", "STH_x.1 zeigt den falschen Text")                        # ein kleiner Fall
        app.save_case()
        self.ids = [first, app.case_id()]
        app.new_case()
        page = app.cases_page
        page.fill()
        page.cmb_review.current(0)
        page.tree.selection_set(self.ids)
        page.analyse("ollama")
        w = next((w for w in app.winfo_children() if isinstance(w, batch.Ask)), None)
        if w:
            self.shown = " ".join(str(x.cget("text")) for x in w.winfo_children()[0].winfo_children() if x.winfo_class() == "TLabel")
            start(w)
        self.win = app.batch
        self.wait(lambda: app.batch is None)
        return w

    def stored(self, i):
        return json.loads((self.app.CASES / f"{self.ids[i]}.json").read_text(encoding="utf-8"))

    def test_series_goes_point_by_point(self):
        with mock.patch.object(stages, "Window", side_effect=AssertionError("keine Rückfrage in der Reihe")):
            self.assertIsNotNone(self.series())
        self.assertIn("1 Entwurf hat mehrere Punkte: zusammen 3 Schritte", self.shown)
        self.assertEqual(self.asked, [1, 2, 3, "Summe", "klein"])
        self.assertTrue(self.stored(0)["stages"]["done"])
        self.assertNotIn("stages", self.stored(1))

    def test_series_without_points_when_switched_off(self):
        self.series(lambda w: (w.var.set(False), w.start()))
        self.assertEqual(self.asked, ["klein", "klein"])
        self.assertFalse(self.app.cfg["batch_steps"])

    def test_series_stops_after_a_step_and_goes_on_there(self):
        app, ollama = self.app, self.ollama

        def halt(p, *a):
            got = ollama(p, *a)
            if self.asked[-1] == 2:
                app.batch.stop = True
            return got
        with mock.patch.object(app, "_run_ollama", halt):
            self.series()
        self.assertEqual(self.asked, [1, 2])
        self.assertIn("angehalten bei Schritt 3 von 3", self.win.list.set(self.ids[0], "result"))
        self.assertEqual([bool(s["answer"]) for s in self.stored(0)["stages"]["steps"]], [True, True, False])
        self.asked = []
        app.refresh_cases()
        c = app.known.read(app.CASES / f"{self.ids[0]}.json")
        self.assertEqual(batch.steps_of(c), 1)
        batch.Batch(app, [c], [], "ollama")
        self.wait(lambda: app.batch is None)
        self.assertEqual(self.asked, [3, "Summe"])

    def test_small_cases_and_claude_as_before(self):
        app = self.app
        with mock.patch.object(app, "run_ai") as run, mock.patch.object(app, "may_ask", lambda *a: True), mock.patch.object(app, "engine_ready", lambda e: True):
            app.analyse_bug("claude")
            app.var_task.set("nur eine Frage?")
            app.analyse_bug("ollama")
        self.assertEqual(run.call_count, 2)
        self.assertFalse(any(isinstance(w, stages.Window) for w in app.winfo_children()))


if __name__ == "__main__":
    unittest.main()

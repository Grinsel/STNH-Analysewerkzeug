"""Zusammenfassung eines ganzen Falls (digest.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import costs  # noqa: E402
import digest  # noqa: E402
import gui  # noqa: E402
import suggest  # noqa: E402
from appcase import AppCase  # noqa: E402

ANSWER = """## TITLE
Wrong trait key.
## PROBLEM
The trait is missing.
## CAUSE
common/a.txt line 7
## FIX
```
# comment
add_trait = x
```
## AREA
events/code
## CERTAINTY
cause: proven
fix: proven
## LEFT OUT
- erste Ursache, später widerlegt"""


class Text(unittest.TestCase):
    def test_sections(self):
        got = digest.sections(ANSWER, digest.ToReport.NAMES)
        self.assertEqual((got["TITLE"], got["FIX"], got["AREA"]), ("Wrong trait key.", "```\n# comment\nadd_trait = x\n```", "events/code"))
        loose = digest.sections("**TITLE**\nA\n## CAUSE: line 3\n## FIX\nNone.\n", digest.ToReport.NAMES)
        self.assertEqual((loose["TITLE"], loose["CAUSE"], loose["FIX"], loose["PROBLEM"]), ("A", "line 3", "", ""))
        self.assertEqual(digest.sections("## LEFT OUT\nalt\n## BESCHREIBUNG DES TESTERS\nabgeschrieben", ("LEFT OUT",)), {"LEFT OUT": "alt"})
        self.assertFalse(any(digest.sections("Hallo, gern!", digest.ToReport.NAMES).values()))

    def test_rounds_in_order_last_answer_of_each(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            for name, text in (("02_R1_endergebnis.txt", "alt"), ("03_R1_analyse_prompt.txt", "Prompt"), ("10_R1_endergebnis.txt", "eins"), ("12_R2_endergebnis.txt", "zwei"), ("13_R2_antwort.txt", "andere")):
                (d / name).write_text(text, encoding="utf-8")
            (d / "runden.json").write_text(json.dumps([{"nr": 1, "art": "Analyse", "text": "", "tests": ["✗ geht nicht: a.txt"]}, {"nr": 2, "art": "Rückfrage", "text": "Warum?", "ergebnis": "Claude"}]), encoding="utf-8")
            got = digest.history(d, "egal")
            self.assertEqual([(r["kind"], r["answer"], r["text"]) for r in got], [("Analyse", "eins", ""), ("Rückfrage", "zwei", "Warum?")])
            text, cut = digest.told(got, 9999)
            self.assertLess(text.index("eins"), text.index("Test im Spiel: ✗"))
            self.assertLess(text.index("Test im Spiel: ✗"), text.index("Warum?"))
            self.assertEqual(cut, [])
        self.assertEqual(digest.history(None, " gezeigt ")[0]["answer"], "gezeigt")          # Protokoll aufgeräumt

    def test_overtaken_causes_never_reach_the_ai(self):
        r = lambda n, a: {"nr": n, "kind": "x", "text": "", "result": "", "tests": [], "answer": a}
        got, notes = digest.overtaken([r(1, "Einleitung\n### Ursache\nalt\n### Lösung\nalt"), r(2, "Nur eine Antwort"), r(3, "### Ursache\nneu"), r(4, "Ja, genau.")])
        self.assertEqual([x["answer"].split("\n")[0] for x in got], ["Einleitung", "Nur eine Antwort", "### Ursache", "Ja, genau."])
        self.assertNotIn("alt", got[0]["answer"])
        self.assertEqual(len(notes), 1)
        self.assertEqual(digest.overtaken([r(1, "### Ursache\na")])[1], [])

    def test_the_oldest_is_cut_first(self):
        rounds = [{"nr": n, "kind": "Analyse", "text": "", "result": "", "tests": [], "answer": c * 900} for n, c in ((1, "a"), (2, "b"))]
        text, cut = digest.told(rounds, 1000)
        self.assertEqual((text.count("b"), text.count("a" * 50), len(cut)), (900, 0, 1))
        self.assertIn("Runde 1", cut[0])


IDEA = "## TITLE\nCheaper crew\n## NOW\nCosts 10.\n## SUGGESTION\nCosts 5.\n## WHY\nToo dear.\n## LEFT OUT\nnichts"


class Window(AppCase):
    kind = "to_report"

    def setUp(self):
        super().setUp()
        app = self.app
        app._engines, app._abilities = (["m"], True), {}
        app.cmb_model.set("m")
        self.asked, self.says = [], ANSWER
        for target, name, value in ((app, "_run_ollama", lambda p, *a: self.asked.append(("lokal", p)) or self.says), (app, "_run_claude", lambda p, *a: self.asked.append(("claude", p)) or self.says),
                                    (app, "_ollama_unload", lambda *a: None), (gui, "find_claude", lambda: ["claude"]), (gui, "stellaris_running", lambda: False)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        app.txt_desc.insert("1.0", "Merkmal fehlt")
        case = app.case_id()
        for n, (kind, q, a) in enumerate((("Analyse", "", "### Ursache\nfalsche erste Ursache"), ("Rückfrage", "Stimmt das?", "Nein. Drück bei dir F5.\n### Ursache\nZeile 7"))):
            app.journal.start_round(case, kind, q)
            app.journal.log(case, "KI fertig", files={"endergebnis.txt": a})
        app.save_case()

    def run_it(self, engine):
        app, end = self.app, time.time() + 15
        w = self.win = getattr(digest, self.kind)(app)

        def poll():
            app.quit() if not app._busy or time.time() > end else app.after(10, poll)
        w.ask(engine)
        app.after(10, poll)
        app.mainloop()
        app.update()
        return w

    def field(self, key):
        return self.win.current()[key].strip()

    def test_whole_case_into_the_report(self):
        w = self.run_it("ollama")
        engine, prompt = self.asked[0]
        self.assertTrue(prompt.startswith(digest.MARK))
        self.assertNotIn("falsche erste Ursache", prompt)
        self.assertLess(prompt.index("Stimmt das?"), prompt.index("Zeile 7"))
        self.assertIn("events/code", prompt)
        self.assertIn("Steht nicht im Fall: add_trait", w.txt["left"].get("1.0", "end"))
        self.assertEqual({k for k, v in w.use.items() if v.get()}, {"title_en", "problem", "cause", "fix", "area"})
        self.assertIn("später widerlegt", w.txt["left"].get("1.0", "end"))
        self.assertEqual(self.app.report_page.vars["title"].get(), "")                       # nur Vorschau
        w.take()
        self.assertEqual((self.field("title_en"), self.field("cause"), self.field("area")), ("Wrong trait key", f"{digest.ASSUMED}\ncommon/a.txt line 7", "events/code (russ)"))
        self.assertTrue(self.field("fix").startswith(digest.ASSUMED))                       # nie im Spiel getestet, also nur vermutet
        stored = json.loads((self.app.CASES / f"{self.app.case_id()}.json").read_text(encoding="utf-8"))
        self.assertEqual(stored["bugreport"]["vars"]["title_en"], "Wrong trait key")
        self.assertEqual(self.app.txt_bug_ai.get("1.0", "end").strip(), "")

    def test_tested_fix_and_doubtful_cause(self):
        self.app.report_page.var_tested.set(True)
        self.app._verdict = "TEILWEISE"
        w = self.run_it("ollama")
        self.assertFalse(w.txt["fix"].get("1.0", "end").startswith(digest.ASSUMED))
        self.assertTrue(w.txt["cause"].get("1.0", "end").startswith(digest.ASSUMED))
        w.destroy()

    def test_typed_text_needs_consent(self):
        r = self.app.report_page
        r.txt["problem"].insert("1.0", "selbst geschrieben")
        w = self.run_it("ollama")
        self.assertFalse(w.use["problem"].get())
        self.assertIn("selbst geschrieben", w.lbl["problem"].cget("text"))
        r.vars["title_en"].set("inzwischen getippt")
        w.take()
        self.assertEqual((r.vars["title_en"].get(), w.winfo_exists(), w.use["title_en"].get()), ("inzwischen getippt", 1, False))
        w.take()
        self.assertEqual((r.vars["title_en"].get(), self.field("problem"), self.field("cause").splitlines()[-1]), ("inzwischen getippt", "selbst geschrieben", "common/a.txt line 7"))

    def test_goes_into_its_own_case(self):
        w = self.run_it("ollama")
        case = self.app.case_id()
        self.app.new_case()
        self.app.txt_desc.insert("1.0", "anderer Fall")
        w.take()
        self.assertEqual((self.app.report_page.vars["title"].get(), self.app.txt_desc.get("1.0", "end").strip()), ("", "anderer Fall"))
        self.assertEqual(json.loads((self.app.CASES / f"{case}.json").read_text(encoding="utf-8"))["bugreport"]["vars"]["title_en"], "Wrong trait key")

    def test_claude_only_after_yes(self):
        self.app.cfg["ask_costs"] = True
        with mock.patch.object(costs, "allowed", lambda *a, **k: False):
            self.run_it("claude").destroy()
        self.assertEqual(self.asked, [])
        with mock.patch.object(costs, "allowed", lambda *a, **k: True):
            w = self.run_it("claude")
        self.assertEqual([x for x, _ in self.asked], ["claude"])
        self.assertEqual(w.txt["cause"].get("1.0", "end").strip(), "common/a.txt line 7")
        w.destroy()

    def test_own_answer_is_no_round_and_bad_form_changes_nothing(self):
        self.says = "Gern! Hier mein Text."
        w = self.run_it("ollama")
        self.assertIn("nicht die verlangte Form", w.var_info.get())
        self.assertEqual(str(w.btn_take.cget("state")), "disabled")
        w.destroy()
        self.assertEqual([r["answer"][:4] for r in digest.history(self.app.journal.case_dir(self.app.case_id()))], ["### ", "Nein"])

    # ---------- Vorschlag ----------
    def made(self):
        self.app.update()
        self.app.update()
        return [suggest.read(f) for f in self.app.SUGGESTIONS.glob("*.json")]

    def test_no_bug_but_an_idea_stands_in_the_status_list(self):
        app, r = self.app, self.app.report_page
        r.set_status("gemeldet")
        self.assertIn("Kein Fehler, ein Vorschlag", r.cmb_status.cget("values")[-1])
        item, shown = object(), []
        with mock.patch("statuspush.idea", lambda *a: item), mock.patch("statuspush.Window", lambda *a, **k: shown.append(a[2])):
            for take in (False, True):
                r.cmb_status.current(len(digest.cs.STATUS))
                r.cmb_status.event_generate("<<ComboboxSelected>>")
                app.update()
                w = next(x for x in app.winfo_children() if isinstance(x, digest.ToSuggestion))
                self.assertEqual((r.status, r.cmb_status.get()), ("gemeldet", digest.cs.with_forum("gemeldet")))      # bis hierher ist nichts geändert
                if not take:
                    w.destroy()
                    app.update()
                    self.assertEqual((r.status, self.made(), shown), ("gemeldet", [], []))
                    continue
                w.plain()
                w.take()
            self.assertEqual((len(self.made()), r.status, shown), (1, "so gewollt", [[item]]))      # ein Zug: Vorschlag, Status, Vorschau fürs Berichte-Repo

    def test_a_draft_stays_a_draft(self):
        app = self.app
        with mock.patch("statuspush.Window") as shown, mock.patch("digest.messagebox.askyesno", return_value=False):
            w = digest.as_kind(app)
            w.plain()
            w.take()
            self.assertEqual((len(self.made()), app.report_page.status), (1, "Entwurf"))
        self.assertFalse(shown.called)

    def test_case_becomes_a_suggestion(self):
        app, self.kind, self.says = self.app, "to_suggestion", IDEA
        case, before = app.case_id(), app.txt_desc.get("1.0", "end")
        w = self.run_it("ollama")
        self.assertEqual(self.made(), [])
        w.take()
        s, = self.made()
        self.assertEqual((s.title, s.points[0].now, s.points[0].idea, s.points[0].why, s.case, s.mod_version, s.edition), ("Cheaper crew", "Costs 10.", "Costs 5.", "Too dear.", case, "aaaa1111", "beta"))
        self.assertEqual((app.case_id(), app.txt_desc.get("1.0", "end")), (case, before))
        stored = json.loads((app.CASES / f"{case}.json").read_text(encoding="utf-8"))
        self.assertTrue(suggest.find(app.SUGGESTIONS, stored["suggestion"]))
        self.assertIsNone(digest.to_suggestion(app))                                        # öffnet jetzt den vorhandenen
        self.assertEqual(app._suggestion.txt["idea"].get("1.0", "end").strip(), "Costs 5.")
        self.assertEqual(len(self.made()), 1)
        app.close_suggestion()
        app.new_case()
        self.assertEqual(app._to_suggestion, "")
        app._load_case(app.CASES / f"{case}.json")
        self.assertEqual(app._to_suggestion, stored["suggestion"])

    def test_without_ai(self):
        w = digest.to_suggestion(self.app)
        w.btn_plain.invoke()
        self.assertEqual({k: t.get("1.0", "end").strip() for k, t in w.txt.items()}, {"title": "Merkmal fehlt", "now": "Merkmal fehlt", "idea": "", "why": "Zeile 7", "left": ""})
        w.txt["now"].insert("end", "mehr")
        w.take()
        self.assertEqual((self.made()[0].points[0].now, self.asked), ("Merkmal fehltmehr", []))

    def test_closing_while_it_runs(self):
        app = self.app
        gate = []
        with mock.patch.object(app, "_run_ollama", lambda *a: [time.sleep(.02) for _ in iter(lambda: not gate, False)] and ANSWER):
            w = digest.to_report(app)
            w.ask("ollama")
            w.close()
            gate.append(1)
        app._on_ai_chunk("später Rest")
        self.assertFalse(app._busy)
        self.assertEqual(app.report_page.vars["title"].get(), "")


if __name__ == "__main__":
    unittest.main()

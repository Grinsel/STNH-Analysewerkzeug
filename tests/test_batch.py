"""Mehrere Entwürfe nacheinander (batch.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import batch  # noqa: E402
import cases  # noqa: E402
import costs  # noqa: E402
import gui  # noqa: E402
import refuse  # noqa: E402
from appcase import AppCase  # noqa: E402

CAUSE = "### Ursache\nZeile 1 in common/a.txt\n### Lösung\nx\n### Discord (English)\nx"


class Several(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app._engines, app._abilities = (["m"], True), {}
        for folder in self.mods.values():
            (Path(folder) / "common").mkdir()
            (Path(folder) / "common" / "a.txt").write_text("foo_bar_x = {\n\ta = 1\n}\n", encoding="utf-8")
        self.ids = []
        for n in range(3):
            app.new_case()
            app.txt_desc.insert("1.0", f"Fehler {n} bei foo_bar_x, der Name ist falsch")
            app.save_case()
            self.ids.append(app.case_id())
        app.new_case()
        self.asked, self.answers = [], lambda n: CAUSE
        for name, fn in (("_run_ollama", self.answer), ("_run_claude", self.answer), ("_ollama_gpu_share", lambda *a: None),
                         ("_ollama_unload", lambda *a: None)):
            p = mock.patch.object(app, name, fn)
            p.start()
            self.addCleanup(p.stop)
        for target, name, value in ((gui, "find_claude", lambda: ["claude"]), (gui, "stellaris_running", lambda: False), (gui.messagebox, "showerror", self.no_dialog),
                                    (gui.messagebox, "showinfo", self.no_dialog), (gui.casespage.messagebox, "askyesno", lambda *a, **k: self.yes(*a))):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.questions, self.agree = [], True

    def no_dialog(self, *a, **k):
        raise AssertionError(f"Fenster wartet auf einen Klick: {a}")

    def yes(self, *a):
        self.questions.append(a[1])
        return self.agree

    def answer(self, prompt, *rest):
        if "strenger, skeptischer Gutachter" in prompt:
            return "URTEIL: BESTÄTIGT"
        n = next(i for i in range(9) if f"Fehler {i} bei" in prompt)
        self.asked.append(n)
        got = self.answers(n)
        if isinstance(got, Exception):
            raise got
        return got

    def run_all(self, engine, during=lambda: None, ids=None):
        page = self.app.cases_page
        page.fill()
        page.tree.selection_set(ids or self.ids)
        page.analyse(engine)
        end = time.time() + 40

        def poll():
            during()
            if self.app.batch and time.time() < end:
                self.app.after(10, poll)
            else:
                self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()                                  # nicht update(): Der Hintergrund liest den Titel des Falls
        self.assertIsNone(self.app.batch, "nicht fertig geworden")
        self.app.update()

    def saved(self, i):
        return json.loads((self.app.CASES / f"{self.ids[i]}.json").read_text(encoding="utf-8"))

    def results(self):
        return [self.saved(i)["result"] for i in range(3)]

    def test_all_in_order_and_result_in_the_list(self):
        self.answers = lambda n: CAUSE if n != 1 else "### Belege fehlen\n- x"
        self.run_all("ollama")
        self.assertEqual((self.asked, self.results()), ([0, 1, 2], ["belegt", "Belege fehlen", "belegt"]))
        page = self.app.cases_page
        self.assertEqual(page.tree.set(self.ids[1], "result").strip(), "? Beweis fehlt noch")
        self.assertEqual(page.tree.selection(), (self.ids[1],))              # das Unklare ist für Claude markiert
        page.sort_by("result")
        self.assertEqual(page.tree.selection(), (self.ids[1],))
        self.assertEqual(page.tree.get_children()[2 if not page.tree.table.now[1] else 0], self.ids[1])
        self.assertEqual(self.questions, [])

    def test_open_case_and_typed_text_come_back(self):
        app = self.app
        app.txt_desc.insert("1.0", "Offener Fall, nie gespeichert")
        app.var_terms.set("eigene, Begriffe")
        app.txt_ask.insert("1.0", "halbe Frage")
        app.report_page.vars["title"].set("Mein Titel")
        app.report_page.txt["problem"].insert("1.0", "getipptes Problem")
        self.run_all("ollama")
        self.assertEqual((app.txt_desc.get("1.0", "end").strip(), app.var_terms.get(), app.txt_ask.get("1.0", "end").strip(), app.report_page.vars["title"].get(),
                          app.report_page.txt["problem"].get("1.0", "end").strip()),
                         ("Offener Fall, nie gespeichert", "eigene, Begriffe", "halbe Frage", "Mein Titel", "getipptes Problem"))
        self.assertNotIn(app.case_id(create=False), self.ids)
        for i in range(3):
            self.assertIn(f"Fehler {i}", self.saved(i)["desc"])
            self.assertEqual(self.saved(i)["bugreport"]["vars"]["title"], "")

    def test_open_case_may_be_one_of_them(self):
        app = self.app
        app.open_case_file(app.CASES / f"{self.ids[2]}.json")
        app.txt_desc.insert("end", " und noch etwas")
        self.run_all("ollama")
        self.assertEqual((app.case_id(), app._result), (self.ids[2], "belegt"))
        self.assertIn("und noch etwas", app.txt_desc.get("1.0", "end"))

    def test_empty_window_stays_empty(self):
        self.run_all("ollama")
        self.assertEqual((self.app.case_id(create=False), self.app.has_content()), ("", False))

    def test_stop_after_the_running_one_and_go_on_later(self):
        self.run_all("ollama", during=lambda: self.asked and self.app.batch and not self.app.batch.stop and self.app.batch.halt())
        self.assertEqual((self.asked, self.results()), ([0], ["belegt", "", ""]))
        self.assertEqual(set(self.app.cases_page.tree.selection()), set(self.ids[1:]))
        self.run_all("ollama", ids=self.app.cases_page.tree.selection())
        self.assertEqual((self.asked, self.results()), ([0, 1, 2], ["belegt"] * 3))

    def test_quota_keeps_the_finished_ones(self):
        self.answers = lambda n: CAUSE if n == 0 else RuntimeError("You've hit your usage limit")
        self.run_all("claude")
        self.assertEqual((self.asked, self.results()), ([0, 1], ["Claude", "", ""]))
        self.assertIn("3 Entwürfe", self.questions[0])
        self.assertEqual(set(self.app.cases_page.tree.selection()), set(self.ids[1:]))
        self.assertEqual(self.saved(1)["analysis"], "")

    def test_one_failure_does_not_stop_the_rest(self):
        self.answers = lambda n: RuntimeError("kaputt") if n == 1 else CAUSE
        self.run_all("ollama")
        self.assertEqual((self.asked, self.results()), ([0, 1, 2], ["belegt", "", "belegt"]))

    def test_claude_only_after_yes(self):
        self.agree = False
        self.run_all("claude")
        self.assertEqual((self.asked, len(self.questions)), ([], 1))

    def test_model_only_for_these_and_no_review(self):
        app, page = self.app, self.app.cases_page
        app._on_engines((["m", "klein"], True))
        app.cmb_model.set("m")
        page.show_models()
        self.assertEqual((page.cmb_model.get(), page.REVIEWS[page.cmb_review.current()]), ("m", "lokal"))      # vorbelegt wie bisher
        page.cmb_model.set("klein")
        page._model_chosen()
        page.cmb_review.current(page.REVIEWS.index("ohne"))
        used, real = [], app._run_ollama
        with mock.patch.object(app, "_run_ollama", lambda p, model, *a: used.append((model, "Gutachter" in p)) or real(p, model, *a)):
            self.run_all("ollama")
        self.assertEqual(used, [("klein", False)] * 3)
        self.assertEqual((app.cmb_model.get(), app.cfg["ollama_model"], page.cmb_model.get()), ("m", "m", "klein"))
        self.assertEqual(self.questions, [])

    def test_claude_as_reviewer_asks_once_with_number(self):
        page, claude = self.app.cases_page, []
        with mock.patch.object(self.app, "_run_claude", lambda p, *a: claude.append(p) or "URTEIL: BESTÄTIGT"):
            page.cmb_review.current(page.REVIEWS.index("Claude"))
            self.agree = False
            self.run_all("ollama")
            self.assertEqual((self.asked, claude, len(self.questions)), ([], [], 1))
            self.agree = True
            self.run_all("ollama")
        self.assertEqual((self.asked, len(claude), len(self.questions)), ([0, 1, 2], 3, 2))
        self.assertIn("höchstens 3 Anfragen", self.questions[1])

    def test_used_up_reviewer_keeps_the_analysis_and_goes_on(self):
        page = self.app.cases_page
        page.cmb_review.current(page.REVIEWS.index("Claude"))
        with mock.patch.object(self.app, "_run_claude", mock.Mock(side_effect=costs.UsedUp(costs.used_up("You've hit your session limit · resets 3:45pm")))):
            self.run_all("ollama")
            self.assertEqual(self.app._run_claude.call_count, 1)                              # danach wird Claude nicht mehr gefragt
        self.assertEqual((self.asked, self.saved(0)["analysis"]), ([0, 1, 2], CAUSE))
        self.assertEqual([self.saved(i)["triage"] for i in range(3)], [{"wait": "prüfen", "way": cases.WAYS[1]}] * 3)
        self.assertEqual(set(page.tree.selection()), set(self.ids))
        self.assertIn("ab 15:45 Uhr", self.saved(0)["report_de"])

    def test_singular(self):
        app = self.app
        app.refresh_cases()
        with mock.patch.object(gui.winhelp, "recycle", lambda paths: True):
            for n, want in ((1, "1 Fall in den Papierkorb gelegt."), (2, "2 Fälle in den Papierkorb gelegt.")):
                app.delete_cases(app.known_cases[:n])
                self.assertEqual(app.var_info.get(), want)
        app.to_archive([app.CASES / f"{self.ids[0]}.json"])
        self.assertIn("1 Fall ins Archiv", app.var_info.get())
        c = cases.Case("1", "T")
        self.assertTrue(batch.question([c], [(c, "x")]).startswith("1 Entwurf von Claude"))
        self.assertIn("wird 1 markierter Fall", batch.question([c], [(c, "x")]))
        self.assertIn("1 weiterer Fall", cases.delete_question([c] * 11))

    def report(self, *which):
        """Diese Fälle sind schon gemeldet, wie aus dem Berichte-Repo geholt."""
        for i in which:
            f = self.app.CASES / f"{self.ids[i]}.json"
            d = json.loads(f.read_text(encoding="utf-8"))
            d["bugreport"]["vars"]["title"] = f"Bericht {i}"
            d["bugreport"]["txt"]["cause"] = "Steht so im Bericht"
            cases.write_fields(f, status="bestätigt", link=f"https://github.com/Spock55000/stnh-reports/issues/{i + 5}", report=f"https://github.com/Spock55000/stnh-reports/issues/{i + 5}",
                               bugreport=d["bugreport"], report_en="Old text", analysis="Alte Analyse", result="unklar")
        self.app.refresh_cases()

    def test_reported_cases_only_after_a_yes_and_unchanged(self):
        self.report(0, 1)
        same = ("status", "link", "report", "bugreport", "report_en")
        before = [{k: self.saved(i)[k] for k in same} for i in range(2)]
        self.run_all("claude")
        self.assertEqual(self.asked, [0, 1, 2])
        self.assertIn("2 markierte Fälle sind schon gemeldet", self.questions[0])
        self.assertIn("Bei 2 davon ersetzt sie", self.questions[0])
        self.assertEqual(len(self.questions), 2)                                # danach wie immer die Frage nach dem Kontingent
        self.assertEqual([{k: self.saved(i)[k] for k in same} for i in range(2)], before)
        self.assertEqual([self.saved(i)["result"] for i in range(3)], ["Claude"] * 3)
        self.assertIn("Zeile 1 in common/a.txt", self.saved(0)["analysis"])
        self.assertTrue(any("Alte Analyse" in p.read_text(encoding="utf-8") for p in self.app.CASES.parent.rglob("*analyse_vorher.md")))

    def test_no_means_only_the_drafts(self):
        self.report(0)
        self.agree = False
        page = self.app.cases_page
        page.fill()
        page.tree.selection_set(self.ids[0])
        with mock.patch.object(batch, "Batch") as run:
            page.analyse("claude")
            run.assert_not_called()
        self.assertEqual(len(self.questions), 1)
        with mock.patch.object(batch, "again_question", lambda *a: False):
            self.run_all("ollama")
        self.assertEqual(self.asked, [1, 2])

    def test_the_reason_is_there_to_see(self):
        app, page = self.app, self.app.cases_page
        cases.write_fields(app.CASES / f"{self.ids[0]}.json", desc="")
        app.refresh_cases()
        page.fill()
        page.tree.selection_set(self.ids[0])
        with mock.patch.object(app, "winfo_viewable", lambda: 1), mock.patch.object(refuse, "Note", wraps=refuse.Note) as note:
            page.analyse("claude")
        self.assertIn("keine Beschreibung", note.call_args[0][1])
        self.assertIn("keine Beschreibung", app._refused.lbl.cget("text"))
        refuse.why(app, "noch etwas")                                           # der alte Zettel geht mit dem nächsten
        self.assertIsNone(app._refused)

    def test_who_is_skipped(self):
        c = lambda i, **k: cases.Case(str(i), f"T{i}", **k)
        todo, skipped = batch.split([c(3), c(2, status="Entwurf"), c(4, status="gemeldet"), c(5, hard=True), c(6, described=False), c(7, edition="public"),
                                     c(8, kind="suggestion"), c(9, file=Path("_archiv/9.json"))], "ollama", "beta")
        self.assertEqual(([x.id for x in todo], [x.id for x, _ in skipped]), (["2", "3"], ["4", "5", "6", "7", "8", "9"]))
        self.assertEqual(len(batch.split([c(5, hard=True)], "claude", "beta")[0]), 1)
        self.assertEqual([x.id for x in batch.split([c(4, status="gemeldet"), c(9, status="gemeldet", file=Path("_archiv/9.json"))], "claude", "beta", True)[0]], ["4"])

    def test_result_of_older_cases(self):
        for a, v, want in (("x", "BESTÄTIGT", "belegt"), ("x", "TEILWEISE", "unklar"), ("x", "KORRIGIERT", "Claude"), ("", cases.NO_EVIDENCE, "Belege fehlen"),
                           ("x", "", "unklar"), ("", "", "")):
            self.assertEqual(cases.result_of(a, v), want)


if __name__ == "__main__":
    unittest.main()

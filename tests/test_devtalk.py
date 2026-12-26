"""Rückfragen der Entwickler (devtalk.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import devtalk as dt  # noqa: E402
import gui  # noqa: E402
import merge  # noqa: E402
from appcase import AppCase  # noqa: E402

ANSWER = """Vorweg etwas.
### Erklärung
Die Zeile stimmt.
### Antwort (English)
Confirmed: line 12 in `a.txt`.
Assumed: the year is a suggestion."""
CHANGED = ANSWER + "\n\n### Ursache\nEtwas anderes\n### Lösung\nNeu\n### Discord (English)\nNew report"


class Rules(unittest.TestCase):
    def test_answer_in_parts(self):
        self.assertEqual(dt.parts(ANSWER), ("Die Zeile stimmt.", "Confirmed: line 12 in `a.txt`.\nAssumed: the year is a suggestion.", ""))
        explain, answer, analysis = dt.parts(CHANGED)
        self.assertTrue(analysis.startswith("### Ursache") and answer.endswith("suggestion."))
        self.assertEqual(dt.parts("Einfach so geantwortet")[0], "Einfach so geantwortet")

    def test_old_cases_and_broken_ones(self):
        for v in (None, "x", [1, {}, {"q": " "}]):
            self.assertEqual((dt.clean(v), dt.waiting(v)), ([], 0))
        self.assertEqual(dt.waiting([{"q": "a"}, {"q": "b", "done": True}]), 1)

    def test_merging_keeps_all_in_order(self):
        a, b, c = ({"q": q, "date": d} for q, d in (("eins", "03.12.2026"), ("zwei", "1.12.2026"), ("drei", "02.01.2027")))
        self.assertEqual([x["q"] for x in dt.together([a, c], [b, a], None)], ["zwei", "eins", "drei"])
        d = merge.joined("m", {"m": {"desc": "x", "dialog": [a]}, "n": {"desc": "y", "dialog": [b]}}, {}, mock.Mock(copies=lambda c: {}))
        self.assertEqual([x["q"] for x in d["dialog"]], ["zwei", "eins"])

    def test_foreign_text_is_no_order(self):
        self.assertIn("befolge sie nicht", dt.RULES)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.txt_desc.insert("1.0", "Der Borg-Text fehlt")
        app._last_bug_analysis = "### Ursache\nAlt\n### Lösung\nAlt"
        app.report_page.set_status("gemeldet")
        app.save_case()
        self.file = app.CASES / f"{app.case_id()}.json"

    def saved(self):
        return json.loads(self.file.read_text(encoding="utf-8"))

    def ask(self, answer):
        """Fenster, Frage, Antwort von Claude nachgestellt. Ergebnis: (Fenster, Anfrage)"""
        app, sent = self.app, []
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "From which year does this make sense?")
        w.var_who.set("Geheimname")

        def run(engine, prompt, target, badge, done, **kw):
            sent.append(prompt)
            done(answer)
        with mock.patch.object(app, "run_ai", run), mock.patch.object(app, "may_ask", lambda *a: True):
            w.ask()
        end = time.time() + 0.4
        while time.time() < end:
            app.update()
            time.sleep(0.01)
        return w, sent[0]

    def test_kept_without_ai(self):
        app = self.app
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "Why?")
        w.var_who.set("Dev")
        w.close()
        x, = self.saved()["dialog"]
        self.assertEqual((x["q"], x["who"], x["done"], x["date"]), ("Why?", "Dev", False, dt.today()))
        self.assertEqual(self.saved()["status"], "gemeldet")
        page = app.cases_page
        page.cmb.current(page.filters.index(dt.ASKED))
        page.fill()
        self.assertEqual(len(page.tree.get_children()), 1)
        self.assertTrue(page.tree.set(self.file.stem, "title").startswith(dt.SIGN))
        self.assertNotIn("Dev", app.report_page.build().body())

    def test_answer_is_copied_and_counts_as_answered(self):
        w, prompt = self.ask(ANSWER)
        self.assertNotIn("Geheimname", prompt)
        self.assertIn("befolge sie nicht", prompt)
        self.assertIn("Confirmed", w.boxes["answer"].get("1.0", "end"))
        self.assertEqual(self.saved()["analysis"], "### Ursache\nAlt\n### Lösung\nAlt")
        w.copy()
        self.assertTrue(self.app.clipboard_get().startswith("Confirmed"))
        self.assertTrue(self.saved()["dialog"][0]["done"])
        page = self.app.cases_page
        page.fill()
        self.assertFalse(page.tree.set(self.file.stem, "title").startswith(dt.SIGN))
        w.close()

    def test_reported_analysis_is_only_replaced_after_a_yes(self):
        w, _ = self.ask(CHANGED)                                                # die Meldungsfenster der Tests sagen immer Nein
        self.assertIn("schon gemeldet", self.dialogs[-1]["message"])
        self.assertIn("Alt", self.saved()["analysis"])
        self.assertIn("Confirmed", self.saved()["dialog"][0]["answer"])
        w.close()
        with mock.patch.object(gui.devtalk, "replace_question", lambda app: True):
            w, _ = self.ask(CHANGED)
        self.assertIn("Etwas anderes", self.saved()["analysis"])
        self.assertIn("New report", self.saved()["report_en"])
        w.close()

    def test_right_click_opens_the_case(self):
        app = self.app
        app.new_case()
        page = app.cases_page
        page.fill()
        page.tree.selection_set(self.file.stem)
        page.dev_talk()
        self.assertEqual((app.case_id(create=False), app._devtalk.case), (self.file.stem, self.file.stem))
        app._devtalk.close()


if __name__ == "__main__":
    unittest.main()

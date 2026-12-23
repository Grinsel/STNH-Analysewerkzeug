"""Tests für das Aufräumen der Bild-KI-Antwort. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bugsearch  # noqa: E402
import chain  # noqa: E402

HEAD = "EVENT-ID: keine\nTITEL: Tello II\nTEXT: Klasse J\n----- DEBUG -----\n-------------------\nSCHLÜSSEL: pc_gas_giant\nAUFFÄLLIG: "


class CleanReading(unittest.TestCase):
    def test_loop_is_removed(self):
        text = HEAD + "Der Name fehlt. " + "Der Text „Lieg“ ist ein Fehler. " * 56 + "Der Text „L"
        got = bugsearch.clean_reading(text, cut=True)
        self.assertEqual(got, HEAD + "Der Name fehlt. Der Text „Lieg“ ist ein Fehler.")

    def test_loop_without_sentence_end(self):
        got = bugsearch.clean_reading("TEXT: " + "immer wieder das " * 40)
        self.assertLess(len(got), 60)

    def test_normal_answer_stays(self):
        text = HEAD + "Der Name fehlt („Das  wurde zerstört“). Ein Button ist leer."
        self.assertEqual(bugsearch.clean_reading(text), text)

    def test_guess_is_no_search_term(self):
        desc = "— Aus Screenshot gelesen —\n" + HEAD + "Das sollte grammatikalisch anders sein."
        self.assertNotIn("grammatikalisch", bugsearch.extract_terms(desc))
        self.assertIn("pc_gas_giant", bugsearch.build_bug_prompt(desc, "", False))
        self.assertIn(bugsearch.READING_NOTE.strip(), bugsearch.build_bug_prompt(desc, "", False))
        self.assertNotIn(bugsearch.READING_NOTE.strip(), bugsearch.build_bug_prompt("Nur Text.", "", False))

    def test_guess_does_not_make_it_a_text_issue(self):
        desc = "— Aus Screenshot gelesen —\n" + HEAD + "Der Text ist falsch übersetzt."
        self.assertTrue(chain.is_text_issue(desc))
        self.assertFalse(chain.is_text_issue(desc, "Das Schiff baut auf jedem Gasriesen eine Station."))


class Summary(unittest.TestCase):
    def test_summary_section(self):
        text = "### Ursache\nA\n### Kurzfassung (English)\nThe name is\nempty. Is this intended?\n### Discord (English)\nLong"
        self.assertEqual(bugsearch.summary_of(text), "The name is empty. Is this intended?")
        self.assertEqual(bugsearch.summary_of(text + "\n## Kurzfassung (English)\nBetter."), "Better.")

    def test_no_summary(self):
        for text in ("", "### Ursache\nKurzfassung fehlt", "### Kurzfassung (English)\nkeine\n### Discord (English)\nx",
                     "### Kurzfassung (English)\n### Discord (English)\nx"):
            self.assertEqual(bugsearch.summary_of(text), "", text)

    def test_every_prompt_asks_for_it(self):
        self.assertIn("### Kurzfassung (English)", bugsearch.build_bug_prompt("x", "", False))
        self.assertIn("### Kurzfassung (English)", bugsearch.build_review_prompt("x", "", "y", with_fix=True))


if __name__ == "__main__":
    unittest.main()

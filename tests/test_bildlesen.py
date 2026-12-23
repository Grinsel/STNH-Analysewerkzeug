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


if __name__ == "__main__":
    unittest.main()

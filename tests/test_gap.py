"""„Belege fehlen“: Die lokale KI gibt zu, dass sie es nicht weiß. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bugsearch  # noqa: E402

GAP = "- Es fehlt: die Regel fürs Umwandeln\n- Als Nächstes prüfen: common/terraform"


class Gap(unittest.TestCase):
    def test_recognised(self):
        want = "### Belege fehlen\n" + GAP
        for text in (f"### Belege fehlen\n{GAP}", f"**Belege fehlen:**\n{GAP}", f"Ich sehe es nicht.\n\n## Belege fehlen\n{GAP}\n",
                     f"### Ursache\nBelege reichen nicht.\n{GAP}", f"### Ursache\n### Belege fehlen\n{GAP}", f"### **Ursache**\n\n#### **Belege fehlen:**\n{GAP}\n### Lösung\nX",
                     f"### Belege fehlen\n{GAP}\n\n### Lösung\nÄndere X.\n### Discord (English)\nThe cause is X."):
            self.assertEqual(bugsearch.missing_evidence(text), want, text)

    def test_empty_gap_says_so(self):
        self.assertIn("nicht gesagt", bugsearch.missing_evidence("### Belege fehlen\n### Lösung\nÄndere X."))

    def test_real_cause_stays(self):
        for text in ("### Ursache\nZeile 12 sperrt es.\n### Lösung\nWeg damit.\n### Belege fehlen\n- Vanilla", "### Ursache\nDie Belege fehlen im Log.", "", "Keine Ahnung"):
            self.assertEqual(bugsearch.missing_evidence(text), "", text)

    def test_only_the_local_ai_is_asked_for_it(self):
        self.assertIn("### Belege fehlen", bugsearch.build_bug_prompt("x", "", False))
        self.assertNotIn("Belege fehlen", bugsearch.build_bug_prompt("x", "", True))

    def test_claude_is_told_to_search(self):
        self.assertIn("Suche die\nUrsache selbst", bugsearch.build_review_prompt("x", "", GAP, with_fix=True, gap=True))
        self.assertNotIn("Suche die\nUrsache selbst", bugsearch.build_review_prompt("x", "", GAP, with_fix=True))


if __name__ == "__main__":
    unittest.main()

"""Tests für mehrere Bilder je Fall. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bugsearch  # noqa: E402
import casefiles  # noqa: E402


class Images(unittest.TestCase):
    def test_prompt_names_every_image(self):
        make = lambda *i: bugsearch.build_bug_prompt("Fehler", "Kontext", True, images=list(i))
        self.assertNotIn("beigefügt", make())
        self.assertIn("einen Screenshot des Fehlers beigefügt: a.png", make("a.png"))
        text = make("a.png", "b.png")
        self.assertIn("2 Bilder zum Fehler beigefügt:\n- a.png\n- b.png", text)
        self.assertIn("alle mit dem Read-Werkzeug", text)

    def test_case_folder_note_asks_to_look(self):
        with tempfile.TemporaryDirectory() as tmp:
            pics = [Path(tmp) / n for n in ("a.png", "B.JPG", "x.sav")]
            for p in pics:
                p.write_bytes(b"x")
            files = casefiles.CaseFiles(Path(tmp) / "f")
            files.sync("1", pics)
            self.assertIn("Bilder des Testers: B.JPG, a.png. Sieh dir alle", files.note("1"))
            files.sync("1", pics[2:])
            self.assertNotIn("Bilder des Testers", files.note("1"))


if __name__ == "__main__":
    unittest.main()

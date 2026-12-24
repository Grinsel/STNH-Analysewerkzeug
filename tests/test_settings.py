"""Tests für die Einstellungen. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gui  # noqa: E402
import settings  # noqa: E402


class Folders(unittest.TestCase):
    def test_folder_is_recognised(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(settings.folder_ok(tmp))
            self.assertFalse(settings.folder_ok(tmp, "localisation"))
            (Path(tmp) / "localisation").mkdir()
            self.assertTrue(settings.folder_ok(tmp, "localisation"))
        self.assertFalse(settings.folder_ok(tmp))
        self.assertFalse(settings.folder_ok("  "))              # leer wäre sonst der Ordner des Werkzeugs

    def test_every_folder_has_a_default(self):
        self.assertEqual([key for _, key, _ in settings.FOLDERS if key not in gui.DEFAULTS], [])


if __name__ == "__main__":
    unittest.main()

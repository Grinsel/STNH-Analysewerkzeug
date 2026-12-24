"""Tests für den Fallordner. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import casefiles  # noqa: E402

CASE = "2026-12-24_120000"


class Files(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.files = casefiles.CaseFiles(self.root / "fallordner")
        self.pic, self.sav = self.root / "bild.png", self.root / "auto.sav"
        self.pic.write_bytes(b"png")
        self.save("alt")

    def save(self, text):
        with zipfile.ZipFile(self.sav, "w") as z:
            z.writestr("gamestate", text)

    def names(self):
        d = self.files.dir(CASE)
        return sorted(p.name for p in d.iterdir()) if d.is_dir() else []

    def test_copy_and_remove(self):
        self.assertEqual(self.files.sync(CASE, []), [])
        self.assertEqual(self.names(), [])                          # ohne Anhang kein Ordner
        self.files.sync(CASE, [self.pic, self.sav])
        self.assertEqual(self.names(), ["auto.sav", "bild.png", "inhalt.json"])
        self.files.sync(CASE, [self.sav])
        self.assertEqual(self.names(), ["auto.sav", "inhalt.json"])
        self.files.sync(CASE, [])
        self.assertEqual(self.names(), [])
        self.assertTrue(self.pic.is_file() and self.sav.is_file())  # Vorlagen bleiben

    def test_same_name_from_two_folders(self):
        other = self.root / "b" / "Bild.png"
        other.parent.mkdir()
        other.write_bytes(b"zwei")
        self.files.sync(CASE, [self.pic, other])
        self.assertEqual({p.read_bytes() for p in self.files.copies(CASE).values()}, {b"png", b"zwei"})

    def test_autosave_keeps_old_state(self):
        self.files.sync(CASE, [self.sav])
        self.save("neu")
        self.files.sync(CASE, [self.sav])
        self.assertEqual(self.files.unpack(CASE)[0].read_text(), "alt")
        self.files.sync(CASE, [self.sav], again=[self.sav])
        self.assertEqual(self.files.unpack(CASE)[0].read_text(), "neu")
        copy = self.files.copies(CASE)[str(self.sav)]
        self.sav.unlink()
        self.files.sync(CASE, [copy])                               # Vorlage weg, der Fall nutzt die Kopie
        self.assertTrue(copy.is_file())
        self.assertEqual(len([n for n in self.names() if n.endswith(".sav")]), 1)

    def test_unpack_and_tidy(self):
        bad = self.root / "kaputt.sav"
        bad.write_bytes(b"kein Archiv")
        self.files.sync(CASE, [self.sav, bad])
        self.assertEqual([p.name for p in self.files.unpack(CASE)], ["auto_gamestate.txt"])
        self.assertIn("auto_gamestate.txt", self.files.note(CASE))
        self.files.tidy()
        self.assertEqual(self.names(), ["auto.sav", "inhalt.json", "kaputt.sav"])
        self.assertNotIn("Entpackte", self.files.note(CASE))

    def test_only_case_ids(self):
        for bad in ("", "..", "../x", "a/b"):
            self.assertRaises(ValueError, self.files.dir, bad)


if __name__ == "__main__":
    unittest.main()

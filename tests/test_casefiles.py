"""Tests für den Fallordner. Start: python -m unittest discover tests"""
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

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
            z.writestr(zipfile.ZipInfo("gamestate"), text)          # festes Datum, sonst wären zwei gleiche nach einem Sekundenwechsel verschieden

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

    def test_unpacked_without_player_names(self):
        """Claude liest das Entpackte. Die Namen der Mitspieler braucht es dafür nicht."""
        players = 'version="x"\nplayer=\n{\n\t{\n\t\tname="Kirk"\n\t\tcountry=0\n\t}\n}\ncountry=\n{\n\tname="Reich"\n}\n'
        for text, want in ((players, players.replace("Kirk", "Player 1")), (players.replace("country=0", ""), None), ("country=1", "country=1")):
            src = self.root / "auto.sav"
            with zipfile.ZipFile(src, "w") as z:
                z.writestr("gamestate", text)
            self.files.sync(CASE, [src], again=[src])
            got = self.files.unpack(CASE)
            self.assertEqual(got[0].read_bytes().decode("utf-8") if got else None, want)
            self.files.tidy()

    def test_unpack_and_tidy(self):
        bad = self.root / "kaputt.sav"
        bad.write_bytes(b"kein Archiv")
        self.files.sync(CASE, [self.sav, bad])
        self.assertEqual([p.name for p in self.files.unpack(CASE)], ["auto_gamestate.txt"])
        self.assertIn("auto_gamestate.txt", self.files.note(CASE))
        self.files.tidy()
        self.assertEqual(self.names(), ["auto.sav", "inhalt.json", "kaputt.sav"])
        self.assertNotIn("Entpackte", self.files.note(CASE))

    # ---------- gleicher Spielstand in vielen Fällen ----------
    B, C = "2026-12-24_130000", "2026-12-24_140000"

    def copy(self, case):
        return next(p for p in self.files.copies(case).values() if p.suffix == ".sav")

    def test_same_content_takes_the_space_once(self):
        other = self.root / "x" / "anders benannt.sav"
        other.parent.mkdir()
        other.write_bytes(self.sav.read_bytes())
        for case, src in ((CASE, self.sav), (self.B, other), (self.C, self.sav)):
            self.assertEqual(self.files.sync(case, [src]), [])
        a, b, c = map(self.copy, (CASE, self.B, self.C))
        self.assertTrue(os.path.samefile(a, b) and os.path.samefile(a, c))
        self.assertFalse(os.path.samefile(a, self.sav))                                       # nie mit der Vorlage geteilt
        self.assertEqual(self.files.doubles(), [])
        self.assertEqual(self.files.cases_with(other), [CASE, self.B, self.C])
        self.assertFalse(list(self.files.base.glob("*/*.neu")) + list(self.files.base.glob("*/*.kopie")))

    def test_a_shared_file_is_never_overwritten(self):
        for case in (CASE, self.B):
            self.files.sync(case, [self.sav])
        self.save("neu")
        self.files.sync(self.B, [self.sav], again=[self.sav])
        self.assertEqual((self.files.unpack(CASE)[0].read_text(), self.files.unpack(self.B)[0].read_text()), ("alt", "neu"))

    def test_removing_it_from_one_case_leaves_the_others(self):
        for case in (CASE, self.B, self.C):
            self.files.sync(case, [self.sav])
        self.files.sync(CASE, [])
        shutil.rmtree(self.files.dir(self.B))
        self.assertEqual(self.files.unpack(self.C)[0].read_text(), "alt")

    def test_merging_older_copies(self):
        for case, text in ((CASE, "alt"), (self.B, "alt"), (self.C, "neu")):                  # wie vor 1.68 angelegt
            self.save(text)
            with mock.patch.object(casefiles, "_share", lambda *a: False):
                self.files.sync(case, [self.sav])
        self.assertFalse(os.path.samefile(self.copy(CASE), self.copy(self.B)))
        size = self.copy(self.B).stat().st_size
        self.assertEqual(self.files.doubles(), [(self.copy(CASE), self.copy(self.B))])
        self.assertEqual(self.files.merge(), (1, size))
        self.assertTrue(os.path.samefile(self.copy(CASE), self.copy(self.B)))
        self.assertEqual([self.files.unpack(c)[0].read_text() for c in (CASE, self.B, self.C)], ["alt", "alt", "neu"])
        self.assertEqual(self.files.merge(), (0, 0))

    def test_a_drive_without_links_just_copies(self):
        with mock.patch.object(casefiles.os, "link", side_effect=OSError):
            for case in (CASE, self.B):
                self.assertEqual(self.files.sync(case, [self.sav]), [])
            self.assertEqual(self.files.merge(), (0, 0))
        self.assertEqual(self.files.unpack(self.B)[0].read_text(), "alt")

    def test_only_case_ids(self):
        for bad in ("", "..", "../x", "a/b"):
            self.assertRaises(ValueError, self.files.dir, bad)


if __name__ == "__main__":
    unittest.main()

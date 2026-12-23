"""Tests für die Suche nach Stellaris und der Mod. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import locate  # noqa: E402


class Locate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name).resolve()

    def stnh(self, path, events=25):
        for sub in ("common", "events", "localisation"):
            (path / sub).mkdir(parents=True)
        for i in range(events):
            (path / "events" / f"STH_{i}.txt").touch()
        return path

    def test_libraries(self):
        (self.dir / "steamapps").mkdir()
        (self.dir / "steamapps" / "libraryfolders.vdf").write_text('"0" { "path"  "D:\\\\Spiele\\\\Steam" }', encoding="utf-8")
        self.assertEqual(locate.libraries(self.dir), [self.dir, Path("D:\\Spiele\\Steam")])
        self.assertEqual(locate.libraries(self.dir / "fehlt"), [self.dir / "fehlt"])

    def test_beta_wins_over_workshop_and_submods(self):
        docs = self.dir / "docs"
        self.stnh(docs / "mod" / "stnh_testfixes", events=2)
        shop = self.stnh(self.dir / "workshop" / "content" / "1")
        (docs / "mod" / "ugc_1.mod").write_text(f'name="STNH"\npath="{shop.as_posix()}"', encoding="utf-8")
        self.assertEqual(locate.mod([docs]), shop)
        copy = self.stnh(docs / "mod" / "a")
        self.assertEqual(locate.mod([docs]), copy)
        beta = self.stnh(docs / "mod" / "newhorizons_beta")
        (beta / ".git").mkdir()
        self.assertEqual(locate.mod([docs]), beta)
        self.assertIsNone(locate.mod([]))

    def test_good_paths_are_kept(self):
        good = self.stnh(self.dir / "meine_beta")
        with mock.patch.object(locate, "documents", return_value=[]), mock.patch.object(locate, "game", return_value=self.dir):
            self.assertEqual(locate.settings({"mod_root": str(good), "game_root": str(self.dir)}), {})
            self.assertEqual(locate.settings({"mod_root": "", "game_root": ""}), {"game_root": str(self.dir)})


if __name__ == "__main__":
    unittest.main()

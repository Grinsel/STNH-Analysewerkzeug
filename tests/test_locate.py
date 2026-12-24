"""Tests für die Suche nach Stellaris und der Mod. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import locate  # noqa: E402
import testmod  # noqa: E402


class Locate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name).resolve()
        patch = mock.patch.object(locate, "steam_libraries", return_value=[self.dir / "steam"])      # nicht den echten PC durchsuchen
        patch.start()
        self.addCleanup(patch.stop)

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

    def test_workshop_is_found_without_mod_file(self):
        shop = self.stnh(self.dir / "steam" / locate.WORKSHOP)
        self.assertEqual(locate.editions([]), {"public": shop})
        self.assertEqual(locate.mod([]), shop)
        beta = self.stnh(self.dir / "docs" / "mod" / "newhorizons")
        self.assertEqual(locate.editions([self.dir / "docs"]), {"beta": beta, "public": shop})
        self.assertEqual((locate.edition(beta), locate.edition(shop), locate.edition(str(shop).upper())), ("beta", "public", "public"))

    def test_nothing_is_written_next_to_the_workshop(self):
        shop = self.dir / "steam" / locate.WORKSHOP
        with mock.patch.object(locate, "documents", return_value=[self.dir / "docs"]):
            public, beta = testmod.TestMod(shop), testmod.TestMod(self.dir / "docs" / "mod" / "newhorizons")
        self.assertEqual(public.mods_dir, self.dir / "docs" / "mod")
        self.assertEqual(beta.root, self.dir / "docs" / "mod" / "stnh_testfixes")        # wie bisher
        self.assertNotEqual(public.root, beta.root)

    def test_versions_fit(self):
        for game, mod, want in (("v4.6.2", "v4.6.1", False), ("v4.6.2", "v4.6.2", True), ("v4.6.2", "v4.6.*", True), ("v4.6.2", "4.*", True),
                                ("v4.6.2", "v4.5.*", False), ("v4.6.2", "v4.6", True), ("", "v4.6.1", True), ("v4.6.2", "", True), ("v4.6.10", "v4.6.1", False)):
            self.assertEqual(locate.fits(game, mod), want, (game, mod))
        (self.dir / "descriptor.mod").write_text('version="1"\nsupported_version="v4.6.1"\n', encoding="utf-8")
        self.assertEqual(locate.supported(self.dir), "v4.6.1")

    def test_edition_at_a_time(self):
        log = [[0, "beta"], [100, "public"], [200, "beta"]]
        self.assertEqual([locate.edition_at(log, t, "beta") for t in (50, 150, 250)], ["beta", "public", "beta"])
        self.assertEqual(locate.edition_at([], 50, "public"), "public")

    def test_good_paths_are_kept(self):
        good = self.stnh(self.dir / "meine_beta")
        with mock.patch.object(locate, "documents", return_value=[]), mock.patch.object(locate, "game", return_value=self.dir):
            self.assertEqual(locate.settings({"mod_root": str(good), "game_root": str(self.dir)}), {})
            self.assertEqual(locate.settings({"mod_root": "", "game_root": ""}), {"game_root": str(self.dir)})


if __name__ == "__main__":
    unittest.main()

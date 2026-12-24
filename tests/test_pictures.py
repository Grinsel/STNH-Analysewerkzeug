"""Tests für fehlende Bilder. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import audit  # noqa: E402
import pictures  # noqa: E402


class Pictures(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.mod, self.game = Path(tmp.name) / "mod", Path(tmp.name) / "game"
        self.put(self.game, "gfx/interface/icons/technologies/tech_van.dds")
        self.put(self.game, "interface/a.gfx", 'spriteTypes = {\n\tspriteType = {\n\t\tname = "GFX_van"\n\t\ttexturefile = "gfx/weg.dds"\n\t}\n}\n')
        self.put(self.mod, "gfx/interface/icons/jobs/JOB_captain.dds")
        self.put(self.mod, "interface/m.gfx", 'spriteTypes = {\n\tspriteType = {\n\t\tname = "GFX_own"\n\t}\n\tspriteType = {\n\t\tname = "GFX_TNG+Era"\n\t}\n}\n')

    @staticmethod
    def put(root, rel, text=""):
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def names(self, leftover=False):
        return {i.name: i for i in pictures.check(self.mod, self.game) if i.leftover == leftover}

    def test_paths_and_sprites(self):
        self.put(self.mod, "events/e.txt", "country_event = {\n\tid = a.1\n\tpicture = GFX_fehlt\n\tpicture = gfx_OWN\n\tpicture = GFX_van # icon = GFX_kommentar\n"
                 "\tpicture = GFX_TNG+Era\n\tpicture = GFX_$ART$\n\tpicture = GFX_teil_$ART$\n\ticon = \"gfx/interface/Icons/technologies/TECH_van.dds\"\n\ticon = gfx/nix.dds\n\ticon = gfx/x_$A$.dds\n}\n")
        got = self.names()
        self.assertEqual(set(got), {"GFX_fehlt", "gfx/nix.dds"})
        self.assertEqual((got["GFX_fehlt"].line, got["GFX_fehlt"].level, got["GFX_fehlt"].kind), (3, audit.SURE, audit.PICTURE))

    def test_missing_in_vanilla_too_is_a_leftover(self):
        self.put(self.mod, "interface/b.gfx", 'spriteType = {\n\tname = "GFX_b"\n\ttexturefile = "gfx//weg.dds"\n}\n')
        self.assertEqual((set(self.names()), set(self.names(True))), (set(), {"gfx/weg.dds"}))

    def test_icons_by_name(self):
        self.put(self.mod, "common/technology/t.txt", "tech_van = {\n}\ntech_ohne = {\nprerequisites = { x }\n}\ntech_mit = {\n\ticon = tech_van\n}\n"
                 "tech_falsch = {\n\ticon = tech_weg\n}\ntech_skript = {\n\tinline_script = x\n}\n")
        self.put(self.mod, "common/pop_jobs/j.txt", "captain = {\n}\nkoch = {\n}\n")
        self.put(self.mod, "common/edicts/e.txt", "edikt_ohne = {\n}\n")                # dort nennt das Spiel kein Bild nach dem Objekt
        got = self.names()
        self.assertEqual({n: i.level for n, i in got.items()}, {"tech_ohne": audit.CHECK, "tech_weg": audit.SURE, "koch": audit.CHECK})
        self.assertEqual((got["tech_ohne"].line, got["tech_weg"].line), (3, 10))

    def test_packed_dlc_counts(self):
        self.put(self.mod, "events/e.txt", "picture = GFX_dlc\nicon = gfx/dlc.dds\n")
        self.assertEqual(len(self.names()), 2)
        (self.game / "dlc" / "a").mkdir(parents=True)
        with zipfile.ZipFile(self.game / "dlc" / "a" / "a.zip", "w") as z:
            z.writestr("gfx/dlc.dds", "")
            z.writestr("interface/d.gfx", 'spriteType = { name = "GFX_dlc" }')
        self.assertEqual(self.names(), {})

    def test_needs_the_game(self):
        self.assertRaises(ValueError, pictures.check, self.mod, None)


if __name__ == "__main__":
    unittest.main()

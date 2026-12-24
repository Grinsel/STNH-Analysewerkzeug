"""Tests für „Kommt das Bauteil im Spiel vor?“. Start: python -m unittest discover tests"""
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ingame  # noqa: E402


class InGame(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def save(self, name, parts, mods=(), when=1000.0):
        f = self.root / "saves" / name
        f.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(f, "w") as z:
            z.writestr("meta", 'date="2250.03.01"\n' + ("mods=\n{\n" + "".join(f'\t"{m}"\n' for m in mods) + "}\n" if mods else ""))
            z.writestr("gamestate", "".join(f'\ttemplate="{p}"\n' for p in parts))
        os.utime(f, (when, when))
        return f

    def test_collects_over_games_and_reads_once(self):
        store = self.root / "staende" / "bauteile.json"
        old, new, other = self.save("a/1.sav", ["GUN_1"], when=1), self.save("a/2.sav", ["GUN_2"], when=2), self.save("b/1.sav", ["GUN_3"])
        broken = self.root / "saves" / "c" / "x.sav"
        broken.parent.mkdir()
        broken.write_bytes(b"kaputt")
        saves, always = [old, new, other, broken], lambda names, when: True
        self.assertEqual(ingame.Seen(store).update(saves, always), 3)                 # je Partie der neueste
        seen = ingame.Seen(store)
        self.assertEqual((set(seen.names), seen.games), ({"gun_2", "gun_3"}, 2))
        self.assertEqual(seen.update(saves, always), 0)
        self.save("a/2.sav", ["GUN_4"], when=5)                                       # Autosave überschrieben: Altes bleibt gemerkt
        self.assertEqual(seen.update(saves, always), 1)
        self.assertEqual(ingame.verdict("GUN_2", seen, {"GUN_2": "Grund"})[0], ingame.YES)
        self.assertIn("a/2.sav, Spieljahr 2250", ingame.verdict("GUN_4", seen, {})[1])
        self.assertEqual(ingame.verdict("GUN_9", seen, {"GUN_9": "Grund"}), (ingame.NO, "Grund"))
        self.assertEqual(ingame.verdict("GUN_8", seen, {})[0], ingame.OPEN)

    def test_single_save_can_be_chosen(self):
        store, always = self.root / "bauteile.json", lambda names, when: True
        saves = [self.save(f"p{n}/1.sav", [f"GUN_{n}", "GUN_X"], when=n + 1) for n in range(14)]
        seen = ingame.Seen(store)
        self.assertEqual((seen.update(saves, always), seen.update(saves, always)), (12, 2))
        got = seen.recent()
        self.assertEqual([Path(p).parent.name for p, _ in got], [f"p{n}" for n in range(13, 3, -1)])     # die letzten 10
        newest = got[0][0]
        self.assertEqual(ingame.verdict("GUN_13", seen, {}, newest)[0], ingame.YES)
        self.assertEqual(ingame.verdict("GUN_5", seen, {}, newest)[0], ingame.OPEN)
        self.assertEqual(ingame.verdict("GUN_5", seen, {})[0], ingame.YES)                               # „Alle“ wie bisher
        self.assertEqual(ingame.verdict("GUN_1", seen, {})[0], ingame.YES)                               # auch ältere als die letzten 10
        self.assertEqual((seen.where("GUN_13", newest), seen.where("GUN_5", newest), seen.where("GUN_99")), ("2250", "", ""))
        self.assertEqual(seen.where("GUN_1"), "2250")

    def test_list_from_an_older_version_is_filled_up(self):
        store, always = self.root / "bauteile.json", lambda names, when: True
        saves = [self.save("a/1.sav", ["GUN_1"], when=5)]
        store.write_text(json.dumps({"names": {"gun_1": "a/1.sav, Spieljahr 2250"}, "read": {str(saves[0]): {"when": 5, "mine": True}}}), encoding="utf-8")
        seen = ingame.Seen(store)
        self.assertEqual((seen.recent(), seen.where("GUN_1")), ([], "a/1.sav, Spieljahr 2250"))
        self.assertEqual((seen.update(saves, always), len(seen.recent()), seen.update(saves, always)), (1, 1, 0))

    def test_editions_stay_apart(self):
        check = ingame.belongs({"New Horizons Beta Testing"}, {"Star Trek: New Horizons"}, lambda when: when > 10)
        self.assertTrue(check({"New Horizons Beta Testing", "UI Mod"}, 0))
        self.assertFalse(check({"Star Trek: New Horizons"}, 99))
        self.assertFalse(check({"UI Mod"}, 99))                                       # Partie ohne STNH
        self.assertEqual([check(set(), t) for t in (5, 50)], [False, True])           # Spielstand nennt keine Mods
        same = ingame.belongs({"Star Trek: New Horizons"}, {"Star Trek: New Horizons"}, lambda when: when > 10)
        self.assertEqual([same({"Star Trek: New Horizons"}, t) for t in (5, 50)], [False, True])

    def test_reasons_in_the_script(self):
        mod, game = self.root / "mod", self.root / "game"
        for root, rel, text in (
                (mod, "common/component_templates/a.txt", """weapon_component_template = {
\tkey = "FREE"
\thidden = yes
\tprerequisites = { "tech_ok" }
}
utility_component_template = {
\tkey = "LOCKED"
\tprerequisites = { "tech_no" }
}
utility_component_template = {
\tkey = "GONE"
\tprerequisites = { "tech_missing" }
}
utility_component_template = {
\tkey = "OFF"
\tpotential = { always = no }
}
"""), (mod, "common/technology/t.txt", "tech_ok = {\n}\ntech_no = {\n\tpotential = { always = no }\n}\n")):
            f = root / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
        parts = [(k, "common/component_templates/a.txt", n) for k, n in (("FREE", 2), ("LOCKED", 7), ("GONE", 11), ("OFF", 15))]
        got = ingame.doubts(parts, mod, game)
        self.assertEqual(set(got), {"LOCKED", "GONE", "OFF"})                         # hidden = yes ist kein Grund
        self.assertIn("tech_no", got["LOCKED"])
        self.assertIn("die es nicht gibt", got["GONE"])
        self.assertNotIn("GONE", ingame.doubts(parts, mod, None))                     # ohne Spielordner kann sie aus Vanilla kommen

    def test_names_from_the_launcher(self):
        mod = self.root / "mod" / "newhorizons"
        mod.mkdir(parents=True)
        (mod / "descriptor.mod").write_text('name="Star Trek: New Horizons"', encoding="utf-8")
        (mod.parent / "a.mod").write_text(f'name="New Horizons Beta Testing"\npath="{mod.as_posix()}"', encoding="utf-8")
        (mod.parent / "b.mod").write_text('name="Andere"\npath="mod/andere"', encoding="utf-8")
        self.assertEqual(ingame.mod_names(mod, mod.parent), {"Star Trek: New Horizons", "New Horizons Beta Testing"})


if __name__ == "__main__":
    unittest.main()

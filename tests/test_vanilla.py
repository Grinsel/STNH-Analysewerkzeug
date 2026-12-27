"""Stellaris-Fassungen vergleichen (vanilla.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import modnews  # noqa: E402
import vanilla as v  # noqa: E402
from appcase import AppCase  # noqa: E402

OLD = {"common/technology/a.txt": "tech_a = { cost = 1 }\ntech_gone = { cost = 1 }\ntech_quiet = { x = 1 }\ntech_moves = { x = 1 }\n", "common/buildings/b.txt": "building_b = { x = 1 }\n", "common/buildings/c.txt": "building_c = { x = 1 }\n",
       "localisation/english/l_english.yml": 'l_english:\n key_a:0 "Old"\n key_b:0 "Old"\n', "events/same.txt": "country_event = { id = e.1 }\n"}
NEW = OLD | {"common/technology/a.txt": "tech_a = { cost = 2 }\n", "common/technology/z.txt": "tech_moves = { x = 1 }\n", "common/buildings/b.txt": "building_b = { x = 2 }\n", "common/buildings/c.txt": "building_c = { x = 2 }\nbuilding_new = { }\n",
             "localisation/english/l_english.yml": 'l_english:\n key_a:0 "New"\n key_b:0 "New"\n'}
MOD = {"common/buildings/b.txt": "building_b = { y = 1 }\n", "common/buildings/my.txt": "building_c = { y = 1 }\n", "events/m.txt": "country_event = { id = m.1\n trigger = { has_technology = tech_gone } # tech_quiet\n}\n",
       "localisation/english/m_l_english.yml": 'l_english:\n key_a:0 "Mine"\n'}


def write(root: Path, files: dict, version=""):
    for n, text in files.items():
        (root / n).parent.mkdir(parents=True, exist_ok=True)
        (root / n).write_text(text, encoding="utf-8")
    if version:
        (root / "launcher-settings.json").write_text(json.dumps({"rawVersion": version, "version": f"Name {version} (1)"}), encoding="utf-8")
    return root


class Compare(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.game = write(self.root / "game", OLD, "v4.6.2")
        self.mod = write(self.root / "mod", MOD)
        self.stands = v.Stands(self.root / "grundspiel")

    def test_saved_once_and_reminded_before(self):
        self.assertEqual((self.stands.all(), self.stands.missing(self.game), self.stands.missing(None)), ([], "v4.6.2", ""))
        before = {p: p.read_bytes() for p in self.game.rglob("*") if p.is_file()}
        self.stands.save(self.game)
        s, = self.stands.all()
        self.assertEqual((s.version, set(s.sums), self.stands.missing(self.game)), ("v4.6.2", set(OLD), ""))
        self.assertEqual({p: p.read_bytes() for p in self.game.rglob("*") if p.is_file()}, before)      # das Spiel wird nur gelesen
        self.assertEqual(s.text("common/buildings/b.txt"), OLD["common/buildings/b.txt"])
        write(self.game, {}, "v4.7")
        self.assertEqual(self.stands.missing(self.game), "v4.7")
        (self.root / "grundspiel" / "kaputt.zip").write_bytes(b"x")
        self.assertEqual(len(self.stands.all()), 1)
        self.stands.save(self.game)
        self.stands.save(self.game)                          # nie über einen vorhandenen
        self.assertEqual(len(self.stands.all()), 3)

    def test_what_concerns_the_mod_comes_first(self):
        self.stands.save(self.game)
        write(self.game, NEW, "v4.7")
        old, new = self.stands.all()[0], v.Game(self.game)
        changes, files = modnews.compare(v.Between(old, new), "a", "b")
        self.assertNotIn("events/same.txt", files)
        got = {g: {v.plain(c.name): (c.state, c.hint) for c in cs} for g, cs in v.sort_out(changes, self.mod).items()}
        self.assertEqual(got[v.OVER], {"building_b": ("geändert", "Die Mod ersetzt diese ganze Datei"), "building_c": ("geändert", "Die Mod hat eine eigene Fassung davon"), "key_a": ("geändert", "Die Mod hat eine eigene Fassung davon")})
        self.assertEqual(got[v.USED], {"tech_gone": ("entfernt", "Noch benutzt in events/m.txt:2")})
        self.assertEqual(set(got[v.REST]), {"tech_a", "tech_quiet", "tech_moves", "building_new", "key_b"})      # nur im Kommentar genannt oder nur umgezogen

    def test_a_case_never_holds_code_of_the_game(self):
        c = modnews.Change("Skript", "tech_a", "common/technology/a.txt", "geändert", "tech_a = { cost = 1 }", "tech_a = { cost = 2 }", "Die Mod hat eine eigene Fassung davon")
        text = json.dumps(v.draft([c, c], "v4.6.2", "v4.7", "7e55", "beta"), ensure_ascii=False)
        self.assertNotIn("cost", text)
        self.assertIn("tech_a geändert (+1)", text)

    def test_folder_stays_out_of_the_repo(self):
        self.assertIn("grundspiel/", (Path(v.__file__).parent / ".gitignore").read_text(encoding="utf-8").splitlines())


class InTheTool(AppCase):
    def test_save_compare_and_make_a_case(self):
        app = self.app
        app.app_dir = app.CASES.parent
        game, mod = write(app.CASES.parent / "spiel", OLD, "v4.6.2"), write(app.CASES.parent / "modx", MOD)

        def wait():
            end = time.time() + 20
            while app._busy and time.time() < end:
                app.update()
                time.sleep(.01)
            app.update()
        with mock.patch.object(app, "_paths", lambda: (mod, game)):
            app.news_page.remind()
            self.assertIn("v4.6.2", app.news_page.lbl_game.cget("text"))
            w = v.show(app)
            self.assertIn("noch nicht gesichert", w.lbl_now.cget("text"))
            w.save()
            wait()
            self.assertIn("ist gesichert", w.lbl_now.cget("text"))
            self.assertEqual(app.news_page.lbl_game.cget("text"), "")
            write(game, NEW, "v4.7")
            w.fill_stands()
            w.run()
            wait()
            self.assertEqual([len(w.tree.get_children(g)) for g in v.GROUPS], [3, 1, 6])        # was umzog, steht mit alter und neuer Stelle da
            self.assertFalse(w.tree.item(v.REST, "open"))
            w.tree.selection_set(w.tree.get_children(v.USED))
            w.show()
            w.make()
        f, = app.CASES.glob("*.json")
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual((d["status"], d["bugreport"]["vars"]["game_version"], d["terms"]), ("Entwurf", "v4.7", "tech_gone"))
        w.destroy()


if __name__ == "__main__":
    unittest.main()

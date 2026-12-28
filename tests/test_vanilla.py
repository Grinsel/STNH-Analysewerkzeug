"""Stellaris-Fassungen vergleichen (vanilla.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import modnews  # noqa: E402
import standfolder as sf  # noqa: E402
import sweep  # noqa: E402
import vanilla as v  # noqa: E402
import vanillafix as vf  # noqa: E402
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

    # Ein nachgestelltes Update: ein Name fällt weg, eine Definition bekommt etwas dazu, ein Text ist neu. Der Rest geht die Mod nichts an
    BEFORE = {"common/technology/a.txt": "tech_gone = { cost = 1 }\ntech_far = { cost = 1 }\n", "common/buildings/b.txt": "building_b = { potential = { x = yes } cost = 1 }\nbuilding_c = { cost = 1 }\n", "localisation/english/l_english.yml": 'l_english:\n key_a:0 "Old"\n'}
    AFTER = {"common/technology/a.txt": "tech_far = { cost = 2 }\ntech_new = { cost = 1 }\n", "common/buildings/b.txt": "building_b = { potential = { x = yes } new_rule = { y = yes } cost = 1 }\nbuilding_c = { cost = 9 }\n",
             "localisation/english/l_english.yml": 'l_english:\n key_a:0 "New"\n key_new:0 "Secret words of the game"\n'}
    MINE = {"common/buildings/my.txt": "# Eigenes\nbuilding_b = {\n\tpotential = { z = yes } # new_rule = kommt später\n\tcost = 5\n}\nbuilding_c = { cost = 5 }\n", "events/m.txt": "country_event = {\n\tid = m.1\n\ttrigger = { has_technology = tech_gone }\n}\n", "localisation/english/l_english.yml": 'l_english:\n key_a:0 "Mine"\n'}

    def update(self, mine=None):
        root = Path(tempfile.mkdtemp(dir=self.root))
        old, new, mod = write(root / "a", self.BEFORE, "v4.6.2"), write(root / "b", self.AFTER, "v4.7"), write(root / "m", self.MINE | (mine or {}))
        changes, _ = modnews.compare(v.Between(v.Game(old), v.Game(new)), "a", "b")
        return vf.broken(v.sort_out(changes, mod), mod)

    def test_exactly_what_is_broken(self):
        got = self.update()
        self.assertEqual([(x.kind, x.name) for x in got], [(vf.GONE, "tech_gone"), (vf.LACKS, "building_b"), (vf.TEXTS, "key_new")])      # das Schwerste zuerst, und nichts Unbeteiligtes
        self.assertIn("events/m.txt:3", got[0].why)
        self.assertIn("new_rule, y", got[1].why)
        self.assertEqual((got[0].spots[0][0], got[1].spots[0][0]), ("events/m.txt:3", "common/buildings/my.txt:2"))
        self.assertIn("rohe Schlüssel", got[2].why)

    def test_what_the_mod_fixed_is_done(self):
        first = self.update()
        book = vf.Book(self.root / "staende" / "fassungen.json")
        book.keep("a → b", "1111", first, "v4.6.2", "v4.7")
        self.assertIsNone(book.before("a → b", "1111"))      # noch dieselbe Mod-Version
        self.assertIsNone(book.before("b → c", "2222"))
        later = self.update({"events/m.txt": "country_event = { id = m.1 }\n"})
        book = vf.Book(book.file)
        done, stay, fresh = vf.since(book.before("a → b", "2222"), later)
        self.assertEqual(([i["name"] for i in done], stay, fresh), (["tech_gone"], 2, 0))
        book.keep("a → b", "2222", later, "v4.6.2", "v4.7")
        book.keep("a → b", "2222", later, "v4.6.2", "v4.7")
        self.assertEqual([s["mod"] for s in vf.Book(book.file).pairs["a → b"]], ["1111", "2222"])
        text = book.file.read_text(encoding="utf-8")
        self.assertNotIn("Secret words", text)               # nichts vom Text und Code des Grundspiels
        self.assertNotIn("new_rule = {", text)
        for broken in ("[]", "{", '{"pairs": {"x": 3, "y": [1]}}'):
            book.file.write_text(broken, encoding="utf-8")
            self.assertIsNone(vf.Book(book.file).before("x", ""))

    def test_as_cards_in_midas(self):
        with mock.patch.object(vf, "FILE", self.root / "fassungen.json"):
            self.assertEqual(vf.sure(vf.build()), [])
            vf.Book(vf.FILE).keep("a → b", "1111", self.update(), "v4.6.2", "v4.7")
            w = vf.build()
            found = vf.sure(w)
            self.assertEqual([(f.kind, f.level) for f in found], [(k, vf.MAYBE) for k in vf.KINDS])
            for f in found:
                c = vf.cards.make(w, f)
                self.assertEqual((c.clear, c.question), (False, vf.ASK[f.kind]))
                self.assertNotIn("Secret words", vf.cards.tell(c))
            self.assertIn("has_technology = tech_gone", vf.cards.tell(vf.cards.make(w, found[0])))

    def test_a_case_never_holds_code_of_the_game(self):
        c = modnews.Change("Skript", "tech_a", "common/technology/a.txt", "geändert", "tech_a = { cost = 1 }", "tech_a = { cost = 2 }", "Die Mod hat eine eigene Fassung davon")
        text = json.dumps(v.draft([c, c], "v4.6.2", "v4.7", "7e55", "beta"), ensure_ascii=False)
        self.assertNotIn("cost", text)
        self.assertIn("tech_a geändert (+1)", text)

    def test_folder_stays_out_of_the_repo(self):
        self.assertIn("grundspiel/", (Path(v.__file__).parent / ".gitignore").read_text(encoding="utf-8").splitlines())


class Move(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.stands, self.new = v.Stands(self.root / "alt"), self.root / "neu"
        self.new.mkdir()
        for version in ("v4.6", "v4.7"):
            self.stands.save(write(self.root / version, OLD, version))
        self.files = [s.file for s in self.stands.all()]

    def test_every_copy_is_checked_and_nothing_replaced(self):
        name = self.files[0].name
        (self.new / name).write_bytes(b"fremd")
        made = sf.copy(self.files, self.new)
        self.assertEqual((len(made), (self.new / name).read_bytes()), (2, b"fremd"))
        self.assertEqual({s.version for s in v.Stands(self.new).all()}, {"v4.6", "v4.7"})
        self.assertEqual(sf.copy(self.files, self.new), [])                     # liegt schon alles da
        self.assertTrue(all(f.is_file() for f in self.files))
        self.assertFalse(list(self.new.glob("*.neu")))

    def test_a_fault_leaves_the_old_folder_as_it_was(self):
        real, calls = sf.shutil.copyfile, []

        def second_breaks(a, b):
            calls.append(a)
            real(a, b)
            if len(calls) == 2:
                Path(b).write_bytes(b"kaputt")
        with mock.patch.object(sf.shutil, "copyfile", second_breaks), self.assertRaises(OSError):
            sf.copy(self.files, self.new)
        self.assertEqual((list(self.new.iterdir()), len(self.stands.all())), ([], 2))
        with mock.patch.object(sf.shutil, "disk_usage", return_value=mock.Mock(free=10)), self.assertRaises(OSError) as why:
            sf.copy(self.files, self.new)
        self.assertIn("zu wenig Platz", str(why.exception))
        self.assertEqual(list(self.new.iterdir()), [])

    def test_foreign_archives_are_not_ours(self):
        for n, members in enumerate(({"x.txt": "a"}, {v.META: json.dumps({"version": "1", "build": "1", "date": "2026-01-01", "files": 1}), "fremd/x.txt": "a"},
                                     {v.META: json.dumps({"version": "1", "build": "1", "date": "2026-01-01"})}, {v.META: "[]"})):
            with zipfile.ZipFile(self.stands.folder / f"fremd{n}.zip", "w") as z:
                for name, text in members.items():
                    z.writestr(name, text)
        self.assertEqual(sorted(s.file for s in self.stands.all()), sorted(self.files))

    def test_missing_chosen_folder_is_said_and_never_made(self):
        s = v.Stands(self.root / "platte" / "stände", True)
        self.assertEqual((s.lost, s.all(), s.missing(self.root / "v4.6")), (True, [], ""))
        with self.assertRaises(OSError):
            s.save(self.root / "v4.6")
        self.assertFalse(s.folder.exists() or s.folder.parent.exists())
        self.assertFalse(v.Stands(self.root / "nie").lost)                      # der eigene Ordner entsteht erst beim ersten Sichern

    def test_not_in_the_mod_the_game_or_their_data(self):
        r = self.root
        for name in ("mod/a", "spiel/b", "Stellaris/logs", "Stellaris/save games", "Stellaris/x", "steam/workshop/content/1", "frei", "spiel2"):
            (r / name).mkdir(parents=True)
        cfg = {"mod_root": str(r / "mod"), "game_root": str(r / "spiel"), "log_dir": str(r / "Stellaris" / "logs"), "save_root": str(r / "Stellaris" / "save games"), "mod_public": ""}
        with mock.patch.object(sf.locate, "documents", lambda: []):
            got = {name: bool(sf.forbidden(r / name, cfg)) for name in ("mod", "mod/a", "spiel", "spiel/b", "Stellaris/x", "Stellaris", "steam/workshop/content/1", "frei", "spiel2")}
        self.assertEqual([n for n, no in got.items() if not no], ["frei", "spiel2"])


class InTheTool(AppCase):
    def test_change_the_folder(self):
        app = self.app
        app.app_dir = app.CASES.parent
        base = app.CASES.parent
        game, new = write(base / "spiel", OLD, "v4.6.2"), base / "platte"
        new.mkdir()
        v.stands(app).save(game)
        app.show_settings("folders")
        place, gone = app._settings.stands, []

        def wait(done):
            end = time.time() + 20
            while not done() and time.time() < end:
                app.update()
                time.sleep(.01)
            self.assertTrue(done())
        wait(lambda: "1 Stand" in place.lbl.cget("text"))
        self.assertIn(str(base / v.HOME), place.lbl.cget("text"))
        with mock.patch.object(app, "_paths", lambda: (base, game)), mock.patch.object(sf.locate, "documents", lambda: []), \
                mock.patch.object(sf.winhelp, "recycle", lambda files: gone.extend(files) or [f.unlink() for f in files] or True), mock.patch.object(sf.filedialog, "askdirectory", lambda **k: str(new)):
            with mock.patch.object(sf.messagebox, "askyesnocancel", return_value=None):
                place.choose()
            self.assertEqual(app.cfg["stands_dir"], "")
            with mock.patch.object(sf.messagebox, "askyesnocancel", return_value=True), mock.patch.object(sf, "copy", side_effect=OSError("voll")):
                place.choose()
                wait(lambda: not app._busy)
            self.assertEqual((app.cfg["stands_dir"], gone), ("", []))           # ging schief: alles wie vorher
            with mock.patch.object(sf.messagebox, "askyesnocancel", return_value=True):
                place.choose()
                wait(lambda: not app._busy)
            self.assertEqual((app.cfg["stands_dir"], len(gone), len(v.stands(app).all())), (str(new), 1, 1))
            new.rename(base / "abgezogen")
            app.news_page.remind()
            self.assertIn("externen Festplatte", app.news_page.lbl_game.cget("text"))
            place.refresh()
            wait(lambda: "externen Festplatte" in place.lbl.cget("text"))
        app._settings.close()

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
            top, = w.tree.get_children("broken")
            self.assertEqual((w.tree.item(top, "text"), w.tree.index("broken"), w.tree.item("broken", "open")), ("tech_gone", 0, True))
            self.assertNotIn("done", w.tree.get_children())
            self.assertFalse(w.tree.item(v.REST, "open"))
            w.tree.selection_set(w.tree.get_children(v.USED))
            w.show()
            w.make()
        f, = app.CASES.glob("*.json")
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual((d["status"], d["bugreport"]["vars"]["game_version"], d["terms"]), ("Entwurf", "v4.7", "tech_gone"))
        self.assertTrue(w.tree.set("broken|0", "known"))                        # steht jetzt in einem Fall
        w.var_known.set(True)
        w.fill()
        self.assertEqual(w.tree.get_children("broken"), ())
        w.var_known.set(False)
        w.midas()
        win = sweep.show(app)
        self.assertEqual((win.area, [g.kind for g in win.found]), (vf, [vf.GONE]))
        win.destroy()
        write(mod, {"events/m.txt": "country_event = { id = m.1 }\n"})
        with mock.patch.object(app, "_paths", lambda: (mod, game)), mock.patch.object(app, "version", "cccc3333"):
            w.run()
            wait()
        self.assertIn("1 erledigt, 0 geblieben, 0 neu", w.lbl.cget("text"))
        self.assertEqual(w.tree.item(w.tree.get_children("done")[0], "text"), "tech_gone")
        w.destroy()


if __name__ == "__main__":
    unittest.main()

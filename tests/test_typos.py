"""„Meintest du …?“ (typos.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import batch  # noqa: E402
import bugsearch  # noqa: E402
import chain  # noqa: E402
import scanner  # noqa: E402
import typos  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_precheck import loc, write  # noqa: E402


def world(base: Path) -> tuple[Path, Path]:
    mod, game = base / "m", base / "g"
    write(mod, "common/buildings/b.txt", "\n".join(f"building_machine_fabrication_{n} = {{\n\tuses_flag_abc = yes\n}}" for n in range(1, 6)))
    write(mod, "events/x.txt", "country_event = {\n\tid = STH_policy.999\n\ttitle = STH_policy.999.t\n}")
    loc(mod, "x", "english", **{"building_machine_fabrication_1": "Machine Works", "STH_policy.999.t": "Hello"})
    write(game, "common/v.txt", "only_in_vanilla_thing = { a = 1 }")
    return mod, game


class Finding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        mod, game = world(Path(cls.tmp.name))
        index = scanner.build_loc_index(mod, game)
        s = bugsearch.ModSearch(mod, index, game)
        chain._index(s)
        cls.names = typos.Names(s, index, game)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_words_that_look_like_a_key(self):
        text = "building_x_1 und STH_borg.1007. In common/a_b/file_name.txt, l_german, autosave_2250.03.01.sav, $MOD_X_Y$, C:\\x_y\\z, bild_20261225_1.png und normal"
        self.assertEqual(typos.suspects(text), ["STH_borg.1007", "building_x_1"])

    def test_similar_names(self):
        look = lambda t, *known: typos.look(self.names, t, known)
        (got,) = look("Das building_maschine_fabrication_1 fehlt")
        self.assertEqual((got["word"], got["like"][0], len(got["like"])), ("building_maschine_fabrication_1", "building_machine_fabrication_1", 3))
        self.assertEqual(look("STH_polcy.999")[0]["like"], ["STH_policy.999"])
        self.assertEqual(look("ganz_anders_xyz"), [{"word": "ganz_anders_xyz", "like": []}])
        for fine in ("building_machine_fabrication_1", "BUILDING_machine_fabrication_2", "STH_policy.999", "uses_flag_abc", "only_in_vanilla_thing", "Beta7.5 läuft"):
            self.assertEqual(look(fine), [], fine)
        self.assertEqual(look("ganz_anders_xyz", "Ganz_Anders_xyz"), [])


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        mod, game = world(Path(app.CASES).parent)
        app.var_mod.set(str(mod))
        app.var_game.set(str(game))
        app.index = app.search = None
        app.txt_desc.insert("1.0", "building_maschine_fabrication_1 zeigt den falschen Text")
        self.search()

    def wait(self, until):
        end = time.time() + 40

        def poll():
            self.app.after(10, poll) if not until() and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(until())

    def search(self):
        self.app.start_bug_search()
        self.wait(lambda: not self.app._busy)

    def test_hint_and_one_click(self):
        app = self.app
        self.assertEqual(app.typo_panel.winfo_manager(), "pack")
        self.assertIn("building_maschine_fabrication_1 steht im Fall, aber weder in der Mod", app._bug_ctx_text)
        app.take_name("building_maschine_fabrication_1", "building_machine_fabrication_1", False)
        self.wait(lambda: not app._busy)
        self.assertIn("building_maschine_fabrication_1", app.txt_desc.get("1.0", "end"))      # die Beschreibung bleibt
        self.assertIn("building_machine_fabrication_1", app.var_terms.get())
        self.assertNotIn("maschine", app.var_terms.get())
        self.assertIn("## Objekt building_machine_fabrication_1", app._bug_ctx_text)
        self.assertEqual(app.typo_panel.winfo_manager(), "")

    def test_description_only_when_ticked(self):
        app = self.app
        app.var_task.set("Prüfe building_maschine_fabrication_1")
        app.take_name("building_maschine_fabrication_1", "building_machine_fabrication_1", True)
        self.wait(lambda: not app._busy)
        self.assertEqual((app.txt_desc.get("1.0", "end").strip(), app.var_task.get()), ("building_machine_fabrication_1 zeigt den falschen Text", "Prüfe building_machine_fabrication_1"))

    def test_the_missing_key_may_be_the_bug(self):
        app = self.app
        app.leave_name("building_maschine_fabrication_1")
        self.assertEqual(app.typo_panel.winfo_manager(), "")
        self.search()
        self.assertEqual(app._typos, [])
        f = app.CASES / f"{app.case_id()}.json"
        app.new_case()
        self.assertEqual(app._typos_ok, [])
        app._load_case(f)
        self.assertEqual(app._typos_ok, ["building_maschine_fabrication_1"])

    def test_hint_is_kept_with_the_case(self):
        app = self.app
        f = app.CASES / f"{app.case_id()}.json"
        self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["typos"][0]["like"][0], "building_machine_fabrication_1")
        app.new_case()
        self.assertEqual(app.typo_panel.winfo_manager(), "")
        app._load_case(f)
        self.assertEqual(app.typo_panel.winfo_manager(), "pack")

    def test_a_series_does_not_ask(self):
        app = self.app
        app._bug_ctx_text = ""
        app.save_case()
        c = app.known.read(app.CASES / f"{app.case_id()}.json")
        with mock.patch.object(app, "analyse_bug", lambda *a, **k: setattr(app, "_result", "belegt")):
            b = batch.Batch(app, [c], [], "ollama")
            self.wait(lambda: app.batch is None)
        self.assertIn("⚠ building_maschine_fabrication_1 gibt es nicht (ähnlich: building_machine_fabrication_1)", b.list.set(c.id, "result"))


if __name__ == "__main__":
    unittest.main()

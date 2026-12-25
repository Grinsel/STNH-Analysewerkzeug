"""Vorprüfung ohne KI (precheck.py). Start: python -m unittest discover tests"""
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
import gui  # noqa: E402
import precheck  # noqa: E402
import scanner  # noqa: E402
from appcase import AppCase  # noqa: E402

LANGS = ("english", "german", "french", "polish", "russian", "spanish", "braz_por")


def write(root: Path, rel: str, text: str):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8-sig")


def loc(root: Path, name: str, lang: str, **texts):
    write(root, f"localisation/{lang}/{name}_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in texts.items()))


def worlds(base: Path) -> tuple[Path, Path]:
    """Kleine Mod und kleines Grundspiel nach den Prüffällen aus dem Auftrag."""
    mod, game = base / "m", base / "g"
    write(game, "common/scripted_loc/00_loc.txt", "defined_text = {\n\tname =  GetMindDesc\n}\ndefined_text = {\n\tname = GetRefiners\n}\ndefined_text = { name = GetKept }")
    write(game, "common/scripted_loc/01_loc.txt", "defined_text = { name = GetVanillaOnly }")
    write(mod, "common/scripted_loc/00_loc.txt", "defined_text = { name = GetKept }\n# name = GetMindDesc")
    loc(game, "g", "english", greet="Hello [Root.GetName|U]", x="[GetMindDesc]")
    for lang in ("english", "german"):
        loc(mod, "m", lang, ap_mind_desc="[GetMindDesc]", mod_refiners_mult="Aus $refiner_plural$", refiner_plural="[Root.GetRefiners]", tech_ok_desc="[GetKept] [GetVanillaOnly] [This.GetName] [concept_a]",
            tech_typo_desc="Der [GetRutlerTitle]", tech_loop_a="$tech_loop_b$", tech_loop_b="$tech_loop_a$")
    write(mod, "common/ascension_perks/a.txt", "ap_mind = {\n\tpotential = { can_study = yes }\n}")
    write(mod, "common/technology/t.txt", "tech_ok = { cost = 1 }\ntech_typo = { cost = 1 }")
    write(mod, "common/buildings/b.txt", "building_depot_1 = {\n\tcost = 1\n\tpotential = {\n\t\texists = owner\n\t\towner = { has_drone_authority = yes }\n\t}\n\tdestroy_trigger = { NOT = { has_drone_authority = yes } }\n\ton_built = { not_a_condition = yes }\n}")
    write(mod, "common/scripted_triggers/s.txt", "has_drone_authority = {\n\thas_drone_uncached = yes\n}\nhas_drone_uncached = {\n\tOR = {\n\t\thas_country_flag = undine_vanguard # Kommentar\n\t\tround_and_round = no\n\t}\n}\n"
          "round_and_round = { has_drone_authority = yes }\nnot_a_condition = { always = yes }\ncan_study = { has_technology = tech_ok }")
    return mod, game


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.mod, cls.game = worlds(Path(cls.tmp.name))
        cls.index = scanner.build_loc_index(cls.mod, cls.game)
        cls.s = bugsearch.ModSearch(cls.mod, cls.index, cls.game)
        chain._index(cls.s)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_(self, said, text_issue=True, own=(), loose=()):
        return precheck.run(self.s, self.index, chain.resolve_keys(self.s, said), list(own), list(loose), said, text_issue, self.game)

    def test_command_from_a_replaced_file(self):
        """Prüffälle: der Befehl steht nur in einer Datei des Grundspiels, die die Mod ersetzt, auch über $…$ hinweg."""
        for said, command, way in (("ap_mind_desc ist leer", "GetMindDesc", "ap_mind_desc"), ("ap_mind hat keine Beschreibung", "GetMindDesc", "ap_mind_desc"),
                                   ("mod_refiners_mult hat leere Klammern", "GetRefiners", "mod_refiners_mult → refiner_plural")):
            (fact,), _ = self.run_(said)
            self.assertTrue(fact.startswith(f"Textbefehl [{command}] in {way} (EN/DE): Definiert ist der Befehl nur im Grundspiel (common/scripted_loc/00_loc.txt:"), fact)
            self.assertIn("bleibt die Stelle leer", fact)

    def test_commands_that_exist(self):
        self.assertEqual(self.run_("tech_ok_desc")[0], [])                                    # Mod, übriges Grundspiel, vom Spiel selbst
        self.assertEqual(self.run_("tech_loop_a")[0], [])                                     # dreht sich nicht im Kreis
        (fact,), _ = self.run_("tech_typo_desc")
        self.assertIn("weder in der Mod noch im Grundspiel definiert", fact)
        self.assertIn("vermutlich leer", fact)

    def test_without_the_base_game_nothing_is_claimed(self):
        self.assertEqual(precheck.Commands(self.mod, None).missing("GetMindDesc"), "")

    def test_only_certain_and_fitting_things_become_facts(self):
        facts, part = self.run_("ap_mind geht nicht", text_issue=False)
        self.assertEqual(facts, [])
        self.assertIn("Nebenbei", part)
        facts, part = self.run_("ein Text fehlt", loose=["ap_mind_desc"])                     # klang nur ähnlich
        self.assertEqual(facts, [])
        self.assertIn("GetMindDesc", part)

    def test_conditions_down_to_the_last_step(self):
        _, part = self.run_("building_depot_1 fehlt", text_issue=False)
        self.assertIn("fragt in potential (Zeile 5), destroy_trigger (Zeile 7) nach has_drone_authority", part)
        self.assertIn("has_drone_uncached (common/scripted_triggers/s.txt:4): has_drone_uncached = { OR = { has_country_flag = undine_vanguard round_and_round = no } }", part)
        self.assertEqual(part.count("round_and_round (common"), 1)
        self.assertNotIn("not_a_condition", part)

    def test_space_is_limited(self):
        self.assertIn(precheck.NOTHING, self.run_("nichts")[1])
        long = precheck._fit(["### a\n" + "x\n" * 3000, "### b\n" + "y\n" * 3000, "### c\n" + "z\n" * 3000])
        self.assertLess(len(long), precheck.ROOM + 300)
        self.assertIn("### a", long)
        self.assertNotIn("### c", long)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        mod, game = worlds(Path(app.CASES).parent)
        app.var_mod.set(str(mod))
        app.var_game.set(str(game))
        app.index = app.search = None

    def wait(self, until):
        end = time.time() + 30

        def poll():
            self.app.after(10, poll) if not until() and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(until())

    def search(self, text):
        app = self.app
        app.new_case()
        app.txt_desc.insert("1.0", text)
        app.start_bug_search()
        self.wait(lambda: not app._busy)
        return app._bug_ctx_text

    def test_it_is_in_the_findings_and_goes_to_the_ai(self):
        app = self.app
        ctx = self.search("Der Text ap_mind_desc fehlt")
        self.assertIn(precheck.HEAD, ctx)
        self.assertIn("Textbefehl [GetMindDesc]", ctx.split(precheck.HEAD)[0])                # oben bei den gesicherten Befunden
        self.assertTrue(any("GetMindDesc" in f for f in app._bug_facts))
        self.assertIn("undine_vanguard", self.search("building_depot_1 lässt sich nicht bauen"))

    def test_a_failure_does_not_stop_the_search(self):
        with mock.patch.object(precheck, "run", side_effect=ValueError("x")):
            self.assertIn("building_depot_1", self.search("building_depot_1 lässt sich nicht bauen"))

    def test_older_drafts_are_searched_again_in_a_series(self):
        app = self.app
        self.search("building_depot_1 lässt sich nicht bauen")
        app._bug_ctx_text = "alte Fundstellen"
        app.save_case()
        case = app.known.read(app.CASES / f"{app.case_id()}.json")
        with mock.patch.object(app, "analyse_bug", lambda *a, **k: setattr(app, "_result", "belegt")):
            batch.Batch(app, [case], [], "ollama")
            self.wait(lambda: app.batch is None)
        app.open_case_file(case.file)
        self.assertNotIn("alte Fundstellen", app._bug_ctx_text)


if __name__ == "__main__":
    unittest.main()

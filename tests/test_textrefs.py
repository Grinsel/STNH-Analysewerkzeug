"""Großprüfung der Verweise in Texten (textrefs.py). Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import scanner  # noqa: E402
import sweep  # noqa: E402
import textrefs as tr  # noqa: E402
from appcase import AppCase  # noqa: E402

LINES = {
    "common/buildings/a.txt": "building_good = { potential = { exists = owner } }\nbuilding_off = { potential = { always = no } }\nbuilding_new_school = { }",
    "common/traits/a.txt": "trait_fine = { }\ntrait_shiny_fur = { }",
    "common/pop_jobs/a.txt": "farmer = { }",
    "common/policies/a.txt": "economic_policy = { option = { name = economic_policy_civilian } option = { name = economic_policy_military } }",
    "common/governments/authorities/a.txt": "auth_x = { }",
    "common/game_concepts/a.txt": "concept_fleet = { alias = { concept_navy } }",
    "events/e.txt": "desc = own_1 desc = own_2 desc = own_3 desc = own_4 desc = own_5 desc = own_6 desc = old_1 text = tip_x"}
EN = {"own_1": "['building:building_good'] ['trait:trait_fine'] ['job:job_farmer_plural'] ['policy:economic_policy:economic_policy_civilian'] ['authority:auth_x:auth_y'] ['concept_navy'] ['concept_fleet_plural', a fleet] $own_2$ $NAME$ $building_good$",
      "own_2": "['building:building_off'] ['building:building_old_school'] ['policy:economic_policy:economic_policy_gone'] ['concept_navi']",
      "own_3": "$TITLE$ costs $mod_armies_upkeep_mult$", "own_4": "$mod_nothing_mult$ $MOD_NOTHING$ $VALUE$", "own_5": "['trait:trait_shiny_furr'] ['alien:thing'] ['trait:$TRAIT$']", "own_6": "$first.contact$",
      "old_1": "['building:building_vanilla']", "nobody_reads_this": "['building:building_gone']", "mod_armies_upkeep_mult": "Upkeep", "building_old_school": "School", "building_new_school": "School"}
DE = EN | {"own_3": "$TITEL$ kostet $mod_armen_upkeep_mult$", "own_6": "$erster.Kontakt$"}


def world(root: Path):
    (root / "localisation/english").mkdir(parents=True)
    (root / "localisation/english/a_l_english.yml").write_text("l_english:\n old_1:0 \"['building:building_vanilla']\"\n", encoding="utf-8-sig")
    (root / "localisation/german").mkdir(parents=True)
    (root / "localisation/german/a_l_german.yml").write_text("l_german:\n old_1:0 \"['building:building_vanilla']\"\n", encoding="utf-8-sig")
    entry = lambda d, f: {k: scanner.LocEntry(k, v, f, n, "mod") for n, (k, v) in enumerate(d.items(), 1)}
    index = SimpleNamespace(entries={"english": entry(EN, "en.yml"), "german": entry(DE, "de.yml")}, lower={"english": {k.lower(): k for k in EN}}, vanilla_refs={"first.contact"})
    return tr.build(SimpleNamespace(lines={k: v.splitlines() for k, v in LINES.items()}, vanilla=set()), index, root)


class Rules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            cls.w = world(Path(d))
        cls.found = tr.sure(cls.w)

    def of(self, key):
        return {(f.kind, f.cause) for f in self.found if f.key == key}

    def test_what_is_right_stays_quiet(self):
        self.assertEqual(self.of("own_1"), set())

    def test_missing_and_disabled(self):
        self.assertEqual(self.of("own_2"), {(tr.OFF, "building:building_off"), (tr.GONE, "building:building_old_school"), (tr.GONE, "policy:economic_policy:economic_policy_gone"), (tr.GONE, "concept_navi")})

    def test_mistakes_in_the_translation(self):
        self.assertEqual(self.of("own_3"), {(tr.WRONG, "TITEL"), (tr.WRONG, "mod_armen_upkeep_mult")})
        self.assertEqual(self.of("own_6"), {(tr.WRONG, "erster.Kontakt")})
        f = next(f for f in self.found if f.cause == "TITEL")
        self.assertIn("$TITLE$", f.note)
        self.assertEqual(f.place, "de.yml:3")

    def test_placeholders_of_the_game_are_fine(self):
        self.assertEqual(self.of("own_4"), {(tr.NO_TEXT, "mod_nothing_mult"), (tr.NO_TEXT, "MOD_NOTHING")})

    def test_unknown_kinds_are_counted_not_guessed(self):
        self.assertEqual(self.of("own_5"), {(tr.GONE, "trait:trait_shiny_furr")})
        self.assertEqual(self.w.skipped, 2)

    def test_what_was_meant(self):
        note = {f.cause: f.note for f in self.found}
        self.assertIn("building_new_school", note["building:building_old_school"])      # derselbe Name im Spiel
        self.assertIn("trait_shiny_fur", note["trait:trait_shiny_furr"])                # vertippt
        self.assertIn("concept_navy", note["concept_navi"])

    def test_only_own_texts_that_are_shown_are_certain(self):
        level = {f.cause: (f.level, f.note) for f in self.found}
        self.assertEqual(level["building:building_off"][0], tr.SURE)
        self.assertEqual(level["building:building_vanilla"][0], tr.MAYBE)
        self.assertIn("Grundspiel", level["building:building_vanilla"][1])
        self.assertEqual(level["building:building_gone"][0], tr.MAYBE)
        self.assertIn("nirgends zu sehen", level["building:building_gone"][1])


class InTheWindow(AppCase):
    def test_area_without_local_ai(self):
        win = sweep.show(self.app)
        win.cmb_area.current(list(sweep.AREAS).index("texts"))
        win.load()
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sweep.State, "save"):
            win.state_.checked(tr, world(Path(d)), "aaaa1111")
        win.regroup()
        win.tell_state()
        win._look()
        self.assertEqual((str(win.btn_ai.cget("state")), str(win.btn_sure.cget("state"))), ("disabled", "normal"))
        self.assertIn("Mehr braucht es in diesem Bereich nicht", win.var_state.get())
        self.assertIn("unbekannt ist oder erst das Spiel sie einsetzt: 2.", win.var_state.get())
        self.assertEqual(win.kinds, ["alle", *tr.KINDS])
        g = next(g for g in win.found if g.cause == "TITEL")
        self.assertEqual((g.level, g.title), ("sicher", "own_3"))
        d = sweep.draft(tr, g, "aaaa1111", "beta")
        self.assertIn("de.yml", d["bugreport"]["vars"]["what_where"])
        self.assertIn("$TITLE$", d["bugreport"]["txt"]["problem"])


if __name__ == "__main__":
    unittest.main()

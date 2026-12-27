"""Stufenaufstieg der Anführer (levelup.py), ohne KI und ohne Spiel. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import levelup as lu  # noqa: E402
import traits as tr  # noqa: E402

SUBS = "".join(f"subclass_{c}_a = {{ leader_trait_type = subclass leader_class = {{ {c} }} }}\n" for c in lu.CLASSES)
POOL = "".join(f"early_{c}_{n} = {{ leader_class = {{ {c} }} }}\nvet_{c}_{n} = {{ leader_trait_type = veteran leader_class = {{ {c} }} leader_potential_add = {{ has_trait = subclass_{c}_a }} }}\n"
               f"fate_{c}_{n} = {{ leader_trait_type = destiny leader_class = {{ {c} }} }}\n" for c in lu.CLASSES for n in "xy")
FULL = SUBS + POOL


def found(script, lines=None, old=(), weight=lambda t: None):
    files = {"common/traits/a.txt": script.splitlines(), **{k: v.splitlines() for k, v in (lines or {}).items()}}
    return {(f.key, f.cause.split()[0]) for f in lu.sure(tr.collect(files), files, weight, old)}


class Conditions(unittest.TestCase):
    def test_true_false_and_unknown(self):
        def ask(text, has=()):
            _, body, *_ = tr.parse(f"x = {{ {text} }}")[0]
            return lu.holds(body, lu.EMPIRES["Undine"], set(has), {"subclass_a", "subclass_b"})
        for text, want in (("owner = { is_undine_empire = yes }", True), ("owner = { is_undine_empire = no }", False), ("has_civic = x", None), ("NOT = { is_undine_empire = yes }", False), ("NOR = { is_undine_empire = no has_civic = x }", None),
                           ("OR = { is_undine_empire = no has_civic = x }", None), ("OR = { is_undine_empire = yes has_civic = x }", True), ("NAND = { is_undine_empire = no has_civic = x }", True), ("has_trait = subclass_a", True),
                           ("has_trait = subclass_b", False), ("has_trait = irgendwas", None), ("exists = owner", True), ("has_civic = x is_undine_empire = no", False), ("always = no", False), ("any_owned_planet = { x = y }", None)):
            self.assertIs(ask(text, ("subclass_a",)), want, text)


class Levels(unittest.TestCase):
    def test_enough_to_choose(self):
        self.assertEqual(found(FULL), set())

    def test_nothing_to_choose(self):
        self.assertEqual(found(FULL.replace("fate_scientist_x = {", "fate_scientist_x = { randomized = no", 1).replace("fate_scientist_y = {", "fate_scientist_y = { randomized = no", 1), {"events/e.txt": "add_trait = fate_scientist_x add_trait = fate_scientist_y"}),
                         {("subclass_scientist_a", "destiny")})
        self.assertEqual(found(FULL, weight=lambda t: 0 if t.key == "vet_official_x" else None), {("subclass_official_a", "veteran")})
        self.assertIn(("subclass_commander_a", "früh"), found(FULL.replace("early_commander_x", "early_official_z").replace("early_official_z = { leader_class = { commander }", "early_official_z = { leader_class = { official }")))

    def test_empty_only_for_one_empire(self):
        script = FULL.replace("subclass_commander_a = {", "subclass_commander_a = { leader_potential_add = { owner = { is_undine_empire = no } }")
        files = {"common/traits/a.txt": script.splitlines()}
        got = [f.note for f in lu.sure(tr.collect(files), files, lambda t: None)]
        self.assertEqual(len(got), 1, got)
        self.assertTrue(got[0].startswith("Undine, Kommandanten: Auf Stufe 4"))

    def test_tiers(self):
        good = "a = { leader_class = { official } }\na_2 = { leader_class = { official } replace_traits = { a } }\na_3 = { leader_class = { official } replace_traits = { a_2 } }"
        self.assertEqual(found(good), set())
        self.assertEqual(found(good.replace("replace_traits = { a_2 }", "replace_traits = { weg }")), {("a_3", "ersetzt")})
        self.assertEqual(found(good.replace("replace_traits = { a_2 }", "")), {("a_3", "kette")})
        self.assertEqual(found(good.replace("a_3 = { leader_class = { official }", "a_3 = { leader_class = { official scientist }")), {("a_3", "klasse")})

    def test_never(self):
        script = "a = { leader_class = { official } randomized = no }\nb = { leader_class = { official } randomized = no }\n"
        self.assertEqual(found(script), {("a", "nie"), ("b", "nie")})
        self.assertEqual(found(script.replace("a =", "leader_trait_x_a =").replace("b =", "leader_trait_x_b ="), {"common/scripted_effects/e.txt": "add_trait = leader_trait_$KIND$_a"}), {("leader_trait_x_b", "nie")})      # zusammengesetzt vergeben
        self.assertEqual(found("trait_a = { leader_class = { official } randomized = no }", {"events/e.txt": "add_trait = trait_a"}), set())
        files = {"common/traits/a.txt": script.splitlines()}
        self.assertEqual(len({f.cause for f in lu.sure(tr.collect(files), files, lambda t: None, {"a", "b"})}), 1)      # Reste aus dem Grundspiel sind eine Zeile
        wrong = SUBS + "leader_trait_z = { leader_class = { scientist } leader_potential_add = { has_trait = subclass_official_a } }"
        self.assertIn(("leader_trait_z", "nie"), found(wrong))


class Weights(unittest.TestCase):
    """R8: Für eine Kombination aus Klasse, Reichsart und Ratssitz bleibt keine Unterklasse mit einem Gewicht über 0."""
    AWAY = "ai_weight = { modifier = { is_councilor = yes factor = @none } modifier = { is_councilor = no factor = 2 } }"
    SCRIPT = f"""
subclass_guide = {{ leader_trait_type = subclass leader_class = {{ official }} leader_potential_add = {{ isBajoranReligiousLeader = yes }} }}
subclass_governor = {{ leader_trait_type = subclass leader_class = {{ official }} {AWAY} }}
subclass_speaker = {{ leader_trait_type = subclass leader_class = {{ official }} leader_potential_add = {{ NAND = {{ exists = owner owner = {{ is_gestalt = yes }} }} }} }}
subclass_admiral = {{ leader_trait_type = subclass leader_class = {{ commander }} ai_weight = {{ modifier = {{ has_civic = x factor = 0 }} }} }}
"""

    def seats(self, script):
        return lu.seats(tr.collect({"common/traits/a.txt": script.splitlines()}), {"@none": "0"})

    def test_only_officials_on_the_council_of_a_gestalt_empire(self):
        got = self.seats(self.SCRIPT)
        self.assertEqual({k for k in got if k[0] != "Undine"}, {("Gestaltbewusstsein", "official", True)})      # was offen ist (has_civic), zählt zugunsten der Mod
        self.assertEqual(self.seats(self.SCRIPT.replace("factor = @none", "factor = 0.1")), {})
        files = {"common/traits/a.txt": self.SCRIPT.splitlines()}
        items = tr.collect(files)
        note = lambda old: [f.note for f in lu.sure(items, files, lambda t: None, old, {"@none": "0"}, {"@none": "0"}) if f.cause.startswith("gewicht")]
        self.assertTrue(note({})[0].startswith("Gestaltbewusstsein, Beamte im Rat: "))
        self.assertEqual(note(items), [])                                                      # im Grundspiel genauso


if __name__ == "__main__":
    unittest.main()

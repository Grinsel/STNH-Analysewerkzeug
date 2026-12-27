"""Wer bekommt eine Eigenschaft, darf er sie haben, und gibt es sie? (classfit.py) Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import classfit as cf  # noqa: E402
import scanner  # noqa: E402
import sweep  # noqa: E402
import traits  # noqa: E402

TRAITS = """
leader_trait_army_veteran = { leader_class = { official } planet_modifier = { x_mult = 1 } }
leader_trait_hero = { leader_class = { commander legend } modifier = { x_mult = 1 } randomized = no }
leader_trait_any = { modifier = { x_mult = 1 } leader_trait_type = positive }
# leader_trait_curator = {
#	leader_class = { scientist }
# }
"""
EVENTS = """
country_event = {
	id = STH_a.1
	immediate = {
		create_leader = {
			class = scientist
			name = "Khan Noonien Singh"
			traits = {
				trait = leader_trait_army_veteran
				trait = leader_trait_hero # Kommentar: trait = leader_trait_gibt_es_nicht
				trait = random_traits
				0 = leader_trait_any
				trait = leader_trait_$NAME$
			}
		}
		create_leader = { class = general traits = { trait = leader_trait_hero trait = leader_trait_army_veteran } }
		create_leader = { class = random_ruler traits = { trait = leader_trait_army_veteran } }
		create_leader = { class = $CLASS$ traits = { trait = leader_trait_army_veteran } }
		add_trait = { trait = leader_trait_curator show_message = no }
		add_trait = trait_strong
		add_traits_at_start_of_list = yes
		if = { limit = { has_trait = leader_trait_never_given } }
	}
}
"""


class Fits(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "events").mkdir()
        (self.root / "events" / "taken.txt").write_text("", encoding="utf-8")
        self.w = self.world()

    def world(self, **files):
        lines = {"common/traits/a.txt": TRAITS.splitlines(), "common/traits/species.txt": ["trait_strong = { cost = 1 }"], "events/STH_a.txt": EVENTS.splitlines()} | {k.replace("__", "/") + ".txt": v.splitlines() for k, v in files.items()}
        return traits.build(SimpleNamespace(lines=lines, vanilla=set()), SimpleNamespace(entries={"english": {}, "german": {}}), self.root)

    def found(self, w, kind):
        return [f for f in traits.sure(w) if f.kind == kind]

    def test_the_class_may_not_have_it(self):
        got = self.found(self.w, cf.KLASSE)
        self.assertEqual([(f.key, f.cause.split()[-1], f.place, f.level) for f in got],
                         [("leader_trait_army_veteran", "scientist", "events/STH_a.txt:5", "sicher"), ("leader_trait_hero", "scientist", "events/STH_a.txt:5", "sicher"), ("leader_trait_army_veteran", "commander", "events/STH_a.txt:16", "sicher")])      # general gilt als commander, random_ruler und $CLASS$ stehen nicht fest
        self.assertIn("Khan Noonien Singh wird als Forscher angelegt", got[0].note)
        self.assertIn("nur für Kommandanten · legendäre Anführer", got[1].note)

    def test_given_but_not_defined(self):
        got, = self.found(self.w, cf.FEHLT)                                                    # auskommentiert zählt nicht als definiert, Spezies schon
        self.assertEqual((got.key, got.level, got.place), ("leader_trait_curator", "sicher", "events/STH_a.txt:19"))
        w = self.world(events__taken="a = { add_trait = leader_trait_lost }")
        self.assertEqual([(f.key, f.level) for f in self.found(w, cf.FEHLT)], [("leader_trait_curator", "sicher"), ("leader_trait_lost", "Verdacht")])      # Datei aus dem Grundspiel: nur ein Verdacht

    def test_the_file_of_the_mod_replaces_the_one_of_the_game(self):
        (self.root / "common" / "traits").mkdir(parents=True)
        (self.root / "common" / "traits" / "a.txt").write_text("leader_trait_curator = { leader_class = { scientist } modifier = { x = 1 } }", encoding="utf-8")
        self.assertEqual(len(self.found(self.world(), cf.FEHLT)), 1)
        lines = self.w.lines | {"common/traits/z.txt": ["leader_trait_curator = { leader_class = { scientist } modifier = { x = 1 } }"]}      # eine eigene Datei des Grundspiels wird daneben geladen
        w = traits.build(SimpleNamespace(lines=lines, vanilla={"common/traits/z.txt"}), SimpleNamespace(entries=self.w.texts), self.root)
        self.assertEqual(self.found(w, cf.FEHLT), [])
        self.assertNotIn("leader_trait_curator", w.traits)

    def test_one_row_per_trait_and_class_with_all_places(self):
        w = self.world(events__STH_b="a = { create_leader = { class = scientist name = Zwei traits = { trait = leader_trait_hero } } }")
        st = sweep.State(self.root / "s.json")
        st.checked(traits, w, "v")
        g = next(g for g in sweep.groups(traits, sweep.State(st.file)) if g.kind == cf.KLASSE and "hero" in g.cause)
        self.assertEqual([r["place"] for r in g.rows], ["events/STH_a.txt:5", "events/STH_b.txt:1"])
        gone = next(g for g in sweep.groups(traits, st) if g.kind == cf.FEHLT)
        self.assertEqual((gone.title, bool(gone.rows[0]["mark"])), ("leader_trait_curator", True))
        self.assertIn("leader_trait_curator", sweep.second_prompt(traits, w, [gone]))          # auch wozu es keinen Eintrag gibt
        self.assertIn("events/STH_b.txt:1", sweep.draft(traits, g, "v", "beta")["bugreport"]["txt"]["problem"])

    def test_broken_scripts_end(self):
        for text in ("}}}}", "create_leader = {", "a = { b = ", "create_leader = { traits = { trait = } }", "{ " * 5000, "a = { " * 5000 + "add_trait = x"):
            cf.given({"events/x.txt": [text]})


DOUBTS = """
subclass_medic = { leader_trait_type = subclass leader_class = { scientist } custom_tooltip = x }
crew = { leader_class = { commander official scientist } planet_modifier = { x_mult = 1 } }
crew_2 = { leader_class = { commander } replace_traits = { crew } planet_modifier = { x_mult = 1 } }
given = { leader_class = { commander official } planet_modifier = { x_mult = 1 } }
given_2 = { leader_class = { commander } replace_traits = { given } planet_modifier = { x_mult = 1 } randomized = no }
doctor = { leader_class = { scientist official } planet_modifier = { x_mult = 1 } leader_potential_add = { has_trait = subclass_medic } }
other = { leader_class = { scientist official } planet_modifier = { x_mult = 1 } leader_potential_add = { NOT = { has_trait = subclass_medic } } triggered_modifier = { potential = { leader_class = scientist } x = 1 } }
nobody = { leader_class = { scientist official } planet_modifier = { x_mult = 1 } leader_potential_add = { always = no } }
gunner = { leader_class = { commander official scientist } fleet_modifier = { ship_weapon_damage = 0.1 } modifier = { ship_hull_mult = 0.1 } }
gunner_council = { leader_class = { commander official } fleet_modifier = { ship_weapon_damage = 0.1 } councilor_modifier = { x = 1 } }
trooper = { leader_class = { commander scientist } army_modifier = { army_damage_mult = 0.1 } }
painted = { inline_script = { script = trait/icon CLASS = scientist } leader_class = { official } planet_modifier = { x_mult = 1 } }
painted_all = { inline_script = { script = trait/icon CLASS = leader } leader_class = { official } planet_modifier = { x_mult = 1 } }
only_science = { leader_class = { scientist } planet_modifier = { x_mult = 1 } }
only_command = { leader_class = { commander } planet_modifier = { x_mult = 1 } }
"""
LATER = """
country_event = { id = x.1 immediate = {
	random_owned_leader = { limit = { leader_class = commander } add_trait = { trait = only_science } add_trait = only_command
		if = { limit = { has_trait = y } add_trait = only_science } }
	random_owned_leader = { limit = { leader_class = commander } change_leader_class = scientist add_trait = only_science
		add_trait = only_command
		owner = { random_owned_leader = { add_trait = only_command } } }
	random_owned_leader = { limit = { NOT = { leader_class = commander } } add_trait = only_science }
	random_owned_leader = { limit = { OR = { leader_class = commander leader_class = scientist } } add_trait = only_science }
	create_leader = { class = official effect = { add_trait = only_science } }
} }
"""


class OnlyDoubts(Fits):
    """R3 bis R7"""

    def doubts(self, game=""):
        folder = self.root / "common" / "traits"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "a.txt").write_text(game, encoding="utf-8")
        lines = {"common/traits/a.txt": DOUBTS.splitlines(), "events/x.txt": LATER.splitlines()}
        w = traits.build(SimpleNamespace(lines=lines, vanilla=set()), SimpleNamespace(entries={"english": {}, "german": {}}), self.root)
        got = [f for f in traits.sure(w) if f.kind == cf.KLASSE]
        self.assertEqual({f.level for f in got}, {"Verdacht"})
        return got

    def test_each_rule_and_its_exceptions(self):
        got = {}
        for f in self.doubts():
            got.setdefault(f.cause.split()[0], []).append((f.key, f.note))
        self.assertEqual({k: sorted({key for key, _ in v}) for k, v in got.items()},
                         {"stufe": ["crew_2"], "bedingung": ["doctor"], "nutzlos": ["gunner", "trooper"], "symbol": ["painted"], "später": ["only_command", "only_science"]})
        self.assertIn("auch für Beamte · Forscher", got["stufe"][0][1])
        self.assertIn("auch für Beamte, ihre", got["bedingung"][0][1])
        self.assertEqual([("Beamte" in n, "Forscher" in n) for _, n in sorted(got["nutzlos"])], [(True, False), (False, True)])      # Kampfwerte beim Forscher sind gewollt, Armeen führt er nicht

    def test_the_class_after_the_change_counts(self):
        self.assertEqual(sorted((f.key, f.place, f.cause.split()[-1]) for f in self.doubts() if f.cause.startswith("später")),
                         [("only_command", "events/x.txt:6", "scientist"), ("only_science", "events/x.txt:10", "official"), ("only_science", "events/x.txt:3", "commander"), ("only_science", "events/x.txt:4", "commander")])

    def test_the_same_in_the_base_game_does_not_count(self):
        self.assertEqual({f.cause.split()[0] for f in self.doubts(DOUBTS)}, {"später"})        # Skripte der Mod bleiben


for _name in [n for n in dir(Fits) if n.startswith("test_")]:                                  # die laufen schon oben
    setattr(OnlyDoubts, _name, None)


if __name__ == "__main__":
    unittest.main()

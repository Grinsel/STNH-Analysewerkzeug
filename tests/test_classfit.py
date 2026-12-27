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


if __name__ == "__main__":
    unittest.main()

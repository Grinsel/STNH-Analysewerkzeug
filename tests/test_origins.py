"""Bereich „Ursprünge“ der Großprüfung (origins.py), ohne KI und ohne Spiel. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import civics  # noqa: E402
import origins as og  # noqa: E402
import scanner  # noqa: E402

BASE = {"common/solar_system_initializers/s.txt": "home = { name = x }", "common/traits/t.txt": "trait_a = { }", "common/technology/t.txt": "tech_a = { }", "common/buildings/b.txt": "building_a = { }",
        "common/governments/g.txt": "gov_a = { }", "common/governments/authorities/a.txt": "auth_a = { }", "common/ethics/e.txt": "ethic_a = { }", "common/species_classes/s.txt": "HUM = { }", "common/planet_classes/p.txt": "pc_a = { }",
        "events/game_start.txt": "country_event = { id = start.1 trigger = { has_country_flag = flag_a } }"}
LAND = """fed = {
	origin = origin_a authority = auth_a government = gov_a initializer = home civics = { civic_a } ethic = ethic_a planet_class = pc_a
	species = { class = HUM trait = trait_a } species_class = HUM
}"""


def world(origin, others=None, land=LAND, texts=None):
    files = BASE | {"common/governments/civics/c.txt": origin + "\ncivic_a = { modifier = { x_mult = 1 } }", "prescripted_countries/p.txt": land} | (others or {})
    en = {"origin_a": "Explorers", "origin_a_desc": "They explore.", "TIP": "Gives something"} | (texts or {})
    entry = lambda d: {k: scanner.LocEntry(k, v, "l.yml", 1, "mod") for k, v in d.items()}
    return og.make({k: v.splitlines() for k, v in files.items()}, set(), {"english": entry(en), "german": entry({k: v + " (de)" for k, v in en.items()})}, {})


def origin(more=""):
    return f"origin_a = {{ is_origin = yes description = TIP modifier = {{ x_mult = 1 }} {more} }}"


class Origins(unittest.TestCase):
    def found(self, w):
        return {(f.level, f.kind, f.key, f.cause) for f in og.sure(w)}

    def test_nothing_wrong(self):
        w = world(origin("initializers = { home } flags = { flag_a } traits = { trait = trait_a }"))
        self.assertEqual(og.sure(w), [])
        self.assertEqual((set(w.items), w.countries), ({"origin_a", "fed"}, {"fed"}))          # Staatselemente gehören in ihren eigenen Bereich
        self.assertEqual([t.key for t in w.items.values() if og.asks(w, t)], ["origin_a"])

    def test_the_start(self):
        w = world(origin("initializers = { weg } flags = { niemand } traits = { trait = trait_weg }"))
        self.assertEqual(self.found(w), {("sicher", og.START, "origin_a", "system weg"), ("sicher", og.START, "origin_a", "eigenschaft trait_weg"), (og.MAYBE, og.START, "origin_a", "flagge niemand")})

    def test_what_the_empire_gets(self):
        gifts = "on_game_start_country = { if = { limit = { has_origin = origin_a } give_technology = { tech = %s } add_building = %s country_event = { id = %s } } }"
        w = world(origin(), {"common/on_actions/a.txt": gifts % ("tech_a", "building_a", "start.1")})
        self.assertEqual(og.sure(w), [])
        self.assertIn("tech_a", og.tell(w, w.items["origin_a"]))
        w = world(origin(), {"common/on_actions/a.txt": gifts % ("tech_weg", "building_a", "start.1")})
        self.assertEqual(self.found(w), {("sicher", og.START, "origin_a", "start tech_weg")})

    def test_every_reference_of_a_given_empire(self):
        self.assertEqual(self.found(world(origin(), land=LAND.replace("initializer = home", 'initializer = ""'))), set())      # leer heißt zufällig
        for name, value in (("origin", "origin_a"), ("authority", "auth_a"), ("government", "gov_a"), ("initializer", "home"), ("ethic", "ethic_a"), ("planet_class", "pc_a"), ("trait", "trait_a"), ("species_class", "HUM")):
            w = world(origin(), land=LAND.replace(f"{name} = {value}", f"{name} = weg"))
            self.assertEqual(self.found(w), {("sicher", og.REICH, "fed", f"{name} weg")}, name)
        self.assertEqual(self.found(world(origin(), land=LAND.replace("{ civic_a }", "{ civic_a civic_weg }"))), {("sicher", og.REICH, "fed", "civics civic_weg")})

    def test_no_effect(self):
        idle = origin().replace("modifier = { x_mult = 1 }", "")
        self.assertEqual(self.found(world(idle)), {(og.MAYBE, civics.WIRKUNG, "origin_a", "origin_a")})
        self.assertEqual(self.found(world(idle, {"events/e.txt": "country_event = { id = a.1 trigger = { has_origin = origin_a } }"})), set())

    def test_civics_stay_as_they_were(self):
        """Die gespeicherten Ergebnisse der Staatselemente bleiben gültig: Nach Ursprüngen wird dort nicht gefragt."""
        files = {"events/e.txt": ["x = { has_civic = civic_a }", "y = { has_origin = origin_a }"]}
        self.assertEqual(civics.askers(files, {"civic_a", "origin_a"}), {"civic_a": ["events/e.txt"]})
        self.assertEqual(civics.askers(files, {"civic_a", "origin_a"}, None, og.ASKED, "origin_"), {"origin_a": ["events/e.txt"]})


if __name__ == "__main__":
    unittest.main()

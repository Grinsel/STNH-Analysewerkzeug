"""Boni und Stellen von Gebäuden, Distrikten und Zonen (buildings.py). Alles nachgebaut, keine Dateien der Mod. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import buildings as b  # noqa: E402
import realmfit  # noqa: E402
import sweep  # noqa: E402

UNDINE = "exists = owner owner = { is_undine_empire = yes }"
FILES = {
    "common/game_rules/00.txt": "can_fill_worker_job = { OR = { has_pop_group_flag = ok can_fill_worker_job_old = yes } }",
    "common/scripted_triggers/a.txt": """
can_fill_worker_job_old = { hidden_trigger = { exists = owner owner = { is_gestalt_country = no } } }
can_fill_drone_job_old = { owner = { is_gestalt_country = yes } }
can_fill_ruler_job_old = { owner = { NOT = { has_country_flag = sth_gestalt_country } } }
""",
    "common/pop_jobs/a.txt": """
farmer = { possible_precalc = can_fill_worker_job }
farmer_undine = { possible = { owner = { is_undine_empire = yes } } }
agri_drone = { possible_precalc = can_fill_drone_job }
ambassador = { possible_precalc = can_fill_ruler_job }
""",
    "common/districts/a.txt": """
district_farming = { triggered_planet_modifier = { potential = { owner = { is_gestalt = no } } modifier = { job_farmer_add = 1 } } triggered_planet_modifier = { potential = { owner = { is_gestalt = yes } } modifier = { job_agri_drone_add = 1 job_farmer_undine_add = 1 } } }
""",
    "common/buildings/a.txt": f"""
undine_farm_1 = {{ potential = {{ {UNDINE} }} planet_modifier = {{ pop_farmer_bonus_workforce_mult = 0.3 }} }}
undine_farm_2 = {{ potential = {{ {UNDINE} }} planet_modifier = {{ pop_farmer_bonus_workforce_mult = 0.4 }} }}
farm_2 = {{ potential = {{ owner = {{ OR = {{ is_borg_empire = no is_undine_empire = yes }} }} }} destroy_trigger = {{ owner = {{ OR = {{ is_borg_empire = yes is_undine_empire = yes }} }} }} planet_modifier = {{ pop_farmer_bonus_workforce_mult = 0.3 }} }}
undine_good = {{ potential = {{ {UNDINE} }} planet_modifier = {{ pop_farmer_bonus_workforce_mult = 0.3 pop_farmer_undine_bonus_workforce_mult = 0.3 }} }}
undine_group = {{ potential = {{ {UNDINE} }} planet_modifier = {{ pop_slave_bonus_workforce_mult = 0.3 pop_cat_worker_bonus_workforce_mult = 0.3 job_farmer_stability_add = 1 }} }}
nobody = {{ potential = {{ always = no }} planet_modifier = {{ pop_farmer_undine_bonus_workforce_mult = 0.3 }} }}
""",
    "common/zones/a.txt": """
zone_unity = { triggered_district_planet_modifier = { potential = { exists = owner } job_ambassador_add = 100 } }
zone_asks = { triggered_district_planet_modifier = { potential = { owner = { is_gestalt = no } } job_ambassador_add = 100 } }
zone_maybe = { triggered_district_planet_modifier = { potential = { owner = { has_technology = x } } job_ambassador_add = 100 } }
""",
    "common/buildings/vanilla.txt": f"old_farm = {{ potential = {{ {UNDINE} }} planet_modifier = {{ pop_farmer_bonus_workforce_mult = 0.3 }} }}",
}


class Buildings(unittest.TestCase):
    def setUp(self):
        self.w = b.build(SimpleNamespace(lines={k: v.splitlines() for k, v in FILES.items()}, vanilla={"common/buildings/vanilla.txt"}), SimpleNamespace(entries={}), Path("fehlt"))
        self.found = b.sure(self.w)

    def test_a_bonus_nobody_can_use(self):
        got = [f for f in self.found if f.kind == realmfit.REICH]
        self.assertEqual([f.key for f in got], ["undine_farm_1", "undine_farm_2"])            # farm_2 wird bei den Undine abgerissen, die übrigen Reiche haben den Bauern
        self.assertEqual(len({f.cause for f in got}), 1)                                      # Stufen sind eine Zeile
        self.assertIn("Bauen dürfen es nur: Undine", got[0].note)

    def test_jobs_nobody_may_fill(self):
        got = [f for f in self.found if f.kind == b.EMPTY]
        self.assertEqual([(f.key, f.cause) for f in got], [("zone_unity", "leer ambassador")])      # was unbekannt ist, zählt nicht
        self.assertIn("Undine, Borg, Schwärme, Maschinenreiche", got[0].note)

    def test_only_suspicions(self):
        self.assertEqual({(f.level, f.clear) for f in self.found}, {(b.MAYBE, True)})
        self.assertIs(sweep.AREAS["buildings"], b)


if __name__ == "__main__":
    unittest.main()

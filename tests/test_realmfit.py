"""Boni, von denen eine Reichsart nichts hat (realmfit.py). Alles nachgebaut, keine Dateien der Mod. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import realmfit as rf  # noqa: E402
import realmjobs as rj  # noqa: E402
import traits  # noqa: E402

ALL, NORMAL, HIVE, MACHINE = "trait_is_gestalt_check = yes", "trait_is_gestalt_check = no", "trait_is_hive_check = yes", "trait_is_machine_check = yes"
HERE = "exists = FROM FROM = { owner = { is_same_value = root.owner } }"


def branch(asks, job):
    return f"\ttriggered_background_planet_modifier = {{\n\t\tpotential = {{ {HERE} {asks} }}\n\t\t{job} = 100\n\t}}\n"


def trait(name, *branches, may="owner = { country_uses_food = yes }", more=""):
    return f"{name} = {{\n\tleader_class = {{ official }}\n\tleader_potential_add = {{ {may} }}\n{more}" + "".join(branch(*b) for b in branches) + "}\n"


def world(now, before=""):
    lines = {"common/traits/a.txt": now.splitlines()}
    w = traits.World(traits.collect(lines), {}, lines, {})
    w.old = traits.collect({"common/traits/a.txt": before.splitlines()})
    return w


class Home(unittest.TestCase):
    def lost(self, text):
        w = world(text)
        got = [tuple(r.name for r in rf.left_out(w.items["leader_trait_a"], judges)) for judges in (None, rj.Jobs({}).judges)]
        self.assertEqual(got[0], got[1])
        return got[0]

    def test_who_gets_nothing(self):
        normal, u, b, h, m = (NORMAL, "job_x_add"), "Undine", "Borg", "Schwärme", "Maschinenreiche"
        for name, branches, want in (("nur gewöhnliche", [normal], (u, b, h, m)), ("alle Kollektive", [normal, (ALL, "job_y_add")], ()), ("nur Maschinen", [normal, (MACHINE, "job_y_add")], (u, b, h)), ("nur Schwärme", [normal, (HIVE, "job_y_add")], (u, b, m)),
                                     ("beide einzeln", [normal, (HIVE, "job_y_add"), (MACHINE, "job_y_add")], (u, b)), ("dazu Undine", [normal, (HIVE, "job_y_add"), (MACHINE, "job_y_add"), ("owner = { is_undine_empire = yes }", "job_y_add")], (b,)),
                                     ("dazu die Behörde der Borg", [normal, (HIVE, "job_y_add"), (MACHINE, "job_y_add"), ("owner = { has_authority = auth_cybernetic_consciousness }", "job_y_add")], (u,)),
                                     ("fragt nicht danach", [("", "job_x_add")], ()), ("nur für Kollektive", [(ALL, "job_y_add")], ()), ("im Zweifel nicht", [normal, ("owner = { has_technology = x }", "job_y_add")], ()), ("keiner", [], ())):
            self.assertEqual(self.lost(trait("leader_trait_a", *branches)), want, name)

    def test_no_finding_where_they_cannot_have_it(self):
        normal, every = (NORMAL, "job_x_add"), ("Undine", "Borg", "Schwärme", "Maschinenreiche")
        for may, want in (("owner = { is_gestalt = no }", ()), ("owner = { is_machine_empire = no }", every[:3]), ("owner = { country_uses_consumer_goods = yes }", every), ("trait_is_gestalt_check = no", ()), ("owner = { NOR = { is_undine_empire = yes is_borg_empire = yes } }", every[2:])):
            self.assertEqual(self.lost(trait("leader_trait_a", normal, may=may)), want, may)

    def test_undine_and_borg_on_their_own(self):
        now = trait("leader_trait_a", (NORMAL, "job_x_add"), (HIVE, "job_y_add"), (MACHINE, "job_y_add"))
        w = world(now, trait("leader_trait_a", (NORMAL, "job_x_add"), (ALL, "job_y_add")))
        f, = rf.home(w, w.old)
        self.assertEqual(f.level, rf.MAYBE)
        self.assertIn("Undine und Borg gehen leer aus", f.note)
        self.assertIn("no branch for Undine and Borg", f.english)

    def test_the_finding(self):
        now = trait("leader_trait_a", (NORMAL, "job_x_add")) + trait("leader_trait_a_2", (NORMAL, "job_x_add"), more="\treplace_traits = { leader_trait_a }\n") + trait("leader_trait_b", (NORMAL, "job_x_add")) + trait("leader_trait_c", (NORMAL, "job_x_add"), (MACHINE, "job_z_add"))
        old = trait("leader_trait_a", (NORMAL, "job_x_add"), (ALL, "job_drone_add")) + trait("leader_trait_b", (NORMAL, "job_x_add"))
        w = world(now, old)
        got = rf.home(w, w.old)
        self.assertEqual([(f.key, f.cause, f.level) for f in got], [("leader_trait_a", "heimat leader_trait_a", rf.MAYBE), ("leader_trait_a_2", "heimat leader_trait_a", rf.MAYBE), ("leader_trait_c", "heimat leader_trait_c", rf.MAYBE)])      # b ist im Grundspiel genauso
        self.assertIn("job_drone_add", got[0].note)
        self.assertIn("vor und nach dem Ernennen", got[0].note)
        self.assertTrue(got[2].note.count("Undine, Borg und Schwärme") and "machine empires" not in got[2].english)
        self.assertEqual(w.lines["common/traits/a.txt"][int(got[0].place.rpartition(":")[2]) - 1].strip(), "triggered_background_planet_modifier = {")
        self.assertIn(rf.REICH, {f.kind for f in traits.sure(w)})
        self.assertIn(rf.REICH, traits.KINDS)
        self.assertIn("Heimatplaneten", traits.CONTEXT)


FILES = {
    "common/pop_jobs/a.txt": """
worker = { possible_precalc = can_fill_worker_job possible = { owner = { has_any_drone_authority = no } } resources = { category = planet_x } }
drone = { possible_precalc = can_fill_drone_job resources = { category = planet_x } }
undine_only = { possible = { owner = { is_undine_empire = yes } } resources = { category = planet_y } }
lazy = { weight = { weight = 0 modifier = { factor = 0 owner = { is_gestalt = yes } } } }
nobody = { resources = { category = planet_z } }
""",
    "common/buildings/a.txt": """
house = { potential = { exists = owner } inline_script = { script = jobs/both AMOUNT = 100 } }
lab = { potential = { owner = { is_undine_empire = yes } } planet_modifier = { job_undine_only_add = 100 } }
gone = { destroy_trigger = { owner = { is_gestalt = yes } } planet_modifier = { job_lazy_add = 1 } }
""",
    "common/inline_scripts/jobs/both.txt": """
triggered_planet_modifier = { potential = { owner = { my_regular = yes } } modifier = { job_worker_add = $AMOUNT$ } }
triggered_planet_modifier = { potential = { owner = { is_gestalt = yes } } modifier = { job_drone_add = $AMOUNT$ } }
""",
    "common/scripted_triggers/a.txt": """
my_regular = { has_any_drone_authority = no }
loop_a = { loop_b = yes }
loop_b = { loop_a = yes }
torn = { always = yes }
""",
    "common/scripted_triggers/b.txt": "torn = { always = no }",
}


class Jobs(unittest.TestCase):
    def setUp(self):
        self.j = rj.Jobs({k: v.splitlines() for k, v in FILES.items()})

    def test_who_has_which_job(self):
        want = {"worker": {rj.NORMAL}, "drone": {rj.UNDINE, rj.BORG, rj.HIVE, rj.MACHINE}, "undine_only": {rj.UNDINE}, "lazy": {rj.NORMAL}, "nobody": set()}
        self.assertEqual({x: {r for r in rj.REALMS if self.j.has(x, r)} for x in want}, want)

    def test_what_cannot_be_known_stays_open(self):
        judge = self.j.judges["Undine"]
        rules = lambda text: [(k, v) for k, v, *_ in rj.parse(text)]
        for text, want in (("loop_a = yes", None), ("torn = yes", None), ("my_regular = yes", False), ("my_regular = no", True), ("has_technology = x", None), ("OR = { has_technology = x is_gestalt = yes }", True), ("NOT = { is_undine_empire = yes }", False), ("NOR = { is_borg_empire = yes has_technology = x }", None),
                           ("has_authority = auth_psionic_consensus", True), ("has_authority = auth_democratic", False), ("count_x = { limit = { is_gestalt = no } }", None), ("", True)):
            self.assertIs(judge.holds(rules(text)), want, text)
        self.assertIs(self.j.judges["gewöhnliche Reiche"].holds(rules("has_authority = auth_democratic")), None)

    def test_what_a_modifier_means(self):
        self.assertEqual([self.j.meant(x) for x in ("job_worker_add", "pop_drone_bonus_workforce_mult", "worker_jobs_bonus_workforce_mult")], [{"worker"}, {"drone"}, {"worker", "drone"}])
        for x in ("pop_slave_bonus_workforce_mult", "pop_cat_worker_bonus_workforce_mult", "job_worker_stability_add", "trader_jobs_bonus_workforce_mult", "planet_jobs_produces_mult"):
            self.assertEqual(self.j.meant(x), set(), x)      # Gruppen und eigene Modifikatoren

    def test_traits(self):
        def one(name, *parts, may="always = yes"):
            return f"{name} = {{ leader_class = {{ official }} leader_potential_add = {{ {may} }} " + " ".join(f"triggered_planet_modifier = {{ potential = {{ {when} }} {mod} = 1 }}" for when, mod in parts) + " }\n"
        w = world(one("t_bad", ("", "pop_worker_bonus_workforce_mult")) + one("t_beside", ("trait_is_gestalt_check = no", "pop_worker_bonus_workforce_mult"), ("trait_is_gestalt_check = yes", "pop_drone_bonus_workforce_mult")) + one("t_group", ("", "worker_jobs_bonus_workforce_mult"))
                  + one("t_never", ("", "pop_worker_bonus_workforce_mult"), may="owner = { is_gestalt = no }") + one("t_same", ("", "pop_worker_bonus_workforce_mult")) + one("t_civic", ("owner = { has_valid_civic = civic_x }", "pop_worker_bonus_workforce_mult")) + one("t_other", ("", "pop_slave_bonus_workforce_mult")), one("t_same", ("", "pop_worker_bonus_workforce_mult")))
        self.assertEqual(rf.jobs(w, w.old), [])              # ohne die Liste der Stellen keine Behauptung
        w.jobs = self.j
        f, = rf.jobs(w, w.old)
        self.assertEqual((f.key, f.kind, f.level), ("t_bad", rf.REICH, rf.MAYBE))
        self.assertIn("Undine, Borg, Schwärme, Maschinenreiche", f.note)


if __name__ == "__main__":
    unittest.main()

"""Boni, von denen eine Reichsart nichts hat (realmfit.py). Alles nachgebaut, keine Dateien der Mod. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import realmfit as rf  # noqa: E402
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
    def test_who_gets_nothing(self):
        normal = (NORMAL, "job_x_add")
        for name, branches, want in (("nur gewöhnliche", [normal], (True, True)), ("alle Kollektive", [normal, (ALL, "job_y_add")], (False, False)), ("nur Maschinen", [normal, (MACHINE, "job_y_add")], (True, False)), ("nur Schwärme", [normal, (HIVE, "job_y_add")], (False, True)),
                                     ("beide einzeln", [normal, (HIVE, "job_y_add"), (MACHINE, "job_y_add")], (False, False)), ("fragt nicht danach", [("", "job_x_add")], (False, False)), ("nur für Kollektive", [(ALL, "job_y_add")], (False, False)), ("keiner", [], (False, False))):
            t = world(trait("leader_trait_a", *branches)).items["leader_trait_a"]
            self.assertEqual(rf.left_out(t), want, name)

    def test_no_finding_where_they_cannot_have_it(self):
        normal = (NORMAL, "job_x_add")
        for may, want in (("owner = { is_gestalt = no }", (False, False)), ("owner = { is_machine_empire = no }", (True, False)), ("owner = { country_uses_consumer_goods = yes }", (True, True)), ("trait_is_gestalt_check = no", (False, False))):
            self.assertEqual(rf.left_out(world(trait("leader_trait_a", normal, may=may)).items["leader_trait_a"]), want, may)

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


if __name__ == "__main__":
    unittest.main()

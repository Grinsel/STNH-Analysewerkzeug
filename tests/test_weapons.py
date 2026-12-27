"""Bereich „Waffen“ der Großprüfung (weapons.py), ohne KI und ohne Spiel. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import scanner  # noqa: E402
import sweep  # noqa: E402
import weapons as wp  # noqa: E402

HEAD = "# Kommentar;;;\nkey;cost;min_damage;max_damage;hull_damage;shield_damage;shield_penetration;armor_damage;armor_penetration;min_windup;max_windup;cooldown;range;accuracy;tracking;end\n"
ROW = "{};1;{};{};1;1.5;0;0.5;0;0;0;10;40;0.8;0.1;\n"


def weapon(key, size="small", set_="LASER_1", more=""):
    return f'weapon_component_template = {{ key = "{key}" size = {size} type = instant icon = "GFX_a" component_set = "{set_}" prerequisites = {{ "tech_a" }} {more} }}\n'


def world(script, rows, texts=None, game=(), vanilla=None):
    lines = {"common/component_templates/a.txt": script.splitlines(), "common/technology/t.txt": ["tech_a = {", "}"], **{k: v.splitlines() for k, v in (vanilla or {}).items()}}
    en = {"LASER_1": "Laser", "LASER_1_DESC": "Strong against shields.", "LASER_2": "Laser II", "LASER_2_DESC": "Better."} if texts is None else texts
    entry = lambda d: {k: scanner.LocEntry(k, v, "l.yml", 1, "mod") for k, v in d.items()}
    return wp.make(lines, set(vanilla or ()), {"english": entry(en), "german": entry({k: v + " (de)" for k, v in en.items()})}, [HEAD + rows, ""], {"GFX_a"}, set(game))


class Weapons(unittest.TestCase):
    def found(self, w):
        return {(f.level, f.kind, f.key) for f in wp.sure(w)}

    def test_nothing_wrong(self):
        w = world(weapon("S1", more="upgrades_to = S2") + weapon("M1", "medium") + weapon("S2", set_="LASER_2"), ROW.format("S1", 5, 10) + ROW.format("M1", 10, 20) + ROW.format("S2", 7, 14))
        self.assertEqual(wp.sure(w), [])
        self.assertEqual(len({t.base for t in w.items.values()}), 1)                          # Größen und Stufen gehören zusammen
        self.assertEqual([w.items[k].tier for k in ("S1", "S2")], [1, 2])
        self.assertEqual(len(sweep.packs(list(w.items.values()))), 1)

    def test_values(self):
        w = world(weapon("A") + weapon("B", more="damage = { min = 1 max = 2 }") + weapon("C"), ROW.format("C", 9, 3) + ROW.format("REST", 1, 2))
        self.assertEqual(self.found(w), {("sicher", wp.WERTE, "A"), (wp.MAYBE, wp.WERTE, "C"), (wp.MAYBE, wp.WERTE, "REST")})      # B nennt seine Werte selbst
        self.assertEqual(w.items["REST"].line, 4)

    def test_the_table_of_the_mod_replaces_the_one_of_the_game(self):
        f, = wp.sure(world(weapon("A"), "", game=("A",)))
        self.assertEqual((f.level, "Im Grundspiel hat sie welche" in f.note), ("sicher", True))

    def test_what_does_not_exist(self):
        w = world(weapon("A", more="upgrades_to = WEG").replace("tech_a", "tech_weg").replace("GFX_a", "GFX_weg"), ROW.format("A", 1, 2))
        self.assertEqual(self.found(w), {("sicher", wp.VERWEIS, "A"), ("sicher", wp.ICON, "A")})
        self.assertEqual(len(wp.sure(w)), 3)
        w = world(weapon("A", more="upgrades_to = GAME"), ROW.format("A", 1, 2), vanilla={"common/component_templates/00.txt": weapon("GAME")})
        self.assertEqual((self.found(w), list(w.items)), (set(), ["A"]))                      # geprüft werden nur die der Mod, gefunden auch andere

    def test_weaker_is_only_a_suspicion(self):
        w = world(weapon("S1", more="upgrades_to = S2") + weapon("M1", "medium") + weapon("S2", set_="LASER_2"), ROW.format("S1", 10, 10) + ROW.format("M1", 5, 5) + ROW.format("S2", 8, 8))
        self.assertEqual(self.found(w), {(wp.MAYBE, wp.STUFE, "S2"), (wp.MAYBE, wp.GROESSE, "M1")})

    def test_names_and_hidden_ones(self):
        w = world(weapon("A") + weapon("B", set_="X") + weapon("C", set_="Y", more="hidden = yes"), ROW.format("A", 1, 2) + ROW.format("B", 1, 2) + ROW.format("C", 1, 2))
        self.assertEqual(self.found(w), {("sicher", "Text", "B")})                             # A heißt wie sein component_set, C sieht niemand
        self.assertEqual(w.skipped, 1)

    def test_a_loop_of_tiers_ends(self):
        w = world(weapon("A", more="upgrades_to = B") + weapon("B", more="upgrades_to = A"), ROW.format("A", 1, 1) + ROW.format("B", 1, 1))
        self.assertEqual(sorted(t.tier for t in w.items.values()), [2, 2])

    def test_only_what_needs_a_mind_goes_to_the_ai(self):
        w = world(weapon("S1") + weapon("M1", "medium") + weapon("X", set_="OHNE") + weapon("H", more="hidden = yes"), "".join(ROW.format(k, 1, 2) for k in ("S1", "M1", "X", "H")))
        self.assertEqual([t.key for t in w.items.values() if wp.asks(w, t)], ["S1"])          # M1 hat denselben Text und dieselben Faktoren
        text = wp.tell(w, w.items["S1"])
        self.assertIn("Strong against shields.", text)
        self.assertIn("Faktor gegen Schilde 1.5", text)
        state = sweep.State(Path("gibt/es/nicht.json"))
        self.assertEqual([t.key for t in state.todo(wp, w)], ["S1"])

    def test_broken_table_does_no_harm(self):
        self.assertEqual(wp.table(""), {})
        self.assertEqual(wp.table("a;1;2\nkey;x;y\nb;zwei;3;4;5\n;;\n"), {"b": (3, {"y": 3.0})})


if __name__ == "__main__":
    unittest.main()

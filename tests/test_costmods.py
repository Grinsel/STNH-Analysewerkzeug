"""Kosten, die nur im Tooltip stehen (costmods.py). Alles nachgebaut, keine Dateien der Mod. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cards  # noqa: E402
import costmods as c  # noqa: E402
import sweep  # noqa: E402

FILES = {
    "common/economic_categories/a.txt": """
station_gatherers = { parent = stations generate_mult_modifiers = { produces cost } }
station_researchers = { parent = stations generate_mult_modifiers = { produces } }
ships = { generate_mult_modifiers = { upkeep } triggered_cost_modifier = { key = yard_build } }
""",
    "common/ship_sizes/a.txt": """
mining_station = { class = shipclass_mining_station resources = { category = station_gatherers } }
research_station = { class = shipclass_research_station resources = { category = station_researchers } }
platform = { class = shipclass_military_station resources = { category = ships } }
corvette = { class = shipclass_military resources = { category = ships } }
""",
    "common/strategic_resources/a.txt": "minerals = { }",
    "common/scripted_modifiers/a.txt": "own_thing_cost_mult = { icon = x }",
    "common/technology/a.txt": """
tech_a = {
	modifier = {
		shipclass_mining_station_build_cost_mult = -0.33
		station_gatherers_cost_mult = -0.33
		station_gatherers_minerals_cost_mult = -0.1
		yard_build_cost_mult = -0.1
		own_thing_cost_mult = 1
		# shipclass_mining_station_build_cost_mult = -9
	}
}
tech_b = { modifier = { shipclass_research_station_build_cost_mult = -0.33 shipclass_military_station_build_cost_mult = -0.5 } }
tech_c = { modifier = { made_up_cost_mult = -0.33 engine_thing_cost_mult = 1 } }
tech_d = { modifier = { made_up_cost_mult = -0.33 } }
""",
    "common/static_modifiers/15.txt": "twice = { shipclass_mining_station_build_cost_mult = -0.5 }",
    "common/static_modifiers/16.txt": "twice = { shipclass_mining_station_build_cost_mult = -0.5 }",
    "common/script_values/a.txt": "some_value_cost_mult = { base = 1 }",
    "common/static_modifiers/vanilla.txt": "from_the_game = { shipclass_mining_station_build_cost_mult = -0.5 }",
}
GAME = {"common/edicts/a.txt": "x = { modifier = { engine_thing_cost_mult = 1 } }", "common/static_modifiers/16.txt": "twice = {\n\tshipclass_mining_station_build_cost_mult = -0.5\n}"}


class Costs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for rel, text in GAME.items():
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.root / rel).write_text(text, encoding="utf-8")
        self.w = c.build(SimpleNamespace(lines={k: v.splitlines() for k, v in FILES.items()}, vanilla={"common/static_modifiers/vanilla.txt"}), SimpleNamespace(entries={}), self.root)
        self.w.shelf = cards.Shelf(self.root)
        self.found = c.sure(self.w)

    def of(self, key):
        return [f for f in self.found if f.key == key]

    def test_what_is_found(self):
        self.assertEqual(sorted((f.kind, f.key, f.place) for f in self.found), sorted([
            (c.STATION, "tech_a", "common/technology/a.txt:4"), (c.STATION, "tech_b", "common/technology/a.txt:12"), (c.GAME, "tech_b", "common/technology/a.txt:12"),
            (c.UNKNOWN, "tech_c", "common/technology/a.txt:13"), (c.UNKNOWN, "tech_d", "common/technology/a.txt:14"),
            (c.STATION, "twice", "common/static_modifiers/15.txt:1"), (c.STATION, "twice", "common/static_modifiers/16.txt:1")]))
        self.assertEqual({f.level for f in self.found}, {c.MAYBE})

    def test_what_would_work_instead(self):
        a, = self.of("tech_a")
        self.assertIn("wirken müsste also station_gatherers_cost_mult", a.note)
        b = next(f for f in self.of("tech_b") if f.kind == c.STATION)
        self.assertIn("umbenennen allein reicht also nicht", b.note)                          # die Kategorie erzeugt keinen
        self.assertIn("ungeprüft", next(f for f in self.of("tech_b") if f.kind == c.GAME).note)

    def test_the_same_in_the_game_and_twice_in_the_mod(self):
        for f in self.of("twice"):
            self.assertIn("Im Grundspiel steht es an derselben Stelle genauso", f.note)
            self.assertIn("gilt nur einer davon", f.note)
        self.assertNotIn("Grundspiel steht", self.of("tech_a")[0].note)

    def test_cards_go_straight_to_claude(self):
        with tempfile.TemporaryDirectory() as d:
            st = sweep.State(Path(d) / "s.json")
            st.checked(c, self.w, "v")
            self.assertEqual((st.open_cards(), st.todo(c, self.w)), ([], []))
            rows = {g.cause: g for g in sweep.groups(c, st)}
            self.assertEqual(len(rows["made_up_cost_mult"].rows), 2)                           # eine Ursache, eine Zeile
            asked = sweep.second_prompt(c, self.w, [rows["shipclass_mining_station_build_cost_mult tech_a"]])
            self.assertIn("generate_mult_modifiers = { produces cost }", asked)
            self.assertFalse(any(g.ready for g in rows.values()))


if __name__ == "__main__":
    unittest.main()

"""MIDAS, Bereich „Leistung“ (heavy.py). Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import heavy as h  # noqa: E402
import sweep  # noqa: E402
import sweepbase as sb  # noqa: E402

HOOKS = """on_monthly_pulse_country = { events = { t.1 t.2 t.3 t.6 } }
on_yearly_pulse = { events = { t.4 } }
on_colony_yearly_pulse = { events = { t.5 } }
"""
EVENTS = """country_event = {
	id = t.1
	is_triggered_only = yes
	immediate = {
		every_country = {
			every_owned_planet = { set_planet_flag = x }
		}
	}
}
country_event = {
	id = t.2
	is_triggered_only = yes
	trigger = {
		any_country = { has_country_flag = a }
		has_country_flag = b
	}
}
country_event = {
	id = t.3
	is_triggered_only = yes
	trigger = { has_country_flag = b }
	immediate = {
		every_country = { every_owned_leader = { exists = yes } }
	}
}
country_event = {
	id = t.4
	is_triggered_only = yes
	immediate = { random_country = { limit = { is_ai = yes } every_owned_planet = { x = y } } }
}
planet_event = {
	id = t.5
	is_triggered_only = yes
	trigger = { num_pops > 5 }
}
country_event = {
	id = t.6
	is_triggered_only = yes
	immediate = { log = "a" log = "b" log = "c" }
}
planet_event = {
	id = t.7
	trigger = { always = yes }
}
"""


def world(events: str = EVENTS, game: str = "") -> h.World:
    class Ix:
        lines = {"common/on_actions/x.txt": HOOKS.splitlines(), "events/t.txt": events.splitlines()}
        vanilla = set()

    class Loc:
        entries = {}
    with tempfile.TemporaryDirectory() as d:
        if game:
            (Path(d) / "events").mkdir()
            (Path(d) / "events" / "t.txt").write_text(game, encoding="utf-8")
        return h.build(Ix, Loc, Path(d))


class Rules(unittest.TestCase):
    def found(self, w):
        return {(f.key, f.kind) for f in h.sure(w)}

    def test_each_rule_and_nothing_else(self):
        self.assertEqual(self.found(world()), {("t.1", h.LOOP), ("t.3", h.LOOP), ("t.2", h.LATE), ("t.5", h.FAST), ("t.6", h.LOG), ("t.7", h.ALWAYS)})

    def test_heaviest_first_and_always_a_suspicion_with_a_source(self):
        got = h.sure(world())
        self.assertEqual(got[0].key, "t.1")
        order = [f.key for f in got if f.kind == h.LOOP]
        self.assertEqual(order, ["t.1", "t.3"])                                  # mit billiger Bedingung davor wiegt es weniger
        self.assertTrue(all(f.level == sb.MAYBE and "Quelle:" in f.note and "Vermutetes Gewicht" in f.note and f.english for f in got))

    def test_a_cheap_condition_in_front_helps(self):
        self.assertTrue(h.gated(world().items["t.3"].body))
        self.assertFalse(h.gated(world().items["t.2"].body))                     # das Teure steht davor

    def test_random_picks_one(self):
        body = sb.parse("random_country = { limit = { any_owned_planet = { a = b } } every_owned_ship = { c = d } }")[0]
        n, names = h.loops([("random_country", body[1])])
        self.assertEqual((n, names), (200 * 10, ["random_country", "any_owned_planet"]))

    def test_the_same_in_the_base_game_is_no_find(self):
        self.assertEqual(self.found(world(game=EVENTS)), set())

    def test_called_events_count_too_but_less(self):
        w = world(EVENTS.replace("immediate = { log", "immediate = { country_event = { id = t.8 } log") + "country_event = {\n\tid = t.8\n\tis_triggered_only = yes\n}\n")
        self.assertEqual((w.hooks["t.8"], w.runs["t.8"]), ("on_monthly_pulse_country", w.runs["t.6"] / 5))

    def test_it_is_an_area_of_midas_without_ai(self):
        self.assertIs(sweep.AREAS["heavy"], h)
        self.assertEqual(h.CHECKS, {})
        self.assertIn("script_profiler", h.CONTEXT)


if __name__ == "__main__":
    unittest.main()

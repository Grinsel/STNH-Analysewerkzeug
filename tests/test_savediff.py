"""Tests für die Auswertung von Spielständen. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import savediff  # noqa: E402
import scanner  # noqa: E402

GAMESTATE = '''version="x"
player=
{
	{
		name="Tester"
		country=0
	}
}
planets=
{
	planet=
	{
		8258=
		{
			planet_class="pc_gas_giant"
			planet_size=20
			name=
			{
				key="PLANET_NAME_FORMAT"
				variables=
				{
					{
						key="PARENT"
						value=
						{
							key="NAME_Tello"
						}
					}
					{
						key="NUMERAL"
						value=
						{
							key="II"
						}
					}
				}
			}
			controller=0
			shipclass_orbital_station=77
			deposits=
			{
				5 6 
			}
		}
		9=
		{
			planet_class="pc_barren"
			planet_size=9
			name=
			{
				key="Leer"
			}
		}
	}
}
country=
{
	0=
	{
		name=
		{
			key="NAME_Test_Empire"
		}
		budget=
		{
			current_month=
			{
				income=
				{
					country_base=
					{
						energy=99
					}
				}
			}
			last_month=
			{
				income=
				{
					country_base=
					{
						energy=10
					}
					orbital_mining_deposits=
					{
						energy=2.5
						trade=4
					}
				}
				expenses=
				{
					ships=
					{
						energy=3
					}
				}
				trade_expenses=
				{
					market=
					{
						energy=1
					}
				}
			}
		}
		government=
		{
			type="gov_x"
			authority="auth_x"
			civics=
			{
				"civic_x"
			}
			origin="%s"
		}
		modules=
		{
			standard_economy_module=
			{
				resources=
				{
					energy=1234.5
				}
			}
		}
	}
	1=none
}
fleet=
{
	77=
	{
		name=
		{
			key="x"
		}
		ship_class=%s
	}
}
deposit=
{
	5=
	{
		type="d_trade_value_4"
	}
	6=
	{
		type="d_energy_1"
	}
}
'''

MOD = {
    "common/deposits/a.txt": """d_trade_value_4 = {
	station = shipclass_mining_station
	resources = { category = x produces = { trade = 4 } }
	drop_weight = {
		weight = 1
	}
}
d_energy_1 = { # Kommentar mit { Klammer
	station = shipclass_mining_station
	resources = { category = x produces = { energy = 1 } }
}
""",
    "common/strategic_resources/r.txt": """trade = {
	visibility_prerequisite = { NOR = { has_origin = origin_assimilator has_origin = origin_biospecies } }
}
energy = { tradable = yes }
""",
}


class Saves(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        for rel, text in MOD.items():
            f = self.dir / "mod" / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")

    def state(self, name="a.sav", date="2200.01.01", origin="origin_biospecies", ship="shipclass_mining_station"):
        with zipfile.ZipFile(self.dir / name, "w") as z:
            z.writestr("meta", f'version="v4"\ndate="{date}"\n')
            z.writestr("gamestate", GAMESTATE % (origin, ship))
        return savediff.load(self.dir / name)

    def report(self, states, text="Lagerstätte fehlt [ID: #8258]"):
        return savediff.report(states, text, "", self.dir / "mod")

    def test_planet_is_read(self):
        p = self.state().planets["8258"]
        self.assertEqual((p.name, p.cls, p.controller, p.station, p.deposits),
                         ("Tello II", "pc_gas_giant", "0", "shipclass_mining_station", ["d_trade_value_4", "d_energy_1"]))

    def test_income_is_last_full_month_with_market(self):
        self.assertEqual(self.state().budget["energy"], (12.5, 3.0, -1.0))

    def test_hidden_resource_is_a_fact(self):
        text, facts = self.report([self.state()])
        hidden = [f for f in facts if "ausgeblendet" in f]
        self.assertEqual(len(hidden), 1, facts)
        for part in ("d_trade_value_4", "liefert 4 trade", "has_origin = origin_biospecies", "deposits/a.txt:1"):
            self.assertIn(part, hidden[0])
        self.assertNotIn("Zum Abbauen", hidden[0])
        self.assertIn("Ursprung: origin_biospecies", text)
        self.assertIn("energy: Bestand 1.234", text)
        self.assertNotIn("drop_weight", text)

    def test_visible_resource_is_no_fact(self):
        _, facts = self.report([self.state(origin="origin_earth")])
        self.assertEqual(len(facts), 1, facts)            # nur die Zeile zum Planeten

    def test_wrong_station_is_a_fact(self):
        _, facts = self.report([self.state(origin="origin_earth", ship="shipclass_research_station")])
        self.assertEqual(sum("Zum Abbauen braucht sie shipclass_mining_station" in f for f in facts), 2, facts)

    def test_unknown_id(self):
        _, facts = self.report([self.state()], "[ID: #4711]")
        self.assertEqual(len(facts), 1)
        self.assertIn("4711", facts[0])

    def test_two_saves_are_compared_in_order(self):
        old = self.state("alt.sav", "2199.01.01", ship="shipclass_research_station")
        text, facts = self.report([self.state(), old])
        self.assertRegex(text, r"Vorher:\s+alt\.sav")
        self.assertTrue(any("Im früheren Spielstand" in f and "research_station" in f for f in facts), facts)

    def test_single_save_event_facts(self):
        ctx = "## Event x.1 – events/x.txt (Zeile 1)\n```\n     1  give_technology = { tech = tech_a }\n```"
        self.assertIn("vorhanden: keins", savediff.event_facts(ctx, self.state())[0])


class Triggers(unittest.TestCase):
    def check(self, code):
        st = savediff.State(Path("x"), values={"Regierung": {"origin": "o1"}}, techs={"t1": "1"})
        return savediff.check_trigger(st, savediff.parse(code), [])

    def test_logic(self):
        for code, want in (("always = no", False), ("has_origin = o1", True), ("NOT = { has_origin = o1 }", False),
                           ("NOR = { has_origin = o2 has_origin = o3 }", True), ("OR = { has_origin = o2 has_technology = t1 }", True),
                           ("NAND = { has_origin = o1 has_technology = t2 }", True), ("has_origin = o1 has_technology = t2", False)):
            self.assertIs(self.check(code), want, code)

    def test_unknown_stays_unknown(self):
        for code in ("has_ancrel = yes", "NOT = { has_ancrel = yes }", "num_pops > 3", "OR = { has_origin = o2 has_ancrel = yes }"):
            self.assertIsNone(self.check(code), code)
        self.assertIs(self.check("OR = { has_origin = o1 has_ancrel = yes }"), True)
        self.assertIs(self.check("always = no has_ancrel = yes"), False)


class Technologies(unittest.TestCase):
    def test_named_by_key_or_quoted_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "common" / "technology" / "t.txt"
            f.parent.mkdir(parents=True)
            f.write_text("tech_warp_5 = {\n\tcost = 1\n}\ntech_schild = {\n}\ntech_rest = {\n}\n", encoding="utf-8")
            index = scanner.LocIndex()
            index.entries["german"] = {"tech_schild": scanner.LocEntry("tech_schild", "Schilde", "x.yml", 1, "mod")}
            text = "tech_warp_5 geht nicht, „schilde“ auch nicht, some_other_key ist egal"
            self.assertEqual(savediff.tech_names(text, tmp, None, index), {"tech_schild": "Schilde", "tech_warp_5": ""})
            self.assertEqual(savediff.tech_names("Schilde ohne Anführungszeichen", tmp, None, index), {})
            old, new = savediff.State(Path("a.sav"), "2200.01.01"), savediff.State(Path("b.sav"), "2201.01.01", techs={"tech_warp_5": "1"})
            facts = savediff.tech_facts({"tech_warp_5": "", "tech_schild": "Schilde"}, [old, new])
            self.assertIn("im früheren Spielstand nicht erforscht, im späteren erforscht (Stufe 1)", facts[0])
            self.assertIn("(„Schilde“): beim Reich des Spielers im Spielstand b.sav (2201.01.01) nicht erforscht", facts[1])


class PlanetIds(unittest.TestCase):
    def test_ids(self):
        self.assertEqual(savediff.planet_ids("Tello II [ID: #8258] und Planet-ID 12, [ID: #8258]"), ["8258", "12"])
        self.assertEqual(savediff.planet_ids("EVENT-ID: STH_borg.1007 im Jahr 2250, Planet 3"), [])


if __name__ == "__main__":
    unittest.main()

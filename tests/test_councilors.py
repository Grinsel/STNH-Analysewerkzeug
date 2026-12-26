"""Großprüfung der Ratsposten ohne Staatselement (councilors.py). Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import councilors  # noqa: E402
import scanner  # noqa: E402
import sweep  # noqa: E402
from appcase import AppCase  # noqa: E402

SEATS = """
councilor_research = { leader_class = { scientist } possible = { is_nomadic = no } modifier = { ships_upkeep_mult = -0.1 } }
councilor_ruler_klingon = { possible = { always = no } modifier = { ships_upkeep_mult = -0.2 } }
councilor_mindwarden = { possible = { always = no } modifier = { ships_upkeep_mult = -0.2 } }
councilor_mining = { custom_tooltip = "mining_tip" }
councilor_broken = { conditional_tooltip = no_such_tip modifier = { raw_mult = 1 } }
councilor_guilds = { civic = civic_guilds custom_tooltip = no_text_either }
"""
EN = {"councilor_research": "Science Officer", "councilor_research_desc": "Leads research", "councilor_ruler_klingon": "Chancellor", "councilor_ruler_klingon_desc": "Rules", "councilor_mining": "Chairman of Mines",
      "councilor_mining_desc": "Mines", "mining_tip": "Stability +1", "councilor_broken": "Keeper of the Peace", "councilor_broken_desc": "Guards the $building_gone$", "building_gone": "Vault",
      "mod_ships_upkeep_mult": "Ship Upkeep", "mod_raw_mult": "Raw Mult"}
DE = EN | {"councilor_research": "Forschung", "councilor_research_desc": "Leitet die Forschung", "councilor_mining": "Bergbauvorsitzender", "mod_ships_upkeep_mult": "Schiffsunterhalt", "mod_raw_mult": "raw_mult_name_x"}


def world(root: Path, seats: str = SEATS):
    for sub, name, text in ((councilors.SEATS, "a.txt", "councilor_research = { }\ncouncilor_mining = { }"), ("localisation/english", "a_l_english.yml", 'l_english:\n councilor_research_desc:0 "Leads research"\n councilor_mining_desc:0 "Before"')):
        (root / sub).mkdir(parents=True, exist_ok=True)
        (root / sub / name).write_text(text, encoding="utf-8")
    lines = {councilors.SEATS + "a.txt": seats.splitlines(), "common/governments/authorities/a.txt": ["ruler_council_position = councilor_ruler_klingon # ruler_council_position = councilor_mindwarden"],
             "common/pop_jobs/j.txt": ['has_councilor = { COUNCILOR = "councilor_mining" }', "mult = value:councilor_level|TYPE|councilor_mining|"], "events/e.txt": ["set_council_position = councilor_research"],
             "events/f.txt": ["is_councilor_type = councilor_broken"], "common/personalities/p.txt": ["is_councilor_type = councilor_research"]}
    entry = lambda d: {k: scanner.LocEntry(k, v, "l.yml", 1, "mod") for k, v in d.items()}
    return BUILD(SimpleNamespace(lines=lines, vanilla=set()), SimpleNamespace(entries={"english": entry(EN), "german": entry(DE)}), root)


BUILD = councilors.build


class Seats(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.w = world(self.root)

    def test_rulers_are_in_use_even_if_switched_off(self):
        self.assertEqual((set(self.w.items), self.w.skipped), ({"councilor_research", "councilor_ruler_klingon", "councilor_mining", "councilor_broken"}, 1))      # mit civic: siehe Staatselemente

    def test_without_ai(self):
        got = {(f.key, f.kind, f.cause) for f in councilors.sure(self.w)}
        self.assertEqual(got, {("councilor_broken", "Text", "englisch councilor_broken"), ("councilor_broken", "Text", "fehlt no_such_tip"), ("councilor_broken", "Modifikator", "roh mod_raw_mult"),
                               ("councilor_broken", "Gebäude", "gebäude building_gone"), ("councilor_broken", "Text", "englisch councilor_broken_desc")})

    def test_what_the_ai_gets_to_see(self):
        tell = lambda k: councilors.tell(self.w, self.w.items[k])
        self.assertIn("Andere Skripte fragen danach: common/pop_jobs/j.txt", tell("councilor_mining"))
        self.assertIn("Tooltip EN: Stability +1", tell("councilor_mining"))
        self.assertIn("Beschreibung für die Mod geändert", tell("councilor_mining"))
        self.assertIn("Beschreibung unverändert", tell("councilor_research"))
        self.assertNotIn("fragen danach", tell("councilor_research"))                         # nur besetzt, oder nur für KI-Reiche
        self.assertIn("Posten des Herrschers", tell("councilor_ruler_klingon"))
        self.assertIn("nur in dieser Mod", tell("councilor_ruler_klingon"))
        self.assertIn("events/f.txt", tell("councilor_broken"))

    def test_claims_that_can_be_checked(self):
        keys = ["councilor_mining", "councilor_research", "councilor_ruler_klingon"]
        ask = lambda letter: [len(v) for v in sweep.read(councilors, self.w, [self.w.items[k] for k in keys], "\n".join(f'P{n} | {letter} | "Schlüssel: {k}" | Grund' for n, k in enumerate(keys, 1))).values()]
        self.assertEqual((ask("A"), ask("B")), ([0, 1, 1], [1, 1, 0]))                        # die Wirkung von „mining“ steht bei den Berufen


class InTheWindow(AppCase):
    def test_nothing_found_is_said(self):
        app = self.app
        win = sweep.show(app)
        win.cmb_area.current(list(sweep.AREAS).index("councilors"))
        win.load()
        self.assertIn("Noch nichts geprüft", win.var_state.get())
        self.assertNotIn("nichts gefunden", win.var_state.get())
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(sweep.State, "save"):
            win.state_.checked(councilors, world(Path(tmp), "\n".join(SEATS.splitlines()[:4])), "aaaa1111")
        win.regroup()
        win.tell_state()
        text = win.var_state.get()
        self.assertIn("2 Einträge geprüft ohne KI", text)
        self.assertIn("Ohne KI wurde hier nichts gefunden.", text)
        self.assertIn("nicht geprüft: 1.", text)
        self.assertEqual((win.found, win.kinds), ([], ["alle", "Text", "Modifikator", "Gebäude", "Text und Wirkung", "Aus Vanilla"]))


if __name__ == "__main__":
    unittest.main()

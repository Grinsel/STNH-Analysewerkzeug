"""Namen und Rohstoffe der Stellen (jobnames.py). Alles nachgebaut, keine Dateien der Mod. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cards  # noqa: E402
import jobnames as j  # noqa: E402
import scanner  # noqa: E402
import sweep  # noqa: E402

JOBS = {"gatherer": ("Biomass Gatherer", "food"), "baker": ("Food Baker", "food"), "priest": ("Priest", "unity"), "smith": ("Mineral Smith", "alloys"), "melter": ("Melts Minerals", "alloys"), "idle": ("Energy Lounger", ""), "off": ("Biomass Nobody", "food"),
        **{f"d{n}": ("Many Drones", "food") for n in range(7)}}
FILES = {
    "common/pop_jobs/a.txt": "\n".join(f"{k} = {{ possible = {{ owner = {{ is_undine_empire = yes }} }} resources = {{ category = c {f'produces = {{ {r} = 5 }}' if r else ''} {'upkeep = { minerals = 1 }' if k == 'melter' else ''} }} }}" for k, (_, r) in JOBS.items()),
    "common/strategic_resources/a.txt": "food = { }\nminerals = { }\nalloys = { }\nunity = { }\nenergy = { }\nconsumer_goods = { }\nsr_crew = { }",
    "common/governments/authorities/a.txt": "auth_psionic_consensus = { localization_postfix = psionic }",
    "common/buildings/a.txt": "house = { planet_modifier = { " + " ".join(f"job_{k}_add = 1" for k in JOBS if k != "off") + " } }",
    "common/zones/a.txt": """
zone_mixed = {
	triggered_desc = { trigger = { owner = { is_gestalt = yes has_civic = x } } text = job_ghost_effect_desc }
	triggered_desc = { trigger = { always = no } text = job_never_effect_desc }
	triggered_desc = { text = job_priest_effect_desc }
	triggered_desc = { text = other_text }
}
""",
}
TEXTS = {"food": "$concept_food$", "concept_food": "Food", "minerals": "Minerals", "alloys": "Alloys", "unity": "Unity", "energy": "Energy", "consumer_goods": "Supplies", "consumer_goods_psionic": "Biomass", "sr_crew": "Officers", "sr_crew_psionic": "Drones",
         "job_ghost": "Ghost", "job_ghost_effect_desc": "[ghost.GetIcon] haunts", "job_never": "Never", "job_never_effect_desc": "x", "job_priest_effect_desc": "x", "other_text": "[Root.GetName] [spook.GetNamePlural]"} | {f"job_{k}": n for k, (n, _) in JOBS.items()}


class Names(unittest.TestCase):
    def setUp(self):
        entry = {k: scanner.LocEntry(k, v, "l.yml", 1, "mod") for k, v in TEXTS.items()}
        self.w = j.build(SimpleNamespace(lines={k: v.splitlines() for k, v in FILES.items()}, vanilla=set()), SimpleNamespace(entries={"english": entry, "german": {}}), Path("fehlt"))
        self.found = j.sure(self.w)

    def test_a_name_with_another_resource(self):
        got = [f for f in self.found if f.kind == j.NAMED]
        self.assertEqual([f.key for f in got], ["gatherer"])      # „Biomass“ sind bei den Undine die Versorgungsgüter. „Mineral“ ist nicht „Minerals“, Verbrauchtes zählt nicht, „Drones“ ist ein gewöhnliches Wort
        self.assertIn("Bei Undine heißt so consumer_goods", got[0].note)
        self.assertEqual((got[0].level, got[0].clear, got[0].ask), (j.MAYBE, False, j.ASK))

    def test_the_card_has_all_it_needs(self):
        f = next(f for f in self.found if f.key == "gatherer")
        text = cards.tell(cards.make(self.w, f))
        for want in ("Name EN: Biomass Gatherer", "produces = { food = 5 }", "consumer_goods heißt „biomass“"):
            self.assertIn(want, text)
        with tempfile.TemporaryDirectory() as d:
            st = sweep.State(Path(d) / "s.json")
            st.checked(j, self.w, "v")
            self.assertEqual([x["key"] for x in st.open_cards()], ["gatherer"])                # nur das ist eine Frage für die lokale KI

    def test_a_job_that_does_not_exist(self):
        got = [f for f in self.found if f.kind == j.NO_JOB]
        self.assertEqual([(f.key, f.cause, f.clear) for f in got], [("zone_mixed", "stelle fehlt ghost", True)])      # was nie zu sehen ist oder keinen Namen als Stelle hat, zählt nicht
        self.assertIn("Undine", got[0].note)
        self.assertNotIn("gewöhnliche", got[0].note)


if __name__ == "__main__":
    unittest.main()

"""Bereich „Traditionen“ der Großprüfung (traditions.py), ohne KI und ohne Spiel. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import scanner  # noqa: E402
import traditions as tr  # noqa: E402

GAME = {"common/traditions/00.txt": ["tr_old = { modifier = { pop_happiness = 0.1 } }"]}
CATEGORY = 'tradition_a = { adoption_bonus = "tr_a_adopt" traditions = { "tr_a_1" "tr_a_2" } }'


def world(script, category=CATEGORY, others=None, texts=None, game=None):
    lines = {"common/traditions/a.txt": ("tr_a_adopt = { modifier = { pop_happiness = 0.1 } }\n" + script).splitlines(), "common/tradition_categories/a.txt": category.splitlines(),
             **{k: v.splitlines() for k, v in (others or {}).items()}}
    en = {"tradition_a": "Harmony", "tr_a_1": "Mind", "tr_a_1_desc": "Happy people.", "tr_a_2": "Body", "tr_v": "Undine Mind", "EMPTY": "\\n", "TIP": "Gives something"} | (texts or {})
    entry = lambda d: {k: scanner.LocEntry(k, v, "l.yml", 1, "mod") for k, v in d.items()}
    return tr.make(lines, set(), {"english": entry(en), "german": entry({k: v if v == "\\n" else v + " (de)" for k, v in en.items()})}, GAME if game is None else game)


FINE = "tr_a_1 = { modifier = { pop_happiness = 0.2 } }\ntr_a_2 = { modifier = { pop_happiness = 0.2 } }\n"


class Traditions(unittest.TestCase):
    def found(self, w):
        return {(f.level, f.kind, f.key) for f in tr.sure(w)}

    def test_nothing_wrong(self):
        w = world(FINE)
        self.assertEqual(tr.sure(w), [])
        self.assertEqual(w.sort, {"tr_a_adopt": tr.TRADITION, "tr_a_1": tr.TRADITION, "tr_a_2": tr.TRADITION, "tradition_a": tr.CATEGORY})

    def test_categories_and_references(self):
        w = world(FINE + "tr_allein = { modifier = { pop_happiness = 0.2 } possible = { has_tradition = tr_weg } }", CATEGORY.replace('"tr_a_2" }', '"tr_a_2" "tr_fehlt" }'), texts={"tr_allein": "Alone"})
        self.assertEqual(self.found(w), {("sicher", tr.VERWEIS, "tr_allein"), ("sicher", tr.VERWEIS, "tradition_a")})
        self.assertEqual(len(tr.sure(w)), 3)

    def test_no_effect_is_only_a_suspicion_and_other_scripts_count(self):
        script = "tr_a_1 = { }\ntr_a_2 = { on_enabled = { give_technology = tech_x } }\n"
        self.assertEqual(self.found(world(script)), {(tr.MAYBE, tr.WIRKUNG, "tr_a_1")})
        self.assertEqual(self.found(world(script, others={"events/e.txt": "country_event = { trigger = { has_tradition = tr_a_1 } }"})), set())
        shown = "country_event = { desc = { trigger = { has_tradition = tr_a_1 } text = x } }"
        self.assertEqual(self.found(world(script, others={"events/e.txt": shown})), {(tr.MAYBE, tr.WIRKUNG, "tr_a_1")})      # nur eine Anzeige

    def test_variants(self):
        swap = "tradition_swap = {{ name = tr_v inherit_effects = {} inherit_name = no trigger = {{ is_undine_empire = yes }} {} }}"
        make = lambda inherit, more: world(f"tr_a_1 = {{ modifier = {{ pop_happiness = 0.2 }} {swap.format(inherit, more)} }}\ntr_a_2 = {{ modifier = {{ pop_happiness = 0.2 }} }}")
        self.assertEqual(self.found(make("no", "")), {(tr.MAYBE, tr.VARIANTE, "tr_a_1")})
        self.assertEqual(self.found(make("yes", "")), set())
        self.assertEqual(self.found(make("no", "modifier = { pop_happiness = 0.3 }")), set())
        w = make("no", "custom_tooltip = EMPTY modifier = { pop_happiness = 0.3 }")            # wie tr_harmony_undine_4
        f, = tr.sure(w)
        self.assertEqual((f.level, f.kind), (tr.MAYBE, tr.LEER))
        self.assertIn("pop_happiness", f.note)
        self.assertIn("is_undine_empire", tr.tell(w, w.items["tr_a_1"]))

    def test_texts_of_a_variant(self):
        w = world(FINE.replace("tr_a_1 = {", "tr_a_1 = { tradition_swap = { name = tr_neu inherit_name = no inherit_effects = yes }", 1))
        self.assertEqual(self.found(w), {("sicher", "Text", "tr_a_1")})
        w = world(FINE.replace("tr_a_1 = {", "tr_a_1 = { tradition_swap = { name = tr_neu inherit_name = yes inherit_effects = yes }", 1))
        self.assertEqual(self.found(w), set())

    def test_unknown_modifiers(self):
        w = world(FINE.replace("pop_happiness = 0.2", "pop_hapiness = 0.2", 1))
        self.assertEqual(self.found(w), {(tr.MAYBE, tr.UNBEKANNT, "tr_a_1")})
        w = world(FINE.replace("pop_happiness = 0.2", "mein_eigener = 0.2", 1), others={"common/scripted_modifiers/m.txt": "mein_eigener = { icon = x }"})
        self.assertEqual(self.found(w), set())

    def test_switched_off_and_the_ai(self):
        w = world(FINE.replace("tr_a_2 = {", "tr_a_2 = { potential = { always = no }", 1))
        self.assertEqual((w.skipped, "tr_a_2" in w.items), (1, False))
        self.assertEqual([t.key for t in w.items.values() if tr.asks(w, t)], ["tr_a_1"])      # nur sie hat Text und Wirkung
        self.assertTrue(tr.excused(w, w.items["tr_a_1"], "B"))


if __name__ == "__main__":
    unittest.main()

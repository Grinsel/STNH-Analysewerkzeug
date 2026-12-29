"""Nachschlagen und Nachprüfen ohne KI (lookup.py), mit erfundenen Beispielen. Start: python -m unittest discover tests"""
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bugsearch  # noqa: E402
import cases  # noqa: E402
import gui  # noqa: E402
import localtools as lt  # noqa: E402
import lookup  # noqa: E402
import savediff  # noqa: E402
from appcase import AppCase  # noqa: E402

FOG = """# Kommentar
fog_drift = {
	picture = GFX_fog
	stages = {
		thin_fog = {
			icon = GFX_a
			end = 30
			custom_tooltip = nothing_yet
		}
		thick_fog = {
			end = 100
			modifier = { ship_speed_mult = -0.2 }
			triggered_modifier = {
				potential = { has_ethic = ethic_pacifist }
				modifier = { planet_stability_add = 5 }
			}
			on_monthly = { random_list = { 10 = { add_resource = { energy = 5 } } } }
		}
	}
	approach = {
		name = wait_it_out
		default = yes
		on_select = { custom_tooltip = just_wait }
	}
	approach = {
		name = fly_through
		allow = { has_technology = tech_scanner }
		resources = { upkeep = { energy = 10 } }
	}
}
"""
GAME = """storm_season = {
	stages = {
		calm_1 = {
			end = 20
			triggered_modifier = {
				potential = { always = yes }
				modifier = { ship_speed_mult = -0.1 }
			}
		}
	}
	approach = {
		name = brace_for_it
	}
}
"""
REL = "common/situations/fog.txt"


def search(text=FOG, rel=REL):
    lines = text.splitlines()
    return SimpleNamespace(lines={rel: lines}, defs={"fog_drift": (rel, 2)})


class Table(unittest.TestCase):
    def test_every_stage_with_effects_and_conditions(self):
        got = lookup.table(search(), ["fog_drift"], "der Nebel tut nichts")
        self.assertIn("### Ausgezählt: fog_drift, Stufen (common/situations/fog.txt)\n2 insgesamt, davon 1 ohne jede Auswirkung im Skript. Die Tabelle ist vollständig", got)
        rows = {r.split(" (Zeile")[0].strip("| "): r for r in got.splitlines() if r.startswith("| ") and "(Zeile" in r}
        self.assertEqual(rows["thin_fog"], "| thin_fog (Zeile 5) | end = 30 | keine | – |")
        self.assertIn("modifier (Zeile 12): ship_speed_mult = -0.2", rows["thick_fog"])
        self.assertIn("triggered_modifier (Zeile 13): planet_stability_add = 5 [nur wenn potential: has_ethic = ethic_pacifist]", rows["thick_fog"])
        self.assertIn("random_list", rows["thick_fog"])
        self.assertEqual(rows["wait_it_out"], "| wait_it_out (Zeile 20) | – | keine | – |")              # nur ein Hinweistext ist keine Wirkung
        self.assertTrue(rows["fly_through"].endswith("| allow: has_technology = tech_scanner |"))

    def test_other_objects_only_when_someone_asks_for_all(self):
        s = search("x_policy = {\n\toption = { name = a }\n\toption = { name = b }\n}", "common/policies/x.txt")
        s.defs = {"x_policy": ("common/policies/x.txt", 1)}
        self.assertEqual(lookup.table(s, ["x_policy"], "Der Knopf fehlt"), "")
        self.assertIn("| b (Zeile 3)", lookup.table(s, ["x_policy"], "Prüfe alle Optionen"))
        self.assertEqual(lookup.table(s, ["gibt_es_nicht"], "alle"), "")

    def test_a_long_one_says_what_is_missing(self):
        text = "fog_drift = {\n\tstages = {\n" + "".join(f"\t\tpart_{n} = {{ end = {n} modifier = {{ a_{n}_add = {n} }} }}\n" for n in range(40)) + "\t}\n}"
        s = search(text)
        s.defs = {"fog_drift": (REL, 1)}
        got = lookup.table(s, ["fog_drift"], "")
        self.assertIn("40 insgesamt", got)
        self.assertIn(f"nur die ersten {lookup.ROWS}", got)
        self.assertNotIn("vollständig", got)
        self.assertLess(len(got), lookup.ROOM + 500)


class Claims(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game = Path(tmp.name)
        (self.game / "common" / "situations").mkdir(parents=True)
        (self.game / "common" / "situations" / "storm.txt").write_text(GAME, encoding="utf-8")
        self.v = lookup.Vanilla(self.game)

    def wrong(self, cause, text=FOG):
        return lookup.refuted(search(text), self.v, f"### Ursache\n{cause}\n### Lösung\nx")

    def test_the_same_nesting_in_the_base_game_refutes_it(self):
        for said in ("In common/situations/fog.txt, Zeile 13 ist `triggered_modifier` falsch verschachtelt.", "common/situations/fog.txt:13: `triggered_modifier` gehört direkt in die Situation.",
                     "Die Verschachtelung von `triggered_modifier = {` in common/situations/fog.txt (Zeile 14) ist fehlerhaft.", "In common/situations/fog.txt line 13 `triggered_modifier` is wrongly nested."):
            with self.subTest(said=said):
                got = self.wrong(said)
                self.assertEqual(len(got), 1)
                self.assertIn("Zeile 13, genauso verschachtelt wie im Grundspiel (stellaris/common/situations/storm.txt:5): stages > thick_fog > triggered_modifier", got[0][1])

    def test_a_real_fault_stays(self):
        moved = FOG.replace("\tpicture = GFX_fog\n", "\ttriggered_modifier = { potential = { always = yes } }\n")      # so steht es im Grundspiel nie
        self.assertEqual(self.wrong("In common/situations/fog.txt, Zeile 3 ist `triggered_modifier` falsch verschachtelt.", moved), [])
        self.assertEqual(self.wrong("In common/situations/fog.txt, Zeile 12 ist `modifier` falsch verschachtelt."), [])      # direkt in der Stufe steht es dort nicht
        self.assertEqual(self.wrong("In common/situations/fog.txt, Zeile 13 fehlt die Bedingung in `triggered_modifier`."), [])      # keine Aussage über die Schreibweise
        self.assertEqual(lookup.refuted(search(), lookup.Vanilla(None), "### Ursache\nIn common/situations/fog.txt, Zeile 13 ist `triggered_modifier` falsch verschachtelt."), [])

    def test_spelling(self):
        got = self.wrong("`ship_speed_mult` ist kein gültiger Modifikator, siehe common/situations/fog.txt Zeile 12.")
        self.assertIn("schreibt das Grundspiel genauso (stellaris/common/situations/storm.txt:7)", got[0][1])
        self.assertEqual(self.wrong("`shp_sped_mlt` ist falsch geschrieben."), [])

    def test_only_the_wrong_sentence_goes(self):
        text = "### Ursache\nIn common/situations/fog.txt, Zeile 13 ist `triggered_modifier` falsch verschachtelt. Vermutung: Die Bedingung `ethic_pacifist` in Zeile 14 trifft bei diesem Reich nicht zu, darum wirkt nichts.\n### Lösung\nx\n"
        left = lookup.strip(text, lookup.refuted(search(), self.v, text))
        cause = lookup._cause(left)
        self.assertNotIn("falsch verschachtelt", cause)
        self.assertIn("trifft bei diesem Reich nicht zu", cause)
        self.assertIn(lookup.GONE, left)
        self.assertTrue(left.endswith("### Lösung\nx\n"))
        alone = "### Ursache\nIn common/situations/fog.txt, Zeile 13 ist `triggered_modifier` falsch verschachtelt.\n### Lösung\nx"
        self.assertEqual(lookup.strip(alone, lookup.refuted(search(), self.v, alone)), "")
        self.assertEqual(lookup.strip(text, []), text)


class Empire(unittest.TestCase):
    def test_class_archetype_ethics_and_authority(self):
        save = ('player={ { name="x" country=3 } }\nspecies_db=\n{\n\t7=\n\t{\n\t\ttraits=\n\t\t{\n\t\t}\n\t\tclass="AAA"\n\t}\n\t12=\n\t{\n\t\tclass="FOG"\n\t\ttraits=\n\t\t{\n\t\t\ttrait="trait_calm"\n\t\t}\n\t}\n}\n'
                'country=\n{\n\t3=\n\t{\n\t\tfounder_species_ref=12\n\t\tethos=\n\t\t{\n\t\t\tethic="ethic_pacifist"\n\t\t}\n\t\tgovernment=\n\t\t{\n\t\t\ttype="gov_a"\n\t\t\tauthority="auth_b"\n\t\t\tcivics=\n\t\t\t{\n\t\t\t\t"civic_c"\n\t\t\t}\n\t\t}\n\t}\n}\n')
        with tempfile.TemporaryDirectory() as d:
            mod = Path(d) / "mod"
            (mod / "common" / "species_classes").mkdir(parents=True)
            (mod / "common" / "species_classes" / "c.txt").write_text("FOG = { archetype = VAPOUR trait = trait_calm }", encoding="utf-8")
            with zipfile.ZipFile(Path(d) / "a.sav", "w") as z:
                z.writestr("meta", 'version="v4"\ndate="2210.01.01"\n')
                z.writestr("gamestate", "\nplayer=\n{\n\t{\n\t\tcountry=3\n\t}\n}\n" + save.split("\n", 1)[1])
            st = savediff.load(Path(d) / "a.sav")
            self.assertEqual((st.species_class, st.species_traits), ("FOG", ["trait_calm"]))
            one, two = lookup.player(st, mod, None)
            self.assertIn("Spezies-Klasse FOG, Archetyp VAPOUR (common/species_classes/c.txt:1). Eigenschaften der Spezies: trait_calm.", one)
            self.assertEqual(two, "Reich des Spielers: Ethiken ethic_pacifist, Herrschaftsform auth_b, Regierung gov_a, Staatsprinzipien civic_c.")
            self.assertIn("keine Definition gefunden", lookup.player(st, Path(d) / "leer", None)[0])


class LongFiles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        f = Path(tmp.name) / "common" / "situations" / "fog.txt"
        f.parent.mkdir(parents=True)
        f.write_text(FOG + "".join(f"other_{n} = {{\n\ta = 1\n}}\n" for n in range(200)), encoding="utf-8")
        self.new = lambda **k: lt.Reader({"mod": Path(tmp.name)}, **k)

    def test_blocks_of_a_file_and_inside_one(self):
        r = self.new()
        top = r.call("bloecke", {"datei": "mod/" + REL})[1].splitlines()
        self.assertEqual((top[0], top[1].split()), ("mod/common/situations/fog.txt, 630 Zeilen, 201 Blöcke auf oberster Ebene", ["2–30", "fog_drift"]))
        self.assertIn("weitere, bitte mit text eingrenzen", top[-1])
        self.assertEqual([x.split()[-1] for x in r.call("bloecke", {"datei": REL, "in": "stages"})[1].splitlines()[1:]], ["thin_fog", "thick_fog"])
        self.assertEqual(r.call("bloecke", {"datei": REL, "text": "other_19"})[1].count("other_19"), 12)
        self.assertIn("gibt es in dieser Datei nicht", r.call("bloecke", {"datei": REL, "in": "nix"})[1])
        self.assertIn("ist ein Ordner", r.call("bloecke", {"datei": "mod/common"})[1])
        self.assertIn("Abgelehnt", r.call("bloecke", {"datei": "mod/../../x.txt"})[1])
        self.assertEqual(r.looks, [])                                                         # Namen von Blöcken belegen nichts

    def test_it_knows_what_it_has_not_read(self):
        r = self.new()
        got = r.call("lies", {"datei": REL, "ab": 1, "zeilen": 100})[1]
        self.assertIn("Zeile 1 bis 100 von 630", got)
        self.assertIn("Danach kommen noch 530 Zeilen, weiter mit ab=101", got)
        r.call("lies", {"datei": REL, "ab": 200, "zeilen": 1})
        self.assertIn("fog.txt: Zeile 1–100, 200 von 630", r.seen())
        self.assertTrue(r.transcript().startswith("Nur teilweise gelesen"))                   # auch der Prüfer erfährt es
        said = []

        def turn(messages, tools, think):
            said.append(messages[-1]["content"])
            return {"content": "", "thinking": "", "tokens": 1, "calls": [{"function": {"name": "suche", "arguments": {"text": f"other_{len(said)}"}}}]} if tools else {"content": "### Belege fehlen", "thinking": "", "tokens": 1, "calls": []}
        lt.converse(turn, "x", 30000, r)
        self.assertIn("Nur teilweise gelesen", said[-1])

    def test_switched_off_it_is_as_before(self):
        r = self.new(more=False)
        self.assertEqual([t["function"]["name"] for t in r.spec], ["suche", "lies", "ordner"])
        self.assertIn("gibt es nicht", r.call("bloecke", {"datei": REL})[1])
        self.assertTrue(r.call("lies", {"datei": REL})[1].splitlines()[-1].lstrip().startswith("60"))
        self.assertEqual(r.seen(), "")


class InTheTool(AppCase):
    """Was bekommt die KI wirklich, und was wird aus einer widerlegten Ursache? Eine KI wird dabei nie gefragt."""

    def setUp(self):
        super().setUp()
        app = self.app
        base = Path(app.CASES).parent
        mod, game = base / "m", base / "g"
        for root, rel, text in ((mod, REL, FOG + "".join(f"other_{n} = {{ a = 1 }}\n" for n in range(400))), (game, "common/situations/storm.txt", GAME), (mod, "localisation/english/x_l_english.yml", 'l_english:\n fog_drift:0 "Fog"\n')):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8-sig")
        app.var_mod.set(str(mod))
        app.var_game.set(str(game))
        app.index = app.search = None
        app._engines, app._abilities = (["m"], False), {"m": {"tools"}}
        app.cmb_model.set("m")
        app.var_review.set(False)
        self.prompts, self.answers = [], []
        for target, name, value in ((app, "_run_ollama", self.ollama), (app, "_run_claude", mock.Mock(side_effect=AssertionError)), (app, "_ollama_unload", lambda *a: None), (gui, "stellaris_running", lambda: False)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        app.txt_desc.insert("1.0", "Die Situation fog_drift bewirkt nichts, der Bonus fehlt")

    def ollama(self, prompt, model, stopped=None, reader=None, *a):
        self.prompts.append(prompt)
        self.reader = reader
        reader.call("lies", {"datei": REL, "ab": 1, "zeilen": 30})
        return self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]

    def wait(self):
        end = time.time() + 30
        while self.app._busy and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.app.update()
        self.assertFalse(self.app._busy)

    def run_it(self, *answers):
        self.answers = list(answers)
        self.app.start_bug_search()
        self.wait()
        self.app.analyse_bug("ollama")
        self.wait()

    def test_table_length_and_tool_are_in_the_question(self):
        self.run_it("### Ursache\nDie Stufe `thin_fog` hat keine Auswirkung, common/situations/fog.txt Zeile 5.\n### Lösung\nx\n")
        self.assertIn("### Ausgezählt: fog_drift, Stufen", self.prompts[0])
        self.assertIn("- common/situations/fog.txt: 430 Zeilen", self.prompts[0])
        self.assertIn(bugsearch.MORE_RULE, self.prompts[0])
        self.assertTrue(self.reader.more)

    def test_the_switch_turns_all_of_it_off(self):
        self.app.set_option("look_more", False)
        self.run_it("### Ursache\nIn common/situations/fog.txt, Zeile 13 ist `triggered_modifier` falsch verschachtelt.\n### Lösung\nx\n")
        for word in ("Ausgezählt", "Länge der Dateien", "bloecke"):
            self.assertNotIn(word, self.prompts[0])
        self.assertFalse(self.reader.more)
        self.assertIn("falsch verschachtelt", self.app._last_bug_analysis)

    def test_a_refuted_cause_is_never_the_result(self):
        wrong = "### Ursache\nIn common/situations/fog.txt, Zeile 13 ist `triggered_modifier` falsch verschachtelt.\n### Lösung\nx\n"
        self.run_it(wrong)
        self.assertEqual(len(self.prompts), 2)                                                # einmal darf sie nachbessern und erfährt, warum
        self.assertIn("genauso verschachtelt wie im Grundspiel (stellaris/common/situations/storm.txt:5)", self.prompts[1])
        self.assertEqual((self.app._last_bug_analysis, self.app._verdict), ("", cases.NO_EVIDENCE))
        self.assertIn("Die genannte ist widerlegt", self.app.txt_bug_de.get("1.0", "end"))
        self.assertIn("Damit ist die genannte Ursache widerlegt", self.app.txt_bug_ai.get("1.0", "end"))

    def test_the_rest_of_the_cause_stays(self):
        self.run_it("### Ursache\nIn common/situations/fog.txt, Zeile 13 ist `triggered_modifier` falsch verschachtelt. Vermutung: Die Bedingung in Zeile 14 trifft bei diesem Reich nie zu, darum wirkt der Bonus nicht.\n### Lösung\nx\n")
        got = self.app._last_bug_analysis
        self.assertIn("trifft bei diesem Reich nie zu", lookup._cause(got))
        self.assertNotIn("falsch verschachtelt", lookup._cause(got))
        self.assertIn(lookup.GONE, got)


if __name__ == "__main__":
    unittest.main()

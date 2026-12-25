"""Vorprüfung ohne KI (precheck.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import batch  # noqa: E402
import bugsearch  # noqa: E402
import chain  # noqa: E402
import gui  # noqa: E402
import locate  # noqa: E402
import precheck  # noqa: E402
import scanner  # noqa: E402
from appcase import AppCase  # noqa: E402

LANGS = ("english", "german", "french", "polish", "russian", "spanish", "braz_por")


def write(root: Path, rel: str, text: str):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8-sig")


def loc(root: Path, name: str, lang: str, **texts):
    write(root, f"localisation/{lang}/{name}_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in texts.items()))


def worlds(base: Path) -> tuple[Path, Path]:
    """Kleine Mod und kleines Grundspiel nach den Prüffällen aus dem Auftrag."""
    mod, game = base / "m", base / "g"
    write(game, "common/scripted_loc/00_loc.txt", "defined_text = {\n\tname =  GetMindDesc\n}\ndefined_text = {\n\tname = GetRefiners\n}\ndefined_text = { name = GetKept }")
    write(game, "common/scripted_loc/01_loc.txt", "defined_text = { name = GetVanillaOnly }")
    write(mod, "common/scripted_loc/00_loc.txt", "defined_text = { name = GetKept }\n# name = GetMindDesc")
    loc(game, "g", "english", greet="Hello [Root.GetName|U]", x="[GetMindDesc]")
    for lang in ("english", "german"):
        loc(mod, "m", lang, ap_mind_desc="[GetMindDesc]", mod_refiners_mult="Aus $refiner_plural$", refiner_plural="[Root.GetRefiners]", tech_ok_desc="[GetKept] [GetVanillaOnly] [This.GetName] [concept_a]",
            tech_typo_desc="Der [GetRutlerTitle]", tech_loop_a="$tech_loop_b$", tech_loop_b="$tech_loop_a$")
    write(mod, "common/ascension_perks/a.txt", "ap_mind = {\n\tpotential = { can_study = yes }\n}")
    write(mod, "common/technology/t.txt", "tech_ok = { cost = 1 }\ntech_typo = { cost = 1 }")
    write(mod, "common/buildings/b.txt", "building_depot_1 = {\n\tcost = 1\n\tpotential = {\n\t\texists = owner\n\t\towner = { has_drone_authority = yes }\n\t}\n\tdestroy_trigger = { NOT = { has_drone_authority = yes } }\n\ton_built = { not_a_condition = yes }\n}")
    write(mod, "common/scripted_triggers/s.txt", "has_drone_authority = {\n\thas_drone_uncached = yes\n}\nhas_drone_uncached = {\n\tOR = {\n\t\thas_country_flag = undine_vanguard # Kommentar\n\t\tround_and_round = no\n\t}\n}\n"
          "round_and_round = { has_drone_authority = yes }\nnot_a_condition = { always = yes }\ncan_study = { has_technology = tech_ok }")
    for lang in LANGS:                                                                       # c) bis auf Russisch überall noch Englisch
        loc(mod, "s", lang, mod_slave_power="$slave$ Political Power" if lang != "russian" else "Vlast $slave$", mod_purge_power={"english": "$purge$ Political Power", "german": "Politische Macht ($purge$)",
            "french": "Poids politique"}.get(lang, "$purge$ Political Power"), **({} if lang == "polish" else {"word_only_here": "Astrometrics"}))
    texts = {f"unlock_max_{n}_desc": f"§HStadt {n}§! \\nErhöht die Anzahl der Bezirke um §G+{n}%§!." for n in range(1, 4)}      # b)
    loc(mod, "t", "german", **texts)
    loc(mod, "t", "english", **{k: "§HCity§! \\nIncreases the number of districts by §G+2%§!." for k in texts})
    write(mod, "common/technology/u.txt", "\n".join(f"tech_unlock_nr_{n} = {{\n\tdesc = unlock_max_{1 + n % 3}_desc\n}}" for n in range(5)))
    write(mod, "common/technology/w.txt", "tech_works_here = {\n\tcost = 1\n}\ntech_does_nothing = {\n\tmodifier = { ship_speed_mult = 0.1 }\n}")      # d)
    write(mod, "common/districts/d.txt", "district_lab = {\n\ttriggered_planet_modifier = {\n\t\tpotential = {\n\t\t\towner = { has_technology =  tech_works_here }\n\t\t}\n\t\tplanet_labs_mult = 0.02\n\t}\n"
          "\ttriggered_planet_modifier = {\n\t\tpotential = { always = yes }\n\t\tother_thing_add = 5\n\t}\n}")
    write(mod, "common/inline_scripts/x/more.txt", "triggered_planet_modifier = {\n\tpotential = { owner = { has_country_flag = sth_has_tech_works_here } }\n\tmodifier = { planet_max_districts_add = 1 }\n}")
    write(mod, "common/technology/c.txt", "# tech_old_one = {\n# }\n##########\n### Sensors - +2 research district\n# Lab utility II\ntech_with_comment = {\n\tcost = 1\n}\n# gehört nicht dazu\n\ntech_no_comment = {\n\tcost = 1\n}\n# cost = 5\ntech_old_code = {\n\tcost = 1\n}")
    write(mod, "common/ai_budget/i.txt", "ai_thing = {\n\tweight = 1\n\tpotential = { has_technology = tech_works_here }\n\tyard_speed_mult = 3\n}\n# has_technology = tech_works_here")
    return mod, game


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.mod, cls.game = worlds(Path(cls.tmp.name))
        cls.index = scanner.build_loc_index(cls.mod, cls.game)
        cls.s = bugsearch.ModSearch(cls.mod, cls.index, cls.game)
        chain._index(cls.s)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_(self, said, text_issue=True, own=(), loose=()):
        return precheck.run(self.s, self.index, chain.resolve_keys(self.s, said), list(own), list(loose), said, text_issue, self.game)

    def test_command_from_a_replaced_file(self):
        """Prüffälle: der Befehl steht nur in einer Datei des Grundspiels, die die Mod ersetzt, auch über $…$ hinweg."""
        for said, command, way in (("ap_mind_desc ist leer", "GetMindDesc", "ap_mind_desc"), ("ap_mind hat keine Beschreibung", "GetMindDesc", "ap_mind_desc"),
                                   ("mod_refiners_mult hat leere Klammern", "GetRefiners", "mod_refiners_mult → refiner_plural")):
            (fact,), _ = self.run_(said)
            self.assertTrue(fact.startswith(f"Textbefehl [{command}] in {way} (EN/DE): Definiert ist der Befehl nur im Grundspiel (common/scripted_loc/00_loc.txt:"), fact)
            self.assertIn("bleibt die Stelle leer", fact)

    def test_commands_that_exist(self):
        self.assertEqual(self.run_("tech_ok_desc")[0], [])                                    # Mod, übriges Grundspiel, vom Spiel selbst
        self.assertEqual(self.run_("tech_loop_a")[0], [])                                     # dreht sich nicht im Kreis
        (fact,), _ = self.run_("tech_typo_desc")
        self.assertIn("weder in der Mod noch im Grundspiel definiert", fact)
        self.assertIn("vermutlich leer", fact)

    def test_without_the_base_game_nothing_is_claimed(self):
        self.assertEqual(precheck.Commands(self.mod, None).missing("GetMindDesc"), "")

    def test_only_certain_and_fitting_things_become_facts(self):
        facts, part = self.run_("ap_mind geht nicht", text_issue=False)
        self.assertEqual(facts, [])
        self.assertIn("Nebenbei", part)
        facts, part = self.run_("ein Text fehlt", loose=["ap_mind_desc"])                     # klang nur ähnlich
        self.assertEqual(facts, [])
        self.assertIn("GetMindDesc", part)

    def test_conditions_down_to_the_last_step(self):
        _, part = self.run_("building_depot_1 fehlt", text_issue=False)
        self.assertIn("fragt in potential (Zeile 5), destroy_trigger (Zeile 7) nach has_drone_authority", part)
        self.assertIn("has_drone_uncached (common/scripted_triggers/s.txt:4): has_drone_uncached = { OR = { has_country_flag = undine_vanguard round_and_round = no } }", part)
        self.assertEqual(part.count("round_and_round (common"), 1)
        self.assertNotIn("not_a_condition", part)

    def test_all_languages_and_a_translated_pattern(self):
        _, part = self.run_("mod_slave_power ist nicht übersetzt")
        self.assertEqual(part.count("noch der englische Text"), 5)
        self.assertIn("russian: „Vlast $slave$“ (localisation/russian/s_l_russian.yml:2)", part)
        self.assertIn("Muster german: mod_purge_power = „Politische Macht ($purge$)“", part)
        self.assertNotIn("Muster spanish", part)                                              # dort gibt es selbst keines
        _, part = self.run_("word_only_here Übersetzung")
        self.assertIn("polish: FEHLT", part)
        self.assertNotIn("noch der englische Text", part)                                     # ein einzelnes Wort darf gleich heißen

    def test_the_same_sentence_elsewhere(self):
        _, part = self.run_("Text unlock_max_2_desc ist falsch")
        self.assertIn("„Erhöht die Anzahl der Bezirke um“ (german) steht in 3 Texten: unlock_max_1_desc, unlock_max_2_desc, unlock_max_3_desc", part)
        self.assertIn("Benutzt von 5 Objekten im Skript: ", part)
        self.assertIn("ist nicht geprüft", part)

    def test_where_it_works(self):
        _, part = self.run_("tech_works_here bringt nichts", text_issue=False)
        self.assertIn("planet_labs_mult = 0.02 in district_lab (common/districts/d.txt:4)", part)
        self.assertIn("planet_max_districts_add = 1 in inline_scripts/x/more (common/inline_scripts/x/more.txt:2)", part)      # über das Flag
        self.assertIn("Außerdem abgefragt an 1 Stelle, ohne Modifikator im selben Block: ai_thing (common/ai_budget/i.txt:3)", part)
        self.assertNotIn("other_thing_add", part)                                             # der Block daneben gehört nicht dazu
        self.assertNotIn("alle Sprachen", part)
        _, part = self.run_("tech_does_nothing bringt nichts", text_issue=False)
        self.assertIn("ship_speed_mult = 0.1", part)
        self.assertIn("fragt sie sonst niemand ab", part)

    def test_comment_of_the_developers(self):
        _, part = self.run_("tech_with_comment tech_no_comment tech_old_code", text_issue=False)
        self.assertIn("- tech_with_comment (common/technology/c.txt:4): „Sensors - +2 research district Lab utility II“", part)
        self.assertEqual(len(precheck.said(part)), 1)                                         # keine Trennlinie, kein alter Code, keine Leerzeile dazwischen
        self.assertTrue(self.s.block_at("common/technology/c.txt", 7).startswith("     4  ### Sensors - +2 research district\n     5  # Lab utility II\n     6  tech_with_comment"))
        self.assertTrue(self.s.block_at("common/technology/c.txt", 12).startswith("    11  tech_no_comment"))

    def test_translation_goes_below_the_original(self):
        _, part = self.run_("tech_with_comment", text_issue=False)
        self.assertIn("1. Sensors - +2 research district", precheck.translation_prompt(part, "auf Deutsch"))
        new = precheck.translated(part, "Gerne!\n1. „Sensoren, +2 Forschungsbezirk“")
        self.assertIn("Lab utility II“\n" + precheck.TRANSLATED + "Sensoren, +2 Forschungsbezirk", new)
        self.assertEqual((precheck.said(new), precheck.translated(part, "Das kann ich nicht"), precheck.said("")), ([], part, []))

    def test_space_is_limited(self):
        self.assertIn(precheck.NOTHING, self.run_("nichts")[1])
        long = precheck._fit(["### a\n" + "x\n" * 3000, "### b\n" + "y\n" * 3000, "### c\n" + "z\n" * 3000])
        self.assertLess(len(long), precheck.ROOM + 300)
        self.assertIn("### a", long)
        self.assertNotIn("### c", long)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        mod, game = worlds(Path(app.CASES).parent)
        app.var_mod.set(str(mod))
        app.var_game.set(str(game))
        app.index = app.search = None

    def wait(self, until):
        end = time.time() + 30

        def poll():
            self.app.after(10, poll) if not until() and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(until())

    def search(self, text):
        app = self.app
        app.new_case()
        app.txt_desc.insert("1.0", text)
        app.start_bug_search()
        self.wait(lambda: not app._busy)
        return app._bug_ctx_text

    def test_it_is_in_the_findings_and_goes_to_the_ai(self):
        app = self.app
        ctx = self.search("Der Text ap_mind_desc fehlt")
        self.assertIn(precheck.HEAD, ctx)
        self.assertIn("Textbefehl [GetMindDesc]", ctx.split(precheck.HEAD)[0])                # oben bei den gesicherten Befunden
        self.assertTrue(any("GetMindDesc" in f for f in app._bug_facts))
        self.assertIn("undine_vanguard", self.search("building_depot_1 lässt sich nicht bauen"))

    def test_button_translates_into_the_case_it_was_started_for(self):
        app = self.app
        app._engines, app._abilities = (["m"], False), {}
        self.search("building_depot_1 lässt sich nicht bauen")
        app._show_step()
        self.assertEqual(app.btn_comment.winfo_manager(), "")
        self.search("tech_with_comment bringt nichts")
        app._show_step()
        self.assertEqual(app.btn_comment.winfo_manager(), "place")
        case = app.case_id()

        def ollama(*a):
            time.sleep(.2)
            return "1. Übersetzt"
        with mock.patch.object(app, "_run_ollama", ollama), mock.patch.object(gui, "stellaris_running", lambda: False), mock.patch.object(app, "_ollama_unload", lambda *a: None), \
                mock.patch.object(app, "_run_claude", side_effect=AssertionError):
            app.translate_comments()
            app.save_case()
            app.new_case()
            app.txt_desc.insert("1.0", "ein anderer Fall")
            self.wait(lambda: not app._busy)
            app.update()
        self.assertEqual((app.txt_desc.get("1.0", "end").strip(), app._bug_ctx_text), ("ein anderer Fall", ""))
        app.open_case_file(app.CASES / f"{case}.json")
        self.assertIn(precheck.TRANSLATED + "Übersetzt", app._bug_ctx_text)
        app._show_step()
        self.assertEqual(app.btn_comment.winfo_manager(), "")

    def test_answers_outside_a_case_have_an_end(self):
        app, sent = self.app, []

        class Conn:
            sock = None

            def __init__(self, *a, **k): pass

            def connect(self): pass

            def close(self): pass

            def request(self, method, path, body, head): sent.append(json.loads(body)["options"].get("num_predict"))

            def getresponse(self): raise OSError("Ende")
        app._usage = {"in": 0, "out": 0}
        with mock.patch.object(gui.http.client, "HTTPConnection", Conn):
            for apart in (True, False):
                app._apart = apart
                with self.assertRaises(Exception):
                    app._ollama_turn([], "m", None, None, lambda: False)
        self.assertEqual(sent, [app.LONGEST, None])

    def test_a_failure_does_not_stop_the_search(self):
        with mock.patch.object(precheck, "run", side_effect=ValueError("x")):
            self.assertIn("building_depot_1", self.search("building_depot_1 lässt sich nicht bauen"))

    def test_older_drafts_are_searched_again_in_a_series(self):
        app = self.app
        self.search("building_depot_1 lässt sich nicht bauen")
        app._bug_ctx_text = "alte Fundstellen"
        app.save_case()
        case = app.known.read(app.CASES / f"{app.case_id()}.json")
        with mock.patch.object(app, "analyse_bug", lambda *a, **k: setattr(app, "_result", "belegt")):
            batch.Batch(app, [case], [], "ollama")
            self.wait(lambda: app.batch is None)
        app.open_case_file(case.file)
        self.assertNotIn("alte Fundstellen", app._bug_ctx_text)

    def old_case(self):
        """Offener Fall aus der Zeit vor der Vorprüfung, dazu eine Attrappe für die lokale KI."""
        app = self.app
        app._engines, self.asked = (["m"], False), []
        self.search("building_depot_1 lässt sich nicht bauen")
        app._bug_ctx_text = "alte Fundstellen"
        p = mock.patch.object(app, "run_ai", lambda engine, prompt, *a, **k: self.asked.append(prompt))
        p.start()
        self.addCleanup(p.stop)

    def test_a_single_old_case_is_searched_first(self):
        app = self.app
        self.old_case()
        app.var_terms.set("Raumdock, eigener Begriff")
        app.analyse_bug("ollama")
        self.assertEqual((app._busy, self.asked), (True, []))
        self.wait(lambda: self.asked)
        self.assertIn(precheck.HEAD, self.asked[0])
        self.assertNotIn("alte Fundstellen", self.asked[0])
        self.assertEqual(app.var_terms.get(), "Raumdock, eigener Begriff")
        app.analyse_bug("ollama")                            # jetzt ist sie da: gleich analysieren
        self.assertEqual((len(self.asked), app._busy), (2, False))

    def test_without_a_precheck_it_does_not_search_forever(self):
        self.old_case()
        with mock.patch.object(precheck, "run", side_effect=ValueError("x")) as run:
            self.app.analyse_bug("ollama")
            self.wait(lambda: self.asked)
            self.assertEqual(run.call_count, 1)

    def test_cancel_other_case_and_other_edition(self):
        app = self.app
        self.old_case()
        app.analyse_bug("ollama")
        app.cancel()
        self.assertIsNone(app._then)
        self.wait(lambda: precheck.HEAD in app._bug_ctx_text)
        app._bug_ctx_text = "alte Fundstellen"
        app.analyse_bug("ollama")
        first = app.case_id()
        app.new_case()                                       # die Fundstellen kommen in den alten Fall, die Analyse startet nicht im neuen
        self.wait(lambda: not app._busy)
        self.assertEqual((self.asked, app._then), ([], None))
        self.assertIn(precheck.HEAD, json.loads((app.CASES / f"{first}.json").read_text(encoding="utf-8"))["ctx"])
        app._load_case(app.CASES / f"{first}.json")
        app._bug_ctx_text, app.report_page.edition = "alte Fundstellen", locate.PUBLIC
        app.analyse_bug("ollama")
        self.assertEqual((len(self.asked), app._busy), (1, False))


if __name__ == "__main__":
    unittest.main()

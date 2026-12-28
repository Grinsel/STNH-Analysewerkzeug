"""Großprüfung der Staatselemente (civics.py) und Claude als Prüfer. Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import civics  # noqa: E402
import costs  # noqa: E402
import gui  # noqa: E402
import scanner  # noqa: E402
import sweep  # noqa: E402
import sweepbase  # noqa: E402
import traits  # noqa: E402
from appcase import AppCase  # noqa: E402

BUILD = civics.build
WORDS = json.loads((Path(__file__).resolve().parent.parent / "sprachen.json").read_text(encoding="utf-8"))
MOD = """
civic_merchant_guilds = { description = "civic_tooltip_guilds" potential = { ethics = { NOT = { value = a } } } random_weight = { base = 2 } }
civic_bureaucracy = { modifier = { planet_administrators_upkeep_mult = -0.2 envoys_add = 1 potential = { years = 5 } } }
civic_own_tooltip = { modifier = { planet_administrators_upkeep_mult = -0.2 } custom_tooltip = guild_tip }
civic_cult = { modifier = { } description = guild_tip }
civic_asked = { }
civic_only_named = { description = guild_tip }
civic_off = { potential = { always = no } }
civic_off_too = { possible = { always = no } modifier = { a = 1 } }
civic_deep = { potential = { OR = { always = no a = yes } } modifier = { a = 1 } }
origin_x = { is_origin = yes }
"""
SEATS = """
councilor_guilds = { civic = civic_merchant_guilds custom_tooltip = "councilor_guilds_custom" modifier = { planet_administrators_upkeep_mult = 0.1 } }
councilor_off = { civic = civic_off custom_tooltip = no_text_either }
"""
BUILDINGS = """
building_galactic_exchange = { icon = building_galactic_stock_exchange }
building_closed = { potential = { always = no } }
building_fine = { potential = { exists = owner } }
"""
EN = {"civic_merchant_guilds": "Merchant Guilds", "civic_tooltip_guilds": "The $building_galactic_stock_exchange$ and $building_fine$, see $more$", "more": "['building:building_closed'] $building_fine_desc$", "guild_tip": "Tip",
      "building_galactic_stock_exchange": "Stock Exchange", "building_galactic_exchange": "Stock Exchange", "building_closed": "Closed", "building_fine": "Fine", "building_fine_desc": "Nice", "councilor_guilds": "Director",
      "mod_planet_administrators_upkeep_mult": "Upkeep for Administrators", "civic_cult": "Cult of the many", "civic_cult_desc": "This is the way of the cult"}
EN |= {k: "Name" for k in ("civic_bureaucracy", "civic_own_tooltip", "civic_asked", "civic_only_named", "civic_deep")} | {f"{k}_desc": "Text" for k in ("civic_merchant_guilds", "civic_bureaucracy", "civic_own_tooltip", "civic_asked", "civic_only_named", "civic_deep")}
EN["civic_deep"] = "Tal Shiar"
DE = EN | {"civic_tooltip_guilds": "Das Gebäude $building_galactic_stock_exchange$ und $building_fine$, $more$", "civic_merchant_guilds": "Handelsgilden", "mod_planet_administrators_upkeep_mult": "Planet Administrators Upkeep Mult"}


def world(root: Path):
    for sub, name, text in (("common/governments/civics", "a.txt", "civic_merchant_guilds = { }\ncivic_cult = { }"), ("localisation/english", "a_l_english.yml", 'l_english:\n civic_cult_desc:0 "This is the way of the cult"\n civic_merchant_guilds_desc:0 "Before"')):
        (root / sub).mkdir(parents=True, exist_ok=True)
        (root / sub / name).write_text(text, encoding="utf-8")
    lines = {civics.FOLDER + "a.txt": MOD.splitlines(), civics.SEATS + "a.txt": SEATS.splitlines(), civics.BUILDINGS + "a.txt": BUILDINGS.splitlines(), "events/e.txt": ["has_valid_civic = civic_asked # has_civic = civic_cult"],
             "common/personalities/p.txt": ["has_civic = civic_only_named"], "common/scripted_loc/l.txt": ["has_civic = civic_only_named"]}
    entry = lambda d: {k: scanner.LocEntry(k, v, "l.yml", 1, "mod") for k, v in d.items()}
    return BUILD(SimpleNamespace(lines=lines, vanilla=set()), SimpleNamespace(entries={"english": entry(EN), "german": entry(DE)}), root)


class WithoutAi(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.w = world(self.root)

    def notes(self, key):
        return [f"{f.kind}: {f.note}" for f in civics.sure(self.w) if f.key == key and f.level == sweep.SURE]

    def idle(self):
        return {f.key: f.note for f in civics.sure(self.w) if f.kind == civics.WIRKUNG}

    def test_no_effect_is_only_a_suspicion(self):
        got = self.idle()
        self.assertEqual(set(got), {"civic_cult", "civic_only_named"})                        # abgefragt, mit Ratsposten oder Modifikator: nicht dabei
        self.assertIn("Im Grundspiel ist auch keine zu finden", got["civic_cult"])
        self.assertIn("Im Grundspiel gibt es das Staatselement nicht", got["civic_only_named"])
        self.assertIn("an anderer Stelle", got["civic_cult"])
        self.assertTrue(all(f.level == (sweep.MAYBE if f.kind == civics.WIRKUNG else sweep.SURE) for f in civics.sure(self.w)))
        for sub, text in (("events", "has_valid_civic = civic_cult"), ("common/governments/councilors", "councilor_x = { civic = civic_cult }")):
            with tempfile.TemporaryDirectory() as tmp:                                        # im Grundspiel fragt ein Event danach, oder es gibt einen Ratsposten
                (Path(tmp) / sub).mkdir(parents=True)
                (Path(tmp) / sub / "v.txt").write_text(text, encoding="utf-8")
                self.w = world(Path(tmp))
                self.assertIn("Im Grundspiel hat es eine", self.idle()["civic_cult"])
        self.assertIn("Ein Tooltip ist da", self.idle()["civic_cult"])

    def test_nothing_promised_nothing_missing(self):
        c = self.w.items["civic_cult"]
        self.assertFalse(civics.excused(self.w, c, "B"))
        c.body = [("modifier", [])]                                                           # kein Tooltip
        self.assertEqual(set(self.idle()), {"civic_only_named"})
        self.assertIn(civics.NO_PROMISE, civics.tell(self.w, c))
        self.assertTrue(civics.excused(self.w, c, "B"))
        c = self.w.items["civic_only_named"]
        self.w.same.add(c.key)                                                                # alles wie im Grundspiel
        self.assertEqual((self.idle(), civics.excused(self.w, c, "B")), ({}, True))

    def test_only_shown_is_no_effect(self):
        lines = """a = { limit = { has_civic = civic_x } }
desc = { trigger = { has_civic = civic_x } text = y }
b = { ai_weight = { modifier = { has_civic = civic_x } } }
option = {
    trigger = { has_civic = civic_x }
    custom_tooltip = { fail_text = t has_civic = civic_x }
    conditional_tooltip = {
        trigger = { has_civic = civic_x } # }
    }
    name = "}"
    allow = { has_civic = civic_x }
}""".splitlines()
        self.assertEqual(sweepbase.acting(lines, {1, 2, 3, 5, 6, 8, 11}), {1, 5, 6, 11})
        shown = {}
        self.assertEqual(civics.askers({"events/a.txt": lines, "events/b.txt": lines[1:3]}, {"civic_x"}, shown), {"civic_x": ["events/a.txt"]})
        self.assertEqual(shown, {})
        self.assertEqual((civics.askers({"events/b.txt": lines[1:3]}, {"civic_x"}, shown), shown), ({}, {"civic_x": ["events/b.txt"]}))

    def test_what_a_country_gets_at_the_start(self):
        start = """x = { if = { limit = { has_civic = civic_a NOT = { has_civic = civic_b } } set_country_flag = rich give_technology = { tech = t1 } } }"""
        preset = """home = { planet = { init_effect = { create_species = { name = T traits = { trait = trait_tough } }
            create_country = { name = Talos civics = { civic = civic_c } effect = { set_country_flag = old } } } } }"""
        got = civics.given_at_start({"common/scripted_effects/01_start_of_game_effects.txt": [start], "common/solar_system_initializers/x_initialisers.txt": preset.splitlines(), "events/e.txt": [start]}, {"civic_a", "civic_b", "civic_c"})
        self.assertEqual(got, {"civic_a": ["set_country_flag = rich", "give_technology = { tech = t1 }"], "civic_c": ["vorgegebenes Reich Talos: trait = trait_tough, set_country_flag = old"]})
        c = self.w.items["civic_only_named"]
        self.w.start[c.key] = got["civic_c"]
        self.assertIn("trait_tough", civics.tell(self.w, c))
        self.assertIn(c.key, self.idle())                                                     # irgendetwas beim Start genügt nicht
        for lang in ("english", "german"):
            self.w.texts[lang]["trait_tough"] = scanner.LocEntry("trait_tough", "Tip", "l.yml", 1, "mod")
        self.assertNotIn(c.key, self.idle())                                                  # der Tooltip nennt genau diese Eigenschaft

    def test_every_note_is_translated(self):
        for before in (set(), {"civic_cult"}):
            for tip in ([("description", "guild_tip")],):
                self.w.before = before
                for key in ("civic_cult", "civic_only_named"):
                    c = self.w.items[key]
                    c.body = tip
                    self.assertIn(civics._no_effect(self.w, c).note, WORDS)

    def test_one_row_even_if_the_local_ai_says_the_same(self):
        file = self.root / "beta_civics.json"
        st = sweep.State(file)
        found = {"check": "B", "quote": "civic_cult", "why": "bewirkt nichts", "claude": {"says": "bestätigt", "why": "a.txt:1"}}
        st.add(civics, self.w, {"civic_cult": [found]}, "m")                                  # Stand aus 1.96.0, von Claude schon geprüft
        st.checked(civics, self.w, "a")
        row = lambda: [g for g in sweep.groups(civics, sweep.State(file)) if g.kind == civics.WIRKUNG and g.rows[0]["key"] == "civic_cult"]
        g, = row()
        self.assertEqual((g.level, g.own, len(g.rows), g.says), (sweep.MAYBE, True, 1, "bestätigt"))
        self.assertEqual(list(g.ids()), ["sweep verdacht keine wirkung civic_cult"])          # ein Fall aus 1.96.0 wird wiedererkannt
        d = sweep.draft(civics, g, "v", "beta")
        self.assertIn("ohne KI gefunden, von Claude gegengeprüft: bestätigt. a.txt:1", d["desc"])
        self.assertIn("Die lokale KI meldet dasselbe: bewirkt nichts", d["desc"])
        self.assertIn("raised by a script check, confirmed by an AI.", d["bugreport"]["txt"]["problem"])
        asked = sweep.second_prompt(civics, self.w, [g])
        self.assertIn("## P1\nVom Werkzeug ohne KI gefunden (Keine Wirkung)", asked)

    def test_what_claude_said_stays_until_the_entry_changes(self):
        file = self.root / "beta_civics.json"
        st = sweep.State(file)
        st.checked(civics, self.w, "a")
        g = next(g for g in sweep.groups(civics, st) if g.cause == "civic_cult")
        st.judged([(g, "widerlegt", "steht in e.txt:5")])
        says = lambda s: next(g.says for g in sweep.groups(civics, s) if g.cause == "civic_cult")
        again = sweep.State(file)
        again.checked(civics, self.w, "b")                                                    # neu eingelesen, nichts geändert
        self.assertEqual((says(again), says(sweep.State(file))), ("widerlegt", "widerlegt"))
        self.w.texts["german"]["civic_cult_desc"].text = "Neu"
        again.checked(civics, self.w, "c")
        self.assertEqual(says(again), "")

    def test_no_origins_and_nothing_that_is_switched_off(self):
        self.assertEqual((set(self.w.items), self.w.skipped), ({"civic_merchant_guilds", "civic_bureaucracy", "civic_own_tooltip", "civic_cult", "civic_asked", "civic_only_named", "civic_deep"}, 2))

    def test_cases_from_the_order(self):
        notes = self.notes("civic_merchant_guilds")
        self.assertIn("Ratsposten: Ein Tooltip des Ratspostens fehlt, im Spiel steht der rohe Schlüssel councilor_guilds_custom", notes)
        self.assertIn("Gebäude: Der Text nennt das Gebäude „Stock Exchange“ (building_galactic_stock_exchange), das gibt es unter diesem Schlüssel nicht. Denselben Namen hat building_galactic_exchange, vermutlich ist nur der Verweis falsch", notes)
        self.assertIn("Gebäude: Der Text nennt das Gebäude „Closed“ (building_closed), das ist abgeschaltet (always = no)", notes)
        self.assertEqual(len(notes), 3, notes)
        self.assertEqual(self.notes("civic_bureaucracy"), ["Modifikator: Der Name eines Modifikators zeigt auf Deutsch keinen echten Text: mod_planet_administrators_upkeep_mult = „Planet Administrators Upkeep Mult“"])
        self.assertEqual(self.notes("civic_own_tooltip"), [])                                 # der eigene Tooltip ersetzt die Liste
        self.assertEqual(self.notes("civic_cult"), ["Text: Der Name ist auf Deutsch noch Englisch: civic_cult", "Text: Die Beschreibung ist auf Deutsch noch Englisch: civic_cult_desc"])
        self.assertEqual(self.notes("civic_deep"), [])       # „Tal Shiar“ ist ein Eigenname
        seat = next(f for f in civics.sure(self.w) if f.kind == civics.POSTEN)
        self.assertEqual(seat.place, civics.SEATS + "a.txt:2")

    def test_what_the_ai_gets_to_see(self):
        tell = lambda k: civics.tell(self.w, self.w.items[k])
        self.assertIn("Herkunft: Grundspiel, Beschreibung für die Mod geändert", tell("civic_merchant_guilds"))
        self.assertIn("Ratsposten: Director: modifier = { planet_administrators_upkeep_mult = 0.1 }", tell("civic_merchant_guilds"))
        self.assertIn("Herkunft: Grundspiel, Beschreibung unverändert", tell("civic_cult"))
        self.assertIn(civics.IDLE, tell("civic_cult"))
        self.assertIn("fragen danach: events/e.txt", tell("civic_asked"))
        self.assertIn(civics.IDLE, tell("civic_only_named"))                                  # Verhalten der KI-Reiche und Namen zählen nicht als Wirkung

    def test_claims_that_can_be_checked(self):
        keys = ["civic_cult", "civic_asked", "civic_bureaucracy"]
        ask = lambda letter: [len(v) for v in sweep.read(civics, self.w, [self.w.items[k] for k in keys], "\n".join(f'P{n} | {letter} | "Schlüssel: {k}" | Grund' for n, k in enumerate(keys, 1))).values()]
        self.assertEqual((ask("A"), ask("B"), ask("C")), ([1, 1, 1], [1, 0, 0], [1, 0, 0]))

    def test_every_area_has_what_the_window_needs(self):
        for area in sweep.AREAS.values():
            for name in ("NAME", "ENGLISH", "KINDS", "CHECKS", "CONTEXT", "build", "sure", "tell", "excused", "said"):
                self.assertTrue(hasattr(area, name), (area.NAME, name))

    def test_results_from_before_stay(self):
        """Stand aus Version 1.95: ohne „skipped“ und ohne Urteile von Claude."""
        f = self.root / "beta_traits.json"
        f.write_text(json.dumps({"version": "a", "total": 1, "sure": [], "items": {"x": {"mark": "1", "model": "m", "base": "x", "place": "a:1", "name": "X", "found": [{"check": "A", "quote": "q", "why": "w"}]}}}), encoding="utf-8")
        st = sweep.State(f)
        g, = sweep.groups(traits, st)
        self.assertEqual((g.says, st.skipped, g.rows[0]["note"]), ("", 0, "w"))

    def test_answers_of_the_second_check(self):
        rows = [object() for _ in range(4)]
        got = sweep.second(rows, "Ich habe nachgesehen.\nP1 | BESTÄTIGT | steht in a.txt:3 | wirklich\n**P2** | **WIDERLEGT** | so gewollt\nP3 | vielleicht | hm\nP9 | UNKLAR | x")
        self.assertEqual(got, [(rows[0], "bestätigt", "steht in a.txt:3 | wirklich"), (rows[1], "widerlegt", "so gewollt")])


class Claude(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app._engines, app._abilities = (["m"], True), {}
        app.app_dir = Path(app.CASES).parent
        (app.app_dir / "game" / "common").mkdir(parents=True)
        app.var_game.set(str(app.app_dir / "game"))
        root = app.app_dir / "w"
        self.asked, self.questions, self.yes = [], [], True
        self.answer = lambda prompt: "\n".join(f"P{n} | BESTÄTIGT | a.txt:1" for n in range(1, 6))
        for target, name, value in ((civics, "build", lambda *a: world(root)), (app, "_run_claude", self.claude), (app, "_run_ollama", self.never), (gui, "stellaris_running", lambda: False),
                                    (app, "engine_ready", lambda e: True), (sweep, "CHECK", 2), (sweep.messagebox, "askyesno", lambda *a, **k: self.questions.append(a[1]) or self.yes)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.win = win = sweep.show(app)
        win.cmb_area.current(list(sweep.AREAS).index("civics"))
        win.load()
        w = world(root)
        win.state_.checked(civics, w, "aaaa1111")
        win.state_.add(civics, w, {k: [{"check": "A", "quote": k, "why": "passt nicht"}] for k in list(w.items)[:5]}, "m")
        win.regroup()
        self.doubt = [i for i, g in win.rows.items() if g.level == sweep.MAYBE and not g.own]
        self.own = [i for i, g in win.rows.items() if g.level == sweep.MAYBE and g.own]

    def never(self, *a):
        raise AssertionError("die lokale KI wurde gefragt")

    def claude(self, prompt, *a):
        self.assertTrue(self.app._reads)
        self.asked.append(prompt)
        got = self.answer(prompt)
        if isinstance(got, Exception):
            raise got
        return got

    def go(self, start=None):
        (start or self.win.run_claude)()
        end = time.time() + 30

        def poll():
            self.app.after(10, poll) if self.app._busy and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.app.update()
        self.assertFalse(self.app._busy)

    def test_only_marked_doubts_and_only_after_the_question(self):
        win = self.win
        self.assertEqual((len(self.doubt), len(self.own)), (5, 2))
        win.tree.selection_set([i for i, g in win.rows.items() if g.level == sweep.SURE])
        self.app.update()
        self.assertEqual(str(win.btn_claude.cget("state")), "disabled")
        win.tree.selection_set(list(win.rows))
        self.app.update()
        self.assertEqual((str(win.btn_claude.cget("state")), "3" in win.btn_claude.cget("text")), ("normal", False))
        win.tree.selection_set(self.doubt)
        self.app.update()
        self.assertIn("3", win.btn_claude.cget("text"))
        self.yes = False
        self.go()
        self.assertEqual(self.asked, [])
        self.assertIn("Zeilen mit Verdacht: 5\nAnfragen an Claude: 3", self.questions[0])
        self.yes = True
        win.tree.selection_set(self.doubt[:3])
        self.go()
        self.assertEqual(len(self.asked), 2)
        self.assertEqual([win.tree.set(i, "claude") for i in self.doubt], ["bestätigt (Claude)"] * 3 + ["lokale KI: ja"] * 2)
        self.assertIn("3 bestätigt", win.var_state.get())
        again = sweep.State(win.state_.file)
        self.assertEqual(sum(g.says == "bestätigt" for g in sweep.groups(civics, again)), 3)
        d = sweep.draft(civics, win.rows[self.doubt[0]], "v", "beta")
        self.assertIn("von Claude gegengeprüft: bestätigt. a.txt:1", d["desc"])
        self.assertIn("confirmed by a second AI", d["bugreport"]["txt"]["problem"])
        json.dumps(d)

    def test_also_what_the_tool_found_itself(self):
        win = self.win
        win.tree.selection_set(self.own)
        self.go()
        self.assertEqual(len(self.asked), 1)
        self.assertIn("Vom Werkzeug ohne KI gefunden", self.asked[0])
        self.assertEqual([win.tree.set(i, "claude") for i in self.own], ["bestätigt (Claude)"] * 2)
        self.go(win.run)                                     # noch einmal ohne KI: Das Urteil bleibt
        self.assertEqual([win.rows[i].says for i in self.own], ["bestätigt"] * 2)
        self.assertIn("mit Verdacht", self.app.var_info.get())

    def test_no_quota_left(self):
        win, good = self.win, self.answer
        self.answer = lambda p: good(p) if len(self.asked) < 2 else costs.UsedUp("Das Kontingent bei Claude ist aufgebraucht.")
        win.tree.selection_set(self.doubt)
        self.go()
        self.assertEqual(len(self.asked), 2)
        self.assertIn("aufgebraucht", win.var_state.get())
        self.assertIn("Übrig sind 3", win.var_state.get())
        self.assertEqual(set(win.tree.selection()), set(self.doubt[2:]))
        self.answer = good
        self.go()                                            # ein Klick macht beim Rest weiter
        self.assertEqual(len(self.asked), 4)
        self.assertTrue(all(win.rows[i].says for i in self.doubt))


if __name__ == "__main__":
    unittest.main()

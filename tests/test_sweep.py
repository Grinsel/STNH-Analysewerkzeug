"""Großprüfung (sweep.py, traits.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gui  # noqa: E402
import scanner  # noqa: E402
import sweep  # noqa: E402
import traits  # noqa: E402
from appcase import AppCase  # noqa: E402

BUILD = traits.build
ICON = "inline_script = {\n script = trait/icon\n CLASS = official\n }\n"
MOD = f"""
leader_trait_good = {{ {ICON} planet_modifier = {{ planet_jobs_unity_produces_mult = 0.10 }} leader_class = {{ official legend }} }}
leader_trait_good_2 = {{ replace_traits = {{ "leader_trait_good" }} planet_modifier = {{ planet_jobs_unity_produces_mult = 0.20 }} leader_class = {{ official legend }} }}
leader_trait_good_3 = {{ replace_traits = {{ "leader_trait_good_2" }} planet_modifier = {{ planet_jobs_unity_produces_mult = 0.20 }} leader_class = {{ official legend }} }}
leader_trait_prospector = {{ {ICON}
 # Trait effects in prospect_events.txt
 custom_tooltip = prospector_effect
 leader_class = {{ scientist }} selectable_weight = {{ weight = @class_weight inline_script = x/y }} }}
leader_trait_by_event = {{ leader_class = {{ official }} custom_tooltip = prospector_effect }}
leader_trait_empty = {{ leader_class = {{ official }} planet_modifier = {{ }} randomized = no }}
leader_trait_inline = {{ leader_class = {{ official }} inline_script = {{ script = traits/more NR = 1 }} }}
leader_trait_heavy = {{ leader_class = {{ official }} modifier = {{ x_mult = 1 }} selectable_weight = {{ weight = @shared }} }}
leader_trait_raw = {{ leader_class = {{ official }} modifier = {{ x_mult = 1 }} custom_tooltip = no_such_text }}
trait_strong_species = {{ cost = 1 modifier = {{ army_damage_mult = 1 }} }}
"""
GAME = """
leader_trait_prospector = { modifier = { survey = 0.2 } leader_class = { scientist } selectable_weight = { weight = 200 } }
leader_trait_heavy = { modifier = { x_mult = 1 } leader_class = { official } selectable_weight = { weight = 25 } }
leader_trait_good = { modifier = { x_mult = 1 } leader_class = { official } selectable_weight = 100 }
"""
EN = {"leader_trait_good": "Unifier", "leader_trait_good_desc": "This leader is good for the people of our empire", "leader_trait_prospector": "Prospector", "prospector_effect": "$survey_text$ §G+$@survey_amt|0$%§!",
      "survey_text": "Survey chance", "leader_trait_by_event": "Event", "leader_trait_empty": "Empty", "leader_trait_inline": "Inline", "leader_trait_heavy": "Heavy",
      "mod_planet_jobs_unity_produces_mult": "Unity from Jobs", "building_market": "Galactic Exchange"}
DE = EN | {"leader_trait_good": "Vereiniger", "prospector_effect": "$survey_text$ +20%", "survey_text": "Chance"}


def world(root: Path, mod: str = MOD):
    folder = root / "common" / "traits"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "a.txt").write_text(GAME, encoding="utf-8")
    lines = {"common/traits/a.txt": mod.splitlines(), "common/scripted_variables/v.txt": ["@class_weight = 50", "@shared = 200 # viel", "@survey_amt = 20"], "events/prospect_events.txt": ["# leader_trait_prospector"],
             "events/e.txt": ["has_trait = leader_trait_by_event", "add_trait = leader_trait_prospector", "4 = leader_trait_prospector"], "common/inline_scripts/traits/more.txt": ["planet_modifier = { a = 1 }"]}
    entry = lambda d: {k: scanner.LocEntry(k, v, "l.yml", 1, "mod") for k, v in d.items()}
    return BUILD(SimpleNamespace(lines=lines, vanilla=set()), SimpleNamespace(entries={"english": entry(EN), "german": entry(DE)}), root)


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.w = world(self.root)


class WithoutAi(Case):
    def notes(self, key):
        return [f"{f.kind}: {f.note}" for f in traits.sure(self.w) if f.key == key]

    def test_only_leaders_and_their_tiers(self):
        self.assertNotIn("trait_strong_species", self.w.traits)
        self.assertEqual([(self.w.traits[k].base, self.w.traits[k].tier) for k in ("leader_trait_good", "leader_trait_good_2", "leader_trait_good_3")],
                         [("leader_trait_good", 1), ("leader_trait_good", 2), ("leader_trait_good", 3)])

    def test_only_a_tooltip(self):
        """Prüffall aus dem Auftrag: vergeben wird sie, abgefragt nie, und die genannte Datei kennt sie nicht."""
        note = " ".join(self.notes("leader_trait_prospector"))
        self.assertIn("Nur ein Tooltip, keine Wirkung, im Grundspiel hat sie eine", note)
        self.assertIn("verweist auf prospect_events.txt, dort kommt sie nicht vor", note)
        self.assertEqual(self.notes("leader_trait_by_event"), [])                              # ein Skript fragt sie ab
        self.assertEqual(self.notes("leader_trait_inline"), [])                               # die Wirkung kommt aus dem Baustein
        self.assertEqual(("leader_trait_empty" in self.w.traits, self.w.skipped), (False, 1))  # randomized = no, und niemand vergibt sie: abgeschaltet
        lines = self.w.lines | {"events/f.txt": ["add_trait = LEADER_TRAIT_EMPTY # x"]}
        w = BUILD(SimpleNamespace(lines=lines, vanilla=set()), SimpleNamespace(entries=self.w.texts), self.root)
        self.assertEqual(w.skipped, 0)
        self.assertIn("kann Absicht sein", " ".join(f.note for f in traits.sure(w) if f.key == "leader_trait_empty"))

    NEW = """
crew = { leader_class = { official } fleet_modifier = { a_mult = 0.1 b_mult = 0.1 b_mult = 0.1 a_mult = -0.5 } OR = { has_trait = x has_trait = y } }
crew_2 = { leader_class = { official } replace_traits = { crew } modifier = { x_mult = 1 } }
crew_3 = { leader_class = { official } replace_traits = { other_2 } modifier = { x_mult = 1 } }
rear = { leader_class = { official } replace_traits = { crew } modifier = { x_mult = 1 } }
other_2 = { leader_class = { official } replace_traits = { crew } modifier = { x_mult = 1 } }
"""

    def test_two_values_and_the_wrong_tier_before(self):
        found = [(f.kind, f.key, f.level) for f in traits.sure(world(self.root, self.NEW)) if f.kind in (traits.DOPPELT, traits.ERSETZT)]
        self.assertEqual(found, [(traits.DOPPELT, "crew", "sicher"), (traits.ERSETZT, "crew_3", "Verdacht")])      # gleiche Werte, Bedingungen und Stufen ohne Nummer zählen nicht

    def test_the_ai_sees_what_scripts_do_with_it(self):
        t, other = self.w.traits["leader_trait_by_event"], self.w.traits["leader_trait_good"]
        self.assertIn("events/e.txt:1\nhas_trait = leader_trait_by_event", sweep.told(traits, self.w, t))
        self.assertNotIn("Ausschnitt", sweep.told(traits, self.w, other) + traits.tell(self.w, t))
        st = sweep.State(self.root / "g" / "x.json")
        claim = [{"check": "A", "quote": "x", "why": "y"}]
        st.add(traits, self.w, {k: claim if k in (t.key, other.key) else [] for k in self.w.traits}, "m")
        self.assertEqual(st.todo(traits, self.w), [])
        for v in st.items.values():
            v.pop("more")                                                                     # Stand aus einer älteren Version
        self.assertEqual([x.key for x in st.todo(traits, self.w)], [t.key])                    # nur der Verdacht, über den es jetzt mehr zu wissen gibt
        self.assertEqual(st.items[t.key]["found"], claim)                                     # bis dahin bleibt er stehen

    def test_line_numbers_follow_the_file(self):
        st = sweep.State(self.root / "g" / "y.json")
        st.add(traits, self.w, {k: [] for k in self.w.traits}, "m")
        before = {k: v["place"] for k, v in st.items.items()}
        moved = world(self.root, "# neu\n# neu\n" + MOD.replace("unity_produces_mult = 0.10", "unity_produces_mult = 0.15"))
        st.checked(traits, moved, "b")
        got = {k: int(v["place"].rpartition(":")[2]) - int(before[k].rpartition(":")[2]) for k, v in st.items.items()}
        self.assertEqual(got.pop("leader_trait_good"), 0)                                     # geändert: kommt ohnehin noch einmal dran
        self.assertEqual(set(got.values()), {2})

    def test_base_weight(self):
        """Prüffall aus dem Auftrag: 200 statt 25."""
        self.assertIn("Grundgewicht: Grundgewicht 200, im Grundspiel 25 (@shared statt 25)", self.notes("leader_trait_heavy"))
        self.assertIn("Grundgewicht: Grundgewicht 50, im Grundspiel 200 (@class_weight statt 200)", self.notes("leader_trait_prospector"))

    def test_texts(self):
        self.assertEqual(self.notes("leader_trait_good_2") + self.notes("leader_trait_good_3"), [])      # höhere Stufen brauchen keinen eigenen
        self.assertEqual(self.notes("leader_trait_good"), ["Text: Die Beschreibung ist auf Deutsch noch Englisch: leader_trait_good_desc"])
        self.assertEqual(self.notes("leader_trait_raw"), ["Text: Der Name fehlt, im Spiel steht der rohe Schlüssel leader_trait_raw", "Text: Der Tooltip fehlt, im Spiel steht der rohe Schlüssel no_such_text"])

    def test_broken_scripts_do_no_harm(self):
        for bad in ("a = {", "}}}", "a = { b", "= = =", "a = { { } = }", "", "a b c"):
            traits.collect({"common/traits/x.txt": [bad]})


class WithAi(Case):
    def read(self, answer, keys):
        return sweep.read(traits, self.w, [self.w.traits[k] for k in keys], answer)

    def test_portions_keep_tiers_together(self):
        things = [SimpleNamespace(key=f"{f}_{n}", base=f"f{f}") for f in range(12) for n in range(3)] + [SimpleNamespace(key=f"g{n}", base="g") for n in range(30)]
        got = sweep.packs(things)
        self.assertEqual(sum(map(len, got)), len(things))
        self.assertLessEqual(max(map(len, got)), sweep.MOST)
        for f in range(12):
            self.assertEqual(sum(any(t.base == f"f{f}" for t in p) for p in got), 1)

    def test_what_the_ai_gets_to_see(self):
        text = traits.tell(self.w, self.w.traits["leader_trait_prospector"])
        self.assertIn("Tooltip EN: Survey chance +20%", text)
        self.assertNotIn("inline_script", text)
        self.assertIn("planet_jobs_unity_produces_mult = Unity from Jobs", traits.tell(self.w, self.w.traits["leader_trait_good"]))

    def test_only_what_can_be_quoted_counts(self):
        keys = ["leader_trait_good", "leader_trait_prospector", "leader_trait_heavy", "leader_trait_raw"]
        got = self.read('P1 | A | "planet_jobs_unity_produces_mult = 0.10" | Der Text spricht nicht von Einheit\nP2 | B | "steht nirgends" | erfunden\n**P3** | ok\nP9 | ok\nunsinn', keys)
        self.assertEqual({k: [f["check"] for f in v] for k, v in got.items()}, {"leader_trait_good": ["A"], "leader_trait_prospector": [], "leader_trait_heavy": []})      # P4 blieb ohne Antwort

    def test_higher_tier_is_calculated(self):
        keys = ["leader_trait_good", "leader_trait_good_2", "leader_trait_good_3"]
        got = self.read("\n".join(f"P{n} | D | \"planet_jobs_unity_produces_mult\" | lohnt nicht" for n in (1, 2, 3)), keys)
        self.assertEqual([len(got[k]) for k in keys], [0, 0, 1])                              # nur Stufe 3 ist wirklich nicht besser

    def test_missing_in_the_mod_only_after_looking_for_the_shown_name(self):
        for name, left in (("Galactic Exchange", 0), ("Quantum Casino", 1)):
            got = self.read(f'P1 | A | "leader_class" | „{name}“ gibt es nicht', ["leader_trait_good"])
            self.assertEqual(len(got["leader_trait_good"]), left, name)

    def test_state_survives_and_only_changes_are_checked_again(self):
        file = self.root / "g" / "beta_traits.json"
        st = sweep.State(file)
        st.checked(traits, self.w, "aaaa")
        everything = len(st.todo(traits, self.w))
        st.add(traits, self.w, {k: [] for k in self.w.traits if k != "leader_trait_raw"}, "m")
        again = sweep.State(file)
        self.assertEqual(([t.key for t in again.todo(traits, self.w)], everything), (["leader_trait_raw"], len(self.w.traits)))
        other = world(self.root, MOD.replace("unity_produces_mult = 0.10", "unity_produces_mult = 0.15").replace("leader_trait_heavy =", "leader_trait_new ="))
        again.checked(traits, other, "bbbb")
        self.assertEqual({t.key for t in again.todo(traits, other)}, {"leader_trait_raw", "leader_trait_good", "leader_trait_new"})
        self.assertNotIn("leader_trait_heavy", again.items)
        for bad in ("", "[]", '{"sure": 5}', '{"sure": [], "items": []}'):
            file.write_text(bad, encoding="utf-8")
            self.assertEqual(sweep.State(file).items, {})

    def test_one_row_and_one_draft_per_cause(self):
        st = sweep.State(self.root / "x.json")
        st.checked(traits, self.w, "aaaa")
        st.add(traits, self.w, self.read('P1 | A | "leader_class" | passt nicht\nP2 | A | "leader_class" | passt auch nicht', ["leader_trait_good", "leader_trait_good_2"]), "m")
        rows = sweep.groups(traits, st)
        g = next(g for g in rows if g.level == sweep.MAYBE and not g.own)
        self.assertEqual((g.kind, len(g.rows), g.title), ("Text und Wirkung", 2, "Vereiniger"))
        d = sweep.draft(traits, g, "aaaa", "beta")
        self.assertIn("Verdacht der lokalen KI", d["desc"])
        self.assertIn("not confirmed yet", d["bugreport"]["txt"]["problem"])
        self.assertEqual(d["status"], "Entwurf")


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app._engines, app._abilities = (["m"], True), {}
        app.cmb_model.set("m")
        app.app_dir = Path(app.CASES).parent
        game = app.app_dir / "game"
        (game / "common").mkdir(parents=True)
        app.var_game.set(str(game))
        root = app.app_dir / "w"
        self.asked, self.playing, self.answer = [], False, lambda p: "\n".join(f"P{n} | ok" for n in range(1, 14))
        for target, name, value in ((traits, "build", lambda *a: world(root)), (app, "_run_ollama", self.ollama), (app, "_run_claude", self.never), (app, "_ollama_gpu_share", lambda *a: None),
                                    (app, "_ollama_unload", lambda *a: None), (gui, "stellaris_running", lambda: False), (sweep.winhelp, "running", lambda name: self.playing),
                                    (sweep.winhelp, "stay_awake", lambda: None), (sweep, "SIZE", 3), (sweep, "MOST", 3), (gui.messagebox, "showerror", lambda *a, **k: self.errors.append(a))):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.errors = []
        self.win = sweep.show(app)

    def never(self, *a):
        raise AssertionError("Claude wurde gefragt")

    def ollama(self, prompt, *a):
        self.asked.append(prompt)
        got = self.answer(prompt)
        if isinstance(got, Exception):
            raise got
        return got

    def wait(self, during=lambda: None):
        end = time.time() + 30

        def poll():
            during()
            self.app.after(10, poll) if self.app._busy and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertFalse(self.app._busy, "nicht fertig geworden")
        self.app.update()

    def test_from_the_check_to_the_drafts(self):
        app, win = self.app, self.win
        win.run()
        self.wait()
        self.assertEqual((self.asked, app.has_content(), app.case_id(create=False)), ([], False, ""))
        self.assertTrue(win.found and all(g.level == sweep.SURE or g.kind in ("Aufstieg", "Passt nicht zur Klasse") for g in win.found))
        total = len(win.tree.get_children())
        win.cmb_kind.current(win.kinds.index(traits.GEWICHT))
        win.fill()
        self.assertEqual(len(win.tree.get_children()), 2)
        win.cmb_kind.current(0)
        win.var_search.set("prospector gewicht")
        self.assertEqual(len(win.tree.get_children()), 1)
        win.tree.selection_set(win.tree.get_children())
        app.update()
        win.make()
        case, = app.known_cases
        d = json.loads(case.file.read_text(encoding="utf-8"))
        self.assertTrue(case.auto and case.status == "Entwurf")
        self.assertIn("leader_trait_prospector", d["desc"])
        win.var_search.set("")
        self.assertEqual(len(win.tree.get_children()), total)
        self.assertEqual(sum(bool(g.known) for g in win.found), 1)
        win.tree.selection_set([i for i, g in win.rows.items() if g.known])
        app.update()
        self.assertEqual(str(win.btn_make.cget("state")), "disabled")                          # kein zweiter Entwurf dafür

    def test_stop_go_on_and_after_a_restart(self):
        win, quick = self.win, self.answer
        self.answer = lambda p: time.sleep(.15) or quick(p)                                   # sonst ist alles fertig, bevor jemand anhalten kann
        win.run_ai()
        self.wait(lambda: self.asked and not win.stop and win.halt())
        n = len(self.asked)
        done = len(win.state_.items)
        self.assertTrue(0 < done < win.state_.total)
        self.assertIn("Angehalten", win.var_state.get())
        win.close()
        self.app.update()
        win = sweep.show(self.app)
        self.assertEqual(len(win.state_.items), done)
        win.run_ai()
        self.wait()
        self.assertIn("Fertig. Alle", win.var_state.get())
        self.assertEqual(len(win.state_.items), win.state_.total)
        shown = "\n".join(self.asked[n:])
        self.assertFalse([k for k in list(win.state_.items)[:done] if f"Schlüssel: {k}\n" in shown])      # nichts doppelt gefragt

    def test_never_next_to_stellaris(self):
        win, self.playing = self.win, True
        end = time.time() + 1.5
        with mock.patch.object(win, "WAIT", 1):
            win.run_ai()

            def look():
                if time.time() < end:
                    self.assertEqual(self.asked, [])
                else:
                    self.playing = False
            self.wait(look)
        self.assertTrue(self.asked)

    def test_no_answer_is_asked_once_more_in_smaller_portions(self):
        win = self.win
        self.answer = lambda p: "P1 | ok"
        win.run_ai()
        self.wait()
        self.assertIn("keine brauchbare Antwort", win.var_state.get())
        self.assertEqual(self.errors, [])
        self.answer = lambda p: "\n".join(f"P{n} | ok" for n in range(1, 14))
        win.run_ai()
        self.wait()
        self.assertEqual(len(win.state_.items), win.state_.total)

    def test_cards_go_one_by_one_and_a_no_is_folded(self):
        win = self.win
        f = lambda cause: sweep.cards.Card("Aufstieg", "leader_trait_good", "n", "Stimmt das?", [sweep.cards.Spot("a.txt:1", "leader_class = official")])
        row = lambda cause: {"level": sweep.MAYBE, "kind": "Aufstieg", "key": "leader_trait_good", "cause": cause, "note": "n", "english": "e", "place": "a.txt:1", "name": cause, "mark": "m", "card": f(cause).dump()}
        win.run()
        self.wait()
        win.state_.sure = [row("eins"), row("zwei")]
        said = iter(("ja", "nein"))
        self.answer = lambda p: f'P1 | {next(said)} | "leader_class" | x' if "Einzelfrage" in p else "\n".join(f"P{n} | ok" for n in range(1, 14))
        win.run_ai()
        self.wait()
        self.assertEqual(sum("Einzelfrage" in p for p in self.asked), 2)
        shown = lambda: [win.tree.set(i, "claude") for i in win.tree.get_children()]
        self.assertEqual(shown(), ["lokale KI: ja"])
        self.assertIn("„nein“ sagt: 1", win.var_count.get())
        win.tree.selection_set(win.tree.get_children())
        self.app.update()
        self.assertEqual(len(win.doubtful()), 2)                                              # die Stichprobe geht mit
        self.assertIn("vom Werkzeug gefunden → lokale KI: ja", win.txt.get("1.0", "end"))
        win.cmb_stage.current(1 + sweep.STAGES.index("lokale KI: nein"))
        win.every()
        self.assertEqual(shown(), ["lokale KI: nein"])
        win.judge(win.chosen() or list(win.rows.values()), "Tester", "widerlegt", "x")
        sweep.Rates(win).destroy()

    def test_two_failures_in_a_row_end_it_and_keep_the_rest(self):
        win = self.win
        self.answer = lambda p: "\n".join(f"P{n} | ok" for n in range(1, 14)) if len(self.asked) < 2 else RuntimeError("Ollama weg")
        win.run_ai()
        self.wait()
        self.assertEqual((len(self.asked), len(self.errors)), (3, 1))
        self.assertGreater(len(sweep.State(win.state_.file).items), 0)


class WithoutLocal(InTheTool):
    """Ganz ohne lokale KI: Claude sucht, Gemini prüft nach (G244)."""

    def setUp(self):
        super().setUp()
        self.win.close()
        app = self.app
        app.cfg["ai_order"], app.cfg["ai_use"] = ["claude", "gemini"], {"ollama": False}
        self.far, self.questions, self.yes, self.said = [], [], True, {}

        def ask(who):
            def run(prompt, *a, **k):
                self.far.append(who)
                got = self.said[who](prompt) if who in self.said else self.answer(prompt)
                if isinstance(got, Exception):
                    raise got
                return got
            return run
        for target, name, value in ((app, "_run_claude", ask("claude")), (app, "_run_cloud", lambda p, model, prompt, *a, **k: ask(p.id)(prompt)), (app, "_run_ollama", self.never), (gui, "find_claude", lambda: ["claude"]),
                                    (gui.cloud, "ready", lambda e: e == "gemini"), (sweep.messagebox, "askyesno", lambda *a, **k: self.questions.append(a) or self.yes)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        app.ais_changed()
        self.win = sweep.show(app)

    def counted(self):
        """Vor der Rückfrage wird gezählt, im Hintergrund."""
        self.win.run_ai()
        end = time.time() + 20

        def poll():
            self.app.after(10, poll) if (self.win.counting or not self.questions) and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()                                                                   # nicht update(): Der Hintergrund liest Felder des Werkzeugs

    def test_asked_with_the_number_before(self):
        self.yes = False
        self.counted()
        self.assertEqual((len(self.questions), self.far, self.app._busy), (1, [], False))
        n = len(sweep.packs(self.win.state_.todo(traits, self.win.world))) + len(self.win.state_.open_cards("Claude"))
        self.assertGreater(n, 1)
        self.assertIn(f"{n} Anfragen an Claude", self.questions[0][1])

    def test_one_looks_and_the_other_checks(self):
        win, self.playing = self.win, True                                                    # Stellaris stört nur eine KI auf diesem PC
        self.said["claude"] = lambda p: "\n".join(f"P{n} | ok" for n in range(1, 14))
        self.counted()
        self.wait()
        self.assertEqual(set(self.far), {"claude"})
        self.assertIn("Fertig. Alle", win.var_state.get())
        self.assertEqual({v["model"] for v in win.state_.items.values()}, {"Claude"})
        self.assertEqual((win.btn_claude.needs, "Gemini" in win.btn_claude.cget("text")), ("gemini", True))
        self.far.clear()
        self.said["gemini"] = lambda p: "\n".join(f"P{n} | BESTÄTIGT | a.txt:1" for n in range(1, 20))
        win.tree.selection_set([i for i, g in win.rows.items() if g.level == sweep.MAYBE and not g.says][:2])
        self.app.update()
        win.run_claude()
        self.wait()
        self.assertEqual(set(self.far), {"gemini"})
        self.assertIn("Gemini", self.questions[-1][1])
        self.assertEqual(self.errors, [])
        done = [g for g in win.found if g.says]
        self.assertTrue(done)
        self.assertEqual({(g.by, g.says) for g in done}, {(sweep.verdicts.OTHER, sweep.verdicts.YES)})
        self.assertIn("Gemini", done[0].said["why"])

    def test_another_ai_for_this_run_only(self):
        """Die Wahl gilt für einen Lauf, die Einstellung bleibt. Ein angehaltener Lauf weiß, mit wem er begann (G290)."""
        win, app = self.win, self.app
        order = list(app.cfg["ai_order"])
        self.assertEqual((win.more_ai.rest(), win.more_claude.rest()), (["gemini"], ["claude"]))
        self.said["gemini"] = lambda p: gui.costs.UsedUp("Leer.") if len(self.far) > 1 else "\n".join(f"P{n} | ok" for n in range(1, 14))
        with mock.patch.object(win, "run_ai", lambda *a, real=win.run_ai: real("gemini")):
            self.counted()
        self.wait()
        self.assertIn("Anfragen an Google", self.questions[0][1].replace("Gemini", "Google"))
        self.assertEqual((set(self.far), win.engine, app.cfg["ai_order"]), ({"gemini"}, "claude", order))
        self.assertEqual({v["model"] for v in win.state_.items.values()}, {"Gemini"})
        self.assertIn("Begonnen hat er mit Gemini", win.var_state.get())
        self.assertEqual(sweep.State(win.state_.file).begun, "gemini")                         # auch nach einem Neustart
        self.said["gemini"] = self.said["claude"] = lambda p: "\n".join(f"P{n} | ok" for n in range(1, 14))
        self.far.clear()
        with mock.patch.object(sweep.messagebox, "askyesnocancel", return_value=None) as ask:
            win.run_ai()
        self.assertIn("Gemini", ask.call_args.args[1])
        self.assertEqual((self.far, app._busy), ([], False))
        with mock.patch.object(sweep.messagebox, "askyesnocancel", return_value=True):
            win.run_ai()
        self.wait()
        self.assertEqual((set(self.far), win.state_.begun), ({"gemini"}, ""))
        self.far.clear()
        self.said["claude"] = lambda p: "\n".join(f"P{n} | WIDERLEGT | a.txt:1" for n in range(1, 20))
        win.tree.selection_set([i for i, g in win.rows.items() if g.level == sweep.MAYBE and not g.says][:1])
        app.update()
        win.more_claude.fill()
        win.more_claude.menu.invoke(0)
        self.wait()
        self.assertEqual((set(self.far), {g.whose for g in win.found if g.says}), ({"claude"}, {"Claude"}))

    def test_no_button_is_cut_off_in_a_narrow_window(self):
        win, s = self.win, self.app.scale
        win.minsize(1, 1)
        win.geometry(f"{int(860 * s)}x{int(700 * s)}+0+0")
        win.deiconify()
        for _ in range(12):
            win.update()
        for b in (win.btn_sure, win.btn_ai, win.more_ai, win.btn_stop, win.btn_bundle, win.btn_claude, win.more_claude, win.btn_judge, win.btn_make, win.btn_one):
            self.assertTrue(b.winfo_viewable(), b.cget("text"))
            self.assertGreaterEqual(b.winfo_width(), b.winfo_reqwidth(), b.cget("text"))
            self.assertLessEqual(b.winfo_y() + b.winfo_height(), b.master.winfo_height() + 1, b.cget("text"))

    def test_an_ai_that_is_not_ready_is_grey_and_explains_itself(self):
        app, win = self.app, self.win
        app.cfg["ai_order"], app.codex_state, app.engines_known = ["claude", "gemini", "chatgpt"], "missing", True
        app.ais_changed()
        m = win.more_ai.menu
        win.more_ai.fill()
        labels = [m.entrycget(i, "label") for i in range(m.index("end") + 1)]
        self.assertEqual(labels, ["☁  Verdachtsfälle suchen (Gemini)", "☁  Verdachtsfälle suchen (ChatGPT) · noch nicht eingerichtet"])
        with mock.patch.object(sweep.aibutton, "answer") as told:
            m.invoke(1)
        self.assertEqual((told.call_args.args[1], self.far), ("chatgpt_missing", []))

    def test_used_up_keeps_what_is_there(self):
        self.said["claude"] = lambda p: gui.costs.UsedUp("Leer.") if len(self.far) > 1 else "\n".join(f"P{n} | ok" for n in range(1, 14))
        self.counted()
        self.wait()
        self.assertEqual((len(self.far), self.errors), (2, []))
        self.assertTrue(self.win.state_.items)
        self.assertIn("Leer.", self.win.var_state.get())
        self.assertIn("Angehalten", self.win.var_state.get())


for _name in [n for n in dir(InTheTool) if n.startswith("test_") and n not in vars(WithoutLocal)]:
    setattr(WithoutLocal, _name, None)                                                        # die Tests der lokalen KI gelten dort nicht


if __name__ == "__main__":
    unittest.main()

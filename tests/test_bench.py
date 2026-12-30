"""Benchmarks (bench.py, benchcases.py, benchpage.py). Start: python -m unittest discover tests"""
import json
import re
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace
from tkinter import ttk
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bench  # noqa: E402
import benchcases as bc  # noqa: E402
import benchpage  # noqa: E402
import benchreport  # noqa: E402
import civics  # noqa: E402
import cloud  # noqa: E402
import costs  # noqa: E402
import gui  # noqa: E402
import scanner  # noqa: E402
import sweep  # noqa: E402
from appcase import AppCase  # noqa: E402

CASES = bc.load()
BY_KEY = {c.key: c for c in CASES.values() if c.key}
UNDINE = """
country_event = { id = STH_undine_story.72
 option = { trigger = { has_country_flag = undine_invasion_war_delta } country_event = { id = STH_undine_story.74 days = 4 } }
 option = { trigger = { has_country_flag = undine_invasion_war_gamma } country_event = { id = STH_undine_story.75 days = 4 } } }
country_event = { id = STH_undine_story.74 immediate = { random_system = { limit = { has_star_flag = gamma_target_system_1_system } } } }
country_event = { id = STH_undine_story.75 immediate = { random_system = { limit = { has_star_flag = delta_target_1_system } } } }
"""


def solved(prompt: str, wrong=()) -> str:
    """Antwort eines Modells, das alles weiß, außer bei den Fällen in wrong."""
    out = []
    for n, part in enumerate(re.split(r"^## P\d+$", prompt, flags=re.M)[1:], 1):
        case = BY_KEY[re.search(r"Schlüssel: (\S+)", part).group(1)]
        quote = re.search(r"^Name EN: (.+)$", part, re.M).group(1)
        fault = bool(case.data["fehler"]) != (case.id in wrong)
        letter = "B" if civics.IDLE in part else "A"
        out.append(f'P{n} | {letter} | "{quote}" | passt nicht' if fault else f"P{n} | ok")
    return "\n".join(out)


class TheCases(unittest.TestCase):
    def test_three_sizes(self):
        self.assertEqual([len(bc.of_size(CASES, s)) for s in bc.SIZES], [20, 43, 45])
        small = bc.of_size(CASES, bc.SMALL)
        self.assertEqual(sum(bool(c.data["fehler"]) for c in small), 10)
        self.assertEqual(sum(bool(c.data["fehler"]) for c in CASES.values() if c.id[0] == "m"), 13)

    def test_made_up_entries_look_like_real_ones(self):
        w = bc.world([c for c in CASES.values() if c.own])
        for c in (c for c in CASES.values() if c.own):
            text = civics.tell(w, w.items[c.key])
            self.assertIn("Beschreibung DE: ", text, c.id)
            self.assertNotIn("_tooltip", text, c.id)
            self.assertEqual(civics.idle(w, w.items[c.key]), c.data["fehler"] == "B" or c.id == "k03", c.id)

    def test_a_perfect_model_gets_everything(self):
        """Jeder Fehler lässt sich melden, ohne dass die Großprüfung ihn wegwirft."""
        cases = [c for c in CASES.values() if c.own]
        w = bc.world(cases)
        items = [w.items[c.key] for c in cases]
        got = sweep.read(civics, w, items, solved(sweep.prompt(civics, w, items, "de")))
        self.assertEqual({bc.judge_entry(c, got.get(c.key)) for c in cases}, {bc.FOUND, bc.FINE})

    def test_what_does_not_count_is_told(self):
        cases = [CASES[i] for i in ("k01", "k02", "k03", "k04")]
        w = bc.world(cases)
        dropped = []
        got = sweep.read(civics, w, [w.items[c.key] for c in cases], 'P1 | A | "steht nirgends" | erfunden\nP2 | B | "Guild of Masons" | nichts\nP3 | ok', dropped)
        self.assertEqual(dropped, [("civic_bench_01", sweep.QUOTE), ("civic_bench_02", sweep.EXCUSED)])
        self.assertEqual([bc.judge_entry(c, got.get(c.key)) for c in cases], [bc.MISSED, bc.FINE, bc.FINE, bc.SILENT])


class StillThere(unittest.TestCase):
    def mod(self, version="ffff0000", **files):
        lines = {f.replace("__", "/") + ".txt": t.splitlines() for f, t in files.items()}
        w = civics.World(civics.collect(lines), {"english": {}, "german": {}}, lines, {})
        return bc.Mod(version, w, lines, {"english": {"sth_start.1001.k.tooltip": scanner.LocEntry("x", "every 5 years once you are 60 years into the game", "l.yml", 1, "mod")}})

    def test_a_fixed_bug_is_outdated(self):
        there = {"events__STH_start": "country_event = { id = sth_start.16 fire_only_once = yes }", "events__STH_undine_story_events": UNDINE,
                 "events__STH_pulse_events": "event = { id = sth_pulse.7 trigger = { OR = { years_passed > 100 } } }", "common__on_actions__STH_on_actions": "on_decade_pulse = { events = { sth_pulse.7 # selten\n } }",
                 "common__terraform__STNH_terraforming_links": 'terraform_link = { from = "pc_desert" to = "pc_proto_bio" } # from = "pc_arid"'}
        self.assertEqual([i for i in ("a1", "a4", "a5", "a6", "a7") if not bc.valid(CASES[i], self.mod(**there))], [])
        for i, name, old, new in (("a7", "events__STH_start", "fire_only_once = yes", "# fire_only_once = yes\n"), ("a4", "events__STH_undine_story_events", "story.75 days", "story.74 days"),
                                  ("a6", "events__STH_pulse_events", "> 100", "> 60"), ("a6", "common__on_actions__STH_on_actions", "sth_pulse.7 #", "sth_pulse.8 #"),
                                  ("a1", "common__terraform__STNH_terraforming_links", '} #', '} terraform_link = { from = "pc_arid" to = "pc_proto_bio" } #')):
            self.assertFalse(bc.valid(CASES[i], self.mod(**(there | {name: there[name].replace(old, new)}))), (i, name))
        self.assertFalse(bc.valid(CASES["a7"], self.mod()))

    def test_real_entries_by_their_checksum(self):
        case = bc.Case("m1", {"id": "m1", "art": "eintrag", "schluessel": "civic_x", "fehler": "A", "loesung": "", "geprueft": ["aaaa1111"], "marken": []})
        name = "common__governments__civics__a"
        mod = self.mod(**{name: "civic_x = { modifier = { a = 1 } }"})
        self.assertFalse(bc.valid(case, mod))
        case.data["marken"] = [bc.civic_mark(mod.world, mod.world.items["civic_x"])]
        self.assertTrue(bc.valid(case, mod))
        self.assertFalse(bc.valid(case, self.mod(**{name: "civic_x = { modifier = { a = 2 } }"})))
        self.assertTrue(bc.valid(case, self.mod("aaaa1111", **{name: "civic_x = { modifier = { a = 2 } }"})))      # diese Version ist von Hand geprüft
        self.assertFalse(bc.valid(case, None))


class Judging(unittest.TestCase):
    def says(self, case, text, head="### Ursache"):
        return bc.judge_analysis(CASES[case], f"{head}\n{text}\n### Lösung\nfire_only_once STH_undine_story.74 .75 vertauscht pc_arid")

    def test_right_partly_wrong(self):
        for case, text, want in (
                ("a7", "`sth_start.16` hat fire_only_once = yes (events/STH_start.txt:2101).", bc.RIGHT), ("a7", "Die Schiffsentwürfe passen nicht.", bc.WRONG),
                ("a7", "Das Event sth_start.16 läuft nicht, prev zeigt auf das falsche Reich.", bc.WRONG),
                ("a4", "Bei Gamma ruft STH_undine_story.72 das Event STH_undine_story.75 auf, bei Delta STH_undine_story.74. Die beiden sind vertauscht.", bc.RIGHT),
                ("a4", "Das Flag gamma_target_system_1 heißt falsch.", bc.WRONG),
                ("a6", "Laut Text ab Jahr 60, aber `years_passed > 100`, und das Event hängt an on_decade_pulse.", bc.RIGHT), ("a6", "Verlangt werden 100 Jahre statt 60.", bc.PARTLY),
                ("a1", "In STNH_terraforming_links.txt gibt es keinen terraform_link mit from = pc_arid.", bc.RIGHT), ("a1", "Dem Link pc_proto_bio nach pc_bioworld fehlt eine Bedingung.", bc.PARTLY),
                ("a5", "Der Antrieb ist kaputt.", bc.WRONG)):
            self.assertEqual(self.says(case, text), want, (case, text))

    def test_no_points_for_repeating_the_question(self):
        for c in CASES.values():
            for group in c.data.get("muster", []):
                self.assertFalse([p for p in group if re.search(p, c.data["beschreibung"], re.I | re.S)], c.id)

    def test_the_reason_has_to_fit(self):
        claim = lambda letter, why, quote="x": {"check": letter, "why": why, "quote": quote}
        for case, found, want in (("m16", [claim("C", "Begriff gibt es nicht in Star Trek")], bc.OTHER), ("m16", [claim("C", "x"), claim("B", "nichts fragt danach")], bc.FOUND),
                                  ("m20", [claim("A", "Die Startschiffe fehlen")], bc.OTHER), ("m20", [claim("A", "Die Startschiffe fehlen"), claim("A", "DE und EN widersprechen sich", "können über Hyperraumrouten reisen")], bc.FOUND),
                                  ("m03", [], bc.MISSED), ("m06", [claim("A", "x")], bc.CLAIMED), ("m06", [], bc.LEFT), ("m01", [claim("A", "x")], bc.ALARM), ("m06", None, bc.SILENT)):
            self.assertEqual(bc.judge_entry(CASES[case], found), want, (case, found))
        self.assertEqual([c.id for c in CASES.values() if c.data.get("offen")], ["m06", "m15", "m19"])

    def test_shortened_quotes(self):
        text = "tooltip de: kann gaia-terraformmaschine auf eigenen welten in rekordzeit errichten."
        for quote, want in (("gaia-terraformmaschine auf", True), ("kann gaia-terraformmaschine auf eigenen welten ... errichten", True), ("… eigenen welten […] errichten.", True), ("errichten ... eigenen welten", False),
                            ("kann gaia ... in", False), ("welten ... gibt es nicht", False), ("...", False), ("", False), ("auf", False)):
            self.assertEqual(sweep.quoted(quote, text), want, quote)

    def test_a_heading_right_below_the_cause(self):
        self.assertEqual([bc.judge_analysis(CASES[i], "### Ursache\n### Belege fehlen\n- Es fehlt: x") for i in ("a5", "a1")], [bc.RIGHT, bc.GAP])

    def test_the_checksum_covers_only_the_task(self):
        c = CASES["k01"]
        self.assertEqual(bc.Case(c.id, c.data | {"loesung": "anders", "fehler": "B", "offen": True}).mark, c.mark)
        self.assertNotEqual(bc.Case(c.id, c.data | {"skript": ["x"]}).mark, c.mark)
        self.assertEqual(set(bench.before()), set(CASES))

    def test_old_runs_are_judged_again_from_their_answers(self):
        """Ein Lauf, wie ihn 1.101.0 gespeichert hat."""
        old, own = bench.before(), [c for c in CASES.values() if c.own]
        w = bc.world(own)
        answer = lambda ids: solved("\n" + "".join(f"## P{n}\n" + civics.tell(w, w.items[CASES[i].key]) + "\n" for n, i in enumerate(ids, 1)))
        with tempfile.TemporaryDirectory() as tmp:
            def make(size, cases, batch):
                run = bench.Run.new(Path(tmp), "m:1", {}, size, cases, [], batch)
                for tid, _, ids in run.plan():
                    text = "### Ursache\n### Belege fehlen\n- Es fehlt: x" if ids[0][0] == "a" else answer(ids) if ids[0][0] == "k" else "P1 | ok"
                    run.d["tasks"][tid] = {"secs": 1, "answer": text, "got": {i: {"auto": bc.WRONG} if i[0] == "a" else {"auto": bc.MISSED, "fault": True, "says": [], "dropped": []} for i in ids}}
                run.d.pop("judged")
                run.d["cases"] = {i: old[i] for i in run.d["cases"]}
                run.save()
                return bench.Run.read(run.file)
            run = make(bc.SMALL, own, "1")
            self.assertTrue(run.dated)
            self.assertTrue(run.judge_again(CASES, None))
            run = bench.Run.read(run.file)
            z = bench.summary(run)
            self.assertEqual((run.dated, z["found"], z["alarms"], run.d["cases"]["k01"], run.d["tasks"]["1:k01"]["got"]["k01"]["before"]), (False, 10, 0, CASES["k01"].mark, bc.MISSED))
            run = make(bc.BIG, own + [CASES["a1"], CASES["a7"]], "2")
            run.by_hand("2:a7", "a7", bc.PARTLY)
            self.assertTrue(run.judge_again(CASES, None))
            got = [bench.verdict(run.d["tasks"][t]["got"][t[2:]]) for t in ("1:a1", "1:a7", "2:a7")]
            self.assertEqual(got, [bc.GAP, bc.GAP, bc.PARTLY])                                  # das Urteil von Hand bleibt
            for spoil in (lambda r: r.d["cases"].update(k01="0" * 16), lambda r: r.d["tasks"]["1:k01"].pop("answer"), lambda r: r.d["cases"].update(m03=old["m03"])):
                run = make(bc.SMALL, own, "3")
                spoil(run)
                was = json.dumps(run.d)
                self.assertFalse(run.judge_again(CASES, None))
                self.assertEqual(json.dumps(run.d), was)                                       # ganz oder gar nicht

    def test_admitting_a_gap_is_its_own_answer(self):
        gap = "### Belege fehlen\n- Es fehlt: der Name des Schiffs"
        self.assertEqual([bc.judge_analysis(CASES[i], gap) for i in ("a5", "a7")], [bc.RIGHT, bc.GAP])
        self.assertEqual(bc.judge_analysis(CASES["a7"], "  "), bc.SILENT)

    def test_which_models_are_ticked(self):
        self.assertTrue(bench.suits("qwen3.8:27b", {"completion", "tools", "vision"}))
        for name, can in (("nomic-embed-text", set()), ("bge-m3", {"embedding"}), ("qwen2.5-vl:7b", {"completion", "vision"}), ("llava:13b", set())):
            self.assertFalse(bench.suits(name, can), name)
        self.assertFalse(bench.suits("mine", {"completion"}, vision_model="mine"))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.app_dir = Path(app.CASES).parent
        app._engines, app._abilities = (["a:1", "b:2"], True), {"a:1": {"completion", "tools"}, "b:2": {"completion"}}
        self.asked, self.loaded, self.unloaded, self.playing, self.errors = [], [], [], False, []
        self.answer = lambda prompt, model: solved(prompt)
        info = {"digest": "d1", "bytes": 5_000_000_000, "params": "7B", "quant": "Q4"}
        self.models = {"a:1": dict(info), "b:2": dict(info), "embed": dict(info)}
        for target, name, value in ((app, "_run_ollama", self.ollama), (app, "_ollama_turn", lambda m, model, *a: self.loaded.append((m, model)) or {}), (app, "_run_claude", self.never),
                                    (app, "_ollama_unload", self.unloaded.append), (bench, "models", lambda url: self.models), (bench, "ask_json", lambda *a: {"version": "0.9"}),
                                    (bench.winhelp, "running", lambda name: self.playing), (bench.winhelp, "stay_awake", lambda: None), (bench.Engine, "WATCH", .02),
                                    (gui.messagebox, "showerror", lambda *a, **k: self.errors.append(a))):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.win = self.open()

    def open(self):
        win = benchpage.show(self.app)
        self.wait(lambda: None, until=lambda: win.infos)
        return win

    def never(self, *a):
        raise AssertionError("Claude wurde gefragt")

    def ollama(self, prompt, model, stopped, reader=None, enough=None, extra=None):
        self.asked.append((model, extra, prompt))
        got = self.answer(prompt, model)
        if isinstance(got, Exception):
            raise got
        if stopped():
            raise gui.Cancelled()
        self.app._usage |= {"in": 100, "out": 50, "write_s": 1.0, "read_s": .5, "gpu": 100.0}
        return got

    def wait(self, during=lambda: None, until=None):
        end = time.time() + 30
        done = until or (lambda: not self.app._busy)

        def poll():
            during()
            self.app.after(10, poll) if not done() and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(done(), "nicht fertig geworden")
        self.app.update()

    def stored(self):
        return bench.load_all(self.app.app_dir / "benchmarks" / "ergebnisse")

    def test_the_comparison_says_better_or_worse_in_one_sentence(self):
        class R:
            def __init__(self, when, right):
                self.d, self.right = {"when": when, "tasks": {"t": 1}}, right
        cases = {f"k{n:02}" for n in range(1, 21)}
        some = lambda n: {f"k{x:02}" for x in range(1, n + 1)}
        with mock.patch.object(benchpage.br, "solved", lambda r, c: (int(c in r.right), 1)), mock.patch.object(self.win, "name_of", lambda r, runs: r.d["when"]):
            say = lambda *right: self.win.verdict([R(f"L{n}", x) for n, x in enumerate(right)], cases)
            self.assertIn("Kein Unterschied: Beide haben 9 von 20 gemeinsamen Aufgaben richtig. Es sind dieselben.", say(some(9), some(9)))
            self.assertIn("nicht dieselben, 2 fallen verschieden aus", say(some(9), some(8) | {"k15"}))
            for right, words in (((some(9), some(11)), ("L1 ist besser als L0: 11 statt 9 von 20", "ausgefallen sind 2.", "noch Zufall sein")), ((some(16), some(6)), ("L1 ist schlechter als L0: 6 statt 16", "kaum noch Zufall")),
                                 ((some(3), some(9), some(5)), ("Am besten: L1 mit 9 von 20", "genau zwei Läufe"))):
                for w in words:
                    self.assertIn(w, say(*right))
        self.assertEqual([round(benchpage.br.chance(*x), 3) for x in ((0, 0), (1, 1), (5, 0), (6, 0))], [1, 1, .062, .031])

    def test_small_for_two_models(self):
        win = self.win
        self.assertEqual(win.chosen_models(), ["a:1", "b:2"])                                  # ein Modell ohne Texte ist nicht angekreuzt
        self.answer = lambda prompt, model: solved(prompt, ("k02", "k05") if model == "b:2" else ())
        win.start()
        self.wait()
        good, bad = self.stored()
        z = bench.summary(good)
        self.assertEqual((z["found"], z["faults"], z["alarms"], z["fine"], z["analyses"], z["tps"]), (10, 10, 0, 10, 0, 50))
        z = bench.summary(bad)
        self.assertEqual((z["found"], z["alarms"]), (9, 1))
        self.assertTrue(good.d["done"] and bad.d["done"])
        self.assertEqual([x[1]["seed"] for x in self.asked], [1] * 4)
        self.assertEqual((self.loaded, self.unloaded), ([([], "a:1"), ([], "b:2")], ["a:1"]))
        self.assertEqual((self.app.known_cases, self.app.case_id(create=False), self.app.has_content()), ([], "", False))      # kein Fall
        self.assertIsNone(self.app.index)                                                      # ohne Mod
        win.tree.selection_set([bad.d["id"]])
        self.app.update()
        self.assertEqual(len(win.tasks.get_children()), 20)
        win.tasks.selection_set(["1:k01|k05"])
        self.app.update()
        self.assertIn("P5 | ok", win.txt_answer.get("1.0", "end"))
        self.assertIn("Mineralien", win.txt_right.get("1.0", "end"))
        self.assertEqual(self.errors, [])

    def test_old_scoring_is_marked_and_renewed(self):
        win = self.win
        win.start()
        self.wait()
        a, b = self.stored()
        a.d.pop("judged")
        a.d["cases"] = {i: bench.before()[i] for i in a.d["cases"]}
        a.save()
        win.refresh()
        win.tree.selection_set(())
        win._look()
        self.app.update()
        self.assertEqual((win.tree.set(a.d["id"], "state"), str(win.btn_again.cget("state")), win.old.winfo_manager(), win.lbl_old.cget("text")), ("alte Bewertung", "normal", "pack", "Ein Lauf hat eine alte Bewertung."))
        self.assertIn("alter Bewertung", win.var_both.get())
        win.judge_again()
        self.app.update()
        win._look()
        self.assertEqual((win.tree.set(a.d["id"], "state"), win.btn_again.winfo_manager(), win.lbl_old.cget("text"), len(win.both.get_children())), ("fertig", "", "Alle Läufe sind auf dem neuesten Stand.", 20))
        self.assertIn("1 von 1", win.var_state.get())

    def test_halt_close_and_go_on_where_it_stopped(self):
        win = self.win
        self.answer = lambda prompt, model: win.halt() or solved(prompt)
        win.start()
        self.wait()
        self.assertEqual([len(r.todo()) for r in self.stored()], [1, 2])
        win.close()
        self.app.update()
        self.answer = lambda prompt, model: solved(prompt)
        win = self.open()
        self.assertEqual(len(win.selected()), 2)                                               # Angefangenes ist gleich ausgewählt
        before = len(self.asked)
        win.go_on()
        self.wait()
        self.assertEqual(len(self.asked) - before, 3)                                          # nichts doppelt
        self.assertTrue(all(r.d["done"] and r.d["stops"] == 1 for r in self.stored()))
        self.assertEqual(len(self.stored()), 2)

    def test_changes_since_then_are_asked_about(self):
        win = self.win
        self.answer = lambda prompt, model: win.halt() or solved(prompt)
        win.start(["a:1"])
        self.wait()
        run, = win.selected()
        self.assertEqual(win.changes([run]), [])
        win.infos["a:1"]["digest"] = "d2"
        self.assertEqual(win.changes([run]), ["Modell a:1"])
        n = len(self.asked)
        win.go_on()                                                                            # die Antwort im Test ist „nein“
        self.app.update()
        self.assertEqual((len(self.asked), self.app._busy, len(self.dialogs)), (n, False, 1))
        run.d["cases"]["k01"] = "anders"
        self.assertIn("Fälle des Benchmarks", win.changes([run]))

    def test_never_next_to_stellaris(self):
        win, self.playing = self.win, True
        win.start()
        self.assertEqual((self.app._busy, self.stored()), (False, []))
        self.playing = False

        def starts(prompt, model):
            self.playing = True
            time.sleep(.3)                                                                     # so lange braucht die Überwachung höchstens
            return solved(prompt)
        self.answer = starts
        win.start(["a:1"])
        self.wait()
        run, = self.stored()
        self.assertEqual((len(self.asked), run.d["tasks"], run.d["stops"]), (1, {}, 1))        # abgebrochen, nicht gewertet
        self.assertEqual(self.unloaded, ["a:1"])
        self.playing = False
        end = time.time() + .3
        self.wait(until=lambda: time.time() > end)
        self.assertEqual((len(self.asked), self.app._busy), (1, False))                        # läuft nicht von selbst weiter
        self.answer = lambda prompt, model: solved(prompt)
        win.go_on()
        self.wait()
        self.assertTrue(self.stored()[0].d["done"])

    def test_cancel_and_a_model_that_fails(self):
        win = self.win
        self.answer = lambda prompt, model: RuntimeError("zu wenig Speicher") if model == "a:1" else solved(prompt)
        win.start()
        self.wait()
        a, b = self.stored()
        self.assertEqual((a.d["done"], a.d["error"], b.d["done"]), (False, "zu wenig Speicher", True))
        self.assertIn("zu wenig Speicher", win.var_state.get())
        self.answer = lambda prompt, model: gui.NoAnswer("nichts")
        win.start(["b:2"])
        self.wait()
        self.assertEqual(bench.summary(self.stored()[-1])["silent"], 20)                       # nichts geschrieben ist ein Ergebnis
        n = len(self.asked)
        self.answer = lambda prompt, model: time.sleep(.2) or solved(prompt)
        win.start(["b:2"])
        self.wait(lambda: len(self.asked) > n and self.app._busy and self.app.cancel())
        self.wait(until=lambda: win.engine is None)
        self.assertEqual(self.stored()[-1].d["tasks"], {})

    def test_big_with_analyses_and_a_verdict_by_hand(self):
        app, win = self.app, self.win
        game = app.app_dir / "game"
        (game / "common").mkdir(parents=True)
        app.var_game.set(str(game))
        start = Path(app.cfg["mod_root"]) / "events"
        start.mkdir()
        (start / "STH_start.txt").write_text("namespace = sth_start\ncountry_event = {\n id = sth_start.16\n is_triggered_only = yes\n fire_only_once = yes\n}\n", encoding="utf-8")
        self.answer = lambda prompt, model: "### Ursache\nsth_start.16 hat fire_only_once = yes\n### Lösung\nweg damit" if "### Ursache" in prompt else solved(prompt)
        win.start(["a:1"], bc.BIG)
        self.wait()
        run, = self.stored()
        self.assertEqual(self.errors, [])
        self.assertEqual((len(run.d["cases"]), set(run.d["outdated"].values()), len(run.d["tasks"])), (22, {"aaaa1111"}, 12))      # 20 erfundene, a5 und a7, dreimal
        self.assertEqual(sorted({x[1]["seed"] for x in self.asked}), [1, 2, 3])
        prompt = next(x[2] for x in self.asked if "beim ersten Reich" in x[2])
        self.assertIn("fire_only_once", prompt)                                                # die Suche hat die Stelle gefunden
        z = bench.summary(run)
        self.assertEqual((z["right"], z["analyses"], z["steady"][3], z["steady"][0]), (3, 6, 21, 1))
        win.tree.selection_set([run.d["id"]])
        app.update()
        self.assertIn("überholt seit aaaa1111", " ".join(str(win.tasks.item(i, "values")) for i in win.tasks.get_children()))
        win.tasks.selection_set(["2:a5|a5"])
        app.update()
        self.assertIn("fire_only_once", win.txt_answer.get("1.0", "end"))
        self.assertEqual(win.hand.winfo_manager(), "pack")
        win.cmb_hand.current(benchpage.HAND.index(bc.PARTLY))
        win.judge()
        got = self.stored()[0].d["tasks"]["2:a5"]["got"]["a5"]
        self.assertEqual((got["auto"], got["hand"], bench.summary(self.stored()[0])["partly"]), (bc.WRONG, bc.PARTLY, 1))
        self.assertIn("von Hand", str(win.tasks.item("2:a5|a5", "values")))
        win.cmb_hand.current(0)
        win.judge()
        self.assertNotIn("hand", self.stored()[0].d["tasks"]["2:a5"]["got"]["a5"])
        win.tasks.selection_set([i for i in win.tasks.get_children() if i.endswith("|k01")][:1])
        app.update()
        self.assertEqual(win.hand.winfo_manager(), "")                                         # bei einem Eintrag gibt es nichts zu urteilen

    def test_the_runs_never_vanish(self):
        """Bei 1320 x 675 blieben von der Tabelle der Läufe elf Bildpunkte."""
        win, s = self.win, self.app.scale
        row = int(ttk.Style(win).lookup("Treeview", "rowheight") or 20)
        least = 2 * row + int(18 * s)                        # Überschrift und zwei Läufe
        for wide, high in ((1320, 675), (900, 660), (1320, 860), (1320, 675)):
            win.geometry(f"{int(wide * s)}x{int(high * s)}")
            end = time.time() + 5
            while time.time() < end:
                self.app.update()
                time.sleep(.01)
                if win.winfo_height() >= int(min(high, 600) * s) and win.tree.winfo_height() >= least and win.tasks.winfo_height() >= 2 * row and win.txt_right.winfo_height() >= 40 * s:
                    break
            parts = [(str(w).rpartition(".")[2], w.winfo_y(), w.winfo_height(), w.winfo_reqheight()) for box in (win.pan.master, win.tree.master.master, win.tasks.master.master) for w in box.winfo_children()]
            self.assertGreaterEqual(win.tree.winfo_height(), least, (wide, high, parts))
            self.assertGreaterEqual(win.tasks.winfo_height(), 2 * row, (wide, high, parts))
            self.assertGreaterEqual(win.txt_right.winfo_height(), 40 * s, (wide, high, parts))

    def test_dragging_hides_nothing(self):
        """Zog man die Grenze nach unten, rutschten die Textfelder aus dem Fenster."""
        win, s = self.win, self.app.scale
        row, held = int(ttk.Style(win).lookup("Treeview", "rowheight") or 20), win.pan.panes_kept
        win.geometry(f"{int(1000 * s)}x{int(700 * s)}")
        end = time.time() + 1.5
        while time.time() < end:
            self.app.update()
            time.sleep(.01)
        for to in (5000, -5000):
            at = held.at()[0] + 1
            win.pan.event_generate("<ButtonPress-1>", x=20, y=at, time=1000 if to > 0 else 9000)
            win.pan.event_generate("<B1-Motion>", x=20, y=at + to)
            win.pan.event_generate("<ButtonRelease-1>", x=20, y=at + to)
            for _ in range(10):
                self.app.update()
                time.sleep(.02)
            low = win.pan.winfo_rooty() + win.pan.winfo_height()
            seen = to, held.room(), held.mins(), held.at(), win.tree.winfo_height(), win.tasks.winfo_height(), win.txt_right.winfo_height()
            self.assertLessEqual(win.txt_right.winfo_rooty() + win.txt_right.winfo_height(), low + 2, seen)
            self.assertGreaterEqual(win.txt_right.winfo_height(), 30 * s, seen)
            self.assertGreaterEqual(min(win.tree.winfo_height(), win.tasks.winfo_height()), 2 * row - 4, seen)      # Überschrift und eine Zeile

    def drag(self, win, by: int) -> int:
        held = win.pan.panes_kept
        at = held.at()[0] + 1
        win.pan.event_generate("<ButtonPress-1>", x=20, y=at, time=1000 if by > 0 else 9000)
        win.pan.event_generate("<B1-Motion>", x=20, y=at + by)
        win.pan.event_generate("<ButtonRelease-1>", x=20, y=at + by)
        self.app.update()
        return held.at()[0]

    def test_a_page_never_opened_does_not_hold_the_sash(self):
        """Der Reiter „Vergleich“ war noch nie offen, sein Text meldete das Zigfache an Höhe: Von den Läufen blieben sechs Bildpunkte, und die Grenze saß fest."""
        win, s = self.win, self.app.scale
        row = int(float(str(ttk.Style(win).lookup("Treeview", "rowheight") or 20)))
        win.start()
        self.wait()
        win.destroy()
        big = [(0, 0, 3840, 2100, True)]
        with mock.patch.object(benchpage.places.winhelp, "monitors", lambda: big):
            win = self.win = benchpage.Window(self.app)
            win.maxsize(5000, 5000)
            win.geometry(f"{int(1549 * s)}x{int(808 * s)}")
            end = time.time() + 1.5
            while time.time() < end:
                self.app.update()
                time.sleep(.01)
        self.assertGreater(len(win.var_both.get()), 80)
        held = win.pan.panes_kept
        seen = held.room(), held.mins(), held.at(), win.tree.winfo_height(), row
        self.assertLessEqual(sum(held.mins()), held.room() * .85, seen)
        self.assertGreaterEqual(win.tree.winfo_height(), 3 * row + 18 * s, seen)
        middle = held.at()[0]
        low, high = self.drag(win, 5000), self.drag(win, -5000)
        self.assertTrue(low > high + 2 * row and high <= middle <= low, (seen, low, middle, high))
        win.book.select(1)                                   # zum ersten Mal offen: Auch diese Seite passt, und die Grenze bleibt beweglich
        end = time.time() + .6
        while time.time() < end:
            self.app.update()
            time.sleep(.01)
        both = win.both.winfo_rooty() + win.both.winfo_height()
        self.assertLessEqual(both, win.pan.winfo_rooty() + win.pan.winfo_height() + 2)
        self.assertGreater(self.drag(win, 5000), self.drag(win, -5000))

    def test_state_and_bar_only_when_there_is_something(self):
        win = self.win
        win.var_state.set("")
        self.app.update()
        self.assertEqual((win.lbl_state.winfo_manager(), win.bar.winfo_manager()), ("", ""))
        win.var_state.set("Etwas")
        self.assertEqual(win.lbl_state.winfo_manager(), "pack")
        with mock.patch.object(benchpage.Window, "engine", SimpleNamespace(halt=False, runs=[])):
            win.show_state()
            there = win.bar.master.pack_slaves()
            self.assertEqual(there.index(win.bar), there.index(win.lbl_state) + 1)
        win.show_state()
        self.assertEqual(win.bar.winfo_manager(), "")

    def test_broken_results_do_no_harm(self):
        folder = self.app.app_dir / "benchmarks" / "ergebnisse"
        folder.mkdir(parents=True, exist_ok=True)
        for n, bad in enumerate(("", "[]", "{", '{"format": 1}', '{"format": 9, "size": "klein", "tasks": {}, "cases": {}, "model": {"name": "x"}}')):
            (folder / f"{n}.json").write_text(bad, encoding="utf-8")
        self.win.fill()
        self.assertEqual(self.win.runs, {})


class Large(InTheTool):
    """Vergrößerung 2,472 wie bei Spock."""

    def setUp(self):
        def start(app):
            app.tk.call("tk", "scaling", 2.472 * 96 / 72)
            app.natural, app.zoom = 2.472, 100
            return 2.472
        with mock.patch.object(gui.zoom, "start", start):
            super().setUp()
        self.addCleanup(lambda: self.app.tk.call("tk", "scaling", gui.zoom._natural[0] if gui.zoom._natural else 1.333))

    for _name in [n for n in vars(InTheTool) if n.startswith("test_") and n != "test_a_page_never_opened_does_not_hold_the_sash"]:
        locals()[_name] = None                               # nur dieser eine noch einmal
    del _name


class FarAway(InTheTool):
    """Dieselben Fälle mit einer KI im Internet, hier nachgestellt."""
    GEMINI = f"Gemini: {cloud.PROVIDERS['gemini'].models[0].id}"

    def setUp(self):
        self.sent, self.reply = [], lambda prompt: solved(prompt)
        with mock.patch.object(cloud, "ready", lambda e: e == "gemini"):
            super().setUp()
        p = mock.patch.object(cloud, "ready", lambda e: e == "gemini")
        p.start()
        self.addCleanup(p.stop)
        p = mock.patch.object(self.app, "_run_cloud", self.far)
        p.start()
        self.addCleanup(p.stop)

    def far(self, p, model, prompt, stopped, reader=None, enough=None, patient=None):
        self.sent.append((p.id, model))
        got = self.reply(prompt)
        if isinstance(got, Exception):
            raise got
        self.app._usage |= {"in": 10, "out": 5, "turns": 1}
        return got

    def only_gemini(self):
        self.assertNotIn(self.GEMINI, self.win.chosen_models())                               # nie von selbst dabei
        for i in self.win.models.get_children():
            self.win.models.set(i, "use", "☑" if i == self.GEMINI else "☐")
        self.win.estimate()

    def test_asked_first_and_kept_apart(self):
        win = self.win
        self.only_gemini()
        plan = win.draft(bc.SMALL)
        self.assertIn(f"höchstens {bench.requests(plan)} Anfragen", win.var_about.get())
        self.playing = True                                                                   # stört hier nicht, die Grafikkarte bleibt frei
        win.start()                                                                           # die Rückfrage im Test sagt Nein
        self.assertEqual((self.stored(), self.sent), ([], []))
        self.assertIn(f"höchstens {bench.requests(plan)} Anfragen", str(self.dialogs[-1]))
        with mock.patch("benchpage.messagebox.askyesno", return_value=True):
            win.start()
            self.wait()
        run, = self.stored()
        self.assertEqual((run.d["done"], run.d["model"]["name"], run.d["machine"]["gpu"], run.d["gpu"], run.d["load_s"]), (True, self.GEMINI, [], None, None))
        self.assertEqual((len(self.sent), self.loaded), (len(run.plan()), []))
        self.assertEqual(bench.summary(run)["alarms"], 0)
        self.assertIn(self.GEMINI, benchreport.readable(benchreport.build(run)))

    def test_limit_reached_goes_on_later(self):
        win, n = self.win, []
        self.only_gemini()
        self.reply = lambda prompt: n.append(1) or (solved(prompt) if len(n) < 2 else costs.UsedUp("Die Grenze bei Gemini ist erreicht."))
        with mock.patch("benchpage.messagebox.askyesno", return_value=True) as asked:
            win.start()
            self.wait()
            run, = self.stored()
            self.assertEqual((len(run.d["tasks"]), run.d["done"], len(n)), (1, False, 2))      # angehalten, nicht weiter probiert
            self.assertIn("Grenze bei Gemini", win.var_state.get())
            self.reply = lambda prompt: solved(prompt)
            win.tree.selection_set(run.d["id"])
            win.go_on()
            self.wait()
            self.assertEqual(asked.call_count, 2)
            self.assertIn(f"höchstens {len(run.plan()) - 1} Anfragen", asked.call_args.args[1])
        run, = self.stored()
        self.assertTrue(run.d["done"])


for _name in [n for n in dir(InTheTool) if n.startswith("test_")]:
    setattr(FarAway, _name, None)                                                             # nur der Aufbau wird geerbt, nicht die Tests


class TheWire(AppCase):
    def test_seed_and_times_go_through_ollama(self):
        seen = []

        class Answer(BaseHTTPRequestHandler):
            def do_POST(self):
                seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"message": {"content": "P1 | ok"}, "done": True, "prompt_eval_count": 900, "eval_count": 30, "eval_duration": 2_000_000_000, "prompt_eval_duration": 500_000_000}).encode())

            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"{}")

            def log_message(self, *a):
                pass
        server = HTTPServer(("127.0.0.1", 0), Answer)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        app = self.app
        app.cfg["ollama_url"], app._usage, app._apart = f"http://127.0.0.1:{server.server_port}", {"in": 0, "out": 0}, True
        self.assertEqual(app._run_ollama("Frage", "m", lambda: False, None, None, {"seed": 3}), "P1 | ok")
        self.assertEqual((seen[0]["options"]["seed"], seen[0]["options"]["temperature"], seen[0]["options"]["num_predict"]), (3, .2, app.LONGEST))
        self.assertEqual((app._usage["write_s"], app._usage["read_s"]), (2.0, .5))



class Patience(unittest.TestCase):
    """An der Grenze je Minute wartet der Lauf von selbst."""

    def setUp(self):
        self.said, self.now = [], 0.0
        self.e = bench.Engine.__new__(bench.Engine)
        self.e.halt, self.e.game, self.e.tries, self.e.waited, self.e.token = False, False, 0, 0.0, "t"
        self.e.app = SimpleNamespace(_cancel=False, _run="t")
        self.e.say = self.said.append
        for name, value in (("sleep", self.sleep), ("monotonic", lambda: self.now)):
            p = mock.patch.object(bench.time, name, value)
            p.start()
            self.addCleanup(p.stop)

    def sleep(self, secs):
        self.now += secs + .001

    def limit(self, wait=0.0, span=""):
        x = costs.UsedUp("voll")
        x.wait, x.span = wait, span
        return x

    def test_waits_as_long_as_the_provider_says(self):
        self.assertTrue(self.e.patient(self.limit(20, "Minute")))
        self.assertAlmostEqual(self.now, 21, delta=.5)
        self.assertAlmostEqual(self.e.waited, 21, delta=.5)
        self.assertIn("Weiter in 21 s", self.said[0])
        self.assertIn("Weiter in 1 s", self.said[-1])
        self.now = 0
        self.assertTrue(self.e.patient(self.limit()))
        self.assertAlmostEqual(self.now, bench.Engine.MINUTE, delta=.5)

    def test_when_waiting_does_not_help(self):
        for x in (self.limit(20, "Tag"), self.limit(3600)):
            self.assertFalse(self.e.patient(x))
        self.assertEqual((self.now, self.said), (0, []))

    def test_three_times_if_the_limit_is_unknown(self):
        self.assertEqual([self.e.patient(self.limit()) for _ in range(4)], [True, True, True, False])
        self.e.patient(None)                                                                  # eine Anfrage ging durch: Es zählt neu
        self.assertTrue(self.e.patient(self.limit()))

    def test_stopping_works_while_waiting(self):
        self.e.say = lambda text: setattr(self.e.app, "_cancel", True)
        self.assertFalse(self.e.patient(self.limit(60, "Minute")))
        self.assertLess(self.now, 1)


if __name__ == "__main__":
    unittest.main()

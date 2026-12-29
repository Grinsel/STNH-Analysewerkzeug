"""Viele Entwürfe vorsortieren (triage.py). Start: python -m unittest discover tests"""
import dataclasses
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import batch  # noqa: E402
import cases  # noqa: E402
import costs  # noqa: E402
import gui  # noqa: E402
import triage  # noqa: E402
from appcase import AppCase  # noqa: E402

CAUSE = "### Ursache\nZeile 1 in common/a.txt\n### Lösung\nx\n### Discord (English)\nx"
LOCAL, CHECKED, CLAUDE = triage.WAYS


class Read(unittest.TestCase):
    def test_answers_as_models_write_them(self):
        got = triage.read("""Hier meine Einschätzung:
E1 | klein | nur lokal | fehlt: „Energy“ | -
**E2** | **GROSS** | gleich Claude | tritt nur manchmal auf | E3
| E3 | Mittel | lokal, Claude prüft | ein Event | keine |
E4 | unklar | nur lokal | es fehlt, was passiert ist | -
E4 | klein | nur lokal | doppelt | -
E9 | klein | nur lokal | gibt es nicht | -
E5 | riesig | nur lokal | falsche Größe | -
E6 | klein | irgendwie | falscher Weg | -""", list("abcdef"))
        self.assertEqual({k: (v["size"], v["way"]) for k, v in got.items()},
                         {"a": ("klein", LOCAL), "b": ("groß", CLAUDE), "c": ("mittel", CHECKED), "d": ("unklar", "")})
        self.assertNotIn("same", got["b"])                   # so antworteten Modelle vor 1.81.1, das zählt nicht mehr
        self.assertEqual(got["a"]["why"], "fehlt: „Energy“")
        self.assertEqual(triage.read("Das kann ich nicht.", ["a"]), {})

    def test_few_requests(self):
        d = lambda n, desc="kurz": {"id": str(n), "title": "T", "desc": desc, "task": "", "pics": 0}
        self.assertEqual([len(p) for p in triage.parcels([d(n) for n in range(45)], "claude")], [20, 20, 5])
        self.assertEqual([len(p) for p in triage.parcels([d(n) for n in range(10)], "ollama")], [8, 2])
        self.assertEqual([len(p) for p in triage.parcels([d(n, "x" * 9000) for n in range(6)], "ollama", 4096)], [3, 3])      # lange werden gekürzt

    def test_prompt_has_no_names_and_no_findings(self):
        text = triage.prompt([{"id": "a", "title": "T", "desc": r"siehe C:\Users\Maxine\x.png", "task": "prüfe das", "pics": 2}])
        self.assertTrue(text.startswith(triage.MARK))
        self.assertNotIn("Maxine", text)
        self.assertIn("## E1\nTitel: T\n", text)
        self.assertIn("Auftrag: prüfe das\nBilder: 2", text)

    def test_unknown_values_in_a_case(self):
        for bad in (None, 5, "x", [], {"size": "riesig", "way": 3, "same": "abc"}):
            self.assertEqual(cases.triage_of(bad), {"size": "", "way": "", "wait": "", "why": ""})


class Window(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app._engines, app._abilities = (["m"], True), {}
        for folder in self.mods.values():
            (Path(folder) / "common").mkdir()
            (Path(folder) / "common" / "a.txt").write_text("foo_bar_x = {\n\ta = 1\n}\n", encoding="utf-8")
        self.ids = []
        for n in range(4):
            app.new_case()
            app.txt_desc.insert("1.0", f"Fehler {n} bei foo_bar_x, der Name ist falsch")
            app.save_case()
            self.ids.append(app.case_id())
        app.new_case()
        self.log, self.triage_answer, self.questions, self.agree = [], "", [], True
        self.review = lambda who: "URTEIL: UNKLAR" if who == "lokal" and self.unclear == next(n for _, n in reversed(self.log) if n != "prüfen") else "URTEIL: BESTÄTIGT"
        self.unclear = 1                                                                      # dieser Entwurf bleibt lokal unklar
        for name, fn in (("_run_ollama", lambda p, *a: self.answer("lokal", p)), ("_run_claude", lambda p, *a: self.answer("claude", p)),
                         ("_ollama_gpu_share", lambda *a: None), ("_ollama_unload", lambda *a: None)):
            self.patch(app, name, fn)
        self.patch(gui, "find_claude", lambda: ["claude"])
        self.patch(gui, "stellaris_running", lambda: False)
        self.patch(gui.messagebox, "showerror", self.no_dialog)
        self.patch(triage.messagebox, "askyesno", lambda *a, **k: self.questions.append(a[1]) or self.agree)

    def patch(self, target, name, value):
        p = mock.patch.object(target, name, value)
        p.start()
        self.addCleanup(p.stop)

    def no_dialog(self, *a, **k):
        raise AssertionError(f"Fenster wartet auf einen Klick: {a}")

    def answer(self, who, prompt):
        if prompt.startswith(triage.MARK):
            self.log.append((who, "vorsortieren"))
            got = self.triage_answer.pop(0) if isinstance(self.triage_answer, list) else self.triage_answer
            if isinstance(got, Exception):
                raise got
            return got
        if "strenger, skeptischer Gutachter" in prompt:
            self.log.append((who, "prüfen"))
            got = self.review(who)
            if isinstance(got, Exception):
                raise got
            return got
        self.log.append((who, next(n for n in range(9) if f"Fehler {n} bei" in prompt)))
        return CAUSE

    def open(self, ids=None):
        page = self.app.cases_page
        page.fill()
        page.tree.selection_set(ids or self.ids)
        return page.presort()

    def wait(self, until, during=lambda: None):
        end = time.time() + 40

        def poll():
            during()
            self.app.after(10, poll) if not until() and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(until(), "nicht fertig geworden")
        self.app.update()

    def ask(self, win, engine):
        win.ask(engine)
        self.wait(lambda: not self.app._busy)

    def saved(self, i):
        return json.loads((self.app.CASES / f"{self.ids[i]}.json").read_text(encoding="utf-8"))

    FOUR = ("E1 | klein | nur lokal | nur ein Name | E3\nE2 | mittel | lokal, Claude prüft | ein Event | -\n"
            "E3 | groß | gleich Claude | hängt zusammen | -\nE4 | unklar | nur lokal | es fehlt, was passiert | -")

    def test_from_the_estimate_to_the_analysis(self):
        app = self.app
        win = self.open()
        self.triage_answer = self.FOUR
        self.ask(win, "ollama")
        self.assertEqual(self.log, [("lokal", "vorsortieren")])                              # alle vier in einer Anfrage
        a, b, c, d = range(4)                                                                 # älteste zuerst
        self.assertEqual([self.saved(x)["triage"].get("way", "") for x in (a, b, c, d)], [LOCAL, CHECKED, CLAUDE, ""])
        self.assertEqual([win.on[self.ids[x]] for x in (a, b, c, d)], [True, True, True, False])
        self.assertIn("höchstens 2 Anfragen an Claude", win.var_sum.get())
        self.assertEqual((app.case_id(create=False), app.has_content()), ("", False))         # es entsteht kein leerer Fall
        page = app.cases_page
        self.assertEqual(page.tree.set(self.ids[b], "plan"), "mittel · lokal, Claude bei unklar")
        page.sort_by("plan")
        self.assertEqual([self.ids.index(i) for i in page.tree.get_children()][:3], [a, b, c])

        self.log.clear()
        self.agree = False
        win.start()
        self.assertEqual((self.log, len(self.questions), win.winfo_exists()), ([], 1, True))  # Nein: nichts passiert, das Fenster bleibt
        self.assertIn("höchstens 2 Anfragen", self.questions[0])
        self.agree = True
        win.start()
        self.wait(lambda: app.batch is None)
        self.assertEqual(len(self.questions), 2)                                              # eine Rückfrage für alles
        self.assertEqual(sorted(self.log, key=str), sorted([("lokal", a), ("lokal", "prüfen"), ("lokal", b), *[("lokal", "prüfen")] * 2, ("lokal", b), ("claude", "prüfen"), ("claude", c)], key=str))
        self.assertEqual([self.saved(x)["result"] for x in (a, b, c, d)], ["belegt", "belegt", "Claude", ""])
        self.assertEqual(self.saved(a)["triage"]["size"], "klein")                            # die Analyse lässt die Einschätzung stehen

    def test_stop_and_go_on_without_asking_the_ai_again(self):
        app, self.unclear = self.app, None
        win = self.open()
        self.triage_answer = "\n".join(f"E{n} | klein | nur lokal | x | -" for n in range(1, 5))
        self.ask(win, "ollama")
        self.log.clear()
        win.start()
        self.wait(lambda: app.batch is None, lambda: self.log and app.batch and not app.batch.stop and app.batch.halt())
        self.assertEqual(self.questions, [])                                                  # alles lokal: keine Rückfrage
        rest = app.cases_page.tree.selection()
        self.assertEqual(len(rest), 3)
        win = app.cases_page.presort()
        self.assertEqual(win.ways(), dict.fromkeys(rest, LOCAL))
        win.start()
        self.wait(lambda: app.batch is None)
        self.assertEqual([self.saved(i)["result"] for i in range(4)], ["belegt"] * 4)
        self.assertNotIn(("lokal", "vorsortieren"), self.log)

    EMPTY = "You've hit your session limit · resets 5am"

    def ways_set(self, ways):
        """Entwürfe mit diesen Wegen, wie nach dem Einschätzen."""
        for i, way in zip(self.ids, ways):
            cases.write_fields(self.app.CASES / f"{i}.json", triage={"size": "klein", "way": way})
        self.app.refresh_cases()
        return self.open()

    def batches(self):
        return [w for w in self.app.winfo_children() if isinstance(w, batch.Batch)]

    def test_used_up_everything_without_claude_goes_on(self):
        """Entwurf 0 gleich Claude, 1 bleibt lokal unklar, 2 nur lokal, 3 gleich Claude."""
        app, empty = self.app, [True]
        real = self.answer
        claude = mock.Mock(side_effect=lambda p, *a: (_ for _ in ()).throw(costs.UsedUp(costs.used_up(self.EMPTY))) if empty[0] else real("claude", p))
        self.patch(app, "_run_claude", claude)
        self.ways_set([CLAUDE, CHECKED, LOCAL, CLAUDE]).start()
        self.wait(lambda: app.batch is None)
        self.assertEqual(claude.call_count, 1)                                                # nach der ersten Absage nicht mehr gefragt
        self.assertEqual([self.saved(i)["triage"].get("wait", "") for i in range(4)], ["analysieren", "prüfen", "", "analysieren"])
        self.assertEqual((self.saved(1)["analysis"], self.saved(2)["result"], self.saved(0)["result"]), (CAUSE, "belegt", ""))
        page = app.cases_page
        self.assertEqual(set(page.tree.selection()), {self.ids[i] for i in (0, 1, 3)})
        self.assertIn("wartet auf Claude", page.tree.set(self.ids[1], "plan"))
        win, = self.batches()
        self.assertEqual(win.var_wait.get(), "3 Entwürfe warten auf Claude, weiter ab 05:00 Uhr.")
        self.assertIn("höchstens 3 Anfragen", win.btn_go.cget("text"))
        self.assertFalse(win.var_alone.get())

        empty[0], asked = False, len(self.questions)
        self.log.clear()
        app.txt_desc.insert("1.0", "inzwischen getippt")
        self.assertTrue(win.go_on())
        self.wait(lambda: app.batch is None)
        self.assertEqual(self.log, [("claude", 0), ("claude", "prüfen"), ("claude", 3)])      # Entwurf 1 wird nicht noch einmal analysiert
        self.assertEqual([self.saved(i)["result"] for i in range(4)], ["Claude", "belegt", "belegt", "Claude"])
        self.assertEqual([self.saved(i)["triage"].get("wait", "") for i in range(4)], [""] * 4)
        self.assertEqual(len(self.questions), asked)
        self.assertIn("inzwischen getippt", app.txt_desc.get("1.0", "end"))

    def test_the_local_result_without_evidence_waits_too(self):
        app, empty = self.app, [True]
        gap = "### Belege fehlen\n- Es fehlt: der Schlüssel XY"
        self.patch(app, "_run_ollama", lambda p, *a: app.q.put(("ai_chunk", gap)) or gap)     # die Antwort erscheint wie im Betrieb im Feld „KI-Analyse“
        prompts = []

        def claude(p, *a):
            if empty[0]:
                raise costs.UsedUp(costs.used_up(self.EMPTY))
            prompts.append(p)
            return "URTEIL: WIDERLEGT\nKORRIGIERTE ANALYSE\n" + CAUSE
        self.patch(app, "_run_claude", claude)
        win = self.ways_set([CHECKED])
        win.start()
        self.wait(lambda: app.batch is None)
        self.assertEqual((self.saved(0)["triage"]["wait"], self.saved(0)["result"]), ("prüfen", "Belege fehlen"))
        empty[0] = False
        page = app.cases_page
        page.tree.selection_set(self.ids[0])
        page.presort().start()                                                                # geht auch später über „Vorsortieren …“
        self.wait(lambda: app.batch is None)
        self.assertEqual(len(prompts), 1)
        self.assertIn('"""### Belege fehlen\n- Es fehlt: der Schlüssel XY"""', prompts[0])
        self.assertEqual(self.saved(0)["triage"].get("wait", ""), "")

    def test_by_itself_only_with_the_tick_after_the_time_and_when_nobody_types(self):
        app = self.app
        self.patch(app, "_run_claude", mock.Mock(side_effect=costs.UsedUp(costs.used_up(self.EMPTY))))
        self.ways_set([CLAUDE]).start()
        self.wait(lambda: app.batch is None)
        win, = self.batches()
        went = mock.Mock(return_value=True)
        self.patch(win, "go_on", went)
        self.patch(win, "after", lambda *a: None)
        idle = [True]
        self.patch(win, "_idle", lambda: idle[0])
        for tick, at, quiet, want in ((False, 0, True, 0), (True, time.time() + 999, True, 0), (True, 0, False, 0), (True, None, True, 0), (True, 1, True, 1)):
            win.var_alone.set(tick)
            win.at, idle[0] = at, quiet
            win._watch()
            self.assertEqual(went.call_count, want, (tick, at, quiet))

    def test_no_time_no_tick(self):
        app = self.app
        self.patch(app, "_run_claude", mock.Mock(side_effect=costs.UsedUp(costs.used_up("Credit balance is too low"))))
        self.ways_set([CLAUDE]).start()
        self.wait(lambda: app.batch is None)
        win, = self.batches()
        self.assertEqual(str(win.chk_alone.cget("state")), "disabled")
        self.assertIn("sagt Claude Code nicht", win.var_wait.get())

    def test_name_of_the_way_in_1_64(self):
        self.assertEqual(cases.triage_of({"way": "lokal, Claude prüft"})["way"], CHECKED)

    def test_numbered_steps_and_one_question_without_an_estimate(self):
        app, win = self.app, self.open()
        self.assertEqual(win.next_step(), 1)
        win.toggle([self.ids[0]])
        self.assertIn("1 Entwurf jetzt analysieren", win.btn_start.cget("text"))
        self.assertEqual(win.next_step(), 1)                                                  # die übrigen sind noch nicht eingeschätzt
        self.agree = False
        win.start()
        self.assertEqual((len(self.questions), win.winfo_exists(), self.log), (1, 1, []))
        self.assertIn("Noch kein Entwurf ist eingeschätzt", self.questions[0])
        self.triage_answer = "\n".join(f"E{n} | klein | nur lokal | x | -" for n in range(1, 5))
        self.ask(win, "ollama")
        win.looked = False                                                                    # frisch eingeschätzt, noch nichts angesehen
        self.assertEqual(win.next_step(), 2)
        win.tree.selection_set(self.ids[1])
        app.update()
        self.assertEqual(win.next_step(), 3)
        self.assertIn("4 Entwürfe jetzt analysieren", win.btn_start.cget("text"))
        win.toggle(self.ids)
        app.update()
        self.assertEqual((win.ways(), win.next_step()), ({}, 2))

    def test_own_choice_is_kept_and_saved(self):
        win = self.open()
        self.assertEqual(win.ways(), {})
        win.tree.selection_set(self.ids[:2])
        win.set_way(CLAUDE)
        self.assertEqual(win.ways(), dict.fromkeys(self.ids[:2], CLAUDE))
        win.toggle([self.ids[0]])
        self.assertEqual(win.ways(), {self.ids[1]: CLAUDE})
        win.toggle([self.ids[2]])                                                             # ohne Einschätzung: der billigste Weg
        self.assertEqual(win.ways()[self.ids[2]], LOCAL)
        self.assertEqual((self.saved(0)["triage"], self.saved(2)["triage"]), ({"way": CLAUDE}, {"way": LOCAL}))
        self.assertIn("Fehler 0", self.saved(0)["desc"])

    def test_ctrl_a_right_after_opening(self):
        w = self.open()
        self.assertTrue(w.bind("<Control-a>"))
        w.tree.table.mark_all()
        self.assertEqual(set(w.tree.selection()), set(self.ids))

    def test_the_same_only_with_the_same_key(self):
        app, ids = self.app, []
        for text in ("Eingehende Übertragung\nSTH_policy.999 ohne Bild", "Eingehende Übertragung\nsth_start.1001 ohne Bild", "Etwas anderes\nsth_start.1001 ohne Bild"):
            app.new_case()
            app.txt_desc.insert("1.0", text)
            app.save_case()
            ids.append(app.case_id())
        cases.write_fields(app.CASES / f"{ids[0]}.json", triage={"size": "klein", "way": LOCAL, "same": [ids[1]]})       # was die KI früher meinte
        app.refresh_cases()
        w = self.open(ids)
        why = [w.tree.set(i, "why") for i in ids]
        self.assertEqual(why[0], "")
        self.assertIn("vermutlich dasselbe wie: Etwas anderes", why[1])
        self.assertIn("Eingehende Übertragung · sth_start.1001", why[2])
        want = ["Eingehende Übertragung · STH_policy.999", "Eingehende Übertragung · sth_start.1001", "Etwas anderes"]
        self.assertEqual([w.tree.set(i, "title") for i in ids], want)
        page = app.cases_page
        self.assertEqual([page.tree.set(i, "title").split("   ")[0] for i in ids], want)
        self.assertTrue(any("· STH_policy.999" in v for v in app.cmb_cases.cget("values")))
        self.assertEqual(self.app.known.read(app.CASES / f"{ids[0]}.json").title, "Eingehende Übertragung")
        self.assertNotIn("GLEICH", triage.prompt([]))

    def test_sorting_by_the_tick(self):
        win = self.open()
        win.toggle([self.ids[2]])
        win.toggle([self.ids[1]])
        first = lambda: [self.ids.index(i) for i in win.tree.get_children()]
        win.tree.table.click("on")
        self.assertEqual(first(), [1, 2, 0, 3])
        win.toggle([self.ids[1]])
        self.app.update()
        self.assertEqual(first(), [1, 2, 0, 3])                                               # beim Abwählen springt nichts weg
        win.tree.table.click("on")
        self.assertEqual(first(), [0, 1, 3, 2])

    def test_complex_topics_only_with_claude(self):
        cases.write_fields(self.app.CASES / f"{self.ids[0]}.json", complex=True)
        self.app.refresh_cases()
        win = self.open()
        self.triage_answer = "\n".join(f"E{n} | klein | nur lokal | x | -" for n in range(1, 5))
        self.ask(win, "ollama")
        self.assertEqual(win.ways()[self.ids[0]], CLAUDE)
        win.tree.selection_set(self.ids[0])
        win.set_way(LOCAL)
        self.assertEqual(win.ways()[self.ids[0]], CLAUDE)

    def test_open_draft_keeps_its_text(self):
        app = self.app
        app.open_case_file(app.CASES / f"{self.ids[1]}.json")
        app.txt_desc.insert("end", " und noch etwas")
        win = self.open()
        self.triage_answer = "\n".join(f"E{n} | klein | nur lokal | x | -" for n in range(1, 5))
        self.ask(win, "ollama")
        app.txt_desc.insert("end", " und mehr")
        app.save_case()
        self.assertEqual(self.saved(1)["triage"]["size"], "klein")
        self.assertTrue(self.saved(1)["desc"].endswith("und noch etwas und mehr"))
        app.new_case()
        self.assertEqual(app.case_data()["triage"], {})                                       # der nächste Fall erbt nichts

    def test_claude_only_after_yes_and_used_up_keeps_what_is_there(self):
        app = self.app
        app.cfg[costs.OPTION] = True
        win = self.open()
        rows = triage.ais.table()
        self.patch(triage.ais, "table", lambda: rows | {"claude": dataclasses.replace(rows["claude"], many=2)})
        asked = []
        with mock.patch.object(costs, "allowed", lambda a, text: asked.append(text) or False):
            win.ask("claude")
        self.assertEqual((self.log, app._busy), ([], False))
        self.assertIn("höchstens 2 Anfragen", asked[0])
        self.triage_answer = ["E1 | klein | nur lokal | x | -\nE2 | klein | nur lokal | x | -", costs.UsedUp("leer")]
        self.patch(app, "_on_used_up", lambda msg: app._set_busy(False))
        with mock.patch.object(costs, "allowed", lambda a, text: True):
            self.ask(win, "claude")
        self.assertEqual(sum(bool(self.saved(i).get("triage")) for i in range(4)), 2)

    def test_no_tools_for_claude(self):
        app, seen = self.app, []

        class Proc:
            returncode = 0

            def __init__(self, args, **k):
                seen.append(args)

            def communicate(self, *a, **k):
                return json.dumps({"result": "ok"}), ""
        app._usage = dict.fromkeys(("in", "out", "cached", "turns"), 0)
        app._hard, real = False, gui.App._run_claude
        with mock.patch.object(gui.subprocess, "Popen", Proc), mock.patch.object(gui.guard, "_told", lambda cmd: ""):
            for apart in (True, False):
                app._apart = apart
                real(app, "x", Path(self.mods["beta"]), None)
        self.assertNotIn("--allowedTools", seen[0])
        self.assertIn("Read,Grep,Glob", seen[0][seen[0].index("--disallowedTools") + 1])
        self.assertEqual(seen[1][seen[1].index("--allowedTools") + 1], "Read,Grep,Glob")

    def test_deleted_meanwhile(self):
        win = self.open()
        (self.app.CASES / f"{self.ids[0]}.json").unlink()
        win.fresh()
        self.assertNotIn(self.ids[0], win.todo)
        self.assertFalse(triage.store(self.app, self.ids[0], {"size": "klein"}))
        self.assertFalse((self.app.CASES / f"{self.ids[0]}.json").exists())


if __name__ == "__main__":
    unittest.main()

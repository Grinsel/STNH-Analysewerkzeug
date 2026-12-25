"""Viele Entwürfe vorsortieren (triage.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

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
        self.assertEqual((got["b"]["same"], got["c"]["same"], got["a"]["same"]), (["c"], ["b"], []))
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
            self.assertEqual(cases.triage_of(bad), {"size": "", "way": "", "why": "", "same": ()})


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
            return "URTEIL: BESTÄTIGT"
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
        app.cfg["review_rounds_claude"] = 1
        win = self.open()
        self.triage_answer = self.FOUR
        self.ask(win, "ollama")
        self.assertEqual(self.log, [("lokal", "vorsortieren")])                              # alle vier in einer Anfrage
        a, b, c, d = range(4)                                                                 # älteste zuerst
        self.assertEqual([self.saved(x)["triage"].get("way", "") for x in (a, b, c, d)], [LOCAL, CHECKED, CLAUDE, ""])
        self.assertEqual(self.saved(c)["triage"]["same"], [self.ids[a]])
        self.assertEqual([win.on[self.ids[x]] for x in (a, b, c, d)], [True, True, True, False])
        self.assertIn("höchstens 2 Anfragen an Claude", win.var_sum.get())
        self.assertEqual((app.case_id(create=False), app.has_content()), ("", False))         # es entsteht kein leerer Fall
        page = app.cases_page
        self.assertEqual(page.tree.set(self.ids[b], "plan"), "mittel · lokal, Claude prüft")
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
        self.assertEqual(sorted(self.log, key=str), sorted([("lokal", a), ("lokal", "prüfen"), ("lokal", b), ("claude", "prüfen"), ("claude", c)], key=str))
        self.assertEqual([self.saved(x)["result"] for x in (a, b, c, d)], ["belegt", "belegt", "Claude", ""])
        self.assertEqual(self.saved(a)["triage"]["size"], "klein")                            # die Analyse lässt die Einschätzung stehen

    def test_stop_and_go_on_without_asking_the_ai_again(self):
        app = self.app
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
        self.patch(triage, "MANY", {"ollama": 8, "claude": 2})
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
        with mock.patch.object(gui.subprocess, "Popen", Proc):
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

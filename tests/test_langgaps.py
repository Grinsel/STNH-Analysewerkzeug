"""Sprachübersicht, Datei mit den Lücken und ihre Übersetzung (langgaps.py). Start: python -m unittest discover tests"""
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bugsearch  # noqa: E402
import chain  # noqa: E402
import gui  # noqa: E402
import langgaps as lg  # noqa: E402
import precheck  # noqa: E402
import scanner  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_precheck import loc, write  # noqa: E402

TEXTS = {"STH_x.1.title": "The first long title", "STH_x.1.desc": r"Some §Ytext§! for [Root.GetName]\nand more", "STH_x.1.a": "Take this option now", "STH_x.1.b": "Take that other option", "STH_x.1.name": "Risa",
         "STH_x.1.old": "Nobody uses this one", "STH_x.10.title": "Another event entirely"}


def world(base: Path) -> tuple[Path, Path]:
    mod, game = base / "m", base / "g"
    write(mod, "events/x.txt", "country_event = {\n\tid = STH_x.1\n\ttitle = STH_x.1.title\n\tdesc = STH_x.1.desc\n\toption = { name = STH_x.1.a }\n\toption = { name = STH_x.1.B }\n\toption = { name = STH_x.1.name }\n\t# STH_x.1.old\n}")
    write(mod, "common/a.txt", "foo_bar_x = { a = 1 }")
    loc(mod, "x", "english", **TEXTS)
    loc(mod, "x", "german", **{k: f"Deutsch {n}" for n, k in enumerate(TEXTS)})
    loc(mod, "x", "french", **{k: TEXTS[k] for k in ("STH_x.1.title", "STH_x.1.desc", "STH_x.1.name")})
    loc(mod, "other_file", "french", **{"sth_x.1.a": "Option française"})
    (mod / "localisation" / "polish").mkdir()
    loc(game, "g", "polish", **{"STH_x.1.b": "Polska"})
    return mod, game


class Counting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        mod, game = world(Path(cls.tmp.name))
        cls.index = scanner.build_loc_index(mod, game)
        cls.s = bugsearch.ModSearch(mod, cls.index, game)
        chain._index(cls.s)
        cls.g = lg.collect(cls.s, cls.index, precheck.Languages(mod, game), "STH_x.1 ist nicht übersetzt", precheck.Asked())

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_language(self):
        g = self.g
        self.assertEqual((len(g.texts), g.used), (6, {"STH_x.1.title", "STH_x.1.desc", "STH_x.1.a", "STH_x.1.b", "STH_x.1.name"}))      # der Kommentar zählt nicht, STH_x.10 gehört nicht dazu
        self.assertEqual(g.open["german"], {})
        self.assertEqual(g.open["french"], {"STH_x.1.title": lg.ENGLISH, "STH_x.1.desc": lg.ENGLISH, "STH_x.1.b": lg.MISSING, "STH_x.1.old": lg.MISSING})       # „Risa“ darf gleich heißen
        self.assertEqual((g.count("polish"), "STH_x.1.b" in g.open["polish"]), (5, False))
        self.assertEqual(g.count("french", only_used=True), 3)

    def test_table_and_finding(self):
        table = lg.overview(self.g)
        self.assertIn("6 Texte zu STH_x.1, 5 davon nennt das Skript", table)
        self.assertIn("| french | 2 | 2 | 2 |", table)
        self.assertIn("noch englisch oder fehlen: Französisch 4, Polnisch 5. Vollständig: Deutsch.", lg.finding(self.g))
        self.assertEqual(lg.overview(lg.Gaps("x", {"a": "b"}, set(), {"french": {"a": lg.MISSING}})), "")                 # wenige stehen schon einzeln da

    def test_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "neu" / "x.txt"
            self.assertEqual(lg.write(f, self.g, ["german", "french"], True, "7e5", {"french": {"STH_x.1.b": "Prenez"}}, "m"), 3)
            text = f.read_text(encoding="utf-8-sig")
        self.assertNotIn("l_german", text)
        self.assertIn('l_french:\n # still English: "The first long title"\n STH_x.1.title:0 ""\n', text)
        self.assertIn(' # missing: "Take that other option"\n STH_x.1.b:0 "Prenez"', text)
        self.assertIn('MACHINE TRANSLATION, NOT REVIEWED: made with a local AI ("m")', text)
        self.assertNotIn("STH_x.1.old", text)

    def test_only_faithful_translations(self):
        desc, title = TEXTS["STH_x.1.desc"], TEXTS["STH_x.1.title"]
        self.assertEqual(lg.read("Voici :\n1. Du §Ytexte§! pour [Root.GetName]\\net plus\n2) „Le premier titre“", [desc, title]), {desc: r"Du §Ytexte§! pour [Root.GetName]\net plus", title: "Le premier titre"})
        for bad in (r"Du texte pour [Root.GetName]\n", r"Du §Ytexte§! pour [Root.Name]\n", "Du §Ytexte§! pour [Root.GetName] sans", desc, 'Du "§Ytexte§! pour [Root.GetName]\\n', ""):
            self.assertEqual(lg.read(f"1. {bad}", [desc]), {}, bad)
        self.assertEqual(lg.read("9. x\n0. y", [title]), {})

    def test_small_portions_retry_and_nothing_lost(self):
        asked, saved = [], []

        def ask(p):
            asked.append(p)
            if "French" not in p:
                raise RuntimeError("weg")
            return "\n".join(f"{n}. Übersetzt {n}" for n in range(1, 9))
        g = lg.Gaps("x", {f"k{n}": f"Text number {n % 9} is here" + (" §Rred§!" if n == 3 else "") for n in range(18)}, set(), {})
        g.open = {"french": dict.fromkeys(g.texts, lg.MISSING), "polish": dict.fromkeys(g.texts, lg.MISSING)}
        with self.assertRaises(RuntimeError):
            lg.translate(ask, g, ["french", "polish"], False, lambda done, n, total: saved.append((sum(map(len, done.values())), n, total)))
        self.assertEqual(saved[-1], (17, 18, 36))            # die Zeile mit der Farbe bleibt leer
        self.assertEqual(len(asked), 2 + 1 + 1)              # zwei Portionen, einmal einzeln nachgefragt, dann Polnisch
        self.assertTrue(all(len(p) <= lg.BATCH for p in lg.parcels(["a"] * 30)))
        self.assertEqual([len(p) for p in lg.parcels(["a" * 1700, "b" * 1700, "c"])], [1, 2])


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        mod, game = world(Path(self.app.CASES).parent)
        self.app.var_mod.set(str(mod))
        self.app.var_game.set(str(game))
        self.app.index = self.app.search = None

    def wait(self, until):
        end = time.time() + 30

        def poll():
            self.app.after(10, poll) if not until() and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(until())

    def test_button_window_file_and_translation(self):
        app = self.app
        app._engines, app._abilities = (["m"], False), {}
        app.cmb_model.set("m")
        app.txt_desc.insert("1.0", "STH_x.1: Texte sind nicht übersetzt")
        app._show_step()
        self.assertEqual(app.btn_gaps.winfo_manager(), "")
        app.start_bug_search()
        self.wait(lambda: not app._busy)
        app._show_step()
        self.assertEqual(app.btn_gaps.winfo_manager(), "place")
        self.assertIn(lg.HEAD, app._bug_ctx_text)
        self.assertTrue(any("Französisch 4" in f for f in app._bug_facts))
        w = lg.Window(app)
        self.wait(lambda: w.gaps.texts)
        self.assertEqual((w.on, w.total()), ({"french": True, "german": False, "polish": True}, 9))
        w.toggle(["polish"])
        w.var_used.set(True)
        w.show()
        self.assertIn(" 3 Lücken", w.btn_ai.cget("text"))
        w.save()
        r, case = app.report_page, app.case_id()
        self.assertTrue(r.files[0].read_text(encoding="utf-8-sig").count(':0 ""') == 3)

        def ollama(p, *a):
            time.sleep(.05)
            return "1. Premier titre\n2. rien\n3. Prenez cette option"
        with mock.patch.object(app, "_run_ollama", ollama), mock.patch.object(gui, "stellaris_running", lambda: False), mock.patch.object(app, "_run_claude", side_effect=AssertionError):
            w.ask()
            app.new_case()                                   # inzwischen ist ein anderer Fall offen
            app.txt_desc.insert("1.0", "anderer Fall")
            self.wait(lambda: not app._busy)
            app.update()
        self.assertEqual((r.files, app.txt_desc.get("1.0", "end").strip()), ([], "anderer Fall"))
        app.open_case_file(app.CASES / f"{case}.json")
        self.assertEqual(len(r.files), 1)                    # die übersetzte ersetzt die erste
        text = r.files[0].read_text(encoding="utf-8-sig")
        self.assertIn('STH_x.1.title:0 "Premier titre"', text)
        self.assertIn('STH_x.1.desc:0 ""', text)
        self.assertIn("NOT REVIEWED", text)
        self.assertIn("2 Lücken übersetzt, 1 sind leer", w.var_info.get())

    def test_mechanics_need_no_languages(self):
        app = self.app
        app.txt_desc.insert("1.0", "STH_x.1 startet nie")
        app.start_bug_search()
        self.wait(lambda: not app._busy)
        self.assertNotIn(lg.HEAD, app._bug_ctx_text)


if __name__ == "__main__":
    unittest.main()

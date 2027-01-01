"""Übersicht nach dem Spielen (aftergame.py). Start: python -m unittest discover tests"""
import json
import os
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import aftergame as ag  # noqa: E402
import errorhelp  # noqa: E402
import errorlog as el  # noqa: E402
from appcase import AppCase  # noqa: E402

LOG = "[10:00:01][trigger.cpp:10]: Unknown trigger foo_bar in common/a.txt line: 3\n[10:00:02][trigger.cpp:10]: Unknown trigger foo_bar in common/a.txt line: 3\n"
MORE = LOG + "[10:00:03][effect.cpp:9]: Broken effect new_thing in events/b.txt line: 7\n"


def put(f: Path, text: str, at: float) -> Path:
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")
    os.utime(f, (at, at))
    return f


class Collect(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base, self.now = Path(tmp.name), time.time()
        self.start = self.now - 3600
        self.log, self.saves = self.base / "logs", self.base / "saves"
        self.saves.mkdir()
        self.stands = el.Stands(self.base / "staende")

    def collect(self):
        return ag.collect(self.start, self.now + 5, self.log, self.saves, self.stands, el.LogVersions(self.base, "v2"), [self.base / "shots"])

    def test_only_what_the_game_left_behind(self):
        put(self.log / "backup" / "error_1.log", LOG, self.start - 999)
        put(self.log / "error.log", MORE, self.now)
        for name, at in (("alt.png", self.start - 5), ("neu.png", self.now - 5), ("text.txt", self.now)):
            put(self.base / "shots" / name, "x", at)
        left = self.collect()
        self.assertEqual(([e.source for e in left.errors], left.first, [p.name for p in left.shots], left.save), (["effect.cpp:9"], False, ["neu.png"], None))
        self.assertEqual(self.collect().errors, [])                             # beim nächsten Mal nicht mehr neu

    def test_first_log_claims_nothing(self):
        put(self.log / "error.log", LOG, self.now)
        left = self.collect()
        self.assertEqual((left.errors, left.first, left.empty), ([], True, True))

    def test_old_log_and_save_do_not_count(self):
        put(self.log / "error.log", LOG, self.start - 50)
        put(self.saves / "a" / "x.sav", "x", self.start - 50)
        left = self.collect()
        self.assertEqual((left.log, left.save, left.empty), (None, None, True))
        self.assertTrue(ag.collect(self.start, self.now, self.base / "fehlt", self.saves, self.stands, el.LogVersions(self.base, ""), []).empty)


class Causes(unittest.TestCase):
    SHIPS = ("saber", "sovereign", "steamrunner", "akira", "nova", "galaxy", "nebula", "defiant", "intrepid", "excelsior")

    def entries(self, *more):
        return [el.Entry("namelist.cpp:834", f"Name list [LITHOID2] does not have any names for ship size [{x}]!") for x in self.SHIPS] + list(more)

    def test_one_line_and_every_value(self):
        c, = ag.causes(self.entries())
        self.assertEqual((c.text, c.values), ("Name list [LITHOID2] does not have any names for ship size […]!", list(self.SHIPS)))
        d = ag.draft(ag.Left(0, 60), self.entries(), "", "beta", "aaaa1111", "")
        self.assertTrue(all(x in d["desc"] for x in self.SHIPS))                            # nichts abgeschnitten
        self.assertNotIn("saber", d["title"])
        self.assertIn("LITHOID2", d["title"])

    def test_other_places_and_other_words_stay_apart(self):
        other = el.Entry("namelist.cpp:900", self.entries()[0].text), el.Entry("x.cpp:1", "Unknown trigger foo in common/a.txt line: 3")
        self.assertEqual([len(c.entries) for c in ag.causes(self.entries(*other))], [10, 1, 1])
        two = [el.Entry("a", x) for x in ("one two three", "one TWO three", "ONE two three")]     # das dritte wechselt an anderer Stelle
        self.assertEqual([len(c.entries) for c in ag.causes(two)], [2, 1])
        self.assertEqual(len(ag.causes([el.Entry("a", "kurz x"), el.Entry("a", "kurz y")])), 2)

    def test_the_version_that_was_played(self):
        """Fork holt eine neue Beta, während das Spiel läuft."""
        with tempfile.TemporaryDirectory() as d:
            log = put(Path(d) / "error.log", "x", 5000)
            with mock.patch.object(el.vs, "reflog", lambda m: [(1000, "alt"), (4000, "neu")]), mock.patch.object(el.vs, "subject_of", lambda m, s: s):
                self.assertEqual(el.LogVersions(Path(d), "", began=3000).of(log), "alt")
                self.assertEqual(el.LogVersions(Path(d), "").of(log), "neu")


class InTheTool(AppCase):
    def test_one_case_or_one_for_each_cause(self):
        app, left = self.app, self.left()
        left.errors = [el.Entry("n.cpp:1", f"No name for ship size [{x}] here") for x in ("a", "b", "c")] + [el.Entry("x.cpp:2", "Something else is broken"), el.Entry("y.cpp:3", "And this as well")]
        w = ag.Window(app, left)
        w.tree.selection_set(("0", "1", "2"))
        app.update()
        self.assertEqual((w.var_each.get(), w.btn.cget("text")), (False, "→ 1 Entwurf anlegen"))      # dasselbe Muster
        w.tree.selection_set(tuple("01234"))
        app.update()
        self.assertEqual((w.var_each.get(), w.btn.cget("text")), (True, "→ 3 Entwürfe anlegen"))
        w.btn.invoke()
        self.wait(lambda: "3 Entwürfe angelegt" in app.var_info.get() and len([1 for f in app.CASES.glob("*.json") if json.loads(f.read_text(encoding="utf-8")).get("bugreport", {}).get("saves")]) == 3)
        got = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(app.CASES.glob("*.json"))]
        self.assertEqual(sorted(len(x["log_ids"]) for x in got if x.get("log_ids")), [1, 1, 3])
        self.assertEqual(sum(len(x.get("images") or []) for x in got), 1)                     # Bilder nur einmal

    def test_own_choice_stays(self):
        app, left = self.app, self.left()
        w = ag.Window(app, left)
        w.var_each.set(False)
        w.choose()
        w.tree.selection_set(w.tree.get_children())
        app.update()
        self.assertEqual(w.btn.cget("text"), "→ 1 Entwurf anlegen")
        w.destroy()

    def test_the_version_is_read_when_the_game_starts(self):
        app, watch = self.app, ag.Watch(self.app, lambda: True)
        gui_file = Path(app.cfg["mod_root"]) / "interface" / "frontend.gui"
        app.version = "Beta (1a1a2984)"                                                       # noch vom Start des Werkzeugs
        put(gui_file, 'name = "stnh_version"\ntext = "Beta (b834c4ad)"', time.time() - 99)
        watch.start = time.time()
        self.assertEqual(watch.loaded(), "b834c4ad")

    def left(self):
        now = time.time()
        log = put(Path(self.app.cfg["log_dir"]) / "error.log", MORE, now)
        save = self.app.save_root / "u" / "autosave.sav"
        save.parent.mkdir(parents=True)
        with zipfile.ZipFile(save, "w") as z:
            z.writestr("meta", 'version="Test v4.0"\nname="Undine-Reich"\ndate="2250.03.01"\n')
            z.writestr("gamestate", "x")
        shot = put(self.app.CASES.parent / "bild.png", "x", now)
        return ag.Left(now - 4000, now, [e for g in el.read(log) for e in g.entries], False, log, "aaaa1111", save, ag.rp.read_save(save), [shot])

    def wait(self, done):
        end = time.time() + 10

        def poll():
            self.app.quit() if done() or time.time() > end else self.app.after(20, poll)
        self.app.after(20, poll)
        self.app.mainloop()
        self.assertTrue(done())

    def test_one_click_makes_a_draft_and_leaves_the_open_case_alone(self):
        app = self.app
        app.txt_desc.insert("1.0", "offener Fall")
        w = ag.Window(app, self.left())
        self.assertIn("1 h 7 min", w.winfo_children()[0].winfo_children()[0].cget("text"))
        w.btn.invoke()
        self.wait(lambda: "Entwurf angelegt" in app.var_info.get())
        found = [json.loads(f.read_text(encoding="utf-8")) for f in app.CASES.glob("*.json")]
        d, = (x for x in found if x["desc"] != "offener Fall")                                # den sichert ein langsamer Rechner inzwischen auch
        self.assertIn("Broken effect new_thing", d["desc"])
        self.assertEqual((d["status"], len(d["log_ids"]), len(d["images"]), len(d["bugreport"]["saves"]), d["bugreport"]["vars"]["empire"]), ("Entwurf", 2, 1, 1, "Undine-Reich"))
        self.assertEqual((app.txt_desc.get("1.0", "end").strip(), app.images, app.report_page.saves), ("offener Fall", [], []))

    def test_known_messages_are_explained(self):
        app, left = self.app, self.left()
        log = put(app.CASES.parent / "e.log", "".join(f"[10:00:0{n}][x.cpp:{n}]: {t}\n" for n, t in enumerate((
            "Fleet A is in interstellar space without MIA; sending MIA return home", "Repaired savegame, cleared 8 invalid deposits!", "Failed to find entity \"x_entity\" for planet y", "Etwas ganz Neues"))), time.time())
        left.errors = sorted((e for g in el.read(log) for e in g.entries), key=lambda e: e.source)
        w = ag.Window(app, left)
        self.assertEqual([w.tree.set(i, "worth") for i in w.tree.get_children()], [errorhelp.NO, errorhelp.MAYBE, errorhelp.YES, ""])
        self.assertEqual(w.tree.selection(), ("1", "2", "3"))                                 # was sich nicht lohnt, ist nicht vorgewählt
        for row, want in (("1", "Lagerstätten aus dem Spielstand entfernt"), ("3", "kennt das Werkzeug nicht")):
            w.tree.focus(row)
            w.explain()
            self.assertIn(want, w.lbl_told.cget("text"))
        d = ag.draft(left, left.errors, "", "beta", "", "")
        self.assertEqual(d["desc"].count("Bedeutung:"), 3)
        w.destroy()

    def test_what_is_unticked_stays_out(self):
        w = ag.Window(self.app, self.left())
        w.var_save.set(False)
        w.var_shots[0][0].set(False)
        w.tree.selection_set(())
        w.btn.invoke()
        self.assertEqual((list(self.app.CASES.glob("*.json")), w.winfo_exists()), ([], 1))
        w.destroy()

    def test_watch_sees_start_and_end_once(self):
        on, got = [False], []
        watch = ag.Watch(self.app, lambda: on[0])
        with mock.patch.object(watch, "gather", lambda s, e: got.append((s, e))), mock.patch.object(self.app, "after", lambda ms, fn=None: fn()):
            for state in (False, True, True, False, False):
                on[0] = state
                watch.look()
        self.assertEqual(len(got), 1)
        self.assertLess(got[0][0], got[0][1])

    def test_switched_off(self):
        self.app.cfg[ag.OPTION] = False
        self.app.cfg["keep_logs"] = False                                        # beides aus: Dann fragt es Windows gar nicht erst
        asked = []
        ag.Watch(self.app, lambda: asked.append(1)).look()
        self.assertEqual(asked, [])

    def test_already_running_when_the_tool_starts(self):
        now, watch = time.time(), ag.Watch(self.app, lambda: True)
        put(Path(self.app.cfg["log_dir"]) / "system.log", "x", now - 5000)
        self.assertAlmostEqual(watch.began(now), now - 5060, delta=2)
        put(Path(self.app.cfg["log_dir"]) / "system.log", "x", now - 90000)     # von gestern
        self.assertGreater(watch.began(now), now - 60)

    def test_list_of_programs(self):
        self.assertFalse(ag.winhelp.running("gibt_es_nicht.exe"))
        if sys.platform == "win32":
            self.assertTrue(ag.winhelp.running(Path(getattr(sys, "_base_executable", sys.executable)).name))


if __name__ == "__main__":
    unittest.main()

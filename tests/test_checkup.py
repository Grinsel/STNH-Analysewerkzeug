"""„Läuft alles?“ (checkup.py). Kein Test fragt eine echte KI. Start: python -m unittest discover tests"""
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import checkup as c  # noqa: E402
import lang  # noqa: E402
from appcase import AppCase  # noqa: E402


class Rows(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.cases = self.base / "faelle"
        (self.cases / "_archiv").mkdir(parents=True)
        for name in ("mod/localisation", "game/common", "logs", "saves"):
            (self.base / name).mkdir(parents=True)
        for target, name, value in ((c.vs, "find_git", lambda: "C:/git.exe"), (c.vs, "recent_versions", lambda *a: [("aaaa1111", "2026-12-27 10:00")]), (c.locate, "edition", lambda p: c.locate.BETA),
                                    (c, "tags", lambda url: (["eins:7b", "auge:latest"], 12)), (c, "installed", lambda: True)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.cfg = {"mod_root": str(self.base / "mod"), "game_root": str(self.base / "game"), "log_dir": str(self.base / "logs"), "save_root": str(self.base / "saves"),
                    "ollama_url": "http://localhost:11434", "vision_model": "auge", "vision_url": ""}

    def rows(self, **kw) -> dict:
        s = c.Setup(**{"cfg": self.cfg, "model": "eins:7b", "app_dir": self.base, "cases": self.cases, "beta": "aaaa1111", "claude": True, "books": ["de-DE"]} | kw)
        found = list(c.rows(s))
        for r in found:
            self.assertEqual(r.mark == c.BAD, bool(r.todo), r)                  # zu jedem ✗ ein Satz, und nur dazu
        return {r.name: r for r in found}

    def test_all_is_well(self):
        got = self.rows()
        self.assertEqual({r.mark for r in got.values()} - {c.GOOD}, set(), got)
        self.assertEqual(len(got), 13)
        self.assertEqual([self.rows(cloud=[("Gemini", x)])["Gemini"].mark for x in (True, False)], [c.GOOD, c.NONE])
        self.assertIn("2026-12-27", got["Stand der Mod"].value)
        self.assertIn("2 Modelle", got["Ollama"].value)

    def test_what_is_not_set_up_is_no_fault(self):
        with mock.patch.object(c, "tags", lambda url: (None, 4000)), mock.patch.object(c, "installed", lambda: False), mock.patch.object(c.vs, "find_git", lambda: None), \
                mock.patch.object(c.locate, "edition", lambda p: c.locate.PUBLIC):
            got = self.rows(claude=False, books=[])
        self.assertEqual({n for n, r in got.items() if r.mark == c.NONE}, {"Ollama", "Bildmodell", "Git", "Claude Code", "Wörterbücher"})
        self.assertFalse([r for r in got.values() if r.mark == c.BAD])

    def test_the_history_counts_not_the_program(self):
        with mock.patch.object(c.vs, "find_git", lambda: None):
            self.assertEqual(self.rows()["Git"].mark, c.NONE)                   # der Verlauf ist auch so lesbar
            with mock.patch.object(c.vs, "recent_versions", lambda *a: []):
                self.assertEqual(self.rows()["Git"].mark, c.BAD)

    def test_faults_are_found(self):
        (self.cases / "a.json").write_text("{}", encoding="utf-8")
        (self.cases / "_archiv" / "b.json").write_text("{halb", encoding="utf-8")
        self.cfg["log_dir"] = str(self.base / "weg")
        with mock.patch.object(c.shutil, "disk_usage", return_value=mock.Mock(free=1024 ** 3)), mock.patch.object(c.vs, "find_git", lambda: None), \
                mock.patch.object(c.vs, "recent_versions", lambda *a: []):
            got = self.rows(model="zwei:7b", beta="")
        bad = {n for n, r in got.items() if r.mark == c.BAD}
        self.assertEqual(bad, {"Logs (error.log, game.log)", "Git", "Stand der Mod", "Gewähltes Modell", "Freier Platz", "Fälle"})
        self.assertIn("1 von 2 nicht lesbar: b.json", got["Fälle"].value)
        with mock.patch.object(c, "tags", lambda url: (None, 4000)):
            self.assertEqual(self.rows()["Ollama"].mark, c.BAD)                 # installiert, aber aus

    def test_one_broken_part_does_not_stop_the_others(self):
        def broken(s):
            raise RuntimeError("x")
            yield
        with mock.patch.object(c, "PARTS", [broken, c.rest]):
            got = self.rows()
        self.assertEqual((got["Prüfung"].value, "Fälle" in got), ("RuntimeError: x", True))

    def test_text_has_no_user_name(self):
        with mock.patch.object(c.cs, "me", lambda: "Erika"), mock.patch.object(c.cs, "computer", lambda: "PC"):
            text = c.report([c.Row(c.GOOD, "Git", "C:\\Users\\Erika\\git.exe"), c.Row(c.BAD, "Stellaris", "D:\\Erika\\Spiele", "x")], "1")
        self.assertNotIn("Erika", text)

    def test_every_language_has_every_sentence(self):
        import inspect
        import re
        table = c.json.loads(lang.TABLE_FILE.read_text(encoding="utf-8"))
        said = re.findall(r'"([^"\n]{4,})"', "".join(inspect.getsource(f) for f in c.PARTS))
        self.assertEqual([x for x in said if re.search(r"[a-zäöü,] [a-zäöüA-Z]", x) and "{" not in x and x not in table and x != "Claude Code"], [])


class InTheTool(AppCase):
    def test_window_fills_and_can_be_copied(self):
        app = self.app
        with mock.patch.object(c, "tags", lambda url: (None, 1)):
            win = app.show_checkup()
            end = time.monotonic() + 30
            while str(win.btn.cget("state")) == "disabled" and time.monotonic() < end:
                app.update()
                time.sleep(.02)
        self.assertIs(app.show_checkup(), win)
        self.assertGreater(len(win.found), 8)
        text = win.txt.get("1.0", "end")
        self.assertIn("aaaa1111", text)
        self.assertTrue(win.txt.tag_ranges(c.GOOD) and win.txt.tag_ranges(c.BAD))      # die Ordner der Tests gibt es nicht alle
        with mock.patch.object(app, "clipboard_append") as copied:
            win.btn_copy.invoke()
        self.assertIn("Freier Platz", copied.call_args.args[0])
        n = len(app.texts)
        win.destroy()
        self.assertEqual(len(app.texts), n - 1)


if __name__ == "__main__":
    unittest.main()

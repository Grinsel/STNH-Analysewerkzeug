"""Der Umzug zu Version 2 (movedwin.py): Sicherung und „Was ist jetzt wo?“. Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import backups  # noqa: E402
import finder  # noqa: E402
import lang  # noqa: E402
import movedwin  # noqa: E402
import role  # noqa: E402
from appcase import AppCase  # noqa: E402


class Keep(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)
        for n in ("faelle/a.json", "faelle/tief/b.json", "testplan.json", "testplaene/x.json", "vorschlaege/v.json", "einstellungen.json", "gui.py", "debug/c.log"):
            f = self.dir / n
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps({"was": n}), encoding="utf-8")

    def files(self, d: Path) -> dict[str, bytes]:
        return {f.relative_to(d).as_posix(): f.read_bytes() for f in d.rglob("*") if f.is_file()}

    def test_everything_of_mine_once_and_nothing_changes(self):
        before = self.files(self.dir)
        to = movedwin.keep(self.dir, {})
        self.assertEqual(set(self.files(to)), {"faelle/a.json", "faelle/tief/b.json", "testplan.json", "testplaene/x.json", "vorschlaege/v.json", "einstellungen.json"})
        self.assertEqual({k: v for k, v in self.files(self.dir).items() if k in before}, before)
        self.assertEqual([b.path for b in backups.folders(self.dir)], [to])                 # lässt sich wie jede Sicherung aufräumen

    def test_not_for_new_ones_and_not_twice(self):
        for cfg in ({movedwin.TOLD: True}, {"choose_level": True}):
            self.assertIsNone(movedwin.keep(self.dir, cfg))
        (self.dir / "einstellungen.json").unlink()
        self.assertIsNone(movedwin.keep(self.dir, {}))

    def test_half_a_backup_does_not_stay(self):
        with mock.patch("shutil.copy2", side_effect=OSError("voll")):
            self.assertIsNone(movedwin.keep(self.dir, {}))
        self.assertEqual(backups.folders(self.dir), [])


class Shown(AppCase):
    def open(self, mode="experte", **more):
        self.app.set_mode(mode)
        self.app.cfg |= {movedwin.TOLD: False} | more
        return movedwin.started(self.app, None)

    def window(self):
        w = [w for w in self.app.winfo_children() if isinstance(w, movedwin.Window)][-1]
        self.addCleanup(lambda: w.winfo_exists() and w.destroy())
        return w

    def test_once(self):
        self.assertTrue(self.open())
        self.window().destroy()
        self.assertFalse(movedwin.started(self.app, None))

    def test_beginners_never_had_the_old_ones(self):
        self.assertFalse(self.open("anfaenger"))
        self.assertTrue(self.app.cfg[movedwin.TOLD])

    def test_every_button_leads_there(self):
        app = self.app
        for key in ("bug", "rep", "cases", "log", "loc", "audit", "test", "text", "news"):
            w = movedwin.Window(app)
            w.btns[key].invoke()
            self.assertFalse(w.winfo_exists())
            self.assertEqual(str(app.main.select()), app.areas.pages[key])

    def test_the_old_names_are_found_too(self):
        for old, key, _ in movedwin.OLD:
            self.assertIn(key, [r[0] for r in finder.find(self.app, old.partition(" ")[2])], old)

    def test_names_are_those_of_today(self):
        w = movedwin.Window(self.app)
        self.addCleanup(w.destroy)
        self.assertEqual([w.btns[k].cget("text") for k in ("bug", "rep", "cases", "midas")], ["Fall › Beschreiben", "Fall › Bericht", "Meldungen", "Mod prüfen › MIDAS"])
        self.app.set_role(role.DEV)
        d = movedwin.Window(self.app)
        self.addCleanup(d.destroy)
        self.assertEqual(d.btns["cases"].cget("text"), "Aufgaben › Meldungen")

    def test_advanced_sees_only_what_it_had(self):
        self.app.set_mode("fortgeschritten")
        w = movedwin.Window(self.app)
        self.addCleanup(w.destroy)
        self.assertEqual(set(w.btns), {"bug", "rep", "cases", "log", "news", "plan", "plays"})

    def test_in_every_language(self):
        for code in lang.LANGS:
            self.app.set_language(code)
            w = movedwin.Window(self.app)
            self.app.update()
            self.assertTrue(all(b.cget("text") for b in w.btns.values()))
            w.destroy()
        self.app.set_language("de")


if __name__ == "__main__":
    unittest.main()

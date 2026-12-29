"""Von selbst im Berichte-Repo nachsehen (autosync.py). Kein Test geht ins Internet. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import autosync as a  # noqa: E402
from appcase import AppCase  # noqa: E402


class When(unittest.TestCase):
    def test_every(self):
        for v, want in ((None, 30), (0, 0), (30, 30), (360, 360), (1, 5), (10 ** 9, 7 * 24 * 60), ("x", 30), (True, 30), (False, 30), (-3, 5)):
            self.assertEqual(a.every({} if v is None else {a.EVERY: v}), want, v)

    def test_due(self):
        self.assertFalse(a.due({}, 100, 100 + 29 * 60))
        self.assertTrue(a.due({}, 100, 100 + 30 * 60))
        self.assertFalse(a.due({a.EVERY: 0}, 0, 10 ** 9))


class InTheTool(AppCase):
    def clock(self):
        read = []
        c = a.Clock(self.app, lambda: read.append(1))
        c.app = self.app
        return c, read

    def test_at_the_start_and_told_once(self):
        app = self.app
        c, read = self.clock()
        c.first()
        self.assertEqual((len(read), app.var_info.get(), app.cfg["repo_told"]), (1, a.TOLD, True))
        app.var_info.set("")
        c.first()
        self.assertEqual((len(read), app.var_info.get(), self.dialogs), (2, "", []))
        app.cfg[a.START] = False
        c.first()
        self.assertEqual(len(read), 2)

    def test_later_but_not_while_something_runs(self):
        app = self.app
        c, read = self.clock()
        c.tick()
        self.assertEqual(read, [])                                              # noch nicht so weit
        for name, busy in (("_busy", True), ("batch", SimpleNamespace()), ("_beside", SimpleNamespace(why="x", case="", talk=False))):
            before = getattr(app, name)
            c.last = -10 ** 6
            setattr(app, name, busy)
            c.tick()
            setattr(app, name, before)
            self.assertEqual(read, [], name)
        c.tick()
        self.assertEqual(len(read), 1)                                          # danach nachgeholt
        c.tick()
        self.assertEqual(len(read), 1)
        app.cfg[a.EVERY], c.last = 0, -10 ** 6
        c.tick()
        self.assertEqual(len(read), 1)

    def test_the_setting(self):
        app = self.app
        app.show_settings()
        w = app._settings.every
        self.assertEqual((w.box.current(), bool(w.own.winfo_manager())), (0, False))
        for n, want in ((1, 360), (3, 0), (0, 30)):
            w.box.current(n)
            w.chosen()
            self.assertEqual((app.cfg[a.EVERY], bool(w.own.winfo_manager())), (want, False))
        w.box.current(2)
        w.chosen()
        self.assertTrue(w.own.winfo_manager())
        for typed, want in (("45", 45), ("abc", 45), ("1", 5)):
            w.var.set(typed)
            w.typed()
            self.assertEqual((app.cfg[a.EVERY], w.var.get()), (want, str(want)))
        app._settings.close()


if __name__ == "__main__":
    unittest.main()

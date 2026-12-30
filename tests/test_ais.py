"""Alle KIs an einer Stelle (ais.py). Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import ais  # noqa: E402
import cloud  # noqa: E402
import costs  # noqa: E402
import gui  # noqa: E402
from appcase import AppCase  # noqa: E402


class Table(unittest.TestCase):
    def test_each_is_exactly_one_kind(self):
        for a in ais.table().values():
            self.assertEqual(sum((ais.local(a.id), ais.deep(a.id), ais.online(a.id))), 1, a.id)
            self.assertEqual(a.id in costs.PAID, not ais.local(a.id), a.id)      # was nicht auf diesem PC läuft, kostet und wird gefragt
        for no in ("copy", "browser", "paste", ""):
            self.assertFalse(ais.local(no) or ais.deep(no) or ais.online(no), no)

    def test_names(self):
        for name, want in (("lokal", ais.LOCAL), ("automatisch", ais.LOCAL), ("Claude", ais.CLAUDE), ("Gemini", "gemini"), ("", ais.LOCAL)):
            self.assertEqual(ais.named(name), want)


class InTheTool(AppCase):
    def test_what_is_there(self):
        app = self.app
        for models, exe, key in ((["m"], None, False), ([], ["claude"], True)):
            app._engines = (models, False)
            with mock.patch.object(gui, "find_claude", lambda exe=exe: exe), mock.patch.object(cloud, "ready", lambda e, key=key: key):
                self.assertEqual([app.engine_ready(e) for e in ("ollama", "claude", "gemini", "x")], [bool(models), bool(exe), key, False])
        self.assertEqual([app.engine_name(e) for e in ("ollama", "claude", "gemini")], ["lokal", "Claude", "Gemini"])


if __name__ == "__main__":
    unittest.main()

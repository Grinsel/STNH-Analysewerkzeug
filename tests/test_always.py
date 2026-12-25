"""Was bei Textfehlern von selbst geprüft wird. Start: python -m unittest discover tests"""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bugsearch  # noqa: E402
import lang  # noqa: E402
from appcase import AppCase  # noqa: E402


class Always(AppCase):
    def shown(self):
        self.app.show_always()
        win, out = self.app._big["always"], []
        for w in self.app._widgets(win):
            if isinstance(w, ttk.Label):
                out.append(str(w.cget("text")))
        return out

    def test_the_window_shows_what_really_goes_to_the_ai(self):
        app, rules = self.app, bugsearch.always_checked()
        self.assertGreaterEqual(len(rules), 5)
        sent = " ".join(bugsearch.build_bug_prompt("Der Text im Fenster fehlt", "x", with_tools=False).split())
        for rule in rules:
            self.assertIn(rule, sent)
        self.assertTrue({"• " + r for r in rules} <= set(self.shown()))
        app.txt_desc.insert("1.0", "Der Text im Fenster fehlt")
        self.assertIn("Der offene Fall gilt als Textfehler.", self.shown())
        app._set_text(app.txt_desc, "Das Schiff fliegt nicht")
        self.assertTrue(any(x.startswith("Der offene Fall gilt nicht") for x in self.shown()))
        self.assertEqual(sum(isinstance(w, tk.Toplevel) and w.title() == "Von selbst geprüft" for w in app.winfo_children()), 1)

    def test_other_languages_show_the_rules_too(self):
        """regeln.md ändert sich oft. Was noch nicht übersetzt ist, steht dort auf Deutsch."""
        with mock.patch.object(lang, "current", "en"):
            self.assertEqual(len([x for x in self.shown() if x.startswith("• ")]), len(bugsearch.always_checked()))

    def test_other_rules_or_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "regeln.md"
            with mock.patch.object(bugsearch, "RULES_FILE", f):
                self.assertEqual(bugsearch.always_checked(), [])
                f.write_text("## Andere\n- a\n## Nur bei Textfehlern: immer mitprüfen, auch ohne Auftrag\n- eins\n  zwei\n- drei\n## Nur bei Textfehlern: Namen\n- b\n", encoding="utf-8")
                self.assertEqual(bugsearch.always_checked(), ["eins zwei", "drei"])


if __name__ == "__main__":
    unittest.main()

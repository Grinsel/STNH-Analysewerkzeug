"""Ein Hinweis zu jedem Knopf (hints.py). Start: python -m unittest discover tests"""
import ast
import json
import sys
import time
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

import hints  # noqa: E402
import touch  # noqa: E402
from appcase import AppCase  # noqa: E402
from tips import tip  # noqa: E402

END = (".", "!", "?", "…")
# Fenster, die noch keine Hinweise zu allem haben. Die Liste soll nur kürzer werden
LATER = {"aftergame", "attach", "auditpage", "autosync", "backups", "batch", "benchpage", "bundles", "checkup", "collect", "costs", "councilstat", "debugclean", "depspage", "devtalk", "digest", "emptyhint", "followup",
         "forai", "gamecrash", "langgaps", "logpage", "logwin", "merge", "myreports", "nature", "newversion", "online", "pasted", "pinwin", "places", "pullcase", "refuse", "reportmany", "retested", "rulelab", "scriptedit", "setupwin",
         "similar", "stages", "standfolder", "statuspush", "suggest", "sweep", "tablefilter", "tags", "textfind", "textpage", "timelinewin", "touchstones", "triage", "typos", "vanilla", "vanished", "whatnext", "whose", "wrongtext", "modpanel",
         "aibutton", "testmod", "zoom", "myreports", "levelup", "sample", "steps", "column", "setup", "whichmod", "bluescreen", "mapwin", "trait", "traitwin", "savefix", "verdicts"}


def words_of(node) -> list[str]:
    return [c.value for c in ast.walk(node) if isinstance(c, ast.Constant) and isinstance(c.value, str) and len(c.value) > 3]


def called(f) -> str:
    return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""


class Words(unittest.TestCase):
    def test_every_hint_is_a_sentence_in_every_language(self):
        table = json.loads((ROOT / "sprachen.json").read_text(encoding="utf-8"))
        more = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in (ROOT / "sprachen").glob("*.json")}
        said = {t for v in hints.TEXTS.values() for t in (v if isinstance(v, tuple) else (v,))}
        for p in ROOT.glob("*.py"):
            for x in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                if isinstance(x, ast.Call) and called(x.func) == "tip" and len(x.args) > 1:
                    said |= set(words_of(x.args[1]))
        self.assertEqual([t for t in said if not t.rstrip().endswith(END)], [])
        for t in {t for t in said & set(table) if t.endswith(".")}:
            for lang, text in table[t].items():
                self.assertTrue(text.rstrip().endswith(END), (lang, text))
            for lang, L in more.items():
                self.assertTrue(L.get(t, ".").rstrip().endswith(END), (lang, L.get(t)))

    def test_no_hint_only_repeats_the_label(self):
        flat = lambda s: "".join(c for c in s.lower() if c.isalnum())
        for label, v in hints.TEXTS.items():
            text = v[0] if isinstance(v, tuple) else v
            self.assertNotEqual(flat(label), flat(text), label)
            self.assertLess(len(text), 190, label)

    def test_the_most_used_windows_are_complete(self):
        """Feste Beschriftungen in den Fenstern, die schon dran waren: Jede hat einen Hinweis, beim Anlegen oder in hints.TEXTS."""
        kinds, missing = {"Button", "Checkbutton", "Menubutton"}, []
        for p in sorted(ROOT.glob("*.py")):
            if p.stem in LATER:
                continue
            tree = ast.parse(p.read_text(encoding="utf-8"))
            done = {id(x) for n in ast.walk(tree) if isinstance(n, ast.Call) and called(n.func) == "tip" and n.args for x in ast.walk(n.args[0])}
            for n in ast.walk(tree):
                if isinstance(n, ast.Call) and called(n.func) in kinds and id(n) not in done and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id in ("ttk", "aibutton"):
                    text = next((k.value for k in n.keywords if k.arg == "text"), None)
                    if isinstance(text, ast.Constant) and text.value.strip() not in hints.NEEDS_NONE and not hints.TEXTS.get(text.value.strip()):
                        missing.append((p.stem, n.lineno, text.value))
        self.assertEqual(missing, [])


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.win = tk.Toplevel(self.app)
        self.win.geometry("400x200+0+0")

    def test_found_by_the_label_in_every_language(self):
        b = ttk.Button(self.win, text="Neuester")
        b.pack()
        self.assertEqual(hints.text_for(b), "Hängt deinen neuesten Spielstand an.")
        self.app.set_language("en")
        self.assertNotEqual(b.cget("text"), "Neuester")
        self.assertEqual(hints.text_for(b), "Hängt deinen neuesten Spielstand an.")      # übersetzt wird beim Zeigen
        self.app.set_language("de")
        ttk.Label(self.win, text="Tag:").pack(side="left")
        c = ttk.Combobox(self.win)
        c.pack(side="left")
        self.assertIn("diesem Tag", hints.text_for(c))
        self.assertIsNone(hints.ready(ttk.Button(self.win, text="Irgendwas ganz anderes")))

    def test_a_grey_button_says_why(self):
        b = ttk.Button(self.win, text="Fall öffnen", state="disabled")
        self.assertIn("Markiere zuerst", hints.text_for(b))
        b.configure(state="normal")
        self.assertNotIn("Markiere", hints.text_for(b))
        own = tip(ttk.Button(self.win, text="↗ Beitrag"), "Eigener Text.")
        self.assertEqual(hints.text_for(own), "Eigener Text.")

    def test_a_long_press_shows_it_and_does_not_trigger(self):
        hit = []
        b = ttk.Button(self.win, text="Neuester", command=lambda: hit.append(1))
        b.pack(fill="both", expand=True)
        self.app.update()

        def press(ms):
            b.event_generate("<Enter>", x=5, y=5)
            b.event_generate("<ButtonPress-1>", x=5, y=5)
            end = time.time() + ms / 1000
            while time.time() < end:
                self.app.update()
                time.sleep(.01)
            shown = bool(getattr(b, "_tip", None) and b._tip.win)
            b.event_generate("<ButtonRelease-1>", x=5, y=5)
            self.app.update()
            return shown
        with mock.patch.object(touch, "by_finger", lambda: True):
            self.assertFalse(press(50))
            self.assertEqual(hit, [1])                       # kurz getippt: wie immer
            self.assertTrue(press(hints.LONG + 250))
            self.assertEqual(hit, [1])
            b._tip.hide()
        with mock.patch.object(touch, "by_finger", lambda: False):
            press(hints.LONG + 250)                          # mit der Maus gilt auch ein langer Klick
            self.assertEqual(hit, [1, 1])


if __name__ == "__main__":
    unittest.main()

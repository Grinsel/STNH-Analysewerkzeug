"""Tests für die Sprachen des Werkzeugs. Start: python -m unittest discover tests"""
import gc
import json
import re
import sys
import tempfile
import time
import tkinter as tk
import unittest
import weakref
from pathlib import Path
from tkinter import ttk
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import lang  # noqa: E402
import wrongtext  # noqa: E402
from appcase import AppCase  # noqa: E402


class Languages(unittest.TestCase):
    def test_every_language_is_complete(self):
        for code, (name, answer, ratio, stripes) in lang.LANGUAGES.items():
            self.assertTrue(name and answer.startswith("auf "), code)
            self.assertGreater(ratio, 1)
            self.assertTrue(all(0 <= c <= 255 for x in (0, .3, .5, .99, 1) for y in (0, .3, .5, .99, 1) for c in lang._flag_colour(code, x, y)), code)
        self.assertLessEqual(set(lang.LANGS), set(lang.ANSWER_IN))
        self.assertEqual(list(lang.LANGUAGES), ["en", "de", "fr", "fi", "es", "it", "pt", "pl", "ru", "cy", "tlh"])
        self.assertEqual(set(lang.LANGS), {"de", *lang.MUST, *(f.stem for f in (ROOT / "sprachen").glob("*.json"))})      # ohne Datei steht keine zur Wahl

    def test_every_text_is_translated(self):
        table = json.loads((ROOT / "sprachen.json").read_text(encoding="utf-8"))
        missing = [(c, de) for de, t in table.items() for c in lang.MUST if not t.get(c)]
        self.assertEqual(missing, [])

    def test_the_other_languages_keep_every_placeholder(self):
        """Lücken sind erlaubt. Was da ist, muss zum Original passen."""
        table = json.loads((ROOT / "sprachen.json").read_text(encoding="utf-8"))
        marks = lambda t: re.findall(r"\{[^{}]{0,20}\}", t)
        for f in (ROOT / "sprachen").glob("*.json"):
            code, texts = f.stem, json.loads(f.read_text(encoding="utf-8"))
            with self.subTest(code=code):
                self.assertIn(code, lang.LANGUAGES)
                self.assertEqual([k for k in texts if k not in table], [])                       # Reste von Texten, die es nicht mehr gibt
                self.assertEqual([k for k, v in texts.items() if not isinstance(v, str) or not v.strip()], [])
                order = lambda k: [f"{{{n}}}" for n in range(k.count("{}"))]                      # {1} … {0}: dieselben Werte in anderer Reihenfolge, siehe lang._fill
                self.assertEqual([k for k, v in texts.items() if marks(k) != marks(v) and sorted(marks(v)) != order(k)], [])
                self.assertEqual([k for k, v in texts.items() if k.count("\n") != v.count("\n")], [])
                names = ("A.R.G.U.S.", "MIDAS", "Starten.bat", "ARGUS.bat", "_ARGUS_START.bat", "GitHub", "Discord", "Stellaris", "error.log", "game.log")
                self.assertEqual([(k, n) for k, v in texts.items() for n in names if n in k and n not in v], [])
                if code == lang.EGG:                         # Warnungen, Rückfragen und Fehler bleiben Englisch
                    self.assertEqual([k for k in texts if len(k) > 40 or re.search(r"[?!⚠]|lösch|Papierkorb|Fehler:|nicht", k)], [])
                else:
                    print(f"{code}: {len(texts)} von {len(table)} Texten übersetzt")

    def test_a_missing_text_is_english(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(lang, "FOLDER", Path(d)):
            (Path(d) / "fr.json").write_text(json.dumps({"Schließen": "Fermer", "Seite {} von {}": "Page {} sur {}", "Kaputt": 3}), encoding="utf-8")
            self.addCleanup(lang.load)
            lang.load()
            self.assertEqual(lang._more, {})                 # noch nichts gelesen
            table = {"Schließen": {"en": "Close", "fi": "Sulje"}, "Seite {} von {}": {"en": "Page {} of {}", "fi": "Sivu {}/{}"}, "Öffnen": {"en": "Open", "fi": "Avaa"}, "Noch {} Fälle": {"en": "{} cases left", "fi": "{} jäljellä"}}
            with mock.patch.dict(lang._table, table, clear=True), mock.patch.object(lang, "current", "fr"):
                lang._templates[:] = [(k.split("{}")[0], re.compile("(.*?)".join(re.escape(p) for p in k.split("{}")), re.S), k) for k in table if "{}" in k]
                self.assertEqual([lang.tr(x) for x in ("Schließen", "Öffnen", "Öffnen (3)", "Seite 2 von 5", "Noch 3 Fälle", "Eigener Text")], ["Fermer", "Open", "Open (3)", "Page 2 sur 5", "3 cases left", "Eigener Text"])
                self.assertEqual(lang.gaps("fr"), 2)
            (Path(d) / "it.json").write_text("[kaputt", encoding="utf-8")
            self.assertEqual(lang.more("it"), {})

    def test_flag_colours(self):
        self.assertEqual([lang._flag_colour("de", .5, y) for y in (.1, .5, .99, 1.0)],
                         [(0, 0, 0), (221, 0, 0), (255, 206, 0), (255, 206, 0)])
        self.assertEqual(lang._flag_colour("fi", 0, 0), (255, 255, 255))
        self.assertEqual(lang._flag_colour("en", .5, .5), (200, 16, 46))

    def test_numbers_follow_the_language(self):
        import benchreport
        import tables
        for code, want in (("de", ["18,6", "0,2", "20", "7"]), ("fi", ["18,6", "0,2", "20", "7"]), ("en", ["18.6", "0.2", "20", "7"]), ("ru", ["18,6", "0,2", "20", "7"]), ("cy", ["18.6", "0.2", "20", "7"])):
            with mock.patch.object(lang, "current", code):
                self.assertEqual([lang.num(18.63), lang.num(.2, None), lang.num(20, None), lang.num(7.4, 0)], want, code)
                self.assertEqual(benchreport._secs(3.25), "3.2 s" if code in lang.POINT else "3,2 s")
                cells = [f"{lang.num(n)} GB" for n in (2.5, 18.6, 4.0, 17.9)]
                self.assertEqual([c[:-5] for c in sorted(cells, key=tables.value)], ["2", "4", "17", "18"], code)       # sortiert wie Zahlen


class Wrong(unittest.TestCase):
    def test_the_report_holds_only_the_texts(self):
        lang.load()
        with mock.patch.object(lang, "current", "fi"):
            rows = wrongtext.table()
            text, german = next(r for r in rows if r[1] == "Schließen")
            self.assertEqual(wrongtext.hits(rows, text)[0][0].lower()[:len(text)], text.lower())
            got = wrongtext.report("fi", "1.2.3", text, german, "Sulje ikkuna\nC:\\Users\\Jemand\\x.txt")
        for x in ("Suomi (fi)", "1.2.3", f"> {text}", "> Sulje ikkuna", "> Schließen", "> Close"):
            self.assertIn(x, got)
        self.assertNotIn("Jemand", got)


class InTheTool(AppCase):
    def tight(self, top):
        """Knöpfe und Beschriftungen, die mehr Platz brauchen, als sie haben."""
        return [str(w.cget("text"))[:60] for w in self.app._widgets(top) if isinstance(w, (ttk.Button, ttk.Checkbutton)) and w.winfo_viewable() and w.winfo_width() < w.winfo_reqwidth() - 2]

    def test_closed_windows_are_forgotten(self):
        """Die Listen für den Sprachwechsel hielten jedes geschlossene Fenster mit Tabelle oder Reitern bis zum Beenden fest."""
        top = tk.Toplevel(self.app)
        top.title("Protokoll")
        book, tree = ttk.Notebook(top), ttk.Treeview(top, columns=("a",))
        book.add(ttk.Frame(book), text="Fundstellen")
        tree.heading("a", text="Schlüssel")
        ttk.Label(top, textvariable=tk.StringVar(top, value="Bereit.")).pack()
        before = len(lang._heads), len(lang._tabs)
        gone = [weakref.ref(w) for w in (top, book, tree)]
        top.destroy()
        self.assertEqual((len(lang._heads), len(lang._tabs)), (before[0] - 1, before[1] - 1))
        del top, book, tree
        gc.collect()
        self.assertEqual([r() for r in gone], [None] * 3)

    def test_every_tab_in_every_language(self):
        app = self.app
        app.deiconify()
        app.geometry("{}x{}".format(*app.minsize()))
        for code in lang.LANGS:
            if code in ("de", *lang.MUST):                   # die prüft test_tidy
                continue
            app.set_language(code)
            for tab in app.main.tabs():
                app.main.select(tab)
                end = time.time() + 2
                app.update()
                while self.tight(app) and time.time() < end:
                    app.update()
                    time.sleep(.02)
                with self.subTest(code=code, tab=app.main.tab(tab, "text")):
                    self.assertEqual(self.tight(app), [])
        app.set_language("de")

    def test_hint_and_report_only_where_an_ai_translated(self):
        app = self.app
        app.show_settings("general")
        w = app._settings
        self.assertFalse(w.row_lang.winfo_manager())
        app.set_language("fi")
        self.assertTrue(w.row_lang.winfo_manager())
        self.assertEqual(w.lbl_lang.cget("text"), lang.tr(lang.AI_MADE))
        win = wrongtext.show(app)
        self.assertEqual(str(win.btn_copy.cget("state")), "disabled")
        win.var.set(lang.tr("Schließen"))
        win.list.selection_set(0)
        win.pick()
        win.better.insert("1.0", "Kiinni")
        win.show()
        self.assertIn("> Kiinni", win.out.get("1.0", "end"))
        self.assertIn("German original", win.out.get("1.0", "end"))
        with mock.patch.object(wrongtext.webbrowser, "open") as go:
            win.browser()
        self.assertTrue(go.call_args[0][0].startswith("https://github.com/Spock55000/STNH-ARGUS/issues/new?"))
        self.assertNotIn("Kiinni", go.call_args[0][0])
        win.destroy()
        w.close()
        app.set_language("de")


if __name__ == "__main__":
    unittest.main()

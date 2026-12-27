"""Eingebauter Editor (scriptedit.py): Die Beta wird nie beschrieben, nichts Getipptes geht verloren. Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import scriptedit  # noqa: E402
from appcase import AppCase  # noqa: E402

REL = "common/buildings/a.txt"
DATA = b"\xef\xbb\xbfa = {\r\n\tb = 1 # Kommentar\r\n}\r\nc = { d = \"x\" }\r\n"


class Editor(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.app_dir = Path(app.CASES).parent
        self.mod = Path(app.var_mod.get())
        (self.mod / REL).parent.mkdir(parents=True)
        (self.mod / REL).write_bytes(DATA)
        self.tm = app.testmod_page.tm
        self.tm.setup()
        self.mine = self.tm.add_file(self.mod / REL)
        self.win = self.open()

    def open(self, line=0):
        win = scriptedit.show(self.app, self.tm, REL, line, self.app.testmod_page.look_again)
        self.addCleanup(lambda: win.winfo_exists() and win.destroy())
        return win

    def until(self, done):
        end = time.time() + 10
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(done())

    def answer(self, value):
        return mock.patch.multiple("tkinter.messagebox", askyesno=lambda *a, **k: value, askyesnocancel=lambda *a, **k: value)

    def test_saves_only_into_the_test_mod_and_keeps_the_bytes(self):
        w = self.win
        w.txt.insert("2.6", "7")
        w.changed()
        self.assertTrue(w.dirty and w.title().startswith("● "))
        self.assertTrue(w.save())
        self.assertEqual(self.mine.read_bytes(), DATA.replace(b"b = 1", b"b = 71") if b"b = 71" in self.mine.read_bytes() else DATA.replace(b"b = 1", b"b = 17"))
        self.assertEqual((self.mod / REL).read_bytes(), DATA)
        self.assertFalse(w.dirty)
        copies = list((self.app.app_dir / "testmod_archiv" / "sicherung").rglob("a.txt"))
        self.assertEqual([c.read_bytes() for c in copies], [DATA])
        w.txt.insert("1.0", "# noch einmal\n")
        w.save()
        self.assertEqual(len(list((self.app.app_dir / "testmod_archiv" / "sicherung").rglob("a.txt"))), 1)      # eine Sicherung je Sitzung
        self.assertEqual(self.app.testmod_page.tree.set(REL, "state"), "aktiv")

    def test_nothing_outside_the_test_mod(self):
        for rel in ("../newhorizons/x.txt", "../../x.txt", str(self.mod / REL)):
            self.assertRaises(ValueError, scriptedit.Window, self.app, self.tm, rel)
        self.tm.root = self.mod                                                               # die Testmod zeigt auf die Mod selbst
        self.assertRaises(ValueError, self.tm.own, REL)
        self.win.txt.insert("1.0", "x")
        self.assertFalse(self.win.save())
        self.assertEqual((self.mod / REL).read_bytes(), DATA)

    def test_difference_moves_along(self):
        w = self.win
        self.until(lambda: "noch keine Änderung" in w.dif.get("1.0", "end"))
        w.txt.replace("2.5", "2.6", "9")
        w.changed()
        self.until(lambda: "+\tb = 9" in w.dif.get("1.0", "end"))
        self.assertIn("-\tb = 1", w.dif.get("1.0", "end"))

    def test_brackets_are_named_and_it_still_saves(self):
        w = self.win
        w.txt.delete("3.0", "4.0")
        w.changed()
        self.assertTrue(w.save())
        self.assertIn("Zeile 3", w.lbl.cget("text"))
        self.assertIn("Klammer", w.lbl.cget("text"))
        w.replace_all_text("a = {\n}\n")
        w.txt.mark_set("insert", "1.4")
        w.mark()
        self.assertEqual([str(x) for x in w.txt.tag_ranges("pair")], ["1.4", "1.5", "2.0", "2.1"])

    def test_someone_else_saved_meanwhile(self):
        w = self.win
        self.mine.write_bytes(b"fremd = 1\n")
        w.look_outside()
        self.assertEqual(w.text, "fremd = 1\n")                                               # nichts Eigenes: einfach neu geladen
        w.txt.insert("1.0", "# mein\n")
        self.mine.write_bytes(b"fremd = 2\n")
        w.look_outside()
        self.assertIn("# mein", w.text)
        self.assertFalse(w.save())                                                            # die Rückfrage im Test sagt Nein
        self.assertEqual(self.mine.read_bytes(), b"fremd = 2\n")
        with self.answer(True):
            self.assertTrue(w.save())
        self.assertIn(b"# mein", self.mine.read_bytes())
        self.assertIn(b"fremd = 2\n", [f.read_bytes() for f in (self.app.app_dir / "testmod_archiv").rglob("a.txt")])

    def test_unsaved_text_survives_a_crash(self):
        w = self.win
        w.txt.insert("1.0", "# getippt\n")
        w.keep()
        w.destroy()                                                                           # ohne Speichern weg, wie nach einem Absturz
        self.app.update()
        with self.answer(True):
            w = self.open()
        self.assertTrue(w.text.startswith("# getippt") and w.dirty)
        self.assertEqual(self.mine.read_bytes(), DATA)
        w._do("edit_undo")                                                                    # auch das lässt sich zurücknehmen
        self.assertEqual(w.text, w.doc.text)
        w.txt.insert("1.0", "# neu\n")
        with self.answer(None):
            w.close()
        self.assertTrue(w.winfo_exists())                                                     # Abbrechen: nichts passiert
        w.keep()
        with self.answer(False):
            w.close()
        self.assertFalse(w.winfo_exists())
        self.assertIsNone(w.drafts.get())

    def test_search_replace_and_one_step_back(self):
        w, before = self.win, self.win.text
        w.var_find.set("= ")
        w.var_new.set(":= ")
        w.replace_every()
        self.assertEqual(w.text.count(":= "), before.count("= "))
        w._do("edit_undo")
        self.assertEqual(w.text, before)
        w.txt.tag_remove("sel", "1.0", "end")
        w.txt.mark_set("insert", "1.0")
        w.step(1)
        self.assertEqual(w.txt.index("sel.first"), "1.2")
        w.step(1)
        self.assertEqual(w.txt.index("sel.first"), "2.3")
        w.step(-1)
        self.assertEqual(w.txt.index("sel.first"), "1.2")
        w.replace_one()
        self.assertEqual((w.txt.get("1.0", "1.end"), w.txt.index("sel.first")), ("a := {", "2.3"))

    def test_unreadable_is_only_shown(self):
        self.win.destroy()
        self.mine.write_bytes(b"a = \"\xe4\"\n")
        w = self.open()
        self.assertEqual((str(w.txt.cget("state")), str(w.btn_save.cget("state")), w.save()), ("disabled", "disabled", False))
        self.assertEqual(self.mine.read_bytes(), b"a = \"\xe4\"\n")

    def test_the_place_from_the_case_and_the_solution(self):
        self.win.destroy()
        app = self.app
        app.bug_hits = [SimpleNamespace(art="Objekt", file=REL, line=4, key="c"), SimpleNamespace(art="Skript", file=REL, line=2, key="b")]
        app._last_bug_analysis = "### Ursache\nx\n### Lösung\nSetze **b** auf `2`."
        app.testmod_page.tree.selection_set(REL) if app.testmod_page.tree.exists(REL) else app.testmod_page.refresh()
        app.testmod_page._edit(REL)
        w, = [x for x in app.winfo_children() if isinstance(x, scriptedit.Window)]
        self.assertEqual(w.txt.index("insert"), "4.0")
        w.next_spot()
        self.assertEqual(w.txt.index("insert"), "2.0")
        self.assertIn("Setze b auf 2.", w.sol.get("1.0", "end"))
        self.assertIs(self.open(), w)                                                         # je Datei ein Fenster
        w.destroy()

    def test_long_file_does_not_stall(self):
        self.win.destroy()
        self.mine.write_text("\n".join(f'\tschluessel_{n} = {{ wert = {n % 7} text = "x{n}" }} # {n}' for n in range(19000)) + "\n", encoding="utf-8")
        t0 = time.perf_counter()
        w = self.open(9000)
        self.app.update()
        opened = time.perf_counter() - t0
        t0 = time.perf_counter()
        for _ in range(20):
            w.txt.insert("insert", "a")
            w.changed()
            w.mark()
            w.paint()
        typed = (time.perf_counter() - t0) / 20
        self.assertLess(opened, 5)
        self.assertLess(typed, .1)
        self.assertLess(len(w.txt.tag_ranges("key")), 400)                                    # gefärbt ist nur, was zu sehen ist


if __name__ == "__main__":
    unittest.main()

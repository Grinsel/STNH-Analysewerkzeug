"""Jedes eigene Fenster hat einen Weg hinaus: einen sichtbaren Knopf, das ✕ und fast immer Esc. Start: python -m unittest discover tests"""
import ast
import sys
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import messagebox, ttk
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

import benchpage  # noqa: E402
import foldersfound  # noqa: E402
import forai  # noqa: E402
import logwin  # noqa: E402
import look  # noqa: E402
import pasted  # noqa: E402
import places  # noqa: E402
import sweep  # noqa: E402
import testplan as tp  # noqa: E402
import troublewin  # noqa: E402
from appcase import AppCase  # noqa: E402

OUT = ("Schließen", "Abbrechen", "Fertig", "Nein", "So lassen")
# Ohne einen dieser Knöpfe, mit Grund
WITHOUT = {
    "refuse.Note": "Hinweiszettel, geht nach ein paar Sekunden oder mit einem Klick von selbst zu",
    "stepkeys.StepKeys._show_bubble": "kleine Blase neben der Maus, geht von selbst zu",
    "suggestbox.Box.show": "Liste unter einem Eingabefeld",
    "tips.Tip.show": "Erklärung beim Draufzeigen",
}


def windows() -> dict[str, str]:
    """Alle Stellen, an denen ein eigenes Fenster entsteht: Name -> Quelltext"""
    out = {}
    for f in sorted(ROOT.glob("*.py")):
        text = f.read_text(encoding="utf-8")
        if "Toplevel" not in text:
            continue

        def walk(node, name, text=text):
            for x in ast.iter_child_nodes(node):
                if isinstance(x, (ast.ClassDef, ast.FunctionDef)):
                    here = f"{name}.{x.name}"
                    src = ast.get_source_segment(text, x)
                    if isinstance(x, ast.ClassDef) and any("Toplevel" in ast.unparse(b) for b in x.bases):
                        out[here] = src
                    elif isinstance(x, ast.FunctionDef) and any(isinstance(c, ast.Call) and ast.unparse(c.func) == "tk.Toplevel" for c in ast.walk(x)):
                        out[here] = src
                    walk(x, here)
        walk(ast.parse(text), f.stem)
    return out


class InTheSource(unittest.TestCase):
    def test_every_window_has_a_way_out(self):
        found = windows()
        self.assertGreater(len(found), 45)
        without = {name for name, src in found.items() if not any(f'text="{t}' in src for t in OUT)}
        self.assertEqual(without - set(WITHOUT), set(), "Fenster ohne „Schließen“ oder „Abbrechen“. Knopf ergänzen, oder mit Grund in WITHOUT eintragen")
        self.assertEqual(set(WITHOUT) - without, set(), "steht in WITHOUT, hat aber einen Knopf oder ist weg")

    def test_close_is_never_red(self):
        for name, src in windows().items():
            for line in src.splitlines():
                if 'text="Schließen"' in line:
                    self.assertFalse(any(s in line for s in (*look.STOPS, "Accent.TButton")), (name, line))


class InTheTool(AppCase):
    def openers(self):
        app = self.app
        app.deiconify()                                      # Fenster, die zum Hauptfenster gehören, sieht man nur mit ihm
        (app.CASES.parent / "versionen.json").write_text((ROOT / "versionen.json").read_text(encoding="utf-8"), encoding="utf-8")
        return {
            "Protokoll": lambda: logwin.show(app, "log"),
            "Debug-Verlauf": lambda: logwin.show(app, logwin.Trace.KEY),
            "Versionsgeschichte": lambda: (app.show_versions(), app._ver_win)[1],
            "Antworten der KIs": lambda: pasted.Answers(app, [{"by": "ChatGPT", "text": "x", "date": "1.1.2026"}], "Fall"),
            "Text im eigenen Fenster": lambda: places.mirror(app, app.txt_bug_ctx, "hits", "Fundstellen"),
            "Problem melden": lambda: troublewin.show(app, "1"),
            "Testplan": lambda: (app.show_testplan(), app._testplan)[1],
            "Benchmarks": lambda: benchpage.show(app),
            "Großprüfung": lambda: sweep.show(app),
            "Zustand für eine KI": lambda: forai.Window(app, "1", {}),
            "Gefundene Ordner": lambda: foldersfound.show(app, []),
        }

    def button(self, win):
        todo, got = [win], []
        while todo:
            w = todo.pop()
            todo += [x for x in w.winfo_children() if not isinstance(x, tk.Toplevel)]
            if isinstance(w, ttk.Button) and w.cget("text") == "Schließen":
                got.append(w)
        self.assertEqual(len(got), 1, win.title())
        return got[0]

    def there(self, win):
        """Im kleinsten Fenster, das man ziehen kann, auf dem kleinen Bildschirm bei GitHub."""
        least = win.minsize()
        win.geometry(f"{max(least[0], 300)}x{min(max(least[1], 200), 690)}+0+0")
        win.deiconify()
        for _ in range(12):
            win.update()

    def test_button_cross_and_escape_close(self):
        for name, opener in self.openers().items():
            for way in ("Knopf", "Kreuz", "Esc"):
                with self.subTest(name, way=way):
                    win = opener()
                    self.there(win)
                    b = self.button(win)
                    self.assertTrue(b.winfo_viewable())
                    self.assertLessEqual(b.winfo_rooty() + b.winfo_height(), win.winfo_rooty() + win.winfo_height() + 1)
                    self.assertGreaterEqual(b.winfo_height(), b.winfo_reqheight())
                    self.assertLessEqual(b.winfo_rootx() + b.winfo_width(), win.winfo_rootx() + win.winfo_width() + 1)
                    if way == "Knopf":
                        b.invoke()
                    elif way == "Kreuz":
                        win.tk.call(*win.tk.splitlist(shut)) if (shut := win.protocol("WM_DELETE_WINDOW")) else win.destroy()
                    else:
                        win.focus_force()
                        win.update()
                        win.event_generate("<Escape>")
                    self.app.update()
                    self.assertFalse(win.winfo_exists())

    def test_escape_does_not_stop_what_is_running(self):
        app = self.app
        win = sweep.show(app)
        self.there(win)
        app._busy = True
        win.focus_force()
        win.event_generate("<Escape>")
        app.update()
        self.assertTrue(win.winfo_exists())
        app._busy = False
        self.button(win).invoke()
        win = benchpage.show(app)
        self.there(win)
        app._bench_engine = mock.Mock(over=False, halt=False)
        win.focus_force()
        win.event_generate("<Escape>")
        app.update()
        self.assertTrue(win.winfo_exists())
        app._bench_engine = None
        win.close()

    def test_a_running_report_keeps_the_window(self):
        win = troublewin.show(self.app, "1")
        win._work = lambda job, done: setattr(win, "after_work", done)
        win.account = mock.Mock(login="tester")
        with mock.patch.object(messagebox, "askyesno", return_value=True), mock.patch.object(troublewin.webbrowser, "open"):
            win.github()
            self.assertEqual(str(win.btn_shut.cget("state")), "disabled")
            win.close()
            self.assertTrue(win.winfo_exists())
            win.after_work(7, None)
        self.assertEqual(str(win.btn_shut.cget("state")), "normal")
        win.btn_shut.invoke()
        self.assertFalse(win.winfo_exists())

    def test_a_typed_point_is_not_lost_without_asking(self):
        self.app.show_testplan()
        plan = self.app._testplan
        plan.plan.add(no="1", title="Handel")
        plan.fill()
        for typed, answer, gone in (("", True, True), ("mehr", False, False), ("mehr", True, True)):
            win = tp.Edit(plan, plan.plan.points[0])
            win.deiconify()
            win.txt["steps"].insert("end", typed)
            with mock.patch.object(messagebox, "askyesno", return_value=answer) as asked:
                win.focus_force()
                win.update()
                win.event_generate("<Escape>")
                self.app.update()
            self.assertEqual((not win.winfo_exists(), asked.called), (gone, bool(typed)))
            if win.winfo_exists():
                win.destroy()
        win = tp.Empire(plan)
        win.deiconify()
        win.focus_force()
        win.update()
        win.event_generate("<Escape>")
        self.assertFalse(win.winfo_exists())


if __name__ == "__main__":
    unittest.main()

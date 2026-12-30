"""Verlauf und Debug-Verlauf in eigenen Fenstern (logwin.py). Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import activity  # noqa: E402
import logwin  # noqa: E402
from appcase import AppCase  # noqa: E402

text = lambda win: win.txt.get("1.0", "end-1c")


class Windows(AppCase):
    def test_messages_show_the_same_as_the_log(self):
        app = self.app
        app.var_info.set("eins")
        win = logwin.show(app, "log")
        same = lambda: self.assertEqual(text(win), app.txt_log.get("1.0", "end-1c"))
        same()
        for msg in ("Lese … 100/3800", "Lese … 200/3800", "Lese … 3800/3800", "fertig", "fertig"):
            app.var_info.set(msg)
            win.update_text()
            same()
        self.assertEqual(text(win).count("Lese"), 1)
        self.assertEqual(str(win.txt.cget("state")), "disabled")
        app.txt_log.delete("1.0", "end")
        win.update_text()
        same()

    def test_reading_further_up_is_left_alone(self):
        app = self.app
        win = logwin.show(app, "trace")
        win.deiconify()
        for n in range(200):
            app.activity.note("Knopf", f"Nummer {n}")
        win.update_text()
        app.update()
        self.assertGreater(win.txt.yview()[1], 0.99)
        win.txt.yview_moveto(0.2)
        app.update()
        top = win.txt.index("@0,0")
        app.activity.note("Knopf", "neu")
        win.update_text()
        app.update()
        self.assertEqual(win.txt.index("@0,0"), top)
        self.assertIn("neu", text(win))

    def test_opened_late_it_starts_at_the_end(self):
        """Wie unter Linux: Beim Füllen ist das Fenster noch nicht angeordnet."""
        app = self.app
        for n in range(300):
            app.activity.note("Knopf", f"Nummer {n}")
            app.txt_log.insert("end", f"\nMeldung {n}")
        with mock.patch.object(app, "_dark_titlebar", lambda win: None):                      # ordnet unter Windows nebenbei alles an
            for key in ("trace", "log"):
                win = logwin.show(app, key)
                win.deiconify()
                app.update()
                self.assertGreater(win.txt.yview()[1], 0.99, key)
                app.activity.note("Knopf", "danach")
                app.txt_log.insert("end", "\ndanach")
                win.update_text()
                app.update()
                self.assertGreater(win.txt.yview()[1], 0.99, key)
                win.geometry("700x200")                                                       # kleiner gezogen: das Ende bleibt zu sehen
                app.update()
                app.update()
                self.assertGreater(win.txt.yview()[1], 0.99, key)

    def test_filter_and_errors(self):
        app = self.app
        app.activity.note("Knopf", "KNOPFTEXT")
        app.activity.note("KI", "KITEXT")
        app.activity.note(logwin.ERROR, "FEHLERTEXT")
        win = logwin.show(app, "trace")
        self.assertTrue(all(x in text(win) for x in ("KNOPFTEXT", "KITEXT", "FEHLERTEXT")))
        win.cmb.current(list(logwin.KINDS).index("KI"))
        win.refill()
        self.assertEqual([x in text(win) for x in ("KNOPFTEXT", "KITEXT", "FEHLERTEXT")], [False, True, True])
        line = next(i for i, x in enumerate(text(win).split("\n"), 1) if "FEHLERTEXT" in x)
        self.assertEqual([str(x) for x in win.txt.tag_ranges("bad")], [f"{line}.0", f"{line}.{len(win.txt.get(f'{line}.0', f'{line}.end'))}"])

    def test_no_user_names_and_a_limit(self):
        app = self.app
        app.activity.note("Fall", r"C:\Users\Maxine\Documents\x.txt")
        win = logwin.show(app, "trace")
        self.assertNotIn("Maxine", text(win))
        win.KEEP = 50
        for n in range(80):
            app.activity.note("Fall", f"z{n}")
        win.update_text()
        rows = text(win).split("\n")
        self.assertEqual((len(rows), rows[-1][-3:]), (50, "z79"))

    def test_open_ones_come_back_closed_ones_do_not(self):
        app = self.app
        a, b = logwin.show(app, "log"), logwin.show(app, "trace")
        self.assertIs(logwin.show(app, "log"), a)
        self.assertEqual(app.cfg["log_windows"], ["log", "trace"])
        a.close()
        self.assertEqual(app.cfg["log_windows"], ["trace"])
        b.destroy()                                                                           # so endet es mit dem Werkzeug
        app.update()
        self.assertEqual(app.cfg["log_windows"], ["trace"])
        logwin.reopen(app)
        self.assertTrue(app.log_windows["trace"].winfo_exists())
        self.assertFalse(app.log_windows["log"].winfo_exists())
        self.assertNotIn(b.txt, app.texts)
        for bad in (5, None, ["x", 3], {"a": 1}):
            app.cfg["log_windows"] = bad
            self.assertEqual(logwin._listed(app), [])

    def test_a_failure_makes_the_button_stand_out(self):
        app = self.app
        self.assertEqual(str(app.btn_trace.cget("style")), "Small.TButton")
        try:
            raise ValueError("kaputt")
        except ValueError as exc:
            app.report_callback_exception(type(exc), exc, exc.__traceback__)
        self.assertEqual(str(app.btn_trace.cget("style")), "SmallBad.TButton")
        win = logwin.show(app, "trace")
        self.assertEqual(str(win.btn_crash.cget("style")), "Accent.TButton")
        before = {w for w in app.winfo_children() if isinstance(w, tk.Toplevel)}
        win.btn_crash.invoke()
        report, = {w for w in app.winfo_children() if isinstance(w, tk.Toplevel)} - before
        self.assertTrue(any("kaputt" in t.get("1.0", "end") for t in app.texts if t.winfo_toplevel() is report))


    def test_only_errors_with_their_details(self):
        app = self.app
        app.activity.note("Knopf", "KNOPFTEXT")
        app.journal.base.mkdir(parents=True, exist_ok=True)
        (app.journal.base / "fehler.log").write_text("\n=== 2020-01-01 10:00:00  Version 1, Fall -\nALTER LAUF\n", encoding="utf-8")
        win = logwin.show(app, "trace")
        win.errors()
        self.assertEqual(text(win), logwin.NOTHING)
        try:
            raise ValueError(r"kaputt in C:\Users\Maxine\Documents\x.txt")
        except ValueError as exc:
            app.report_callback_exception(type(exc), exc, exc.__traceback__)
        app.activity.note(logwin.ERROR, "ohne Eintrag")
        win.update_text()
        win.update_text()
        said = text(win)
        self.assertIn("Traceback", said)
        self.assertIn("ohne Eintrag", said)
        for bad in ("KNOPFTEXT", "ALTER LAUF", "Maxine"):
            self.assertNotIn(bad, said)
        first = said.split("\n")[0]
        self.assertTrue(first[14:].startswith(logwin.ERROR) and said.split("\n")[1].startswith("    "), said[:300])
        win.cmb.current(0)
        win.refill()
        self.assertIn("KNOPFTEXT", text(win))
        app.btn_trace.invoke()                               # der rote Knopf führt gleich dorthin
        self.assertEqual((win.cmb.current(), "KNOPFTEXT" in text(win)), (list(logwin.KINDS).index("Fehler"), False))

    def test_the_button_without_a_failure(self):
        app = self.app
        app.btn_trace.invoke()
        self.assertEqual(app.log_windows["trace"].cmb.current(), 0)


class Details(unittest.TestCase):
    def test_each_below_its_line(self):
        lines = ["13:22:09.100  FEHLER      a", "13:25:00.000  FEHLER      b"]
        entries = [("2026-12-30 13:22:10", "=== A\nzwei"), ("2026-12-30 14:00:00", "=== ALLEIN")]
        self.assertEqual(logwin._details(lines, entries).split("\n"), [lines[0], "    === A", "    zwei", "", lines[1], "=== ALLEIN"])


class Since(unittest.TestCase):
    def test_only_new_lines(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            log = activity.Log(Path(tmp) / "x")
            log.note("a", "1")
            log.note("b", "2")
            got, n = log.since(0)
            self.assertEqual(([k for k, _ in got], n), (["a", "b"], 2))
            self.assertEqual(log.since(n), ([], 2))
            for i in range(activity.SHOWN + 10):
                log.note("c", str(i))
            got, n = log.since(2)
            self.assertEqual((len(got), n), (activity.SHOWN, activity.SHOWN + 12))
            log.close()


if __name__ == "__main__":
    unittest.main()

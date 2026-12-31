"""Ablauf-Protokoll (activity.py) und Namen der Debug-Ordner (journal.py). Start: python -m unittest discover tests"""
import sys
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import commondialog, ttk
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import activity  # noqa: E402
import winhelp  # noqa: E402
from appcase import AppCase  # noqa: E402


class InTheTool(AppCase):
    def lines(self):
        self.app.update()
        activity.look()
        end = time.time() + 3
        while not self.app.activity._q.empty() and time.time() < end:
            time.sleep(.01)
        time.sleep(.05)
        f = self.app.activity.file
        return f.read_text(encoding="utf-8") if f.is_file() else ""

    def button(self, page, text, exact=False):
        todo = [page]
        while todo:
            w = todo.pop()
            if isinstance(w, (ttk.Button, ttk.Checkbutton)) and (text == activity._text(w) if exact else text in activity._text(w)):
                return w
            todo += w.winfo_children()
        self.fail(text)

    def test_every_switch_in_the_settings_has_a_name(self):
        """„Discord benutzen“ stand als „= aus“ ohne Namen im Protokoll."""
        import settings
        app, said = self.app, []
        for page in settings.PAGES:
            app.show_settings(page)
            app.update()
            todo = [app._settings]
            while todo:
                w = todo.pop()
                todo += w.winfo_children()
                if isinstance(w, activity.BOXES):
                    with mock.patch.object(activity, "note", lambda kind, text="": said.append(text)):
                        activity._pressed(w)
                    self.assertRegex(said[-1], r"^.*\w{2,}.* = ", (page, str(w)))
            app._settings.close()
        self.assertTrue(any(x.startswith("Discord benutzen = ") for x in said), said)

    def test_buttons_boxes_and_choices(self):
        app = self.app
        self.button(app.page_rep, "game.log-Auszug").invoke()
        app.cases_page.cmb.current(1)
        app.cases_page.cmb.event_generate("<<ComboboxSelected>>")
        app.new_case()
        self.button(app.case_bar, "＋ Neuer Fall", exact=True).invoke()
        got = self.lines()
        self.assertRegex(got, r"Haken +game.log-Auszug = aus  \[.*Bugreport")
        self.assertRegex(got, r"Auswahl +Status = Entwurf  \[.*Meldungen")
        self.assertRegex(got, r"Knopf +＋ Neuer Fall  \[.*Fehlersuche")

    def test_new_button_is_there_by_itself(self):
        pressed = []
        ttk.Button(self.app, text="Ganz neu", command=lambda: pressed.append(1)).invoke()
        self.assertEqual(pressed, [1])
        self.assertIn("Ganz neu", self.lines())

    def test_lists_with_filter_and_hint(self):
        app = self.app
        app.deiconify()
        app.main.select(app.page_audit)
        app.update()
        page = app.audit_page
        page.tree.insert("", "end", values=("a",))
        self.assertRegex(self.lines(), r"Liste +1 Zeilen.*Filter:.*Nur neue.*=aus.*\[.*Events")
        page.tree.delete(*page.tree.get_children())
        page.hint.var_new.set(True)
        page.hint.update_for(0, 5)
        app.update()
        self.assertRegex(self.lines(), r"Liste +0 Zeilen, Hinweis mit Knopf „Alle zeigen“ zu sehen")

    def test_typed_text_never_appears(self):
        app = self.app
        app.deiconify()
        app.update()
        for w in (app.txt_desc, app.txt_task):
            w.event_generate("<FocusIn>")
            w.insert("1.0", "Geheimer Satz")
            w.event_generate("<FocusOut>")
        got = self.lines()
        self.assertRegex(got, r"Eingabe +.*: 13 Zeichen")
        self.assertNotIn("Geheimer", got)

    def test_dialogs_with_answer(self):
        with mock.patch.object(tk.Misc, "_stnh_activity", False), mock.patch.object(commondialog.Dialog, "show", lambda s, **o: "yes"), \
                mock.patch.object(tk.Misc, "_options", tk.Misc._options), mock.patch.object(ttk.Treeview, "heading", ttk.Treeview.heading):
            activity._patch()
            activity.note("x", "")
            from tkinter import messagebox
            self.assertTrue(messagebox.askyesno("Fall verwerfen", "Diesen Entwurf verwerfen?\n\n• Titel des Falls"))
            tk.filedialog.askopenfilename()
        got = self.lines()
        self.assertRegex(got, r"Fenster +Rückfrage „Fall verwerfen“ Diesen Entwurf verwerfen\?\n.*Antwort +yes")
        self.assertNotIn("Titel des Falls", got)
        self.assertRegex(got, r"Fenster +Dateiauswahl")

    def test_case_ids_for_every_step(self):
        app = self.app
        app.txt_desc.insert("1.0", "Fall eins")
        app.save_case()
        a = app.case_id()
        app.new_case()
        app._load_case(app.CASES / f"{a}.json")
        with mock.patch.object(winhelp, "recycle", lambda paths: True):
            app.delete_cases([app.known.read(app.CASES / f"{a}.json")])
        got = self.lines()
        for want in (f"gespeichert: {a}", f"geöffnet: {a}", f"neu begonnen, vorher offen: {a}", f"in den Papierkorb: {a}"):
            self.assertIn(want, got)

    def test_start_says_what_is_running(self):
        self.app._note_start()
        got = self.lines()
        for want in ("Werkzeug ", "Mod-Version aaaa1111 (Beta)", "Stufe Experte", "Prüfer ", "lokales Modell "):
            self.assertIn(want, got)

    def test_window_open_and_closed(self):
        self.app.deiconify()
        self.app.update()
        win = tk.Toplevel(self.app)
        win.title("Probefenster")
        self.app.update()
        win.destroy()
        got = self.lines()
        self.assertIn("offen: „Probefenster“", got)
        self.assertIn("zu: „Probefenster“", got)

    def test_new_debug_folder_has_its_own_title(self):
        app, base = self.app, self.app.journal.base
        app.txt_desc.insert("1.0", "Kolonieüberblick")
        app.jlog("Schritt")
        app.new_case()
        app.txt_desc.insert("1.0", "asdasdasd")
        b = app.case_id()
        app.var_info.set("Eine Meldung legt den Ordner an")
        app.jlog("Schritt")
        self.assertEqual([d.name for d in base.glob(b + "*")], [b + "_asdasdasd"])

    def test_messages_of_other_pages_stay_out_of_the_case(self):
        app = self.app
        app.txt_desc.insert("1.0", "Fall")
        app.jlog("Schritt")
        app.main.select(app.page_audit)
        app.var_info.set("Events und Flags geprüft: 5 Befunde")
        app.main.select(app.page_bug)
        app.var_info.set("Gehört zum Fall")
        log = (app.journal.case_dir(app.case_id()) / "status.log").read_text(encoding="utf-8")
        self.assertIn("Gehört zum Fall", log)
        self.assertNotIn("Events und Flags", log)
        self.assertIn("Events und Flags geprüft: 5", self.lines())


class Files(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "_laeufe"

    def test_old_runs_go_and_size_is_limited(self):
        self.dir.mkdir()
        for n in range(60):
            (self.dir / f"2020-01-01_0000{n:02d}.log").write_text("x", encoding="utf-8")
        with mock.patch.object(activity, "PART", 5000):
            log = activity.Log(self.dir)
            for n in range(3000):
                log.note("Knopf", f"Nummer {n}")
                if n % 300 == 0:
                    time.sleep(.02)
            log.close()
        files = list(self.dir.glob("*.log"))
        self.assertLessEqual(len(files), activity.KEEP_RUNS * 2 + 1)
        self.assertTrue(log.file.with_name(log.file.stem + "_davor.log").is_file())
        self.assertIn("Nummer 2999", log.file.read_text(encoding="utf-8"))

    def test_never_disturbs(self):
        self.dir.write_text("hier liegt eine Datei", encoding="utf-8")       # Ordner lässt sich nicht anlegen
        log = activity.Log(self.dir)
        log.note("Knopf", "x")
        log.close()
        self.assertFalse(log._thread.is_alive())

    def test_user_names_in_paths_are_hidden(self):
        log = activity.Log(self.dir)
        log.note("Start", r"Ordner C:\Users\Maxine\Documents\mod")
        log.close()
        self.assertNotIn("Maxine", log.file.read_text(encoding="utf-8"))

    def test_note_is_fast(self):
        log, t = activity.Log(self.dir), time.perf_counter()
        for n in range(5000):
            log.note("Taste", "x")
        self.assertLess(time.perf_counter() - t, .5)
        log.close()

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_monitors(self):
        got = winhelp.monitors()
        self.assertTrue(got and got[0][4] and got[0][2] > got[0][0])


if __name__ == "__main__":
    unittest.main()

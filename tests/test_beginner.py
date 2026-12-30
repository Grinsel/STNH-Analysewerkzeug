"""Anfänger-Modus: Kein Fall bleibt stecken. Start: python -m unittest discover tests"""
import sys
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import beginner  # noqa: E402
import cases  # noqa: E402
import gui  # noqa: E402
import myreports  # noqa: E402
import pullcase  # noqa: E402
import tellrepo  # noqa: E402
import whose  # noqa: E402
from appcase import AppCase  # noqa: E402


class Beginner(AppCase):
    def test_every_field_can_be_reached_in_the_smallest_window(self):
        app, b = self.app, self.app.beginner
        app.cfg.update(mod_root="", game_root="")
        app.var_mod.set("")
        app.var_game.set("")
        app.set_mode("anfaenger")
        app.deiconify()
        app.geometry("%dx%d" % app.minsize())
        for step in range(4):
            b.go(step)
            for _ in range(8):
                app.update()
            page = b.pages[step]
            low = max(w.winfo_y() + w.winfo_height() for w in page.pack_slaves())
            self.assertGreaterEqual(page.winfo_height(), max(w.winfo_y() + w.winfo_reqheight() for w in page.pack_slaves()) - 2, step)      # nichts wird gequetscht oder abgeschnitten
            self.assertTrue(b.scroll.scrolls() or low <= b.scroll.winfo_height(), step)
        b.go(0)
        for _ in range(8):
            app.update()
        self.assertTrue(b.scroll.scrolls())
        b.scroll.canvas.yview_moveto(1)
        app.update()
        last = b.pages[0].pack_slaves()[-1]
        self.assertLessEqual(last.winfo_rooty() + last.winfo_height(), b.nav.winfo_rooty())

    def setUp(self):
        super().setUp()
        self.app.set_mode("anfaenger")
        self.b, self.r = self.app.beginner, self.app.report_page

    def write(self):
        self.r.vars["title"].set("Event window shows no name")
        self.app._set_text(self.b.txt, "The window has an empty space where the name should be.")
        self.b._to_app(self.b.txt.get("1.0", "end").strip())

    def test_a_missing_version_can_be_typed_here(self):
        app, b, r = self.app, self.b, self.r
        app.version = ""
        self.write()
        r.vars["mod_version"].set("")
        b.go(2)
        self.assertTrue(b.row_version.winfo_manager())
        self.assertIn("Noch nicht melden", b.lbl_light.cget("text"))
        for part in ("2", "2f84", "2f84d094"):
            b.cmb_version.set(part)
            app.update()
            self.assertTrue(b.row_version.winfo_manager(), part)                              # es verschwindet nicht beim ersten Buchstaben
        self.assertNotIn("Noch nicht melden", b.lbl_light.cget("text"), b.lbl_check.cget("text"))
        self.assertIn("2f84d094", b.txt_prev.get("1.0", "end"))
        self.assertEqual(app.mode, "anfaenger")
        b.next()
        self.assertEqual(b.step, 3)

    def test_the_field_is_only_there_when_needed(self):
        self.write()
        self.r.vars["mod_version"].set("aaaa1111")
        self.b.go(2)
        self.assertFalse(self.b.row_version.winfo_manager())

    def test_a_wrong_link_is_explained_at_the_field(self):
        b, r = self.b, self.r
        self.write()
        b.go(3)
        self.assertEqual(b.lbl_link.cget("text"), "")                                         # nicht schimpfen, bevor jemand etwas getan hat
        with mock.patch.object(tellrepo, "after_forum") as goes_on:
            for link, says in (("", "fehlt noch"), ("https://discord.gg/pdg", "Einladung"), ("https://example.org/x", "kein Link zu einem Beitrag")):
                r.var_link.set(link)
                b.btn_next.invoke()
                self.assertIn(says, b.lbl_link.cget("text"))
                self.assertIn(beginner.EXAMPLE, b.lbl_link.cget("text"))
                r.link_entered()
                self.assertEqual(r._saved_link, "")
            goes_on.assert_not_called()
            r.var_link.set(beginner.EXAMPLE)
            self.assertEqual(b.lbl_link.cget("text"), "")
            b.btn_next.invoke()
            goes_on.assert_called_once()

    def test_one_button_ends_it(self):
        """„✓ Bericht abschließen“ zeigt einmal die Vorschau fürs Berichte-Repo und geht danach von selbst zur Liste. Enter im Feld tut dasselbe."""
        app, b, r = self.app, self.b, self.r
        texts, todo = [], [b.pages[3]]
        while todo:
            w = todo.pop()
            todo += w.winfo_children()
            if isinstance(w, ttk.Button):
                texts.append(w.cget("text"))
        self.assertNotIn("✓ Fertig", texts)
        for way in (b.btn_next.invoke, lambda: (b.ent_link.focus_force(), app.update(), b.ent_link.event_generate("<Return>"))):
            app.deiconify()
            self.write()
            b.go(3)
            app.update()
            r.var_link.set(beginner.EXAMPLE)
            win, shown = tk.Toplevel(app), []
            app._tellrepo = win
            with mock.patch.object(tellrepo, "after_forum", lambda a: shown.append(1) or True):
                way()
                app.update()
                self.assertEqual((len(shown), b.listed), (1, False))
                win.destroy()
                for _ in range(3):
                    app.update()
                self.assertEqual((len(shown), b.listed), (1, True))      # nicht noch einmal gefragt
            b.go(0)
            app.new_case()

    def none(self):
        """Ein Rechner ohne Stellaris, ohne die Mod, ohne Spielstände."""
        app = self.app
        for v in (app.var_mod, app.var_game):
            v.set("")
        app.cfg.update(mod_root="", game_root="", save_root=str(app.CASES.parent / "nichts"), log_dir="")
        app.version = ""
        for k in ("mod_version", "game_version", "game_mode"):
            self.r.vars[k].set("")
        self.r.edition = ""
        self.b.go(0)

    def test_every_reason_stands_at_its_field(self):
        app, b, r = self.app, self.b, self.r
        for name, before, after in (("edition", lambda: app.cfg.update(ask_edition=True), lambda: app.cfg.update(ask_edition=False)),
                                    ("title", lambda: None, lambda: r.vars["title"].set("Window is empty")),
                                    ("text", lambda: None, lambda: app._set_text(b.txt, "Nothing there"))):
            before()
            b.go(0)
            head, field = b.needs[name]
            with mock.patch.object(field, "focus_set") as there:                              # im unsichtbaren Fenster gibt es keine Schreibmarke
                b.btn_next.invoke()
            there.assert_called_once()
            self.assertEqual((b.step, b._needed), (0, name))
            self.assertIn("⚠", str(head.cget("text")))
            after()
            b._fine()
            self.assertNotIn("⚠", str(head.cget("text")))
        with mock.patch.object(app, "start_bug_search") as search:
            b.btn_next.invoke()
        search.assert_called_once()
        self.assertEqual(b.step, 1)

    def test_a_click_while_something_runs_is_answered(self):
        self.write()
        self.app._busy = True
        with mock.patch.object(beginner.settings, "folder_ok", lambda *a: True), mock.patch("refuse.Note") as note, mock.patch.object(self.app, "winfo_viewable", lambda: 1):
            self.b.next()
        self.app._busy = False
        self.assertEqual(self.b.step, 0)
        self.assertIn("laufende Arbeit", note.call_args[0][1])

    def test_from_the_first_field_to_the_report_without_any_folder(self):
        app, b, r = self.app, self.b, self.r
        self.none()
        self.assertTrue(b.lbl_anyway.winfo_manager())
        self.assertTrue(b.lbl_mode.winfo_manager())
        r._mode_boxes[0].current(0)
        r._mode_chosen(r._mode_boxes[0])
        self.assertFalse(b.lbl_mode.winfo_manager())
        r.vars["title"].set("Event window shows no name")
        app._set_text(b.txt, "The window has an empty space.")
        with mock.patch.object(app, "start_bug_search") as search:
            b.btn_next.invoke()
        search.assert_not_called()                                                            # es gibt nichts zu durchsuchen
        self.assertEqual(b.step, 1)
        self.assertTrue(b.row_own.winfo_manager())
        self.assertIn("nicht auf diesem Rechner", b.lbl_found.cget("text"))
        b.btn_next.invoke()
        self.assertEqual((b.step, b._needed), (1, "own"))
        b.cmb_own.current(1)
        b._own_edition()
        b.btn_next.invoke()
        self.assertEqual((b.step, b._needed), (1, "mod_version"))
        r.vars["mod_version"].set("287b59")
        r.vars["game_version"].set("v4.6.2")
        self.assertEqual(b._needed, "")
        b.btn_next.invoke()
        self.assertEqual(b.step, 2)
        self.assertTrue(r.public)                                                             # ins richtige Forum
        self.assertNotIn("Noch nicht melden", b.lbl_light.cget("text"), b.lbl_check.cget("text"))
        b.btn_next.invoke()
        self.assertEqual(b.step, 3)
        self.assertIn("stnh_bugs_forum", b.lbl_where.cget("text"))
        built = r.build()
        self.assertEqual((built.edition, built.mod_version, tellrepo.missing(built)), ("public", "287b59", []))
        self.assertIn("287b59 (release)", tellrepo.body(built, []))

    def reported(self, no=0):
        self.write()
        self.r.vars["mod_version"].set("aaaa1111")
        self.r.var_link.set(beginner.EXAMPLE)
        self.r.link_entered()
        if no:
            self.app._report, self.app._sent, self.app._belongs = f"{pullcase.REPO}/issues/{no}", True, whose.OWN
        self.app.save_case()
        return self.app.case_id()

    def test_finished_reports_stand_in_the_list(self):
        app, b, r = self.app, self.b, self.r
        app.set_repo_too(False)                              # sonst käme vorher die Vorschau fürs Berichte-Repo
        old = self.reported()
        b.new()
        r.vars["title"].set("Second one")
        app._set_text(b.txt, "Another thing is broken")
        b._to_app("Another thing is broken")
        app.save_case()
        case = app.case_id()
        b.go(3)
        b._label()
        self.assertEqual((b.btn_next.cget("text"), str(b.btn_next.cget("state"))), ("✓ Bericht abschließen", "normal"))
        with mock.patch.object(beginner.refuse, "why") as why:                                # noch nicht gemeldet: bleibt hier, mit Grund
            b.btn_next.invoke()
        why.assert_called_once()
        self.assertEqual((b.step, b.listed), (3, False))
        r.var_link.set(beginner.EXAMPLE[:-1] + "1")
        b.btn_next.invoke()
        page = b.list_page
        self.assertTrue(b.listed)
        self.assertEqual((page.tree.get_children(), page.tree.selection()), ((case, old), (case,)))      # der neue oben und markiert
        self.assertIn("Second one", page.lbl_done.cget("text"))
        self.assertEqual((page.tree.set(case, "title"), page.tree.set(case, "status"), page.tree.set(case, "where")), ("Second one", "gemeldet", "Discord"))
        self.assertFalse(b.nav.winfo_manager())
        self.assertFalse(app.has_content() or b.txt.get("1.0", "end").strip())                # leer für den nächsten
        page.begin()
        self.assertEqual((b.listed, b.step, bool(b.nav.winfo_manager())), (False, 0, True))

    def test_what_the_list_can_do(self):
        app, b = self.app, self.b
        here = self.reported()
        b.new()
        there = self.reported(77)
        b.new()
        b.show_list()
        page = b.list_page
        self.assertIn("Nr. 77", page.tree.set(there, "where"))
        states = lambda: [str(x.cget("state")) for x in (page.btn_open, page.btn_talk, page.btn_post, page.btn_report, page.btn_tell)]
        page.tree.selection_set(there)
        page.look()
        self.assertEqual(states(), ["normal"] * 4 + ["disabled"])
        page.tree.selection_set(here)
        page.look()
        self.assertEqual(states(), ["normal"] * 3 + ["disabled", "normal"])                   # fehlt noch im Berichte-Repo
        with mock.patch.object(myreports.tellrepo, "show", lambda a: None) as _:
            page.tell()
        self.assertEqual(app.case_id(), here)
        page.open()
        self.assertEqual((b.listed, b.step), (False, 0))
        self.assertIn("empty space", b.txt.get("1.0", "end"))
        b.show_list()
        b.btn_list.invoke()                                                                   # zurück zum offenen Bericht
        self.assertFalse(b.listed)

    def test_only_own_cases(self):
        c = lambda i, **k: cases.Case(str(i), file=Path(k.pop("at", "faelle")) / f"{i}.json", **k)
        got = myreports.own([c(1), c(2, report="x"), c(3, report="x", sent=True), c(4, report="x", belongs="other"), c(5, kind="suggestion"), c(6, at="_archiv")])
        self.assertEqual([x.id for x in got], ["4", "3", "1"])

    def test_discard_only_what_is_not_reported(self):
        app, b = self.app, self.b
        with mock.patch.object(beginner.refuse, "why") as why:
            b.discard()                                                                       # nichts da
            why.assert_called_once()
        self.write()
        app.save_case()
        draft = app.CASES / f"{app.case_id()}.json"
        for yes in (False, True):
            with mock.patch.object(gui.messagebox, "askyesno", lambda *a, yes=yes, **k: yes), mock.patch.object(gui.winhelp, "recycle", lambda paths: [p.unlink() for p in paths if p.is_file()] or True):
                b.btn_discard.invoke()
            self.assertEqual((draft.is_file(), bool(b.txt.get("1.0", "end").strip())), (not yes, not yes))
        case = self.reported()
        with mock.patch.object(gui.refuse, "why") as why:
            b.btn_discard.invoke()
        self.assertIn("schon gemeldet", why.call_args[0][1])
        self.assertTrue((app.CASES / f"{case}.json").is_file())

    def test_the_example_is_a_link_we_accept(self):
        self.assertTrue(cases.DISCORD_LINK.fullmatch(beginner.EXAMPLE))


if __name__ == "__main__":
    unittest.main()

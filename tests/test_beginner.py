"""Anfänger-Modus: Kein Fall bleibt stecken. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import beginner  # noqa: E402
import cases  # noqa: E402
import tellrepo  # noqa: E402
from appcase import AppCase  # noqa: E402


class Beginner(AppCase):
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
                b.btn_finish.invoke()
                self.assertIn(says, b.lbl_link.cget("text"))
                self.assertIn(beginner.EXAMPLE, b.lbl_link.cget("text"))
                r.link_entered()
                self.assertEqual(r._saved_link, "")
            goes_on.assert_not_called()
            r.var_link.set(beginner.EXAMPLE)
            self.assertEqual(b.lbl_link.cget("text"), "")
            b.btn_finish.invoke()
            goes_on.assert_called_once()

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

    def test_the_example_is_a_link_we_accept(self):
        self.assertTrue(cases.DISCORD_LINK.fullmatch(beginner.EXAMPLE))


if __name__ == "__main__":
    unittest.main()

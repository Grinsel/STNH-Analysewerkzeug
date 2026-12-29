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

    def test_the_example_is_a_link_we_accept(self):
        self.assertTrue(cases.DISCORD_LINK.fullmatch(beginner.EXAMPLE))


if __name__ == "__main__":
    unittest.main()

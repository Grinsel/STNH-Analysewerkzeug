"""Führt der Knopf zum Forum ins richtige? Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import beginner  # noqa: E402
import cases  # noqa: E402
import report as rp  # noqa: E402
from appcase import AppCase  # noqa: E402


class Forum(AppCase):
    def test_each_edition_has_its_own_forum(self):
        app, page, b = self.app, self.app.report_page, self.app.beginner
        app.set_mode("anfaenger")
        for edition, name in (("beta", "stnh-beta-forum"), ("public", "stnh_bugs_forum")):
            page.edition = edition
            b.go(3)
            with self.subTest(edition=edition), mock.patch.object(page, "show_post") as show:
                self.assertIn(name, b.btn_forum.cget("text"))
                self.assertIn(name, b.lbl_where.cget("text"))
                b.btn_forum.invoke()
                show.assert_called_once_with(rp.FORUMS[edition])
                page.preview()
                self.assertTrue(page.btn_forum.winfo_manager())

    def test_the_links_are_real_ones(self):
        self.assertTrue(all(cases.DISCORD_LINK.fullmatch(x) for x in rp.FORUMS.values()))

    def test_the_invitation_opens_in_the_browser(self):
        b = self.app.beginner
        button = next(w for w in b.btn_forum.master.winfo_children() if w is not b.btn_forum)
        with mock.patch.object(beginner.webbrowser, "open") as go:
            button.invoke()
        go.assert_called_once_with("https://discord.gg/pdg")


if __name__ == "__main__":
    unittest.main()

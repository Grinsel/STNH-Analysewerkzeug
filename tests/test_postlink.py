"""Beiträge in Discord öffnen: App, Browser, Protokoll. Kein Test öffnet wirklich etwas. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import outlets  # noqa: E402
import pages  # noqa: E402
import postlink  # noqa: E402
import reposync  # noqa: E402
from appcase import AppCase  # noqa: E402

POST, ISSUE = "https://discord.com/channels/1/2", "https://github.com/Spock55000/stnh-reports/issues/5"


class Opening(AppCase):
    def setUp(self):
        super().setUp()
        self.app_says, self.browser_can, self.opened, self.notes = "", True, [], []
        for target, name, new in ((pages.winhelp, "open_in_discord", lambda link: self.opened.append(("app", link)) or self.app_says),
                                  (pages.webbrowser, "open", lambda link: self.opened.append(("browser", link)) or self.browser_can),
                                  (self.app.activity, "note", lambda kind, text="": self.notes.append((kind, text)))):
            p = mock.patch.object(target, name, new)
            p.start()
            self.addCleanup(p.stop)
        self.r = self.app.report_page

    def note(self):
        self.assertNotIn("channels", str(self.notes))        # der Link steht nie im Protokoll
        return next(text for kind, text in reversed(self.notes) if kind == "Discord")

    def test_the_app_first(self):
        self.r.show_post(POST)
        self.assertEqual(self.opened, [("app", POST)])
        self.assertIn("App", self.note())
        self.assertIn("Geöffnet in Discord", self.app.var_info.get())

    def test_the_note_leads_to_the_browser(self):
        self.app.geometry("900x700+0+0")
        self.app.deiconify()
        self.app.update()
        self.r.show_post(POST)
        self.app._refused.btn.invoke()
        self.assertEqual(self.opened, [("app", POST), ("browser", POST)])
        self.assertIn("so gewählt", self.note())
        self.assertFalse(self.app._refused.winfo_exists())

    def test_without_the_app(self):
        self.app_says = "Fehler 1155"
        self.r.show_post(POST)
        self.assertEqual([x for x, _ in self.opened], ["app", "browser"])
        self.assertIn("Fehler 1155", self.note())
        self.browser_can = False
        self.r.show_post(POST)
        self.assertIn("ging nicht", self.note())
        self.assertIn("nicht öffnen", self.app.var_info.get())

    def test_the_setting_and_the_right_click(self):
        app = self.app
        app.show_settings("cases")
        win = app._settings
        self.assertEqual(win.cmb_place.current(), 0)
        win.cmb_place.current(1)
        win.cmb_place.event_generate("<<ComboboxSelected>>")
        app.update()
        self.assertEqual(app.cfg[outlets.PLACE], outlets.BROWSER)
        win.close()
        self.r.show_post(POST)
        m = postlink.menu(app, lambda: POST)
        m.invoke(0)
        m.invoke(1)
        self.assertEqual([x for x, _ in self.opened], ["browser", "app", "browser"])      # der Rechtsklick geht vor
        self.assertIsNone(postlink.menu(app, lambda: ""))

    def test_a_report_is_shown_on_the_page(self):
        app, web = self.app, "https://spock55000.github.io/stnh-reports/report/5.html"
        self.r.show_post(ISSUE)                              # noch nicht in der Liste: Die Seite gibt es vielleicht noch nicht
        app.repo.take([{"number": 5, "kind": "bug", "title": "A"}, {"number": 9, "kind": "test plan", "title": "B"}], "")
        self.r.show_post(ISSUE)
        self.r.show_post(ISSUE, write=True)                  # dort soll etwas eingefügt werden
        self.assertEqual([x for _, x in self.opened], [ISSUE, web, ISSUE])
        self.assertTrue(postlink.page(app, 9).endswith("/report/9.html"))
        self.assertEqual(reposync.Store(app.repo.file).listed, {5, 9})      # auch beim nächsten Start
        self.opened.clear()
        app._report = ISSUE
        self.r.open_report()
        m = postlink.menu(app, self.r.report_link)
        m.invoke(0)
        m.invoke(1)
        self.assertEqual([x for _, x in self.opened], [web, web, ISSUE])


if __name__ == "__main__":
    unittest.main()

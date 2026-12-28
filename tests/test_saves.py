"""Derselbe Spielstand in mehreren Fällen: verlinken statt hochladen (pages.py, report.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import casefiles  # noqa: E402
import gui  # noqa: E402
import report as rp  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_attach import PLAYERS  # noqa: E402

LINK, OTHER = "https://discord.com/channels/265897918752489472/1086291862945546300", "https://discord.com/channels/265897918752489472/1086291862945546301"


class Uploads(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.files = casefiles.CaseFiles(Path(app.CASES).parent / "fallordner")
        self.sav = Path(app.CASES).parent / "autosave.sav"
        self.write("alt")

    def wait(self, done):
        end = time.time() + 10

        def poll():
            self.app.quit() if done() or time.time() > end else self.app.after(20, poll)
        self.app.after(20, poll)
        self.app.mainloop()
        self.assertTrue(done())

    def write(self, text):
        with zipfile.ZipFile(self.sav, "w") as z:
            z.writestr("meta", 'version="v4.6.2"\nname="Undine"\ndate="2250.01.01"\n')
            z.writestr("gamestate", PLAYERS + text)

    def case(self, title, link="", status="gemeldet", edition=None):
        """Fall mit diesem Spielstand anlegen und offen lassen."""
        app, r = self.app, self.app.report_page
        app.new_case()
        app.txt_desc.insert("1.0", title)
        r.vars["title"].set(title)
        if edition:
            r.edition = edition
        r.add_save(self.sav)
        app.sync_files()
        if link:
            r.load_status(status, link)
        app.save_case()
        app.refresh_cases()
        return app.case_id()

    def test_offered_only_for_a_reported_case(self):
        r = self.app.report_page
        self.case("Erster", LINK, status="Entwurf")
        self.case("Öffentlich", LINK, edition="public")
        self.case("Zweiter")
        self.assertEqual((r.known_saves, r.chk_upload.winfo_manager()), ({}, ""))
        self.case("Gemeldet", LINK)
        self.case("Dritter")
        self.assertEqual([(c.title, link) for c, link in r.known_saves.values()], [("Gemeldet", LINK)])
        self.assertEqual(r.chk_upload.winfo_manager(), "pack")
        self.assertIn("save `autosave.sav`", r.build().body())                                # nur ein Angebot
        self.write("anderer Inhalt, gleicher Name")
        self.case("Vierter")
        self.assertEqual(r.known_saves, {})

    def test_link_instead_of_upload(self):
        app, r = self.app, self.app.report_page
        self.case("Gemeldet", LINK)
        cid = self.case("Zweiter")
        r.var_upload.set(True)
        r._link_saves()
        body = r.build().body()
        self.assertIn(f"**Save:** `autosave.sav` is the same file as in {LINK}", body)
        self.assertNotIn("save `autosave.sav`", body)
        self.assertEqual(r.lbl_upload.winfo_manager(), "pack")                                # dort können noch Namen stehen
        folder = rp.make_package(r.build(), Path(app.CASES).parent / "pakete")
        self.assertEqual([p.name for p in folder.glob("*.sav")], [])
        app.new_case()
        self.assertEqual((r.save_links, r.chk_upload.winfo_manager()), ({}, ""))
        app.open_case_file(app.CASES / f"{cid}.json")
        self.assertEqual(list(r.save_links.values()), [LINK])                                 # bleibt beim Fall
        self.assertTrue(r.var_upload.get())
        r.var_upload.set(False)
        r._link_saves()
        self.assertIn("save `autosave.sav`", r.build().body())

    def test_a_case_that_links_itself_points_to_the_first_post(self):
        r = self.app.report_page
        self.case("Gemeldet", LINK)
        cid = self.case("Zweiter", OTHER)
        r.var_upload.set(True)
        r._link_saves()
        (self.app.CASES / f"{next(iter(r.known_saves.values()))[0].id}.json").unlink()        # der erste Fall ist inzwischen gelöscht
        self.app.refresh_cases()
        self.assertEqual(json.loads((self.app.CASES / f"{cid}.json").read_text(encoding="utf-8"))["bugreport"]["save_links"], {str(self.sav): LINK})
        self.case("Dritter")
        self.assertEqual([link for _, link in r.known_saves.values()], [LINK])

    def test_the_attached_state_is_uploaded_not_the_overwritten_autosave(self):
        app, r = self.app, self.app.report_page
        self.case("Erster")
        self.write("neu")
        folder = rp.make_package(r.build(), Path(app.CASES).parent / "pakete")
        with zipfile.ZipFile(folder / "autosave.sav") as z:
            self.assertTrue(z.read("gamestate").endswith(b"alt"))

    def test_attachments_come_from_the_background(self):
        app, r = self.app, self.app.report_page
        self.case("Erster")
        r._step = next(i for i, (_, what) in enumerate(r._steps()) if callable(what))
        at = r._step
        with mock.patch.object(gui.pages.winhelp, "copy_files", return_value=True) as copied:
            r.next_step()
            self.assertTrue(r._packing)
            self.assertEqual(str(r.btn_step.cget("state")), "disabled")
            r.next_step()                                                                     # noch einmal drücken ändert nichts
            self.wait(lambda: not r._packing)
            self.assertEqual((r._step, [p.name for p in copied.call_args.args[0]], copied.call_count), (at + 1, ["autosave.sav"], 1))
            r._step = at
            r.next_step()
            app.new_case()                                                                    # inzwischen ein anderer Fall: nichts kopieren
            self.wait(lambda: not r._packing)
            self.assertEqual((r._step, copied.call_count), (at, 1))
        self.assertEqual(self.dialogs, [])

    def test_a_save_that_cannot_be_cleaned_stays_out(self):
        r = self.app.report_page
        with zipfile.ZipFile(self.sav, "w") as z:
            z.writestr("meta", 'version="v4.6.2"\nname="Undine"\ndate="2250.01.01"\n')
            z.writestr("gamestate", "country=1")
        self.case("Erster")
        got = []
        with mock.patch.object(gui.pages.webbrowser, "open") as opened:
            r._make_package(got.append)
            self.wait(lambda: got)
        self.assertEqual(rp.attachments(got[0][0]), [])
        self.assertIn("autosave.sav", self.dialogs[-1]["message"])
        self.assertEqual(self.dialogs[-1]["type"], "yesno")
        opened.assert_not_called()                                                            # erst mit einem Ja

    def test_text_errors_need_no_save(self):
        app, r = self.app, self.app.report_page
        for desc, missing in (("Der Text im Fenster fehlt", False), ("Das Schiff fliegt nicht", True)):
            app.new_case()
            app.txt_desc.insert("1.0", desc)
            r.vars["title"].set("T")
            r.preview()
            self.assertEqual("Spielstand fehlt" in r.lbl_check.cget("text"), missing, desc)

    def test_no_save_by_itself_for_text_errors(self):
        app, r = self.app, self.app.report_page
        with mock.patch.object(r, "add_newest_save") as newest, mock.patch.object(r, "translate"):
            for desc, kind, calls in (("Der Text im Fenster fehlt", "", 0), ("Das Schiff fliegt nicht", "", 1), ("Das Schiff fliegt nicht", "text", 1), ("Der Text im Fenster fehlt", "event", 2)):
                app.new_case()
                app.txt_desc.insert("1.0", desc)
                r.set_kind(kind)
                r.from_bugsearch()
                self.assertEqual(newest.call_count, calls, (desc, kind))
            self.case("Der Text im Fenster fehlt")
            r.from_bugsearch()
            self.assertEqual(r.saves, [self.sav])                                             # ein angehängter bleibt

    def test_merge_only_after_yes(self):
        app = self.app
        with mock.patch.object(casefiles, "_share", lambda *a: False):
            self.case("Erster")
            self.case("Zweiter")
        self.assertEqual(len(app.files.doubles()), 1)
        for yes, left in ((False, 1), (True, 0)):
            with mock.patch.object(gui.messagebox, "askyesno", lambda *a, **k: yes):
                app.merge_saves()
            self.assertEqual(len(app.files.doubles()), left)
        with mock.patch.object(gui.messagebox, "showinfo") as told:
            app.merge_saves()
        told.assert_called_once()


if __name__ == "__main__":
    unittest.main()

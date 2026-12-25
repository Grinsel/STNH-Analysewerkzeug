"""Tests für mehrere Bilder je Fall. Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bugsearch  # noqa: E402
import casefiles  # noqa: E402
import cases  # noqa: E402
import pages  # noqa: E402
from appcase import AppCase  # noqa: E402


class Images(unittest.TestCase):
    def test_prompt_names_every_image(self):
        make = lambda *i: bugsearch.build_bug_prompt("Fehler", "Kontext", True, images=list(i))
        self.assertNotIn("beigefügt", make())
        self.assertIn("einen Screenshot des Fehlers beigefügt: a.png", make("a.png"))
        text = make("a.png", "b.png")
        self.assertIn("2 Bilder zum Fehler beigefügt:\n- a.png\n- b.png", text)
        self.assertIn("alle mit dem Read-Werkzeug", text)

    def test_case_folder_note_asks_to_look(self):
        with tempfile.TemporaryDirectory() as tmp:
            pics = [Path(tmp) / n for n in ("a.png", "B.JPG", "x.sav")]
            for p in pics:
                p.write_bytes(b"x")
            files = casefiles.CaseFiles(Path(tmp) / "f")
            files.sync("1", pics)
            self.assertIn("Bilder des Testers: B.JPG, a.png. Sieh dir alle", files.note("1"))
            files.sync("1", pics[2:])
            self.assertNotIn("Bilder des Testers", files.note("1"))


class IntoTheReport(AppCase):
    """Bilder der Fehlersuche kommen von selbst in den Bericht, aber nur einmal."""

    def setUp(self):
        super().setUp()
        a = self.app
        a._auto_read = lambda *x: None
        self.pics = [a.CASES.parent / n for n in ("a.png", "b.png")]
        a.show_image = lambda p: a.var_image.set(str(p or ""))
        for p in self.pics:
            p.write_bytes(p.name.encode())

    def look(self):
        self.app.main.select(self.app.page_rep)
        self.app._tab_changed()

    def reopen(self):
        a = self.app
        a.save_case()
        f = a.CASES / f"{a.case_id()}.json"
        a.new_case()
        a.main.select(a.page_bug)
        a._load_case(f)
        return f

    def test_pictures_come_by_themselves(self):
        a = self.app
        for p in self.pics:
            a.set_image(p)
        self.assertEqual(a.report_page.shots, [])
        self.look()
        self.assertEqual(a.report_page.shots, self.pics)
        self.assertEqual(a.images, self.pics)

    def test_removed_ones_stay_away(self):
        a, r = self.app, self.app.report_page
        for p in self.pics:
            a.set_image(p)
        self.look()
        r.lst_shots.selection_set(0, "end")
        r._remove(r.lst_shots, r.shots)
        self.look()
        self.assertEqual(r.shots, [])
        self.reopen()
        self.look()
        self.assertEqual((r.shots, a.images), ([], self.pics))
        a.new_case()                                         # der nächste Fall fängt wieder von vorn an
        a.set_image(self.pics[0])
        self.look()
        self.assertEqual(r.shots, self.pics[:1])

    def test_old_and_reported_cases(self):
        a, r = self.app, self.app.report_page
        a.set_image(self.pics[0])
        f = self.reopen()
        d = json.loads(f.read_text(encoding="utf-8"))
        del d["bugreport"]["shots_own"]                     # Fall aus einer älteren Version
        for status, want in (("gemeldet", 0), ("Entwurf", 1), ("", 1)):
            f.write_text(json.dumps(d | {"status": status}), encoding="utf-8")
            a.main.select(a.page_bug)
            a._load_case(f)
            self.look()
            self.assertEqual(len(r.shots), want, status)

    def test_later_ones_follow_until_the_list_is_changed(self):
        a, r = self.app, self.app.report_page
        a.set_image(self.pics[0])
        self.look()
        a.main.select(a.page_bug)
        a.set_image(self.pics[1])
        self.look()
        self.assertEqual(r.shots, self.pics)
        self.assertIn("1 Bild aus der Fehlersuche", a.var_info.get())
        self.reopen()
        third = self.pics[0].with_name("c.png")
        third.write_bytes(b"c")
        a.set_image(third)
        self.look()
        self.assertEqual(len(r.shots), 3)                    # auch nach dem Laden
        r.lst_shots.selection_set(0)
        r._remove(r.lst_shots, r.shots)
        fourth = third.with_name("d.png")
        fourth.write_bytes(b"d")
        a.set_image(fourth)
        self.look()
        self.assertEqual(len(r.shots), 2)                    # jetzt bestimmt der Tester
        self.reopen()
        self.look()
        self.assertEqual(len(r.shots), 2)

    def test_own_file_and_reported(self):
        a, r = self.app, self.app.report_page
        a.set_image(self.pics[0])
        self.look()
        r.set_status("gemeldet")
        a.set_image(self.pics[1])
        self.look()
        self.assertEqual(r.shots, self.pics[:1])
        r.set_status("Entwurf")
        with mock.patch.object(pages.filedialog, "askopenfilenames", return_value=[str(self.pics[1])]):
            r.pick_shots()
        self.assertTrue(r.shots_own)

    def test_lists_from_before(self):
        for rep, images, want in (({}, ["a"], False), ({"shots": ["a"]}, ["a"], False), ({"shots": ["a"], "shots_used": True}, ["a", "b"], True), ({"shots": [], "shots_used": True}, ["a"], True),
                                  ({"shots": ["a"], "shots_own": False}, ["b"], False)):
            self.assertEqual(cases.shots_own(rep, images), want, rep)

    def test_case_opened_while_the_report_is_showing(self):
        a = self.app
        a.set_image(self.pics[0])
        f = self.reopen()
        a.new_case()
        self.look()
        a._load_case(f)
        self.assertEqual(len(a.report_page.shots), 1)
        self.assertTrue(a.autosave.dirty)                    # wird also gespeichert


if __name__ == "__main__":
    unittest.main()

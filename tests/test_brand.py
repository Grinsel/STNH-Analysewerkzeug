"""Name, Zeichen und Verknüpfung (brand.py). Start: python -m unittest discover tests"""
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import brand  # noqa: E402
import gui  # noqa: E402
import look  # noqa: E402
import settings  # noqa: E402
import sweep  # noqa: E402
from appcase import AppCase  # noqa: E402


class Files(unittest.TestCase):
    def test_every_picture_is_there(self):
        for which in brand.FILES:
            for end, start in ((".ico", b"\0\0\1\0"), (".png", b"\x89PNG"), ("-klein.png", b"\x89PNG")):
                self.assertTrue(brand.path(which, end).read_bytes().startswith(start), (which, end))

    def test_unknown_choice(self):
        self.assertEqual([brand.chosen(c) for c in ({}, {"icon": "ring"}, {"icon": "midas"}, {"icon": 3})], ["cross", "ring", "cross", "cross"])

    def test_the_names_are_what_they_stand_for(self):
        for name, words, _ in brand.LONG:
            self.assertEqual(name.replace(".", ""), "".join(w[0] for w in words.split() if w != "&"), name)

    def test_shortcut_starts_the_tool_without_a_black_window(self):
        with mock.patch.object(brand.shutil, "which", lambda n: {"pyw": r"C:\\Windows\\pyw.exe"}.get(n)), \
                mock.patch.object(brand.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "C:/Desktop/ARGUS (STNH).lnk", "")) as run:
            self.assertEqual(brand.shortcut("ring"), "C:/Desktop/ARGUS (STNH).lnk")
        env = run.call_args.kwargs["env"]
        self.assertTrue(env["ARGUS_EXE"].endswith("pyw.exe"))
        self.assertTrue(env["ARGUS_ARGS"].startswith("-3 ") and "STNH Loc Scanner.pyw" in env["ARGUS_ARGS"])
        self.assertTrue(env["ARGUS_ICON"].endswith("argus-ring.ico,0"))
        with mock.patch.object(brand.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "kein Zugriff\nmehr")), self.assertRaisesRegex(OSError, "^kein Zugriff$"):
            brand.shortcut("ring")


class InTheTool(AppCase):
    def test_title_header_and_choice(self):
        app = self.app
        self.assertTrue(app.title().startswith(f"A.R.G.U.S. {gui.VERSION} – "))
        app.set_theme("starnight", look.ROUND)
        app.header.draw()
        texts = [app.header.itemcget(i, "text") for i in app.header.find_all() if app.header.type(i) == "text"]
        self.assertIn("A.R.G.U.S.", texts)
        self.assertEqual(sum(app.header.type(i) == "image" for i in app.header.find_all()), 1)
        w = settings.Settings(app)
        w.cmb_icon.current(1)
        w.cmb_icon.event_generate("<<ComboboxSelected>>")
        app.update_idletasks()
        self.assertEqual((app.cfg["icon"], gui.load_config()["icon"]), ("ring", "ring"))
        self.assertTrue(str(w.lbl_icon.cget("image")))
        about = brand.About(app, w)
        self.assertEqual(sum(bool(str(x.cget("image"))) for x in about.winfo_children()[0].winfo_children() if "image" in x.keys()), 2)
        w.close()

    def test_starts_without_pictures(self):
        with mock.patch.object(brand, "FOLDER", Path("gibt/es/nicht")):
            self.assertFalse(brand.dress(self.app, "cross", every=True))
            self.app.__dict__.pop("brand_images", None)
            self.assertIsNone(brand.small(self.app, "cross", 32))
            self.app.set_theme("starnight", look.ROUND)
            self.app.header.draw()

    def test_the_big_check_has_its_own(self):
        self.assertTrue(brand.dress(self.app, "cross", every=True))
        w = sweep.Window(self.app)
        self.assertEqual(w.title(), "MIDAS – Großprüfung")
        self.assertTrue(brand.dress(w, "midas"))
        w.destroy()


if __name__ == "__main__":
    unittest.main()

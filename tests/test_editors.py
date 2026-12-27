"""Editor für die Testmod (editors.py). Gestartet wird dabei nichts. Start: python -m unittest discover tests"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import editors as ed  # noqa: E402
from appcase import AppCase  # noqa: E402

REL = "common/a.txt"


class Rules(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def put(self, rel):
        f = self.base / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"")
        return str(f)

    def test_known_places(self):
        npp, code = self.put("pf/Notepad++/notepad++.exe"), self.put("local/Programs/Microsoft VS Code/Code.exe")
        self.put("local/Programs/Microsoft VS Code/bin/code.cmd")
        with mock.patch.dict(os.environ, {"ProgramFiles": str(self.base / "pf"), "ProgramFiles(x86)": "", "LOCALAPPDATA": str(self.base / "local")}):
            self.assertEqual({k: os.path.normcase(v) for k, v in ed.found().items()}, {"Notepad++": os.path.normcase(npp), "Visual Studio Code": os.path.normcase(code)})

    def test_only_a_real_program_on_this_pc(self):
        self.assertTrue(ed.usable(self.put("x y/Mein Editor.exe")))
        for bad in ("", "notepad.exe", self.put("a.cmd"), self.put("a.bat"), self.put("a.txt"), str(self.base / "weg.exe"), "\\\\fremd\\x\\a.exe"):
            self.assertFalse(ed.usable(bad), bad)

    def test_the_call_is_a_list_and_a_file_is_never_a_switch(self):
        for name in ("a b.txt", "-n5.txt", 'mit "x" & calc.txt', "--goto.txt"):
            f = self.base / name
            for exe, line in (("C:/x/notepad++.exe", 7), ("C:/x/Code.exe", 7), ("C:/x/anderer.exe", 7), ("C:/x/notepad++.exe", 0)):
                got = ed.command(exe, f, line)
                self.assertEqual(got[0], exe)
                self.assertTrue(got[-1].startswith(str(self.base)), got)
                self.assertEqual(len(got), 3 if line and "anderer" not in exe else 2)
        self.assertEqual(ed.command("C:/x/notepad++.exe", self.base / "a", 7)[1], "-n7")
        self.assertEqual(ed.command("C:/x/Code.exe", self.base / "a", 7)[1:], ["--goto", f"{self.base / 'a'}:7"])

    def test_nothing_else_is_started(self):
        with mock.patch.object(ed.subprocess, "Popen") as start:
            self.assertRaises(OSError, ed.run, self.put("a.cmd"), self.base / "a.txt")
            start.assert_not_called()
            ed.run(self.put("e.exe"), self.base / "a.txt")
            self.assertIsInstance(start.call_args.args[0], list)
            self.assertNotIn("shell", start.call_args.kwargs)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        mod = Path(self.app.var_mod.get())
        (mod / REL).parent.mkdir(parents=True)
        (mod / REL).write_text("a = 1\n", encoding="utf-8")
        self.page = self.app.testmod_page
        self.page.tm.setup()
        self.page.tm.add_file(mod / REL)
        self.page.refresh()
        self.page.tree.selection_set(REL)

    def test_opens_the_copy_at_the_line(self):
        app, page = self.app, self.page
        app.cfg["editor"] = ed.WINDOWS
        with mock.patch.object(page, "_open") as windows, mock.patch.object(ed, "run") as run:
            page.open_file()
            windows.assert_called_once_with((page.tm.root / REL).resolve())
            app.cfg["editor"] = "C:/x/notepad++.exe"
            app.bug_hits = [SimpleNamespace(art="Objekt", file=REL, line=12, key="a")]
            page.open_file()
            app._last_bug_analysis = f"### Ursache\n`{REL}`, Zeile 34"
            page.open_file()
            self.assertEqual([c.args for c in run.call_args_list], [("C:/x/notepad++.exe", (page.tm.root / REL).resolve(), n) for n in (12, 34)])
            run.side_effect = FileNotFoundError("weg")
            windows.reset_mock()
            page.open_file()                                                                  # die Rückfrage im Test sagt Nein
            windows.assert_not_called()
            self.assertIn("notepad++", str(self.dialogs[-1]).lower())
            with mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
                page.open_file()
            windows.assert_called_once()

    def test_choice_in_the_settings(self):
        app = self.app
        app.show_settings("general")
        win = app._settings
        self.assertEqual(win._editors()[win.cmb_editor.current()][0], ed.OWN)
        exe = Path(app.app_dir) / "Mein.exe"
        exe.write_bytes(b"")
        last = len(win._editors()) - 1
        with mock.patch("settings.filedialog.askopenfilename", lambda **k: str(exe)):
            win._choose_editor(last)
        self.assertEqual((app.cfg["editor"], win.cmb_editor.get()), (str(exe), "Mein"))
        exe.unlink()
        win._show_editor()
        self.assertIn("fehlt", win.cmb_editor.get())
        with mock.patch("settings.filedialog.askopenfilename", lambda **k: str(exe.with_suffix(".cmd"))):
            win._choose_editor(len(win._editors()) - 1)
        self.assertEqual(app.cfg["editor"], str(exe))                                         # abgelehnt, es bleibt beim alten


if __name__ == "__main__":
    unittest.main()

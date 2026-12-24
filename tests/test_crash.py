"""Tests für den Absturzbericht. Start: python -m unittest discover tests"""
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import crash  # noqa: E402
import journal  # noqa: E402


class Crash(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = Path(tmp.name)
        self.debug = self.app / "debug"

    def child(self, code):
        return subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, {str(ROOT)!r}); import crash, faulthandler, os\n"
                               f"r = crash.Run({str(self.debug)!r}, '9.9.9'); print(r.leftovers()); r.start()\n{code}"],
                              capture_output=True, text=True, timeout=60)

    def test_normal_end_leaves_nothing(self):
        self.child("r.stop()")
        self.assertEqual(list(self.debug.iterdir()), [])

    def test_hard_crash_is_kept_with_place(self):
        self.assertNotEqual(self.child("faulthandler._sigsegv()").returncode, 0)
        run = crash.Run(self.debug, "9.9.9")
        self.assertEqual((run.leftovers(), run.leftovers()), (1, 0))        # nur einmal melden
        text = (self.debug / "absturz.log").read_text(encoding="utf-8")
        self.assertIn("Version 9.9.9", text)
        self.assertIn("File \"<string>\"", text)

    def test_killed_from_outside(self):
        self.child("os._exit(1)")
        crash.Run(self.debug, "x").leftovers()
        self.assertIn("von außen beendet", (self.debug / "absturz.log").read_text(encoding="utf-8"))

    def test_second_window_is_no_crash(self):
        run = crash.Run(self.debug, "1")
        run.start()
        self.addCleanup(run.stop)
        self.assertEqual(self.child("r.stop()").stdout.strip(), "0")
        self.assertTrue(run.mark.is_file())

    def test_hang_is_noted_once_and_ends(self):
        seen = []
        run = crash.Run(self.debug, "1", seen.append, hang=.2)
        run.start()
        self.addCleanup(run.stop)
        time.sleep(.5)
        self.assertFalse((self.debug / "haenger.log").exists())             # vor dem ersten Lebenszeichen zählt nichts
        run.beat()
        time.sleep(.8)
        for _ in range(12):
            run.beat()
            time.sleep(.03)
        text = (self.debug / "haenger.log").read_text(encoding="utf-8")
        self.assertEqual(text.count("reagiert seit"), 1)
        self.assertIn("test_hang_is_noted_once_and_ends", text)             # die Stelle, an der das Fenster stand
        self.assertIn("reagiert wieder", text)
        self.assertEqual(len(seen), 1)

    def test_report_has_no_user_names(self):
        self.debug.mkdir()
        entry = "=== 2026-12-24 10:00:0{}  Fall -\n  File \"C:\\Users\\Max Muster\\Desktop\\x.py\", line 1\n{}\\gui.py\n"
        (self.debug / "fehler.log").write_text("\n".join(entry.format(i, self.app) for i in range(5)), encoding="utf-8")
        text = crash.build(self.app, "1.2.3", "Windows 11", "9.0", "10:00:00  Bereit")
        self.assertNotIn("Muster", text)
        self.assertNotIn(str(self.app), text)
        self.assertIn("<Werkzeug>\\gui.py", text)
        self.assertEqual(text.count("=== 2026-12-24"), 3)                   # nur die letzten
        self.assertIn("10:00:04", text)
        self.assertIn("Bereit", text)

    def test_program_errors_name_the_version(self):
        journal.Journal(self.app, "1.2.3").error("", "Traceback x")
        self.assertRegex(crash.last_entries(self.debug / "fehler.log"), r"^=== \d{4}-.*  Version 1\.2\.3, Fall -\nTraceback x")
        self.assertEqual([f.name for f in crash.old_logs(self.app)], ["fehler.log"])

    def test_own_words_stay_after_clearing(self):
        build = lambda: crash.build(self.app, "1", "Windows 11", "9.0")
        self.debug.mkdir()
        (self.debug / "fehler.log").write_text("=== 2026-12-21 10:00:00\nalter Fehler", encoding="utf-8")
        shown = "Ich habe nur gescannt.\n" + build()
        (self.debug / "fehler.log").unlink()
        text = crash.refresh(shown, build())
        self.assertTrue(text.startswith("Ich habe nur gescannt.\nSTNH Werkzeug 1"))
        self.assertNotIn("alter Fehler", text)
        self.assertEqual(text.count("#####"), 3)

    def test_long_entries_are_cut_in_the_middle(self):
        self.debug.mkdir()
        (self.debug / "fehler.log").write_text("=== 2026-12-24 10:00:00\nANFANG" + "x" * 9000 + "ENDE", encoding="utf-8")
        text = crash.last_entries(self.debug / "fehler.log")
        self.assertLess(len(text), 6200)
        self.assertTrue("ANFANG" in text and text.endswith("ENDE") and "gekürzt" in text)


if __name__ == "__main__":
    unittest.main()

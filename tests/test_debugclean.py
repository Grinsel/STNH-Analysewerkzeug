"""Tests für das Aufräumen des Debug-Ordners. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import debugclean as dc  # noqa: E402

A, B, C = "2026-12-23_100000", "2026-12-23_100001", "2026-12-24_090000"


class DebugClean(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name) / "debug"
        for name in (f"{A}_Borg_Event", B, f"{C}_Offener_Fall", "_ohne_fall", "versionen"):
            (self.base / name / "tief").mkdir(parents=True)
            (self.base / name / "tief" / "x.txt").write_bytes(b"x" * 1000)
        for name in ("fehler.log", "index.md", "letzte.txt"):
            (self.base / name).write_text("x", encoding="utf-8")
        self.binned = []
        p = mock.patch.object(dc.winhelp, "recycle", lambda paths: bool(self.binned.extend(paths)) or True)
        p.start()
        self.addCleanup(p.stop)

    def test_list(self):
        got = dc.folders(self.base, {A: "Borg: Event ohne Namen"}, C)
        self.assertEqual([(f.path.name, f.title, f.day, f.size, f.known, f.open) for f in got], [
            (f"{C}_Offener_Fall", "Offener Fall", "24.12.2026", 1000, False, True),
            (B, "ohne Titel", "23.12.2026", 1000, False, False),
            (f"{A}_Borg_Event", "Borg: Event ohne Namen", "23.12.2026", 1000, True, False)])
        self.assertEqual(dc.folders(self.base / "gibt_es_nicht", {}), [])

    def test_open_case_and_other_files_stay(self):
        rows = dc.folders(self.base, {})                                    # beim Auflisten war noch kein Fall offen
        rows += [dc.Folder(self.base / n, n, "") for n in ("fehler.log", "_ohne_fall", "versionen")]
        rows.append(dc.Folder(self.base.parent / f"{A}_woanders", "", ""))
        gone = dc.remove(rows, self.base, C)
        self.assertEqual({p.name for p in self.binned}, {B, f"{A}_Borg_Event"})
        self.assertEqual(len(gone), 2)

    def test_question_names_titles_and_size(self):
        rows = [dc.Folder(self.base, f"Fall {n}", "24.12.2026", 1_048_576) for n in range(12)]
        text = dc.question(rows)
        self.assertIn("• 24.12.2026 – Fall 9  (1,0 MB)", text)
        self.assertNotIn("Fall 10", text)
        self.assertIn("… und 2 weitere Ordner", text)
        self.assertIn("Zusammen 12,0 MB", text)

    def test_sizes(self):
        self.assertEqual([dc.readable(n) for n in (0, 10, 5000, 2_621_440)], ["0 KB", "1 KB", "5 KB", "2,5 MB"])


if __name__ == "__main__":
    unittest.main()

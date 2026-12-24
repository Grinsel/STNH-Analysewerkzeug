"""Tests für die Angabe des Betriebssystems. Start: python -m unittest discover tests"""
import platform
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import osinfo  # noqa: E402
import report as rp  # noqa: E402


class System(unittest.TestCase):
    def test_windows(self):
        self.assertEqual(osinfo.windows_name(26200, "25H2"), "Windows 11 25H2")
        self.assertEqual(osinfo.windows_name(19045, "22H2"), "Windows 10 22H2")
        self.assertEqual(osinfo.windows_name(22000, ""), "Windows 11")

    def test_linux(self):
        fedora = {"PRETTY_NAME": "Fedora Linux 42 (KDE Plasma)", "NAME": "Fedora Linux"}
        self.assertEqual(osinfo.linux_name(fedora, "KDE", "via Proton"), "Linux: Fedora Linux 42 (KDE Plasma), KDE, Stellaris via Proton")
        self.assertEqual(osinfo.linux_name({"NAME": "Ubuntu", "VERSION_ID": "24.04"}, "ubuntu:GNOME", ""), "Linux: Ubuntu 24.04, GNOME")
        self.assertEqual(osinfo.linux_name({}, "", "native"), "Linux: unknown distribution, Stellaris native")

    def test_native_or_proton(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(osinfo.stellaris_runs(Path(d)), "")
            (Path(d) / "stellaris").touch()
            self.assertEqual(osinfo.stellaris_runs(Path(d)), "native")
            (Path(d) / "stellaris.exe").touch()
            self.assertEqual(osinfo.stellaris_runs(Path(d)), "via Proton")
        self.assertEqual(osinfo.stellaris_runs(None), "")

    def test_this_computer_without_its_name(self):
        got = osinfo.detect()
        self.assertTrue(got)
        self.assertNotIn(platform.node().lower() or "?", got.lower())

    def test_line_in_the_report(self):
        self.assertIn("**OS:** Windows 11 25H2", rp.Report(title="T", system="Windows 11 25H2").body())
        self.assertNotIn("**OS:**", rp.Report(title="T").body())


if __name__ == "__main__":
    unittest.main()

"""Läuft als Letzter: Bleibt von jedem geschlossenen Werkzeug zu viel zurück? Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

from appcase import AppCase  # noqa: E402


class Left(unittest.TestCase):
    def test_few_graphic_objects_stay_behind(self):
        n = AppCase.objects
        if len(n) < 50:
            self.skipTest("nur im ganzen Lauf")
        each = (n[-1] - n[0]) / len(n)
        print(f"\nGrafikobjekte: {n[0]} am Anfang, {n[-1]} am Ende, {each:.1f} je Start, {len(n)} Starts", file=sys.stderr)
        self.assertLess(n[-1], 8000)


if __name__ == "__main__":
    unittest.main()

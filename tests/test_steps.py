"""Nummerierte Schritte der Fehlersuche. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import steps  # noqa: E402


class NextStep(unittest.TestCase):
    def test_order(self):
        for state, want in (((False, False, False), 1), ((True, False, False), 3), ((True, True, False), 4), ((True, True, True), 5),
                            ((True, False, False, True), 4), ((False, False, False, True), 1), ((False, True, True), 1), ((True, True, True, False, True), 6), ((True, False, False, False, True), 6), ((False, False, False, False, True), 1)):
            self.assertEqual(steps.next_step(*state), want, state)


if __name__ == "__main__":
    unittest.main()

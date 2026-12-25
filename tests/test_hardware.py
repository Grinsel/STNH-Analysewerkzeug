"""Grafikkarte, Treiber und Arbeitsspeicher (hardware.py). Start: python -m unittest discover tests"""
import json
import platform
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import hardware as hw  # noqa: E402

REAL = hw.cards, hw.memory                      # AppCase ersetzt sie durch feste Angaben

from appcase import AppCase  # noqa: E402


def dev(name, memory, version="1.2.3.4", id="PCI\\VEN_1"):
    return {"name": name, "memory": memory, "version": version, "id": id}


class Reading(unittest.TestCase):
    def test_text(self):
        self.assertEqual(hw.card("NVIDIA GeForce RTX 4070", 12878610432, "32.0.16.1088"), "NVIDIA GeForce RTX 4070, 12 GB, driver 610.88 (32.0.16.1088)")
        self.assertEqual(hw.card("AMD Radeon", 512 * 1024 ** 2, "32.0.21042.62"), "AMD Radeon, 512 MB, driver 32.0.21042.62")
        self.assertEqual(hw.card("Unbekannt", 0, ""), "Unbekannt")

    def test_only_real_cards_that_are_there(self):
        found = [dev("A", hw.GB), dev("Ausgebaut", hw.GB), dev("Virtuell", 0, id="root\\display"), dev("A", hw.GB), dev("", 0)]
        self.assertEqual(hw.pick(found, {"A", "Virtuell"}), ["A, 1 GB, driver 1.2.3.4"])
        self.assertEqual(len(hw.pick(found, set())), 2)

    def test_this_computer_without_its_name(self):
        text = " ".join([*REAL[0](), REAL[1]()])
        self.assertNotIn(platform.node().lower() or "?", text.lower())
        self.assertRegex(REAL[1](), r"^(\d+ GB)?$")

    def test_unreadable_stays_empty(self):
        with mock.patch.object(hw, "_registry", side_effect=OSError):
            self.assertEqual(REAL[0](), [])

    def test_crash_and_graphics(self):
        for yes in ("Spiel stürzt beim Laden ab", "The game crashed", "CTD nach dem Krieg", "Texturen fehlen", "Bildschirm flackert", "Schwarzer Bildschirm", "Absturz"):
            self.assertTrue(hw.matters(yes), yes)
        for no in ("Kein Absturz, nur Text fehlt", "no graphics glitch", "Fenster ist leer", "Handel: Angebot fehlt", "x\nFehler wäre: leere Liste\noder Absturz\nIm Spiel: Name fehlt"):
            self.assertFalse(hw.matters(no), no)


class InTheReport(AppCase):
    def body(self):
        self.app.report_page.preview()
        return self.app.report_page.build().body()

    def test_only_for_crashes_and_graphics(self):
        r = self.app.report_page
        r.vars["title"].set("Event ohne Text")
        self.assertNotIn("Graphics", self.body())
        self.assertIsNone(r._hw_here)                                       # nicht einmal gelesen
        r.vars["title"].set("Game crashes on load")
        self.assertIn("**Graphics:** Karte A, 12 GB, driver 1\n**RAM:** 64 GB", self.body())
        self.assertNotIn("gpu", r.typed())                                  # von selbst eingetragen
        r.vars["title"].set("Event ohne Text")
        self.assertNotIn("Graphics", self.body())

    def test_own_choice_wins_and_is_kept(self):
        app, r = self.app, self.app.report_page
        r.vars["title"].set("Game crashes")
        r.preview()
        r.var_hw.set(False)
        r._hw_clicked()
        self.assertNotIn("Graphics", self.body())
        self.assertTrue(app.autosave.dirty)
        app.save_case()
        f = app.CASES / f"{app.case_id()}.json"
        app.new_case()
        self.assertIsNone(r.hw_own)
        app._load_case(f)
        self.assertNotIn("Graphics", self.body())
        r.var_hw.set(True)
        r._hw_clicked()
        r.vars["ram"].set("")
        self.assertNotIn("RAM", self.body())                                # geleert bleibt geleert

    def test_values_of_a_stored_case_stay(self):
        app, r = self.app, self.app.report_page
        app.show_case({"bugreport": {"vars": {"title": "Crash", "gpu": "Alte Karte", "ram": "8 GB"}, "txt": {}}}, "x")
        self.assertIn("**Graphics:** Alte Karte\n**RAM:** 8 GB", self.body())
        app.show_case({"bugreport": {"vars": {"title": "Crash"}, "txt": {}}}, "y")            # Fall aus 1.51.1
        self.assertIn("Karte A", self.body())

    def test_several_cards(self):
        app, r = self.app, self.app.report_page
        two = ["Karte A, 12 GB, driver 1", "Karte B, 2 GB, driver 1"]
        with mock.patch.object(hw, "cards", lambda: two):
            r.vars["title"].set("Crash")
            r.preview()
            self.assertEqual((r.vars["gpu"].get(), tuple(r.combos["gpu"].cget("values"))), ("", tuple(two)))
            self.assertIn("Grafikkarte fehlt", r.lbl_check.cget("text"))
            r.vars["gpu"].set(two[1])
            r._chosen("gpu")
            app.new_case()
            r.vars["title"].set("Crash again")
            r.preview()
            self.assertEqual(r.vars["gpu"].get(), two[1])                   # die Wahl gilt weiter
        json.dumps(app.cfg)


if __name__ == "__main__":
    unittest.main()

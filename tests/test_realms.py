"""Vorschläge für das Feld „Reich“ (realms.py). Start: python -m unittest discover tests"""
import json
import os
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import realms as rm  # noqa: E402
from appcase import AppCase  # noqa: E402

COUNTRIES = '''undine = {
\tname = "EMPIRE_UNDINE"   # Kommentar { zählt nicht
\truler = {
\t\tname = "RULER_NAME"
\t}
}
earth = { 
\tname = EMPIRE_EARTH
}
nothing = {
\tname = ""
}
odd = {
\tname = "EMPIRE_ODD"
}
'''


def write(root: Path):
    (root / "prescripted_countries").mkdir(parents=True)
    (root / "prescripted_countries" / "a.txt").write_text(COUNTRIES, encoding="utf-8-sig")
    for lang, texts in (("english", {"EMPIRE_UNDINE": "§YUndine§! Vanguard", "EMPIRE_EARTH": "United Earth", "RULER_NAME": "Ulla", "EMPIRE_ODD": "$OTHER$"}), ("german", {"EMPIRE_UNDINE": "Undinen-Vorhut", "EMPIRE_EARTH": "United Earth"})):
        d = root / "localisation" / lang
        d.mkdir(parents=True)
        (d / f"a_l_{lang}.yml").write_text(f"l_{lang}:\n" + "".join(f' {k}:0 "{t}"\n' for k, t in texts.items()), encoding="utf-8-sig")


def save(root: Path, campaign: str, name: str, old: int):
    f = root / campaign / "a.sav"
    f.parent.mkdir(parents=True)
    with zipfile.ZipFile(f, "w") as z:
        z.writestr("meta", f'version="v4"\nname="{name}"\ndate="2300.01.01"\n')
    os.utime(f, (time.time() - old,) * 2)


class Rules(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_from_the_mod(self):
        write(self.root)
        self.assertEqual(rm.of_mod(self.root), [("Undine Vanguard", "Undinen-Vorhut"), ("United Earth", "")])      # nicht der Herrscher, nichts Unlesbares
        self.assertEqual(rm.of_mod(self.root / "fehlt"), [])

    def test_from_the_saves_newest_first(self):
        for n, (name, old) in enumerate((("Alt", 90), ("Neu", 1), ("mp_Zusammen", 50), ("Neu", 70))):
            save(self.root, f"c{n}", name, old)
        (self.root / "c9").mkdir()
        (self.root / "c9" / "kaputt.sav").write_bytes(b"x")
        self.assertEqual(rm.of_saves(self.root), ["Neu", "Zusammen", "Alt"])
        self.assertEqual(rm.of_saves(self.root / "fehlt"), [])

    def test_one_letter_is_enough(self):
        rows = [("Meine Union", "", rm.CASE), ("Undine Vanguard", "Undinen-Vorhut", rm.MOD), ("Undine Vanguard", "", rm.SAVE), ("Borg (alt)", "", rm.MOD)]
        names = lambda text: [r[0] for r in rm.find(text, rows)]
        self.assertEqual(names("U"), ["Meine Union", "Undine Vanguard"])                      # einmal, in der Reihenfolge der Quellen
        self.assertEqual((names("n"), names("ION"), names("vorh"), names("(")), ([], ["Meine Union"], ["Undine Vanguard"], ["Borg (alt)"]))
        self.assertEqual(names("undine vanguard"), [])                                        # steht schon da


class InTheTool(AppCase):
    def wait(self, done):
        end = time.time() + 8
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.02)
        self.assertTrue(done())

    def test_typing_picks_a_name(self):
        app, page = self.app, self.app.report_page
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            write(root / "mod")
            save(root / "saves", "c", "Ulani", 1)
            app.cfg |= {"mod_root": str(root / "mod"), "save_root": str(root / "saves")}
            app.CASES.mkdir(exist_ok=True)
            for n, name in enumerate(("Uralt", "Union")):
                (app.CASES / f"2026-12-0{n + 1}_100000.json").write_text(json.dumps({"title": "x", "bugreport": {"vars": {"empire": name}}}), encoding="utf-8")
            app.refresh_cases()
            app.deiconify()
            app.main.select(app.page_rep)
            self.wait(page.entries["empire"].winfo_viewable)
            box = page.realm_box
            with mock.patch.object(box, "_left", lambda: None):
                self.assertEqual([r[0] for r in page.realms.recent()], ["Union", "Uralt"])
                page.vars["empire"].set("U")
                box.ask()
                self.wait(lambda: box.win)
                self.assertEqual(box.ids, ["Union", "Uralt", "Ulani", "Undine Vanguard", "United Earth"])
                box._step(-1)
                self.assertEqual(box._enter(None), "break")
            self.assertEqual(page.vars["empire"].get(), "United Earth")
            page.vars["empire"].set("Frei erfunden")
            self.assertEqual(page.build().empire, "Frei erfunden")


if __name__ == "__main__":
    unittest.main()

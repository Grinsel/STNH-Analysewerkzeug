"""Rat im Spielstand (councilstat.py). Start: python -m unittest discover tests"""
import os
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import councilstat as c  # noqa: E402
import sweep  # noqa: E402
from appcase import AppCase  # noqa: E402


def leader(no, cls, level, *traits):
    return f'\n\t{no}=\n\t{{\n\t\tname=\n\t\t{{\n\t\t\tkey="X"\n\t\t}}\n\t\tclass="{cls}"\n' + "".join(f'\t\ttraits="{t}"\n' for t in traits) + f"\t\tlevel={level}\n\t}}"


def seat(no, country, no_leader=None):
    return f'\n\t\t{no}=\n\t\t{{\n\t\t\tcountry={country}\n\t\t\ttype="councilor_x"' + (f"\n\t\t\tleader={no_leader}" if no_leader is not None else "") + "\n\t\t}"


def save(path, seats, leaders, mods=("Star Trek: New Horizons",)):
    name = lambda n, key: f'\n\t{n}=\n\t{{\n\t\tname=\n\t\t{{\n\t\t\tkey="{key}"\n\t\t}}\n\t}}'
    text = ('version="x"\ncountry=\n{' + name(0, "Undine") + name(1, "Federation") + "\n}\nleaders=\n{" + "".join(leaders) + "\n}\ncouncil_positions=\n{\n\tcouncil_positions=\n\t{" + "".join(seats) + "\n\t}\n}\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("meta", 'version="v4.6"\nname="Undine"\ndate="2250.01.01"\nmods=\n{\n' + "\n".join(f'\t"{m}"' for m in mods) + "\n}\n")
        z.writestr("gamestate", text)
    return path


SEATS = [seat(0, 0, 10), seat(1, 0, 11), seat(2, 0, 12), seat(3, 1, 13), seat(4, 1), seat(5, 1, 99)]
LEADERS = [leader(10, "official", 5, "leader_trait_a"), leader(11, "scientist", 4), leader(12, "official", 3), leader(13, "commander", 9, "leader_trait_b", "subclass_commander_councilor"), leader(14, "commander", 9)]


class Count(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_only_the_council_and_only_from_level_four(self):
        rows = c.read(save(self.root / "a.sav", SEATS, LEADERS))
        self.assertEqual([(r.empire, r.old, r.bare, r.classes, r.share) for r in rows], [("Undine", 2, 2, {"official": 1, "scientist": 1}, "100 %"), ("Federation", 1, 0, {}, "0 %")])
        text = c.told(rows, "2250.01.01", "f97c0bb9")
        self.assertIn("- Undine: 2 of 2 (1 official, 1 scientist)", text)
        self.assertIn("- all other empires (1): 0 of 1", text)

    def test_says_when_there_is_nothing_to_count(self):
        (self.root / "kaputt.sav").write_bytes(b"PK")
        with self.assertRaisesRegex(ValueError, "nicht lesen"):
            c.read(self.root / "kaputt.sav")
        with self.assertRaisesRegex(ValueError, "kein Rat"):
            c.read(save(self.root / "b.sav", [], LEADERS))


class InTheTool(AppCase):
    def test_only_saves_that_fit(self):
        app = self.app
        now, version = time.time(), Path(app.cfg["mod_root"]) / "interface" / "frontend.gui"
        for name, age, mods in (("neu", 0, ("Star Trek: New Horizons",)), ("alt", 9999, ("Star Trek: New Horizons",)), ("fremd", 0, ("Etwas anderes",))):
            p = save(app.save_root / name / "a.sav", SEATS, LEADERS, mods)
            os.utime(p, (now - age, now - age))
        os.utime(version, (now - 500, now - 500))
        self.assertEqual([p.parent.name for p in c.fitting(app)], ["neu"])                    # vor der jetzigen Fassung gespeichert oder ohne diese Mod: zählt nicht
        win = sweep.show(app)
        win.council()
        w, = [x for x in win.winfo_children() if isinstance(x, c.Window)]
        self.assertEqual(w.tree.get_children(), ())                                            # erst auf Klick
        w.btn.invoke()
        end = time.time() + 10
        while w.busy and time.time() < end:
            app.update()
            time.sleep(.01)
        self.assertEqual([w.tree.set(i, "share") for i in w.tree.get_children()], ["100 %", "0 %"])
        self.assertIn("2 von 3 Ratsmitgliedern", w.lbl.cget("text"))
        w.btn_copy.invoke()
        self.assertIn("mod version aaaa1111", app.clipboard_get())
        w.destroy()
        with mock.patch.object(c, "fitting", lambda app: []):
            w = c.Window(app, win)
        self.assertEqual(str(w.btn.cget("state")), "disabled")
        self.assertIn("Kein Spielstand passt", w.lbl.cget("text"))
        w.destroy()
        win.close()


if __name__ == "__main__":
    unittest.main()

"""Farben bei Rot- und Grünschwäche: Lassen sich gut und schlecht unterscheiden? Nachgerechnet mit dem Modell von Machado (2009). Start: python -m unittest discover tests"""
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import glance  # noqa: E402
import look  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_themes import contrast  # noqa: E402

SEEN = {"rotblind": ((.152286, 1.052583, -.204868), (.114503, .786281, .099216), (-.003882, -.048116, 1.051998)),
        "grünblind": ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.011820, .042940, .968881)),
        "blaublind": ((1.255528, -.076749, -.178779), (-.078411, .930809, .147602), (.004733, .691367, .303900)),
        "gewöhnlich": ((1, 0, 0), (0, 1, 0), (0, 0, 1))}


def lab(colour: str, eye: str) -> tuple:
    v = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in (x / 255 for x in look.rgb(colour))]
    r, g, b = (min(1, max(0, sum(a * x for a, x in zip(row, v)))) for row in SEEN[eye])
    x, y, z = ((t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116) for t in ((.4124 * r + .3576 * g + .1805 * b) / .95047, .2126 * r + .7152 * g + .0722 * b, (.0193 * r + .1192 * g + .9505 * b) / 1.08883))
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


RED_GREEN = ("rotblind", "grünblind", "gewöhnlich")


def apart(a: str, b: str, eyes=RED_GREEN) -> float:
    """Abstand für das Auge, dem es am schwersten fällt."""
    return min(sum((x - y) ** 2 for x, y in zip(lab(a, eye), lab(b, eye))) ** .5 for eye in eyes)


class Sides(unittest.TestCase):
    def test_a_and_b_for_every_eye(self):
        """Blau und Türkis beim Vergleichen, auch bei Blauschwäche und in Graustufen."""
        self.assertEqual(set(look.SIDES), set(look.THEMES))
        for name, (a, b) in look.SIDES.items():
            p = look.THEMES[name]
            self.assertGreater(apart(a, b, SEEN), 22, name)
            self.assertGreater(min(abs(lab(a, eye)[0] - lab(b, eye)[0]) for eye in SEEN), 13, name)
            for back in (a, b):
                self.assertGreaterEqual(contrast(back, p["fg"]), 4.5, name)
                self.assertGreater(apart(back, p["field"], SEEN), 15, name)

    def test_soft_rows_stay_readable(self):
        for name, p in look.THEMES.items():
            for word in look.PILLS:
                self.assertGreaterEqual(contrast(look.soft(word, p), p["fg"]), 4.5, (name, word))
        self.assertEqual(look.soft("erfunden", look.THEMES["light"]), "")


class Safe(unittest.TestCase):
    def setUp(self):
        glance.safe = True
        self.addCleanup(setattr, glance, "safe", False)

    def test_good_and_bad_in_every_theme(self):
        self.assertEqual(set(look.SAFE), set(look.THEMES))
        for name in look.THEMES:
            p = look.palette(name)
            self.assertGreater(apart(p["ok"], p["bad"]), 50, name)
            self.assertGreater(apart(p["ok"], p["warn"]), 50, name)
            for key in ("ok", "bad", "warn"):
                for back in ("bg", "field"):
                    self.assertGreaterEqual(contrast(p[key], p[back]), 7 if name == "contrast" else 4.5, (name, key, back))
            self.assertEqual({k: v for k, v in p.items() if k not in ("ok", "bad", "warn")}, {k: v for k, v in look.THEMES[name].items() if k not in ("ok", "bad", "warn")})

    def test_the_four_levels(self):
        for dark in (False, True):
            for a, b in combinations(glance.LEVELS, 2):
                self.assertGreater(apart(glance.colour(a, dark), glance.colour(b, dark)), 25, (a, b, dark))
            for x in glance.LEVELS:
                self.assertGreaterEqual(contrast(glance.colour(x, dark), glance.ink(x, dark)), 4.5, (x, dark))

    def test_status_signs(self):
        kinds = {look.pill(x) for x in look.PILLS}
        for (a, _), (b, _) in combinations(kinds, 2):
            self.assertGreater(apart(a, b), 24, (a, b))
        for back, ink in kinds:
            self.assertGreaterEqual(contrast(back, ink), 4.5)
        self.assertIsNone(look.pill("erfunden"))

    def test_stop_and_go_look_different(self):
        self.assertGreater(apart(look.stop()[0], look.CALL), 50)

    def test_off_means_as_before(self):
        glance.safe = False
        self.assertEqual({n: look.palette(n) for n in look.THEMES}, look.THEMES)
        self.assertEqual({x: look.pill(x) for x in look.PILLS}, look.PILLS)
        self.assertLess(apart(look.THEMES["blue"]["ok"], look.THEMES["blue"]["bad"]), 10)      # darum gibt es den Schalter


class InTheTool(AppCase):
    def test_a_switch_beside_every_theme(self):
        app = self.app
        self.addCleanup(app.set_safe_colours, False)
        app.deiconify()
        app.show_settings("look")
        w = app._settings
        w.var_safe.set(True)
        app.set_safe_colours(True)
        app.set_theme("blue")
        app.update()
        self.assertEqual((app.pal["ok"], app.cfg["safe_colours"]), (look.SAFE["blue"][0], True))
        app.reset_look()
        self.assertTrue(app.cfg["safe_colours"])                                              # gehört zum Menschen, nicht zum Geschmack
        self.assertLessEqual(w.winfo_reqheight(), 690 * app.scale)                            # sonst passt es bei 1080 Zeilen und 150 % nicht mehr
        w.close()


if __name__ == "__main__":
    unittest.main()

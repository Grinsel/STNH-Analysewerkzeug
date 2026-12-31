"""Leistung aus dem game.log (tempo.py). Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import playlog as pl  # noqa: E402
import tempo  # noqa: E402
from test_playlog import line, play  # noqa: E402


def story(*secs) -> pl.Story:
    """Ein Monat je Zahl, ab 2200.1, so viele Sekunden lang."""
    p, t = pl.Piece(2200 * 360, 0, 0.0, 0.0), 0.0
    for n, s in enumerate([*secs, 1]):
        p.months.append((2200 * 360 + n * 30, t))
        t += s
    p.end, p.until = p.months[-1]
    return pl.Story([p])


class Measure(unittest.TestCase):
    def test_levels_come_from_the_data(self):
        t = tempo.measure(story(*[23, 24, 22] * 12, *[46, 45, 47] * 12))
        self.assertEqual([round(x) for x in t.levels], [23, 46])
        t = tempo.measure(story(*[7, 7.2, 6.9] * 12, *[14, 14.2] * 12))      # eine andere Fassung des Spiels, andere Stufen
        self.assertEqual([round(x) for x in t.levels], [7, 14])
        self.assertEqual(tempo.measure(story(*[5 * 1.35 ** n for n in range(20)])).levels, [])

    def test_a_speed_change_is_not_called_slow(self):
        t = tempo.measure(story(*[23] * 60, *[46] * 60))
        m, = t.marks
        self.assertEqual((m.year, round(m.factor), m.speed), (2205, 2, True))
        self.assertIn("doppelt so lange", tempo.said(m))
        self.assertIn("Geschwindigkeit", tempo.said(m))

    def test_really_slower(self):
        t = tempo.measure(story(*[23] * 72, *[37] * 60))
        m, = t.marks
        self.assertEqual((m.year, m.speed), (2206, False))
        self.assertGreater(t.years[-1].over, .5)

    def test_slowly_but_surely(self):
        t = tempo.measure(story(*[23 * 1.004 ** n for n in range(300)]))
        self.assertEqual(t.marks, [])
        year, k = tempo.drift(t.years)
        self.assertEqual((year, round(k, 1)), (2211, 2.6))
        self.assertIsNone(tempo.drift(tempo.measure(story(*[23] * 200)).years))
        self.assertIsNone(tempo.drift(tempo.measure(story(*[60] * 60, *[23] * 60)).years))      # wird schneller

    def test_pauses_do_not_count(self):
        t = tempo.measure(story(*[23] * 14, 1800, *[23] * 21))
        self.assertEqual({round(y.sec) for y in t.years}, {276})
        self.assertEqual([round(y.still) for y in t.years], [0, 1800, 0])
        self.assertEqual(t.marks, [])

    def test_discarded_years_are_left_out(self):
        data = play(((2200, 1), (2210, 1)), step=50) + play(((2205, 1), (2212, 1)), step=20, begin=50000)
        g, = pl.story([(Path("a.log"), 0)], load=lambda f: data)
        years = {y.year: round(y.sec) for y in tempo.measure(g).years}
        self.assertEqual((years[2203], years[2208]), (600, 240))

    def test_too_little_says_nothing(self):
        t = tempo.measure(story(23, 23))
        self.assertEqual((t.years, t.levels, t.marks), ([], [], []))


class FromTheText(unittest.TestCase):
    DATA = "\n".join([line(100, "2200.1.1", "Empire A 40 owned pops"), line(100, "2200.1.1", "Empire B 60 owned pops"), line(101, "2200.1.1", "Empire A 3 owned planets"), line(104, "2200.1.1", "Empire B 5 owned planets"),
                      line(120, "2200.2.1"), line(120, "2200.2.1"), line(140, "2200.2.9", "Empire A 99 owned pops")]).encode()

    def test_pops_planets_empires(self):
        self.assertEqual(tempo.counts(self.DATA), {2200: {"pops": 100.0, "planets": 8.0, "empires": 2.0}})

    def test_who_writes_most(self):
        self.assertEqual(tempo.writers(self.DATA), [("events/a.txt", 7, 1)])

    def test_new_year_apart_from_the_other_months(self):
        got = tempo.spikes(self.DATA)
        self.assertEqual((got["year"], got["month"]), ([(2200 * 360, 4, 4)], [(2200 * 360 + 30, 0, 2)]))


class Two(unittest.TestCase):
    def test_the_same_years_side_by_side(self):
        a, b = tempo.measure(story(*[20] * 60)), tempo.measure(story(*[28] * 96))
        v = tempo.versus(a, b, {"Mod": "aaaa1111", "Karte": "3000"}, {"Mod": "bbbb2222", "Karte": "3000"})
        self.assertEqual((len(v.rows), round(v.factor, 2), v.differ), (5, 1.4, ["Mod"]))

    def test_a_difference_that_comes_late(self):
        v = tempo.versus(tempo.measure(story(*[20] * 360)), tempo.measure(story(*[20] * 240, *[40] * 120)))
        self.assertEqual((round(v.factor, 1), round(v.late, 1)), (1.0, 2.0))

    def test_english_and_without_names(self):
        t = tempo.measure(story(*[23] * 72, *[37] * 60))
        text = tempo.english("Example", t, {"Mod": "aaaa1111"})
        self.assertIn("From 2206 on, a year takes 1.6x as long", text)
        self.assertIn("not why", text)
        self.assertNotRegex(text, "[äöüß]")


if __name__ == "__main__":
    unittest.main()

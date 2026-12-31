"""Partien, Rücksprünge, Abstecher und Lücken (playlog.py). Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import playlog as pl  # noqa: E402


def line(sec: int, d: str, more: str = "x") -> str:
    sec %= 86400
    return f"[{sec // 3600:02}:{sec % 3600 // 60:02}:{sec % 60:02}][effect_impl.cpp:1]: [{d}] Log effect, file: events/a.txt line: 1. {more}"


def play(*runs, step: int = 23, begin: int = 36000, head: str = "") -> bytes:
    """runs: (von Jahr.Monat, bis Jahr.Monat) oder fertiger Text. Je Monat eine Zeile, step Sekunden auseinander."""
    out, sec = ["[10:00:00][game_application.cpp:264]: Game Version: Example v4.6.2"] + ([head] if head else []), begin
    for r in runs:
        if isinstance(r, str):
            out.append(f"[{sec % 86400 // 3600:02}:{sec % 3600 // 60:02}:{sec % 60:02}]{r}")
            continue
        a, b = (y * 12 + m - 1 for y, m in r)
        for n in range(a, b + 1):
            out.append(line(sec, f"{n // 12}.{n % 12 + 1}.1"))
            sec += step
    return ("\n".join(out) + "\n").encode()


def tell(*files, chosen=None):
    """files: Inhalt je Sitzung, einen Tag auseinander."""
    data = {Path(f"{n}.log"): f for n, f in enumerate(files)}
    return pl.story([(f, 1_000_000 + n * 86400) for n, f in enumerate(data)], chosen, data.get)


class Pieces(unittest.TestCase):
    def valid(self, g):
        return [(pl.date(p.start), pl.date(p.end)) for p in g.valid]

    def test_one_way(self):
        g, = tell(play(((2200, 1), (2203, 6))))
        self.assertEqual((self.valid(g), g.version, g.ask), ([("2200.1.1", "2203.6.1")], "Example v4.6.2", ""))
        self.assertEqual(len(g.pieces[0].months), 42)

    def test_one_jump_back(self):
        g, = tell(play(((2200, 1), (2235, 6)), ((2228, 3), (2260, 1))))
        self.assertEqual(self.valid(g), [("2200.1.1", "2228.2.30"), ("2228.3.1", "2260.1.1")])
        gone, = [p for p in g.pieces if not p.valid]
        self.assertEqual((pl.date(gone.start), pl.date(gone.end)), ("2228.3.1", "2235.6.1"))
        self.assertEqual(pl.told(g), "2200 bis 2235, zurück auf 2228, weiter bis 2260")
        self.assertTrue(all(d < g.valid[1].start for d, _ in g.valid[0].months))

    def test_two_in_a_row(self):
        g, = tell(play(((2263, 1), (2268, 5)), ((2263, 8), (2266, 2)), ((2265, 2), (2270, 1))))
        self.assertEqual(self.valid(g), [("2263.1.1", "2263.7.30"), ("2263.8.1", "2265.1.30"), ("2265.2.1", "2270.1.1")])

    def test_only_a_month_counts_too(self):
        g, = tell(play(((2289, 1), (2289, 6)), ((2289, 5), (2290, 12))))
        self.assertEqual([p.why for p in g.pieces if p.valid], [pl.START, pl.BACK])
        self.assertIn("zurück auf 2289.5.1", pl.told(g))

    def test_a_detour_changes_nothing(self):
        g, = tell(play(((2180, 1), (2182, 8)), ((2156, 4), (2156, 9)), ((2182, 7), (2190, 1))))
        self.assertEqual(self.valid(g), [("2180.1.1", "2182.6.30"), ("2182.7.1", "2190.1.1")])
        trip, = [p for p in g.pieces if p.trip]
        self.assertEqual(pl.date(trip.start), "2156.4.1")
        self.assertEqual(pl.told(g), "2180 bis 2182, Abstecher nach 2156, weiter bis 2190")

    def test_a_new_game_in_the_same_session(self):
        a, b = tell(play(((2150, 1), (2150, 4)), "[galaxy_generator.cpp:4569]: Generating World! Specified Seed: 5", ((2150, 1), (2152, 1))))
        self.assertEqual((self.valid(a), self.valid(b)), ([("2150.1.1", "2150.4.1")], [("2150.1.1", "2152.1.1")]))

    def test_another_game_by_its_number(self):
        a = line(36000, "2200.1.1", "Game id number is 11") + "\n" + line(36020, "2200.2.1") + "\n" + line(36040, "2240.1.1", "Game id number is 22") + "\n"
        self.assertEqual([[p.game for p in g.pieces] for g in tell(a.encode())], [["11"], ["22"]])

    def test_a_gap_is_not_a_course(self):
        g, = tell(play(((2200, 1), (2210, 1))), play(((2230, 1), (2240, 1))))
        self.assertEqual([p.why for p in g.pieces], [pl.START, pl.GAP])
        self.assertEqual(pl.told(g), "2200 bis 2210, Lücke, dann 2230 bis 2240")

    def test_across_two_files(self):
        g, = tell(play(((2300, 1), (2336, 1))), play(((2299, 1), (2310, 1))))
        self.assertEqual(self.valid(g), [("2299.1.1", "2310.1.1")])
        g, = tell(play(((2300, 1), (2336, 1))), play(((2336, 1), (2350, 1))))
        self.assertEqual((len(g.valid), pl.told(g)), (2, "2300 bis 2350"))

    def test_in_doubt_it_asks(self):
        data = play(((2200, 1), (2235, 6)), ((2210, 1), (2210, 2)))
        g, = tell(data)
        self.assertTrue(g.ask)
        g, = tell(data, chosen={g.ask: False})                                   # es war nur ein Blick
        self.assertEqual((self.valid(g), g.ask), ([("2200.1.1", "2235.6.1")], ""))
        g, = tell(data, chosen={g.pieces[-1].key: True})
        self.assertEqual(self.valid(g)[-1], ("2210.1.1", "2210.2.1"))

    def test_over_midnight(self):
        g, = tell(play(((2200, 1), (2202, 1)), step=600, begin=86000))
        p, = g.pieces
        self.assertEqual(p.until - p.at, 24 * 600)

    def test_nothing_in_it(self):
        self.assertEqual(tell(b"[10:00:00][a.cpp:1]: nothing\n"), [])


if __name__ == "__main__":
    unittest.main()

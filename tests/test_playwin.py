"""Fenster „Partien“ (playwin.py). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gamelogs as gl  # noqa: E402
import playwin as pw  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_playlog import line, play  # noqa: E402


class Ticks(unittest.TestCase):
    def test_smooth_values_above_the_top(self):
        for top in (1, 7, 23, 276, 552, 1234, 98765):
            got = pw.ticks(top)
            self.assertTrue(got[0] == 0 and got[-1] >= top and 2 <= len(got) <= 6, (top, got))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        p = mock.patch.object(self.app, "app_dir", Path(self.app.CASES).parent)
        p.start()
        self.addCleanup(p.stop)
        self.store = gl.Store(self.app.app_dir / gl.FOLDER)

    def keep(self, game: str, data: bytes, at: float, mod: str = ""):
        src, saves = self.app.app_dir / "x.log", self.app.app_dir / "saves"
        src.write_bytes(data)
        import os
        save = saves / game / "a.sav"
        save.parent.mkdir(parents=True, exist_ok=True)
        save.write_text("x", encoding="utf-8")
        os.utime(save, (at, at))
        self.store.put(src, "game", saves, at, mod)
        save.unlink()

    def until(self, done):
        end = time.time() + 15
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(done())
        self.app.update()

    def open(self):
        self.app.deiconify()
        w = self.app.show_plays()
        self.until(lambda: not w.names or w.name and w.kept and w.lane.pieces)
        return w

    def test_a_game_from_two_evenings(self):
        app = self.app
        more = line(36000, "2200.1.1", "Secret Player Empire 40 owned pops").encode() + b"\n"
        self.keep("borg_1", more + play(((2200, 1), (2212, 1))), 2_000_000_000, "aaaa1111")
        self.keep("borg_1", play(((2208, 1), (2220, 1)), step=60), 2_000_100_000, "aaaa1111")
        w = self.open()
        self.assertEqual(w.names, ["borg_1"])
        self.assertIn("2200 bis 2212, zurück auf 2208, weiter bis 2220", w.lbl_told.cget("text"))
        self.assertIn("aaaa1111", w.lbl_told.cget("text"))
        self.assertIn("Ab 2208", w.lbl_marks.cget("text"))
        self.assertEqual(w.years.set("2200", "pops"), "40")
        self.assertEqual(len(w.lane.rows()), 2)
        self.assertTrue(w.chart.find_all())
        w.what.current(pw.WHAT.index(pw.POPS))
        w.what.event_generate("<<ComboboxSelected>>")
        app.update()
        self.assertEqual(w.chart.rows, [("borg_1", [(2200, 40.0)])])
        with mock.patch.object(app, "copy_str") as copied:
            w.btn_english.invoke()
        self.assertIn("Mod: aaaa1111", copied.call_args[0][0])
        self.assertNotIn("Secret", copied.call_args[0][0])                       # keine Namen von Spielern
        w.btn_case.invoke()
        self.assertIn("seconds per game year", app.txt_desc.get("1.0", "end"))
        self.assertNotIn("borg_1", "".join(x for _, x in app.activity.since(0)[0]))
        w.destroy()

    def test_two_games_side_by_side(self):
        self.keep("a_1", play(((2200, 1), (2210, 1)), step=20), 2_000_000_000, "aaaa1111")
        self.keep("b_2", play(((2200, 1), (2215, 1)), step=28), 2_000_100_000, "bbbb2222")
        w = self.open()
        self.assertEqual(w.names, ["b_2", "a_1"])
        w.other.current(2)
        w.other.event_generate("<<ComboboxSelected>>")
        self.until(lambda: len(w.chart.rows) == 2)
        self.assertIn("braucht 29 % weniger Zeit", w.lbl_marks.cget("text"))
        self.assertIn("Unterschied: Mod", w.lbl_marks.cget("text"))
        w.destroy()

    def test_only_a_look_is_asked_and_remembered(self):
        self.keep("c_3", play(((2200, 1), (2235, 6)), ((2210, 1), (2210, 2))), 2_000_000_000)
        w = self.open()
        self.assertTrue(w.row_ask.winfo_manager())
        w.decide(False)
        self.until(lambda: not w.row_ask.winfo_manager())
        self.assertIn("Abstecher nach 2210", w.lbl_told.cget("text"))
        w.destroy()
        w = self.open()
        self.assertFalse(w.row_ask.winfo_manager())
        w.destroy()

    def test_without_a_save_and_nothing_at_all(self):
        w = self.open()
        self.assertIn("Noch keine Partie", w.lbl_name.cget("text"))
        w.destroy()
        src = self.app.app_dir / "x.log"
        src.write_bytes(play(((2200, 1), (2202, 1))))
        self.store.put(src, "game", self.app.app_dir / "fehlt", 2_000_000_000)
        w = self.open()
        self.assertEqual(w.names, [gl.NONE])
        with mock.patch.object(pw.simpledialog, "askstring", return_value="romulan_7"):
            w.btn_name.invoke()
        self.assertEqual(w.names, ["romulan_7"])
        w.destroy()


if __name__ == "__main__":
    unittest.main()

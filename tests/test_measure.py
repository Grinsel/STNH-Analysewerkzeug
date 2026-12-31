"""Messlauf (measure.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gamelogs as gl  # noqa: E402
import measure as ms  # noqa: E402
import measurewin as mw  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_playlog import play  # noqa: E402


def run(side: str, month: float, start: int = 2299 * 360) -> ms.Run:
    return ms.Run(f"{side}{month}.log", side, start, 390, month)


class Judge(unittest.TestCase):
    def test_longer_only_outside_the_noise(self):
        v = ms.verdict([run("A", 10), run("B", 14), run("A", 10.4), run("B", 14.2)])
        self.assertEqual((round(v.factor, 2), v.sure), (1.38, True))
        v = ms.verdict([run("A", 10), run("A", 12), run("B", 11), run("B", 13)])
        self.assertFalse(v.sure)                                                 # die Läufe liegen durcheinander
        v = ms.verdict([run("A", 10), run("A", 10.1), run("B", 10.3), run("B", 10.4)])
        self.assertFalse(v.sure)                                                 # sauber getrennt, aber winzig
        self.assertIsNone(ms.verdict([run("A", 10), run("B", 14)]))

    def test_in_turns(self):
        runs, order = [], ""
        while side := ms.plan(runs):
            order += side
            runs.append(run(side, 10))
        self.assertEqual(order, "ABABAB")

    def test_not_the_same_save(self):
        self.assertFalse(ms.odd([run("A", 10), run("B", 10, 2299 * 360 + 5)]))
        self.assertTrue(ms.odd([run("A", 10), run("B", 10, 2310 * 360)]))


class Files(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def session(self, data: bytes) -> gl.Session:
        f = self.d / "x.log"
        f.write_bytes(data)
        return gl.Session(f, "borg_1", "game", 1000.0, len(data))

    def test_a_run_over_a_year(self):
        r = ms.read(self.session(play(((2299, 11), (2300, 12)), step=11)), "A")
        self.assertEqual((r.side, r.month, r.days), ("A", 11.0, 390))
        self.assertIsNone(ms.read(self.session(play(((2299, 11), (2300, 2)))), "A"))              # zu kurz
        self.assertIsNone(ms.read(self.session(play(((2299, 1), (2300, 6)), ((2299, 1), (2300, 6)))), "A"))      # zwischendurch geladen

    def test_results_are_remembered_per_version(self):
        ms.Book(self.d).keep("borg_1", {"A": "aaaa1111", "B": "bbbb2222"}, [run("A", 10), run("B", 14)])
        ms.Book(self.d).keep("borg_1", {"A": "bbbb2222", "B": "cccc3333"}, [run("A", 13), run("B", 20)])
        book = ms.Book(self.d)
        self.assertEqual({r["mod"]: r["month"] for r in book.rows}, {"aaaa1111": 10, "bbbb2222": 13, "cccc3333": 20})
        self.assertEqual(book.before("borg_1", "cccc3333")["mod"], "bbbb2222")
        self.assertIsNone(book.before("anderer", "cccc3333"))
        (self.d / ms.FILE).write_text('[{"mod": 5}, "x"]', encoding="utf-8")
        self.assertEqual(ms.Book(self.d).rows, [])

    def test_settings_survive_nonsense(self):
        self.assertEqual(ms.load(json.loads(json.dumps(ms.dump([run("A", 10)])))), [run("A", 10)])
        self.assertEqual(ms.load([{"a": 1}, {"log": "x", "side": "C", "start": 1, "days": 1, "month": 1}]), [])
        self.assertEqual(ms.load("x"), [])

    def test_a_foreign_accelerator_is_only_seen(self):
        self.assertEqual(ms.foreign(self.d), [])
        (self.d / "version.dll").write_bytes(b"x")
        (self.d / "plugins").mkdir()
        self.assertEqual(ms.foreign(self.d), ["version.dll", "plugins"])
        self.assertEqual(ms.foreign(Path("")), [])



class InTheTool(AppCase):
    def test_step_by_step_until_there_is_a_result(self):
        app = self.app
        base = Path(app.CASES).parent
        with mock.patch.object(app, "app_dir", base), mock.patch.object(mw.Window, "versions"):
            store, at = gl.Store(base / gl.FOLDER), time.time()
            w = mw.Window(app)
            self.assertIn("Wähle A und B", w.lbl_next.cget("text"))
            w.boxes["A"].set("aaaa1111")
            w.boxes["B"].set("aaaa1111")
            w.btn.invoke()
            self.assertIn("zwei verschiedene", w.lbl_why.cget("text"))
            w.boxes["B"].set("bbbb2222")
            w.btn.invoke()

            def game(n: int, mod: str, step: int, months=((2299, 11), (2300, 12))):
                f = base / "x.log"
                f.write_bytes(play(months, step=step, begin=36000 + n))
                store.put(f, "game", base / "sv", at + 3600 * (n + 1), mod)
                w.look()
            self.assertIn("A, Fassung aaaa1111. Lauf 1 von 6", w.lbl_next.cget("text"))
            game(0, "aaaa1111", 10)
            self.assertIn("B, Fassung bbbb2222", w.lbl_next.cget("text"))
            game(1, "cccc3333", 10)
            self.assertIn("weder A noch B", w.lbl_why.cget("text"))
            game(2, "bbbb2222", 15, ((2299, 11), (2300, 2)))
            self.assertIn("kein ganzes Jahr", w.lbl_why.cget("text"))
            game(3, "bbbb2222", 15)
            self.assertIn("wenigstens zwei Läufe", w.lbl.cget("text"))
            game(4, "aaaa1111", 10)
            w.destroy()
            w = mw.Window(app)                                                   # der Messlauf geht nach einem Neustart weiter
            self.assertEqual(len(w.runs), 3)
            game(5, "bbbb2222", 15)
            self.assertIn("B braucht 50 % länger", w.lbl.cget("text"))
            with mock.patch.object(app, "copy_str") as copied:
                w.btn_copy.invoke()
            self.assertIn("B takes 50 % longer per year", copied.call_args[0][0])
            self.assertEqual({r["mod"] for r in ms.Book(store.folder).rows}, {"aaaa1111", "bbbb2222"})
            w.btn_out.invoke()
            self.assertEqual(len(w.runs), 3)
            w.destroy()


if __name__ == "__main__":
    unittest.main()

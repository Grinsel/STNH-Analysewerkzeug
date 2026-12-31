"""Eine Partie im Log-Analyzer, dazu Fälle und Meldungen auf der Zeitleiste (analyzerview.py, playwin.py). Start: python -m unittest discover tests"""
import base64
import gzip
import json
import os
import re
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import analyzerview as av  # noqa: E402
import gamelogs as gl  # noqa: E402
import playlog as pl  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_playlog import play  # noqa: E402


def unpack(page: Path) -> list[tuple[str, bytes]]:
    text = (page.parent / "logs.js").read_text(encoding="utf-8")
    return [(x["name"], gzip.decompress(base64.b64decode(x["data"]))) for x in json.loads(re.fullmatch(r"window\.ARGUS_LOGS = (.*);\n", text, re.S)[1])]


class Build(unittest.TestCase):
    def test_everything_lies_side_by_side_and_nothing_points_outside(self):
        with tempfile.TemporaryDirectory() as d:
            page = av.build(Path(d), [("</script><b>x_1", b"log \xc3\xa4"), ("b_2", b"zwei")])
            html, js = page.read_text(encoding="utf-8"), (page.parent / "logs.js").read_text(encoding="utf-8")
            self.assertEqual(unpack(page), [("</script><b>x_1.log", b"log \xc3\xa4"), ("b_2.log", b"zwei")])
            self.assertNotIn("<", js)
            self.assertEqual(re.findall(r"<script[^>]*src=\"([^\"]+)\"", html), ["logs.js"])      # nichts aus dem Netz
            self.assertLess(html.index("async function stageFiles"), html.index("ARGUS_LOGS"))
            for part in ('id="analyzeBtn"', "function stageFiles"):                               # daran hängt der Weg hinein
                self.assertIn(part, html)

    def test_the_copy_names_its_author_and_no_private_folder(self):
        self.assertIn("Grinsel", (av.PAGE.parent / "HERKUNFT.md").read_text(encoding="utf-8"))
        self.assertNotRegex(av.PAGE.read_text(encoding="utf-8"), r"(?i)[a-z]:\\+users\\+")


class Valid(unittest.TestCase):
    def test_only_what_counts_in_the_end(self):
        data = play(((2200, 1), (2210, 1)), ((2205, 1), (2212, 1)))
        g, = pl.story([(Path("a.log"), 0)], load=lambda f: data)
        got = pl.only_valid(data, 0, "a.log", g)
        again, = pl.story([(Path("a.log"), 0)], load=lambda f: got)
        self.assertEqual([(p.valid, pl.date(p.end)) for p in again.pieces], [(True, "2212.1.1")])
        self.assertEqual(len(got.splitlines()), 1 + 12 * 12 + 1)

    def test_the_game_date_at_a_real_time(self):
        data = play(((2200, 1), (2202, 1)), step=60)
        g, = pl.story([(Path("a.log"), 1000)], load=lambda f: data)
        self.assertEqual((pl.date(pl.played(g, 1000 + 12 * 60)), pl.played(g, 5)), ("2201.1.1", None))


class InTheTool(AppCase):
    def test_from_the_window(self):
        app = self.app
        base = Path(app.CASES).parent
        with mock.patch.object(app, "app_dir", base):
            store, at = gl.Store(base / gl.FOLDER), time.mktime((2026, 12, 20, 12, 0, 0, 0, 0, -1))
            data = play(((2200, 1), (2210, 1)), ((2205, 1), (2212, 1)), step=30)
            save = base / "sv" / "borg_1" / "a.sav"
            save.parent.mkdir(parents=True)
            save.write_text("x", encoding="utf-8")
            os.utime(save, (at, at))
            (base / "g.log").write_bytes(data)
            store.put(base / "g.log", "game", base / "sv", at)
            (base / "e.log").write_text("[10:00:00][a.cpp:1]: start\n[10:06:00][trigger.cpp:9]: Broken thing in events/x.txt line: 7\n[10:06:00][trigger.cpp:9]: Broken thing in events/x.txt line: 7\n", encoding="utf-8")
            begin = store.sessions()[0].start
            store.put(base / "e.log", "error", base / "sv", begin + 360, until=at)
            app.CASES.mkdir(exist_ok=True)
            key = time.strftime("%Y-%m-%d_%H%M%S", time.localtime(begin + 24 * 30))
            (app.CASES / f"{key}.json").write_text(json.dumps({"title": "Mein Fund", "desc": "x", "status": "Entwurf"}), encoding="utf-8")
            app.refresh_cases()
            app.deiconify()
            w = app.show_plays()

            def until(done):
                end = time.time() + 15
                while not done() and time.time() < end:
                    app.update()
                    time.sleep(.01)
                self.assertTrue(done())
                app.update()
            until(lambda: w.lane.pieces)
            (d, title), = w.lane.cases
            self.assertEqual((pl.date(d)[:4], title), ("2202", "Mein Fund"))
            first = w.errors.get_children()[0]
            self.assertEqual((w.errors.set(first, "n"), w.errors.set(first, "at"), w.errors.set(first, "date")[:4]), ("2", "events/x.txt : 7", "2201"))
            with mock.patch.object(app, "show_place") as place:
                w.place(first)
            place.assert_called_once_with("events/x.txt", 7)
            for everything, years in ((False, 0), (True, 61)):
                w.var_all.set(everything)
                with mock.patch.object(av.webbrowser, "open") as opened:
                    w.btn_view.invoke()
                    until(lambda: opened.called)
                self.assertTrue(opened.call_args[0][0].startswith("file:"))
                (name, text), = unpack(store.folder / av.VIEW / "index.html")
                self.assertEqual((name, len(text.splitlines()) - 146), ("borg_1.log", years))
            self.assertEqual(len(store.sessions()), 2)                           # die Ansicht zählt nicht als Partie
            w.destroy()


if __name__ == "__main__":
    unittest.main()

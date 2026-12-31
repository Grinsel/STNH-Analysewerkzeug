"""Spiel-Logs sichern (gamelogs.py, logkeeper.py, logpanel.py). Start: python -m unittest discover tests"""
import gzip
import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import aftergame as ag  # noqa: E402
import gamelogs as gl  # noqa: E402
import logkeeper  # noqa: E402
import logpanel  # noqa: E402
import logs  # noqa: E402
import newversion  # noqa: E402
from appcase import AppCase  # noqa: E402

DAY = time.mktime((2026, 12, 30, 0, 0, 0, 0, 0, -1))


def log(first: str, last: str, *dates: str) -> str:
    """Nachgebautes game.log, von first bis last (Uhrzeit)."""
    return "\n".join([f"[{first}][game_application.cpp:264]: Game Version: Example v4.6.2", *(f"[{last}][effect_impl.cpp:1]: [{d}] Log effect, file: events/a.txt line: 1. x" for d in dates), f"[{last}][a.cpp:1]: end"]) + "\n"


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.logs, self.saves, self.store = self.d / "logs", self.d / "save games", gl.Store(self.d / "spiellogs")
        self.logs.mkdir()

    def put(self, f: Path, text: str, at: float) -> Path:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        os.utime(f, (at, at))
        return f

    def save(self, game: str, at: float):
        self.put(self.saves / game / "autosave.sav", "x", at)


class Keep(Case):
    def test_one_folder_per_game_named_after_the_start(self):
        end = DAY + 23 * 3600
        self.save("borg_123", end - 100)
        self.save("alt_9", end - 90000)                                          # vor dieser Sitzung
        self.put(self.logs / "game.log", log("21:14:05", "23:00:00", "2200.1.1"), end)
        self.put(self.logs / "error.log", "[21:14:09][a.cpp:1]: broken\n[23:00:00][a.cpp:1]: end\n", end)
        got = self.store.keep(self.logs, self.saves)
        self.assertEqual([p.relative_to(self.store.folder).as_posix() for p in got], ["borg_123/2026-12-30_21-14_game.log.gz", "borg_123/2026-12-30_21-14_error.log.gz"])
        self.assertIn("2200.1.1", gl.read(got[0]))
        self.assertEqual(self.store.keep(self.logs, self.saves), [])             # am Inhalt erkannt
        self.assertEqual(sorted(p.name for p in self.logs.iterdir()), ["error.log", "game.log"])      # dort entsteht nichts
        self.assertFalse((self.store.folder / "verzeichnis.sperre").exists())

    def test_both_logs_of_an_evening_stay_together(self):
        end = DAY + 23 * 3600
        self.save("borg_123", end - 100)
        self.put(self.logs / "game.log", log("18:00:00", "23:00:00", "2200.1.1"), end)
        self.put(self.logs / "error.log", "[18:00:09][a.cpp:1]: broken\n", end - 4 * 3600)      # danach kam keine Meldung mehr
        self.store.keep(self.logs, self.saves)
        self.assertEqual({(s.game, s.kind) for s in self.store.sessions()}, {("borg_123", "game"), ("borg_123", "error")})

    def test_over_midnight(self):
        r = gl.Read.of(log("23:30:00", "01:10:00", "2200.1.1").encode(), DAY + 70 * 60)
        self.assertEqual(time.strftime("%d %H:%M", time.localtime(r.start)), "29 23:30")
        mixed = b"[10:00:05][a]: x\n[10:00:04][a]: y\n[10:20:00][a]: z\n"          # zwei Zeilen vertauscht ist kein neuer Tag
        self.assertEqual(gl.Read.of(mixed, 5000).start, 5000 - 1195)

    def test_two_games_in_one_session(self):
        end = DAY + 20 * 3600
        self.save("erst_1", end - 5000)
        self.save("dann_2", end - 50)
        self.put(self.logs / "game.log", log("18:00:00", "20:00:00", "2200.1.1"), end)
        self.store.keep(self.logs, self.saves)
        s, = self.store.sessions()
        self.assertEqual((s.game, s.also), ("dann_2", ["erst_1"]))

    def test_empty_ones_are_only_noted(self):
        self.put(self.logs / "game.log", log("18:00:00", "18:30:00"), DAY + 18.5 * 3600)
        self.assertEqual(self.store.keep(self.logs, self.saves), [])
        self.assertEqual((len(self.store.empties()), self.store.sessions()), (1, []))

    def test_without_a_save_and_moved_by_hand(self):
        self.put(self.logs / "game.log", log("18:00:00", "19:00:00", "2200.1.1"), DAY + 19 * 3600)
        self.store.keep(self.logs, self.saves)
        s, = self.store.sessions()
        self.assertEqual(s.game, gl.NONE)
        self.store.move([s], "../böse:name")
        s, = self.store.sessions()
        self.assertEqual((s.file.parent.parent, "/" in s.game or ":" in s.game), (self.store.folder, False))
        self.assertEqual(self.store.keep(self.logs, self.saves), [])             # weiterhin bekannt

    def test_old_backups_come_over_and_stay(self):
        a = self.put(self.logs / "backup" / "game_2026-12-20_22-00-00.log", log("20:00:00", "22:00:00", "2210.1.1"), 1)
        self.put(self.logs / "backup" / "anderes.log", "x", 1)
        self.assertEqual(self.store.old(self.logs), [a])
        self.assertEqual(self.store.take_old([a], self.saves), 1)
        self.assertEqual(time.strftime("%Y-%m-%d %H:%M", time.localtime(self.store.sessions()[0].start)), "2026-12-20 20:00")
        self.assertTrue(a.exists())
        self.assertEqual(self.store.old(self.logs), [])

    def test_tool_and_helper_at_the_same_time(self):
        self.put(self.logs / "game.log", log("18:00:00", "19:00:00", "2200.1.1"), DAY + 19 * 3600)
        two = [threading.Thread(target=gl.Store(self.store.folder).keep, args=(self.logs, self.saves)) for _ in range(4)]
        for t in two:
            t.start()
        for t in two:
            t.join()
        self.assertEqual(len(self.store.sessions()), 1)

    def test_what_would_have_to_go(self):
        for n in range(3):
            self.put(self.logs / "game.log", log("18:00:00", "19:00:00", f"220{n}.1.1"), DAY + n * 86400 + 19 * 3600)
            self.store.keep(self.logs, self.saves)
        size = self.store.sessions()[0].size
        self.assertEqual([time.strftime("%d", time.localtime(s.start)) for s in self.store.oldest(size * 1.5)], ["31", "30"])
        self.assertEqual(self.store.oldest(1), self.store.sessions()[1:])        # die neueste bleibt immer
        self.assertEqual(self.store.oldest(size * 10), [])

    def test_the_search_reads_them(self):
        self.put(self.logs / "game.log", log("18:00:00", "19:00:00", "2200.1.1").replace(". x", ". STH_borg.1007 fired"), DAY + 19 * 3600)
        self.store.keep(self.logs, self.saves)
        (self.logs / "game.log").unlink()
        with mock.patch.object(logs, "OWN", self.store.folder):
            hit, = logs.search_logs(self.logs, ["STH_borg.1007"])
            self.assertTrue(hit.file.endswith("_game.log.gz"))
            self.assertIn("STH_borg.1007", logs.game_log_excerpt(self.logs, ["STH_borg.1007"]))

    def test_it_never_leaves_the_pc(self):
        here = Path(__file__).resolve().parent.parent
        self.assertIn("/spiellogs/", (here / ".gitignore").read_text(encoding="utf-8").split())
        self.assertIn(gl.FOLDER, newversion.OWN)


class Helper(Case):
    def test_catches_up_then_keeps_after_each_game_and_stops_when_switched_off(self):
        runs, cfgs, kept = iter([False, True, True, False]), [], []

        def cfg():
            cfgs.append(1)
            return {gl.ALWAYS: len(cfgs) <= 4, "log_dir": str(self.logs), "save_root": str(self.saves)}
        store = mock.Mock(keep=lambda *a: kept.append(len(cfgs)))
        logkeeper.loop(lambda: next(runs), lambda s: None, cfg, store)
        self.assertEqual((kept, len(cfgs)), ([1, 4], 7))

    def test_old_scripts_in_the_autostart(self):
        self.put(self.d / "start" / "Logs.lnk", "", 1).write_bytes("C:\\x\\logsicherung.ps1".encode("utf-16-le"))      # so steht es in einer Verknüpfung
        self.put(self.d / "start" / "anderes.lnk", "x", 1)
        self.assertEqual([f.name for f in gl.old_starters(self.d / "start")], ["Logs.lnk"])
        self.assertEqual(gl.old_starters(self.d / "fehlt"), [])


class InTheTool(AppCase):
    def test_after_the_game_and_when_the_tool_starts_later(self):
        app = self.app
        d = Path(app.cfg["log_dir"])
        d.mkdir(parents=True, exist_ok=True)
        (d / "game.log").write_text(log("18:00:00", "19:00:00", "2200.1.1"), encoding="utf-8")
        with mock.patch.object(app, "app_dir", Path(app.CASES).parent):
            store = gl.Store(app.app_dir / gl.FOLDER)
            ag.keep_logs(app, True, lambda: True)                                # Stellaris läuft: Finger weg
            time.sleep(.2)
            self.assertEqual(store.sessions(), [])
            app.cfg[gl.OPTION] = False
            ag.keep_logs(app)
            time.sleep(.2)
            self.assertEqual(store.sessions(), [])
            app.cfg[gl.OPTION] = True
            ag.keep_logs(app, True, lambda: False)
            end = time.time() + 5
            while not store.sessions() and time.time() < end:
                app.update()
                time.sleep(.02)
            self.assertEqual(len(store.sessions()), 1)

    def test_the_page_in_the_settings(self):
        app = self.app
        with mock.patch.object(app, "app_dir", Path(app.CASES).parent), mock.patch.object(gl, "old_starters", return_value=[]):
            app.show_settings("logs")
            p = app._settings.logs
            with mock.patch.object(gl, "set_autostart", return_value=True) as entry, mock.patch.object(logpanel.Panel, "start") as go, mock.patch.object(logpanel.messagebox, "askyesno", return_value=False) as ask:
                p.var_always.set(True)
                p.always()
                self.assertEqual((entry.called, p.var_always.get()), (False, False))      # ohne Ja geschieht nichts
                ask.return_value = True
                p.var_always.set(True)
                p.always()
                self.assertTrue(entry.call_args[0][0][-1].endswith("logkeeper.py"))
                self.assertEqual((app.cfg[gl.ALWAYS], go.call_count), (True, 1))
                p.var_always.set(False)
                p.always()
                self.assertEqual((entry.call_args[0][0], app.cfg[gl.ALWAYS]), (None, False))
            p.cmb.current(0)
            p.cmb.event_generate("<<ComboboxSelected>>")
            app.update()
            self.assertEqual(app.cfg[gl.LIMIT], 1)
            app._settings.close()


if __name__ == "__main__":
    unittest.main()

"""Tests für den Absturzbericht. Start: python -m unittest discover tests"""
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import bluescreen  # noqa: E402
import crash  # noqa: E402
import journal  # noqa: E402
import winstate  # noqa: E402


class Crash(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = Path(tmp.name)
        self.debug = self.app / "debug"

    def child(self, code):
        return subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, {str(ROOT)!r}); import crash, faulthandler, os\n"
                               f"r = crash.Run({str(self.debug)!r}, '9.9.9'); print(r.leftovers()); r.start()\n{code}"],
                              capture_output=True, text=True, timeout=60)

    def why(self, **logs) -> str:
        """Bericht mit diesen Protokollen. Ergebnis: der Satz zur Ursache."""
        for f in self.debug.glob("*.log"):
            f.unlink()
        self.debug.mkdir(exist_ok=True)
        for name, text in logs.items():
            (self.debug / f"{name}.log").write_text(text, encoding="utf-8")
        text = crash.build(self.app, "1", "", "9")
        return text.partition("Vermutliche Ursache: ")[2].partition("\n")[0]

    def test_likely_cause_of_each_kind(self):
        trace = "=== 2026-12-27 10:00:00  Version 1, Fall -\nTraceback (most recent call last):\n  File \"x.py\", line 3, in {}\n    a()\n    ~^^\n{}\n\n"
        for error, want in (("PermissionError: [WinError 32] Der Prozess kann nicht zugreifen: 'a'", "gesperrt: Ein anderes"), ("PermissionError: [Errno 13] Permission denied: 'a'", "darf dort nicht"),
                            ("FileNotFoundError: [Errno 2] No such file or directory: 'a'", "fehlt"), ("MemoryError", "Arbeitsspeicher"), ("OSError: [Errno 28] No space left on device", "Festplatte"),
                            ("OSError: [WinError 112] Es steht nicht genug Platz zur Verfügung", "Festplatte"), ("RuntimeError: Ollama nicht erreichbar (x)", "Ollama war"),
                            ("KeyError: 'PermissionError'\nzweite Zeile", "Fehler im Werkzeug selbst (KeyError)"), ("etwas ganz anderes", "unbekannt")):
            self.assertIn(want, self.why(fehler=trace.format("f", error)), error)
        self.assertIn("(URLError)", self.why(fehler=trace.format("read", "urllib.error.URLError: <urlopen error [WinError 10061]>")).replace("urllib.error.", ""))      # nicht jede Verbindung ist Ollama
        self.assertIn("Ollama war", self.why(fehler=trace.format("ollama_models", "urllib.error.URLError: <urlopen error [WinError 10061]>")))
        for end, want in (("(keine Fehlerstelle: von außen beendet, z. B. Task-Manager)", "von außen"), ("(Windows ist seit dem Start dieses Laufs mit einem Bluescreen abgestürzt: Code 0x9F)", "Bluescreen"),
                          ("(Der PC ging seit dem Start dieses Laufs ohne Herunterfahren aus, z. B. Stromausfall)", "Stromausfall"), ("Windows fatal exception: access violation\n  File \"a.py\"", "unbekannt")):
            self.assertIn(want, self.why(absturz=f"=== 2026-12-27 10:00:00  bemerkt: nicht normal beendet\nVersion 1\n{end}\n"), end)
        self.assertIn("danach ging es weiter", self.why(haenger="=== 2026-12-27 10:00:00  Version 1: Fenster reagiert seit 15 s nicht\n    2026-12-27 10:00:20  reagiert wieder, nach 20 s\n"))

    def test_only_what_really_led_to_the_error(self):
        first = "Traceback (most recent call last):\n  File \"x.py\", line 1, in f\nPermissionError: [Errno 13] x\n\n{}\n\nTraceback (most recent call last):\n  File \"x.py\", line 2, in f\nRuntimeError: y\n"
        head = "=== 2026-12-27 10:00:00  Version 1, Fall -\n"
        self.assertIn("gesperrt", self.why(fehler=head + first.format("The above exception was the direct cause of the following exception:")))
        self.assertIn("(RuntimeError)", self.why(fehler=head + first.format("During handling of the above exception, another exception occurred:")))

    def test_newest_entry_counts_and_no_entry_says_nothing(self):
        old, new = "=== 2026-12-26 10:00:00  Version 1, Fall -\nTraceback:\n  File\nMemoryError\n", "=== 2026-12-27 10:00:00  Version 1: Fenster reagiert seit 15 s nicht\n"
        self.assertIn("nicht reagiert", self.why(fehler=old, haenger=new))
        self.assertEqual(self.why(), "")

    def test_normal_end_leaves_nothing(self):
        self.child("r.stop()")
        self.assertEqual(list(self.debug.iterdir()), [])

    def test_hard_crash_is_kept_with_place(self):
        self.assertNotEqual(self.child("faulthandler._sigsegv()").returncode, 0)
        run = crash.Run(self.debug, "9.9.9")
        self.assertEqual((run.leftovers(), run.leftovers()), (1, 0))        # nur einmal melden
        text = (self.debug / "absturz.log").read_text(encoding="utf-8")
        self.assertIn("Version 9.9.9", text)
        self.assertIn("File \"<string>\"", text)

    def test_killed_from_outside(self):
        self.child("os._exit(1)")
        crash.Run(self.debug, "x").leftovers()
        self.assertIn("von außen beendet", (self.debug / "absturz.log").read_text(encoding="utf-8"))

    EVENT = ("<Event xmlns='x'><System><EventID>41</EventID><TimeCreated SystemTime='2026-12-25T04:27:04.0848050Z'/><Computer>MEIN-PC</Computer></System>"
             "<EventData><Data Name='BugcheckCode'>{}</Data><Data Name='BugcheckParameter1'>0x3</Data></EventData></Event>")

    def test_bluescreen_from_the_event_log(self):
        for code, want in ((0x9F, "Bluescreen abgestürzt: Code 0x9F (DRIVER_POWER_STATE_FAILURE), Neustart am 25.12.2026 um "), (0x7777, "Code 0x7777, Neustart"), (0, "ohne Herunterfahren aus")):
            self.assertIn(want, bluescreen.read(self.EVENT.format(code)))
        self.assertNotIn("MEIN-PC", bluescreen.read(self.EVENT.format(1)))
        for bad in ("", "<Event></Event>", "kein XML", self.EVENT.format("x")):
            self.assertEqual(bluescreen.read(bad), "")

    def test_bluescreen_is_in_the_report_and_only_since_the_start(self):
        self.child("os._exit(1)")
        asked = []
        with mock.patch.object(bluescreen, "events", lambda since: asked.append(since) or self.EVENT.format(0x116)):
            self.assertEqual(crash.Run(self.debug, "x").leftovers(), 1)
        self.assertLess(abs(asked[0] - time.time()), 60)
        text = crash.build(self.app, "1", "", "")
        self.assertIn("Code 0x116 (VIDEO_TDR_FAILURE)", text)
        self.assertNotIn("von außen beendet", text)

    def test_nothing_readable_keeps_the_old_text(self):
        with mock.patch.object(bluescreen.subprocess, "run", side_effect=OSError):
            self.assertEqual(bluescreen.since(time.time()), "")
        self.assertEqual(bluescreen.since(time.time() + 9e4), "")                             # echte Abfrage: in der Zukunft liegt nichts

    def test_second_window_is_no_crash(self):
        run = crash.Run(self.debug, "1")
        run.start()
        self.addCleanup(run.stop)
        self.assertEqual(self.child("r.stop()").stdout.strip(), "0")
        self.assertTrue(run.mark.is_file())

    def test_hang_is_noted_once_and_ends(self):
        seen = []
        run = crash.Run(self.debug, "1", seen.append, hang=.2)
        notes, run.recent = [], lambda: "Knopf Suchen"
        run.note = lambda kind, text: notes.append(text)
        run.start()
        self.addCleanup(run.stop)
        time.sleep(.5)
        self.assertFalse((self.debug / "haenger.log").exists())             # vor dem ersten Lebenszeichen zählt nichts
        log = lambda: (self.debug / "haenger.log").read_text(encoding="utf-8") if (self.debug / "haenger.log").exists() else ""
        run.beat()
        end = time.time() + 20                                              # auf einem ausgelasteten PC dauert alles länger
        while "reagiert seit" not in log() and time.time() < end:
            time.sleep(.05)
        time.sleep(.5)                                                      # hängt weiter: kein zweiter Eintrag
        text = log()
        self.assertEqual(text.count("reagiert seit"), 1)
        self.assertIn("Letzte Bedienung:\nKnopf", text)
        self.assertIn("reagiert seit", "".join(notes))                      # Beginn auch im laufenden Protokoll
        self.assertIn("test_hang_is_noted_once_and_ends", text)             # die Stelle, an der das Fenster stand
        self.assertNotIn("reagiert wieder", text)
        while not seen and time.time() < end:
            run.beat()
            time.sleep(.03)
        self.assertIn("reagiert wieder", log())
        self.assertEqual(len(seen), 1)
        self.assertIn("reagiert wieder", notes[-1])

    def hung(self, states, last=.95, ask=None):
        """Ein Hänger, bei dem Windows der Reihe nach diese Zustände nennt. Ergebnis: (haenger.log, Protokoll, gemeldet)"""
        seen, notes, left = [], [], list(states)
        with mock.patch.object(crash, "AGAIN", (.4, .7)), mock.patch.object(crash.winstate, "look", lambda thread: left.pop(0) if len(left) > 1 else left[0]):
            run = crash.Run(self.debug, "1", seen.append, hang=.2)
            run.note, run.asking = lambda kind, text: notes.append(text), lambda: ask
            run.start()
            self.addCleanup(run.stop)
            run.beat()
            end = time.time() + 20
            while len(notes) < 3 and time.time() < end:
                time.sleep(.02)
            while not notes[-1].startswith("reagiert wieder") and time.time() < end:
                run.beat()
                time.sleep(.03)
            run.stop()
        f = self.debug / "haenger.log"
        return f.read_text(encoding="utf-8") if f.exists() else "", notes, seen

    def test_looked_at_again_but_not_for_ever(self):
        text, notes, seen = self.hung([winstate.State(front=True, idle=3)])
        self.assertEqual((text.count("=== "), text.count("immer noch"), len(notes), len(seen)), (1, 2, 4, 1))
        self.assertEqual(text.count("im Vordergrund ja, minimiert nein, letzte Eingabe am PC vor 3 s"), 3)

    def test_an_open_menu_is_no_failure(self):
        text, notes, seen = self.hung([winstate.State(menu=True)])
        self.assertEqual((text, seen), ("", []))
        self.assertIn("ein Menü ist offen. Kein Fehler", notes[0])

    def test_an_open_file_dialog_is_no_failure(self):
        for state in (winstate.State(windows=2), None):                     # None: Windows sagt nichts, dann zählt, was das Werkzeug weiß
            text, notes, seen = self.hung([state], ask=("Dateiauswahl", 1))
            self.assertEqual((text, seen), ("", []))
            self.assertIn("Dateiauswahl ist offen. Kein Fehler", notes[0])

    def test_a_file_dialog_that_does_not_appear_is_named(self):
        text, notes, seen = self.hung([winstate.State(windows=1)], ask=("Dateiauswahl", 1))
        self.assertIn("Dateiauswahl ist nach", text)
        self.assertIn("noch nicht zu sehen", text)
        self.assertEqual(len(seen), 1)

    def test_a_menu_first_and_then_really_stuck(self):
        text, notes, seen = self.hung([winstate.State(moving=True), winstate.State()])
        self.assertIn("das Fenster wird festgehalten", notes[0])
        self.assertEqual((text.count("=== "), len(seen)), (1, 1))

    def test_never_the_title_of_another_window(self):
        """Weder Titel noch Programm: Danach darf winstate.py gar nicht erst fragen."""
        code = (ROOT / "winstate.py").read_text(encoding="utf-8")
        for name in ("GetWindowText", "GetClassName", "ModuleFileName", "ProcessImageName", "SendMessage"):
            self.assertNotIn(name, code)

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_what_windows_says_about_this_process(self):
        got = winstate.look(threading.get_native_id())
        self.assertTrue(got is None or got.held == "" and "Zustand: " in got.text())          # ohne Fenster gibt es vielleicht nichts zu sagen

    def test_report_has_no_user_names(self):
        self.debug.mkdir()
        entry = "=== 2026-12-24 10:00:0{}  Fall -\n  File \"C:\\Users\\Max Muster\\Desktop\\x.py\", line 1\n{}\\gui.py\n"
        (self.debug / "fehler.log").write_text("\n".join(entry.format(i, self.app) for i in range(5)), encoding="utf-8")
        text = crash.build(self.app, "1.2.3", "Windows 11", "9.0", "10:00:00  Bereit")
        self.assertNotIn("Muster", text)
        self.assertNotIn(str(self.app), text)
        self.assertIn("<Werkzeug>\\gui.py", text)
        self.assertEqual(text.count("=== 2026-12-24"), 3)                   # nur die letzten
        self.assertIn("10:00:04", text)
        self.assertIn("Bereit", text)

    def test_program_errors_name_the_version(self):
        journal.Journal(self.app, "1.2.3").error("", "Traceback x")
        self.assertRegex(crash.last_entries(self.debug / "fehler.log"), r"^=== \d{4}-.*  Version 1\.2\.3, Fall -\nTraceback x")
        self.assertEqual([f.name for f in crash.old_logs(self.app)], ["fehler.log"])

    def test_own_words_stay_after_clearing(self):
        build = lambda: crash.build(self.app, "1", "Windows 11", "9.0")
        self.debug.mkdir()
        (self.debug / "fehler.log").write_text("=== 2026-12-21 10:00:00\nalter Fehler", encoding="utf-8")
        shown = "Ich habe nur gescannt.\n" + build()
        (self.debug / "fehler.log").unlink()
        text = crash.refresh(shown, build())
        self.assertTrue(text.startswith("Ich habe nur gescannt.\nARGUS 1"))
        self.assertNotIn("alter Fehler", text)
        self.assertEqual(text.count("#####"), 3)

    def test_long_entries_are_cut_in_the_middle(self):
        self.debug.mkdir()
        (self.debug / "fehler.log").write_text("=== 2026-12-24 10:00:00\nANFANG" + "x" * 9000 + "ENDE", encoding="utf-8")
        text = crash.last_entries(self.debug / "fehler.log")
        self.assertLess(len(text), 6200)
        self.assertTrue("ANFANG" in text and text.endswith("ENDE") and "gekürzt" in text)


if __name__ == "__main__":
    unittest.main()

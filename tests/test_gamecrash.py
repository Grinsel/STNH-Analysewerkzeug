"""Absturzberichte von Stellaris (gamecrash.py). Start: python -m unittest discover tests"""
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

import cases as cs  # noqa: E402
import gamecrash as gc  # noqa: E402
import report as rp  # noqa: E402
from appcase import AppCase  # noqa: E402

FILES = {"error.log": "[10:00:01][a.cpp:1]: Can't open C:\\Users\\Max\\Documents\\x.txt\n",
         "exception.txt": "Application: Stellaris\n1 stellaris.exe in C:\\Users\\Max\\game\n",
         "meta.yml": 'SavePath: "C:/Users/Max/Documents/save games"\nPlatform: steam\n',
         "settings.txt": 'graphics={\n\tname="keep"\n}\nname="Captain Kirk"\nlanguage="l_german"\n',
         "system.log": "[1][pdx_audio_sdl.cpp:110]: [0] Audio device: Kopfhörer von Max\n[1][pdx_audio_sdl.cpp:117]: [0] Audio driver: wasapi\n"
                       "[1][x.cpp:1]: Captain Kirk joined\n",
         "minidump.dmp": "Max Captain Kirk"}


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.logs, self.out = self.base / "Stellaris" / "logs", self.base / "out"
        self.logs.mkdir(parents=True)
        patch = mock.patch.dict(os.environ, USERNAME="Max")
        patch.start()
        self.addCleanup(patch.stop)

    def crash(self, name="stellaris_20261204_092420", files=FILES, sub="") -> Path:
        d = self.logs.parent / "crashes" / name / sub
        d.mkdir(parents=True)
        for n, text in files.items():
            (d / n).write_bytes(text.encode("utf-8"))
        return self.logs.parent / "crashes" / name

    def packed(self, folder, limit=1 << 20):
        z, left = gc.pack(folder, self.out, limit)
        with zipfile.ZipFile(z) as f:
            return {n: f.read(n).decode("utf-8") for n in f.namelist()}, left


class Finding(Base):
    def test_none_empty_and_several(self):
        self.assertEqual(gc.listed(self.logs), [])
        self.crash("stellaris_20261203_080000", {})
        self.crash("stellaris_20261203_090000", {"minidump.dmp": "x"})          # nur Arbeitsspeicher: nichts zum Anhängen
        self.crash("irgendwas")
        self.assertEqual(gc.listed(self.logs), [])
        for n in ("stellaris_20251012_082827", "stellaris_20261204_092420"):
            self.crash(n)
        self.assertEqual([c.when for c in gc.listed(self.logs)], ["04.12.2026, 09:24", "12.10.2025, 08:28"])

    def test_broken_date(self):
        self.crash("stellaris_20269904_092420")
        self.assertEqual(gc.listed(self.logs), [])

    def test_doubts(self):
        now = time.time()
        self.assertEqual(gc.doubts(now - 60, [now - 600], now), [])
        self.assertEqual(len(gc.doubts(now - 60, [now], now)), 1)
        self.assertEqual(len(gc.doubts(now - 2 * gc.OLD, [now], now)), 2)

    def test_attached(self):
        self.assertEqual([p.name for p in gc.attached(["a/x.csv", "a/stellaris_20261204_092420.zip"])], ["stellaris_20261204_092420.zip"])


class Packing(Base):
    def test_no_names_and_no_dump(self):
        folder = self.crash()
        before = {p.name: p.read_bytes() for p in folder.iterdir()}
        got, left = self.packed(folder)
        self.assertEqual((set(got), left), (set(FILES) - {"minidump.dmp"}, []))
        for name, text in got.items():
            self.assertNotIn("Max", text, name)
            self.assertNotIn("Kirk", text, name)
        self.assertIn("Audio driver: wasapi", got["system.log"])
        self.assertIn('language="l_german"', got["settings.txt"])
        self.assertEqual({p.name: p.read_bytes() for p in folder.iterdir()}, before)        # das Original bleibt

    def test_older_versions_use_a_subfolder(self):
        got, _ = self.packed(self.crash(sub="logs"))
        self.assertIn("logs/error.log", got)
        self.assertFalse([n for n in got if n.endswith(".dmp")])

    def test_huge_file_is_left_out_and_named(self):
        folder = self.crash()
        with mock.patch.object(gc, "BIGGEST", 1000):
            (folder / "error.log").write_bytes(b"x" * 2000)
            got, left = self.packed(folder)
        self.assertNotIn("error.log", got)
        self.assertEqual(left, ["error.log (zu groß)"])

    def test_fits_the_limit(self):
        folder = self.crash()
        (folder / "error.log").write_bytes(os.urandom(200_000).hex().encode())
        got, left = self.packed(folder, 50_000)
        self.assertIn("exception.txt", got)
        self.assertEqual(left, ["error.log (zu groß)"])
        self.assertLessEqual((self.out / f"{folder.name}.zip").stat().st_size, 50_000)

    def test_unknown_and_unreadable(self):
        folder = self.crash(files={**FILES, "extra.bin": "Max"})
        real = Path.read_bytes
        with mock.patch.object(Path, "read_bytes", lambda p: (_ for _ in ()).throw(PermissionError()) if p.name == "meta.yml" else real(p)):
            got, left = self.packed(folder)
        self.assertEqual(sorted(left), ["extra.bin (unbekannte Art)", "meta.yml (nicht lesbar)"])
        self.assertNotIn("meta.yml", got)

    def test_nothing_readable(self):
        with mock.patch.object(Path, "read_bytes", side_effect=PermissionError()):
            z, left = gc.pack(self.crash(), self.out, 1 << 20)
        self.assertIsNone(z)
        self.assertEqual(len(left), 5)
        self.assertFalse(self.out.exists())

    def test_utf16_and_broken_bytes_survive(self):
        text = "C:\\Users\\Max\\a ü"
        self.assertEqual(gc.cleaned("a.log", text.encode("utf-16")).decode("utf-16"), "C:\\Users\\<user>\\a ü")
        self.assertEqual(gc.cleaned("a.log", b"\xff\x80 ok"), b"\xff\x80 ok")


class InTheReport(unittest.TestCase):
    def test_red_without_a_crash_report(self):
        r = rp.Report(title="T", problem="P", mod_version="a")
        light, notes = cs.checklist(r, [], crash=True)
        self.assertEqual((light, notes[0].split(":")[0]), ("rot", "Absturzbericht von Stellaris fehlt"))
        self.assertNotEqual(cs.checklist(r, [])[0], "rot")

    def test_none_was_created(self):
        self.assertIn("No crash report was created", rp.Report(title="T", no_crash=True).body())
        self.assertNotIn("rash report", rp.Report(title="T").body())


class InTheTool(AppCase):
    def crash(self, at: float) -> Path:
        d = Path(self.app.cfg["log_dir"]).parent / "crashes" / time.strftime("stellaris_%Y%m%d_%H%M%S", time.localtime(at))
        d.mkdir(parents=True)
        for n, text in FILES.items():
            (d / n).write_text(text, encoding="utf-8")
        return d

    def wait(self, done):
        end = time.time() + 10

        def poll():
            self.app.quit() if done() or time.time() > end else self.app.after(20, poll)
        self.app.after(20, poll)
        self.app.mainloop()
        self.assertTrue(done())

    def test_only_offered_when_it_is_about_a_crash(self):
        r = self.app.report_page
        row, _, _, _, chk = r._crash_rows[0]
        shown = lambda: (bool(row.winfo_manager()), bool(chk.winfo_manager()))
        r.preview()
        self.assertEqual(shown(), (False, False))
        r.set_kind("graphics")
        self.assertEqual(shown(), (True, False))                                # nur ein Angebot
        self.assertNotIn("Absturzbericht", r.lbl_check.cget("text"))
        r.set_kind("crash")
        self.assertEqual(shown(), (True, True))
        self.assertIn("Absturzbericht", r.lbl_check.cget("text"))
        self.assertIn("nicht melden", r.lbl_light.cget("text"))
        r.var_no_crash.set(True)
        r.preview()
        self.assertNotIn("Absturzbericht", r.lbl_check.cget("text"))
        self.assertIn("No crash report was created", r.build().body())
        r.set_kind("text")
        self.assertNotIn("No crash report was created", r.build().body())

    def test_nothing_there(self):
        self.assertIsNone(self.app.report_page.pick_crash())

    def test_attached_only_after_the_click_and_kept(self):
        app, r = self.app, self.app.report_page
        app.txt_desc.insert("1.0", "Absturz beim Laden")
        r.set_kind("crash")
        old, new = self.crash(time.time() - 3 * gc.OLD), self.crash(time.time() - 60)
        w = r.pick_crash()
        self.assertEqual((w.chosen().folder, w.lbl_doubt.cget("text"), r.files), (new, "", []))
        w.tree.selection_set("1")
        w.look()
        self.assertEqual(w.chosen().folder, old)
        self.assertIn("älter als ein Tag", w.lbl_doubt.cget("text"))
        w.tree.selection_set("0")
        w.make()
        self.wait(lambda: r.files)
        z, = r.files
        self.assertEqual(z.name, new.name + ".zip")
        self.assertNotIn("Absturzbericht", r.lbl_check.cget("text"))
        self.assertIn(z.name, r.build().body())
        d = r.export()
        r.clear()
        self.assertEqual(r.files, [])
        r.import_(d)
        self.assertEqual(r.files, [z])
        r.vars["title"].set("Crash")
        got = []
        r._make_package(got.append)
        self.wait(lambda: got)
        folder = got[0][0]
        with zipfile.ZipFile(folder / z.name) as f:
            self.assertNotIn("minidump.dmp", f.namelist())
        r.drop_crash()
        self.assertEqual(r.files, [])

    def test_warning_when_the_name_is_still_in_the_package(self):
        r = self.app.report_page
        r.vars["title"].set("T")
        r._make_package()
        self.wait(lambda: not r._packing)
        self.assertEqual(self.dialogs, [])
        extra = self.app.CASES.parent / "liste.bin"
        extra.write_bytes(b"D:/Eigene/Benutzerin7/x")
        r.files = [extra]
        with mock.patch.dict(os.environ, USERNAME="Benutzerin7"):
            r._make_package()
            self.wait(lambda: not r._packing)
        self.assertIn("liste.bin", self.dialogs[-1]["message"])

    def test_after_the_game(self):
        import aftergame as ag
        app, now = self.app, time.time()
        self.crash(now - 9000)
        Path(app.cfg["log_dir"]).mkdir(parents=True, exist_ok=True)
        collect = lambda: ag.collect(now - 3600, now, Path(app.cfg["log_dir"]), app.save_root, app.stands, ag.el.LogVersions(Path(app.var_mod.get()), ""), [])
        self.assertTrue(collect().empty)                                        # der alte zählt nicht
        self.crash(now - 30)
        left = collect()
        self.assertFalse(left.empty)
        w = ag.Window(app, left)
        self.assertTrue(w.var_crash.get())
        w.btn.invoke()
        self.wait(lambda: "Absturzbericht angehängt" in app.var_info.get())
        f, = app.CASES.glob("*.json")
        rep = json.loads(f.read_text(encoding="utf-8"))["bugreport"]
        self.assertEqual((rep["kind"], len(gc.attached(rep["files"]))), ("crash", 1))
        self.assertEqual(app.report_page.files, [])                             # der offene Fall bleibt, wie er ist


if __name__ == "__main__":
    unittest.main()

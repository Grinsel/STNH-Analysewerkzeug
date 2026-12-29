"""Paket ohne Python-Installation (package.py) und neue Version einspielen (newversion.py). Start: python -m unittest discover tests"""
import fnmatch
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import brand  # noqa: E402
import newversion as nv  # noqa: E402
import online  # noqa: E402
import package as pk  # noqa: E402
from appcase import AppCase  # noqa: E402

ONE = {"gui.py": b'VERSION = "1.0.0"\n', "old.py": b"weg", "regeln.md": b"alt", "ARGUS.bat": b"start", "python_3.13.1/pythonw.exe": b"exe"}
TWO = {"gui.py": b'VERSION = "1.1.0"\n', "regeln.md": b"neu", "icons/new.png": b"bild", "ARGUS.bat": b"start 2", "python_3.13.2/pythonw.exe": b"exe 2"}
MINE = {"faelle/1.json": "Fall", "fallordner/1/a.png": "Bild", "vorschlaege/x.json": "V", "einstellungen.json": "{}", "testplan.json": "[]", "debug/a.log": "x", "eigenes.txt": "bleibt"}


def everything(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file() and not p.relative_to(root).as_posix().startswith(nv.KEPT)}


def zipped(files: dict, top="ARGUS/") -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for n, b in files.items():
            z.writestr(top + n, b)
    return out.getvalue()


class Put(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = self.root / "ARGUS"
        with zipfile.ZipFile(pk.pack(ONE, self.root)) as z:      # so, wie es jemand auspackt
            z.extractall(self.root)
        for n, text in MINE.items():
            (self.home / n).parent.mkdir(parents=True, exist_ok=True)
            (self.home / n).write_text(text, encoding="utf-8")
        self.two = pk.pack(TWO, self.root).read_bytes()

    def test_new_files_in_and_own_ones_untouched(self):
        before = everything(self.home)
        plan, files = nv.look(self.two)
        kept = nv.put(self.home, plan, files)
        after = everything(self.home)
        for n in MINE:
            self.assertEqual(after[n], before[n], n)
        for n, b in TWO.items():
            self.assertEqual(after[n], b, n)
        self.assertNotIn("old.py", after)
        self.assertIn("python_3.13.1/pythonw.exe", after)        # läuft vielleicht noch, und Verknüpfungen zeigen darauf
        self.assertEqual(nv.packed(self.home)["version"], "1.1.0")
        self.assertFalse((self.home / nv.STAGE).exists())
        for n in ("gui.py", "old.py", "faelle/1.json", "einstellungen.json", "testplan.json", "vorschlaege/x.json"):
            self.assertEqual((kept / n).read_bytes(), before[n], n)

    def test_a_fault_at_any_step_brings_everything_back(self):
        before, plan_files = everything(self.home), nv.look(self.two)
        real = Path.replace
        for stop in range(1, 7):
            calls = []

            def breaks(this, target):
                calls.append(target)
                if len(calls) == stop:
                    raise PermissionError("gesperrt")
                return real(this, target)
            with self.subTest(stop=stop), mock.patch.object(Path, "replace", breaks), self.assertRaises(nv.Refused):
                nv.put(self.home, *plan_files)
            self.assertEqual(everything(self.home), before)
            for d in self.home.glob(nv.KEPT + "*"):              # sonst träfe der nächste Versuch in derselben Sekunde denselben Ordner
                d.rename(self.root / f"weg{stop}")

    def test_what_is_not_ours_is_refused(self):
        def package(files):
            sums = {n: hashlib.sha256(b).hexdigest() for n, b in files.items()}
            return zipped(files | {nv.LIST: json.dumps({"version": "9", "files": sums}).encode()})
        self.assertEqual(nv.look(package(TWO))[1], TWO)
        for bad in ("../x.py", "a/../../x.py", "C:/x.py", "faelle/1.json", "FAELLE/1.json", "einstellungen.json", "testplan_beta.json", "_sicherung_1/x", ".git/config", "a.py:strom", "faelle./1.json", "FALLOR~1/1.json", "a//b", "/x.py", "GUI.py"):
            with self.subTest(bad=bad), self.assertRaises(nv.Refused):
                nv.look(package(TWO | {bad: b"x"}))
        whole = zipfile.ZipFile(io.BytesIO(package(TWO)))
        parts = {n: whole.read(n) for n in whole.namelist()}
        for raw in (b"kein zip", zipped({}), zipped(TWO), zipped(parts | {"ARGUS/gui.py": b"anders"}, ""), zipped(parts | {"ARGUS/mehr.py": b""}, ""), zipped(parts | {"daneben.py": b""}, ""), zipped({k: b for k, b in parts.items() if "regeln" not in k}, "")):
            with self.assertRaises(nv.Refused):
                nv.look(raw)
        with mock.patch.object(nv, "UNPACKED", 5), self.assertRaises(nv.Refused):
            nv.look(package(TWO))

    def test_only_in_a_package(self):
        self.assertIsNone(nv.packed(Path(nv.__file__).parent))
        (self.home / ".git").mkdir()                             # Paket und Fork im selben Ordner: Fork ist zuständig
        self.assertIsNone(nv.packed(self.home))
        with self.assertRaises(nv.Refused):
            nv.put(self.home, *nv.look(self.two))

    def test_own_folders_are_all_known(self):
        lines = [x.strip("/") for x in (Path(nv.__file__).parent / ".gitignore").read_text(encoding="utf-8").splitlines() if x and not x.startswith("#")]
        for x in lines:
            if x not in ("benchmarks/ergebnisse", "__pycache__", "*.pyc", "python_*", nv.LIST, *pk.FIRST):
                self.assertFalse(nv.fine(x.replace("*", "x")), x)


class Online(unittest.TestCase):
    def test_the_sum_from_github_decides(self):
        good = {"name": "ARGUS_1.2.0.zip", "browser_download_url": nv.FILES + "v1.2.0/ARGUS_1.2.0.zip", "digest": "sha256:" + hashlib.sha256(b"zip").hexdigest(), "size": 3}
        ask = lambda *assets: nv.latest(lambda *a: json.dumps({"assets": list(assets)}).encode())
        new = ask({"name": "x"}, good)
        self.assertEqual((new["version"], new["size"]), ("1.2.0", 3))
        self.assertEqual(nv.load(new, lambda *a: b"zip"), b"zip")
        with self.assertRaises(nv.Refused):
            nv.load(new, lambda *a: b"anders")
        for wrong in ({"digest": None}, {"digest": "md5:1"}, {"browser_download_url": "https://example.org/ARGUS_1.2.0.zip"}, {"name": "ARGUS_1.2.0.zip.exe"}, {"size": "3"}):
            self.assertIsNone(ask(good | wrong), wrong)
        for raw in (b"[]", b'{"assets": 0}', b'{"assets": [1]}'):
            self.assertIsNone(nv.latest(lambda *a: raw))
        with mock.patch.object(online, "read", side_effect=online.NotThere("Die Seite antwortet mit einem Fehler (404). …")) as none:
            self.assertIsNone(nv.latest(none))
        self.assertGreater(nv.order("1.10.0"), nv.order("1.9.9"))

    def test_follows_only_github(self):
        h = nv._Github()
        for url in ("https://example.org/a", "http://release-assets.githubusercontent.com/a", "https://github.com/jemand/anders/a.zip", "https://release-assets.githubusercontent.com.example.org/a"):
            with self.subTest(url=url), self.assertRaises(online.NotThere):
                h.redirect_request(None, None, 302, "", {}, url)


class Package(unittest.TestCase):
    def test_same_content_and_nothing_private(self):
        try:
            files = pk.tool()
        except (OSError, subprocess.SubprocessError):
            self.skipTest("kein Git")
        self.assertTrue({"gui.py", "STNH Loc Scanner.pyw", "Starten.bat", "sprachen.json", "LICENSE", "ANLEITUNG.md"} <= files.keys())
        self.assertTrue(all(map(nv.fine, files)))
        self.assertFalse([n for n in files if n.startswith(("tests/", "convo/", ".git"))])

    @unittest.skipUnless(sys.platform == "win32", "Reihenfolge im Explorer von Windows")
    def test_the_start_is_the_first_file_one_sees(self):
        """So sortiert der Explorer: erst die Ordner, dann die Dateien, nach StrCmpLogicalW."""
        import ctypes
        import functools
        cmp = ctypes.WinDLL("shlwapi").StrCmpLogicalW
        cmp.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
        try:
            files = pk.tool()
        except (OSError, subprocess.SubprocessError):
            self.skipTest("kein Git")
        top = sorted({n for n in (*files, *pk.FIRST, pk.LIST, "einstellungen.json", "testplan.json") if "/" not in n}, key=functools.cmp_to_key(cmp))
        self.assertEqual(top[:2], ["_ARGUS_START.bat", "_README_LIESMICH.txt"])

    def test_the_first_words_are_true(self):
        text = pk.FIRST["_README_LIESMICH.txt"].decode("utf-8-sig")
        self.assertEqual((text.count("_ARGUS_START.bat"), text.count('"faelle"'), text.count('"fallordner"'), text.count('"einstellungen.json"')), (2, 2, 2, 2))
        self.assertTrue({"faelle", "fallordner", "einstellungen.json"} <= set(nv.OWN))

    def test_older_packages_accept_the_new_one(self):
        """Der Knopf in 1.211.0 und 1.212.0 prüft mit seinen eigenen Regeln. Was hier steht, darf sich darum nie ändern."""
        home = ("faelle", "fallordner", "vorschlaege", "testplan*.json", "einstellungen.json", "bugreports", "screenshots", "staende", "grosspruefung", "prompts", "debug", "grundspiel", "testmod_archiv", "_sicherung_*", "_neu", ".git", "*.sav", "*.log")
        try:
            names = [*pk.tool(), *pk.FIRST]
        except (OSError, subprocess.SubprocessError):
            self.skipTest("kein Git")
        self.assertTrue({"gui.py", "ARGUS.bat"} <= set(names))
        self.assertEqual((pk.TOP, pk.LIST), ("ARGUS", "paket.json"))
        self.assertEqual([n for n in names if any(fnmatch.fnmatch(n.split("/")[0].lower(), o) for o in home) or re.search(r'[\\:*?"<>|]|~\d', n)], [])

    def test_a_wrong_python_is_never_packed(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "p.zip").write_bytes(b"falsch")
            with self.assertRaises(SystemExit):
                pk.python(Path(d) / "p.zip")
        self.assertTrue(pk.URL.startswith("https://www.python.org/ftp/python/"))

    def test_shortcut_and_restart_use_the_same_python(self):
        exe = nv.HERE / "python_3.13.1" / "python.exe"
        with mock.patch.object(nv.sys, "executable", str(exe)):
            self.assertEqual(brand.starter()[0], str(exe.with_name("pythonw.exe")))
        self.assertIsNone(nv.runner())


@unittest.skipUnless(os.environ.get("GITHUB_ACTIONS"), "lädt Python und öffnet ein Fenster, darum nur auf GitHub")
class WithoutPython(unittest.TestCase):
    """Das echte Paket auf einem PC, auf dem kein Python zu finden ist."""

    def test_unpack_start_and_find_a_case(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            root = Path(d).resolve() / "Ordner mit Leerzeichen & Ümlaut"
            out = pk.pack(pk.tool() | pk.python() | pk.FIRST, root)
            print("Paket:", out.name, f"{out.stat().st_size / 1_048_576:.1f} MB")
            nv.look(out.read_bytes())
            with zipfile.ZipFile(out) as z:
                z.extractall(root)
            home = root / "ARGUS"
            system = os.environ["SystemRoot"]
            env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")} | {"PATH": rf"{system}\System32;{system}", "PYTHONHOME": r"C:\gibt\es\nicht"}
            py = home / pk.RUNTIME / "python.exe"
            (home / "faelle").mkdir()
            (home / "faelle" / "20261228_120000.json").write_text(json.dumps({"when": "2026-12-28 12:00", "title": "Von außen", "status": "Entwurf", "desc": "x"}), encoding="utf-8")
            seen = subprocess.run([str(py), "-c", "import sys; sys.path.insert(0, sys.argv[1]); import gui, cases, newversion; print(newversion.packed()['version'], newversion.runner(), [c.title for c in cases.CaseIndex(gui.App.CASES).all()])", str(home)],
                                  capture_output=True, text=True, encoding="utf-8", errors="replace", env=env | {"PYTHONIOENCODING": "utf-8"}, cwd=home, timeout=120)
            self.assertEqual(seen.returncode, 0, seen.stderr)
            self.assertIn("pythonw.exe", seen.stdout)
            self.assertIn("Von außen", seen.stdout)
            for bat in ("_ARGUS_START.bat", "ARGUS.bat", "Starten.bat"):             # der alte Weg findet hier kein Python und nimmt dann das mitgelieferte
                with self.subTest(bat=bat):
                    subprocess.run([rf"{system}\System32\cmd.exe", "/c", bat], cwd=home, env=env, timeout=60, stdin=subprocess.DEVNULL)
                    self._runs(home, env)

    def _runs(self, home: Path, env: dict):
        ask = ["powershell.exe", "-NoProfile", "-Command", "Get-Process pythonw -ErrorAction SilentlyContinue | Where-Object { $_.Path -like \"*$env:ARGUS_RUN*\" -and $_.MainWindowTitle } | ForEach-Object { \"$($_.Id)|$($_.MainWindowTitle)\" }"]
        end, found = time.time() + 90, ""
        while not found and time.time() < end:
            time.sleep(3)
            found = subprocess.run(ask, capture_output=True, text=True, errors="replace", env=os.environ | {"ARGUS_RUN": pk.RUNTIME}).stdout.strip()
        faults = "\n".join(p.read_text(encoding="utf-8", errors="replace")[-3000:] for p in (home / "debug").rglob("fehler.log"))
        for line in found.splitlines():
            subprocess.run(["taskkill", "/PID", line.split("|")[0], "/F"], capture_output=True)
        self.assertTrue(found, faults)
        self.assertIn("A.R.G.U.S", found, faults)
        self.assertFalse(faults)


class InTheTool(AppCase):
    def test_from_the_button_to_the_restart(self):
        app = self.app
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            with zipfile.ZipFile(pk.pack(ONE, root)) as z:
                z.extractall(root)
            two = pk.pack(TWO | {"gui.py": b'VERSION = "99.0.0"\n'}, root).read_bytes()
            offer = {"assets": [{"name": "ARGUS_99.0.0.zip", "browser_download_url": nv.FILES + "v/ARGUS_99.0.0.zip", "digest": "sha256:" + hashlib.sha256(two).hexdigest(), "size": len(two)}]}

            def wait(w):
                end = time.time() + 20
                while w.winfo_exists() and w.busy and time.time() < end:
                    app.update()
                    time.sleep(.01)
                app.update()
            w = nv.Window(app, lambda url, *a: json.dumps({"assets": []}).encode(), root / "ARGUS")
            wait(w)
            self.assertIn("noch keine Version", w.lbl.cget("text"))
            self.assertEqual(str(w.btn.cget("state")), "disabled")
            w.close()
            w = nv.Window(app, lambda url, *a: json.dumps(offer).encode() if url == nv.API else two, root / "ARGUS")
            wait(w)
            self.assertIn("99.0.0", w.lbl.cget("text"))
            with mock.patch.object(app, "start_again") as again:
                w.go()
                wait(w)
            again.assert_called_once()
            self.assertEqual((root / "ARGUS" / "regeln.md").read_bytes(), b"neu")

    def test_the_button_is_only_in_a_package(self):
        texts = lambda w: [c.cget("text") for c in w.winfo_children() if "text" in c.keys()] + [t for c in w.winfo_children() for t in texts(c)]
        for there in (None, {"files": {}}):
            with mock.patch.object(nv, "packed", return_value=there):
                self.app.show_settings("care")
                self.assertEqual(any("neuer Version sehen" in str(t) for t in texts(self.app._settings)), there is not None)
                self.app._settings.close()


if __name__ == "__main__":
    unittest.main()

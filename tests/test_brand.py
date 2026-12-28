"""Name, Zeichen und Verknüpfung (brand.py). Start: python -m unittest discover tests"""
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import brand  # noqa: E402
import gui  # noqa: E402
import look  # noqa: E402
import pinwin  # noqa: E402
import settings  # noqa: E402
import sweep  # noqa: E402
from appcase import AppCase  # noqa: E402


class Files(unittest.TestCase):
    def test_every_picture_is_there(self):
        for which in brand.FILES:
            for n in brand.SIZES:
                raw = brand.path(which, f"-{n}.png").read_bytes()
                self.assertEqual(struct.unpack(">II", raw[16:24]), (n, n))      # genau so groß, wie der Name sagt
            if which == "spock":                             # hat kein eigenes Fenster
                continue
            ico = brand.path(which, ".ico").read_bytes()
            count = struct.unpack("<HHH", ico[:6])[2]
            self.assertEqual({ico[6 + 16 * i] or 256 for i in range(count)}, set(brand.SIZES))
            small = brand.path(which, "-tk.ico").read_bytes()
            self.assertEqual({small[6 + 16 * i] for i in range(struct.unpack("<HHH", small[:6])[2])}, {16, 32})

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_windows_gets_a_picture_of_its_own_for_every_scaling(self):
        for percent, want in ((100, (16, 32)), (125, (20, 40)), (150, (24, 48)), (200, (32, 64)), (225, (36, 72))):
            got = brand.wanted(96 * percent // 100)
            self.assertEqual(got, want)
            self.assertTrue(set(got) <= set(brand.SIZES))
        self.assertTrue(brand._icon(brand._windows(), brand.path("ring", ".ico"), 72))

    def test_a_shortcut_is_only_changed_never_made(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(brand, "folder", lambda place: Path(d) / place), mock.patch.object(brand, "shortcut", return_value="x") as made:
            self.assertFalse(brand.relink("ring"))
            made.assert_not_called()
            for place in (brand.DESKTOP, brand.MENU):
                (Path(d) / place).mkdir()
                (Path(d) / place / brand.LINK).write_bytes(b"")
                self.assertTrue(brand.relink("ring"))
                made.assert_called_with("ring", place)
            self.assertEqual(made.call_count, 3)             # erst eine, dann beide

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_the_shortcut_carries_the_name_windows_knows_the_tool_by(self):
        with tempfile.TemporaryDirectory() as d:
            link = Path(d) / "Prüfung ä.lnk"
            ask = lambda text: subprocess.run([brand.guard.system("powershell.exe"), "-NoProfile", "-Command", text], capture_output=True, text=True, timeout=60, env=brand.os.environ | {"T_DIR": d, "T_LINK": str(link), "T_NAME": link.name}, creationflags=0x08000000).stdout.strip()
            ask("$l = (New-Object -ComObject WScript.Shell).CreateShortcut($env:T_LINK); $l.TargetPath = $env:ComSpec; $l.Arguments = '/k x'; $l.Save()")
            self.assertTrue(link.is_file())
            brand.mark(link)
            brand.mark(link)                                 # auch ein zweites Mal
            seen = ask("$i = (New-Object -ComObject Shell.Application).NameSpace($env:T_DIR).ParseName($env:T_NAME); $i.ExtendedProperty('System.AppUserModel.ID') + '|' + $i.GetLink.Arguments")
            self.assertEqual(seen, brand.APP_ID + "|/k x")   # und sonst ändert sich nichts
            self.assertEqual(brand.carried(link), brand.APP_ID)
            bare = Path(d) / "ohne.lnk"
            ask("$l = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $env:T_DIR 'ohne.lnk')); $l.TargetPath = $env:ComSpec; $l.Save()")
            self.assertEqual(brand.carried(bare), "")
            with self.assertRaises(OSError):
                brand.mark(Path(d) / "fehlt.lnk")

    def test_unknown_choice(self):
        self.assertEqual([brand.chosen(c) for c in ({}, {"icon": "ring"}, {"icon": "midas"}, {"icon": 3})], ["cross", "ring", "cross", "cross"])

    def test_the_names_are_what_they_stand_for(self):
        for name, words, _ in brand.LONG:
            self.assertEqual(name.replace(".", ""), "".join(w[0] for w in words.split() if w != "&"), name)

    def test_shortcut_starts_the_tool_without_a_black_window(self):
        with mock.patch.object(brand.shutil, "which", lambda n: {"pyw": r"C:\\Windows\\pyw.exe"}.get(n)), \
                mock.patch.object(brand, "folder", lambda place: Path("C:/") / place), mock.patch.object(brand, "mark") as marked, \
                mock.patch.object(brand.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "C:/Desktop/ARGUS (STNH).lnk", "")) as run:
            self.assertEqual(brand.shortcut("ring", brand.MENU), "C:/Desktop/ARGUS (STNH).lnk")
        marked.assert_called_once_with(Path("C:/") / brand.MENU / brand.LINK)
        self.assertEqual(run.call_args.kwargs["env"]["ARGUS_PLACE"], "Programs")
        env = run.call_args.kwargs["env"]
        self.assertTrue(env["ARGUS_EXE"].endswith("pyw.exe"))
        self.assertTrue(env["ARGUS_ARGS"].startswith("-3 ") and "STNH Loc Scanner.pyw" in env["ARGUS_ARGS"])
        self.assertTrue(env["ARGUS_ICON"].endswith("argus-ring.ico,0"))
        with mock.patch.object(brand.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "kein Zugriff\nmehr")), self.assertRaisesRegex(OSError, "^kein Zugriff$"):
            brand.shortcut("ring")


class InTheTool(AppCase):
    def until(self, ready):
        end = time.time() + 10
        while not ready() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(ready())

    def test_pinning_ends_with_the_person(self):
        app = self.app
        w = settings.Settings(app)
        w.open("look")
        for has, shown, first, then in ((brand.APP_ID, True, "✓", "Schritt 3"), ("", False, "Kennung nicht", "Die Verknüpfung liegt hier")):
            with mock.patch.object(brand, "pin", return_value=Path("C:/geheim/x.lnk")) as made, mock.patch.object(brand, "carried", return_value=has), mock.patch.object(brand, "reveal", return_value=shown) as opened:
                w.btn_pin.invoke()
                p = next(x for x in w.winfo_children() if isinstance(x, pinwin.Window))
                self.until(lambda: str(p.btn.cget("state")) == "normal")
                self.assertIn(first, p.lbl.cget("text"))
                opened.assert_not_called()                                      # der Explorer erst nach dem Klick
                self.assertTrue(p.attributes("-topmost"))
                p.btn.invoke()
                self.until(lambda: then in p.lbl.cget("text"))
                made.assert_called_once()
                p.destroy()
        log = "".join(line for _, line in app.activity.since(0)[0])
        self.assertIn("Kennung stimmt", log)
        self.assertIn("Kennung steht nicht darin", log)
        self.assertNotIn("geheim", log)
        with mock.patch.object(brand, "pin", side_effect=OSError("kein Zugriff")):
            p = pinwin.Window(app, w)
            self.until(lambda: "kein Zugriff" in p.lbl.cget("text"))
            self.assertEqual(str(p.btn.cget("state")), "disabled")
            p.destroy()

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_the_running_window_carries_icon_and_command(self):
        app = self.app
        app.deiconify()
        app.update()
        brand.sharpen(app, "ring")
        hwnd = brand._windows().GetParent(app.winfo_id())
        self.assertEqual(brand.adopted(hwnd, brand.IDENT), brand.APP_ID)
        self.assertTrue(brand.adopted(hwnd, brand.ICON).endswith("argus-ring.ico,0"))
        self.assertIn("STNH Loc Scanner.pyw", brand.adopted(hwnd, brand.COMMAND))

    def test_title_header_and_choice(self):
        app = self.app
        self.assertTrue(app.title().startswith(f"A.R.G.U.S. {gui.VERSION} – "))
        app.set_theme("starnight", look.ROUND)
        app.header.draw()
        texts = [app.header.itemcget(i, "text") for i in app.header.find_all() if app.header.type(i) == "text"]
        self.assertIn("A.R.G.U.S.", texts)
        self.assertEqual(sum(app.header.type(i) == "image" for i in app.header.find_all()), 1)
        w = settings.Settings(app)
        w.open("look")
        w.btn_icons["ring"].invoke()
        self.assertEqual((app.cfg["icon"], gui.load_config()["icon"]), ("ring", "ring"))
        self.assertEqual([str(b.cget("style")) for b in w.btn_icons.values()], ["Choice.TButton", "Pick.TButton"])
        self.assertTrue(all(str(b.cget("image")) for b in w.btn_icons.values()))
        words = [str(x.cget("text")) for x in app._widgets(w.pages["about"]) if "text" in x.keys()]
        self.assertTrue(all(any(long in t for t in words) and name in words for name, long, _ in brand.LONG))
        self.assertTrue(all(name.count(".") == 5 for name, _, _ in brand.LONG))
        self.assertEqual(sum(bool(str(x.cget("image"))) for x in app._widgets(w.pages["about"]) if "image" in x.keys()), 3)
        w.close()

    def test_header_takes_a_drawn_size(self):
        for size, want in ((32, 32), (33, 32), (45, 48), (72, 72), (900, 256)):
            self.assertEqual(brand.small(self.app, "cross", size).width(), want)

    def test_every_open_window_changes_at_once_and_midas_keeps_its_own(self):
        app, got = self.app, []
        w = sweep.Window(app)
        with mock.patch.object(brand, "sharpen", lambda win, which: got.append((win, getattr(win, "brand_icon", which)))):
            app.set_icon("ring")
        self.assertIn((app, "ring"), got)
        self.assertIn((w, "midas"), got)
        w.destroy()

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_windows_takes_it(self):
        self.app.deiconify()
        self.app.update()
        self.assertTrue(brand.sharpen(self.app, "cross"))

    def test_starts_without_pictures(self):
        with mock.patch.object(brand, "FOLDER", Path("gibt/es/nicht")):
            self.assertFalse(brand.dress(self.app, "cross", every=True))
            self.app.__dict__.pop("brand_images", None)
            self.assertIsNone(brand.small(self.app, "cross", 32))
            self.app.set_theme("starnight", look.ROUND)
            self.app.header.draw()

    def test_the_big_check_has_its_own(self):
        self.assertTrue(brand.dress(self.app, "cross", every=True))
        w = sweep.Window(self.app)
        self.assertEqual(w.title(), "MIDAS – Großprüfung")
        self.assertTrue(brand.dress(w, "midas"))
        w.destroy()


if __name__ == "__main__":
    unittest.main()

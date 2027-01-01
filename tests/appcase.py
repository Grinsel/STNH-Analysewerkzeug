"""Gemeinsamer Aufbau für Tests, die das ganze Werkzeug brauchen."""
import faulthandler
import functools
import gc
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import commondialog
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import attach  # noqa: E402
import cloud  # noqa: E402
import codexcli  # noqa: E402
import gui  # noqa: E402
import hardware  # noqa: E402
import locate  # noqa: E402
import signin  # noqa: E402


class NoKey(signin.Vault):
    """Statt des echten Anmeldespeichers: Ein Test darf dort nichts lesen und nichts ablegen."""

    def read(self):
        return self.kept

    def write(self, d):
        self.kept = d

    def drop(self):
        self.kept = None


def _at_the_left() -> None:
    """Fenster der Tests öffnen sich am linken Bildschirmrand, hinter allem anderen und ohne Fokus: Nebenher wird gearbeitet."""
    if getattr(tk.Wm, "_left", False):
        return
    tk.Wm._left = True
    geometry, root, top = tk.Wm.wm_geometry, tk.Tk.__init__, tk.Toplevel.__init__

    def deiconify(self):                                    # das echte holt das Fenster nach vorn
        geometry(self, "+0+0")
        self.tk.call("wm", "state", self._w, "normal")
        self.tk.call("lower", self._w)

    def new_root(self, *a, **k):
        root(self, *a, **k)
        self.withdraw()
        geometry(self, "+0+0")

    def new_top(self, *a, **k):
        top(self, *a, **k)
        geometry(self, "+0+0")
        # Nur Tcl, kein Befehl von Python: Den löscht tkinter mit dem Fenster, der Auftrag bliebe aber stehen und träfe später vielleicht einen fremden
        self.tk.eval(f"after idle {{if {{[winfo exists {self._w}]}} {{lower {self._w}}}}}")
    tk.Wm.wm_deiconify = tk.Wm.deiconify = deiconify
    tk.Tk.__init__, tk.Toplevel.__init__ = new_root, new_top


_at_the_left()


@functools.cache
def no_window() -> str:
    """Warum es hier keine Fenster gibt, sonst leer. Einmal gefragt, bevor das Werkzeug startet: Ein Fehler beim Start darf nicht als „keine Oberfläche“ durchgehen."""
    try:
        tk.Tk().destroy()
    except tk.TclError as exc:
        return str(exc)
    return ""


def graphic_objects() -> int:
    """Grafikobjekte, die Windows diesem Programm gerade zählt. Bei 10.000 ist Schluss, dann endet es ohne ein Wort."""
    if sys.platform != "win32":
        return 0
    import ctypes
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = ctypes.c_void_p
    u = ctypes.WinDLL("user32")
    u.GetGuiResources.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    return u.GetGuiResources(k.GetCurrentProcess(), 0)


def _nothing(*_):
    """Statt der Befehle eines geschlossenen Werkzeugs"""


class AppCase(unittest.TestCase):
    """Werkzeug mit eigenem Ordner und zwei leeren Mods, Beta und öffentliche Fassung. Das Fenster bleibt unsichtbar."""
    LONGEST = 300                                           # Sekunden je Test. Danach steht im Protokoll, wo jeder Faden gerade ist, und der Lauf endet, statt still bis zum Abbruch zu warten
    objects: list[int] = []                                 # Grafikobjekte nach jedem geschlossenen Werkzeug

    def setUp(self):
        faulthandler.dump_traceback_later(self.LONGEST, exit=True, file=sys.__stderr__)
        self.addCleanup(faulthandler.cancel_dump_traceback_later)
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)      # ein Hintergrundfaden schreibt vielleicht noch sein Protokoll
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.mods = {}
        for ed, folder, version in ((locate.BETA, base / "mod" / "beta", "aaaa1111"),
                                    (locate.PUBLIC, base / "workshop" / "content" / "281990" / "688086068", "bbbb2222")):
            (folder / "localisation").mkdir(parents=True)
            (folder / "interface").mkdir()
            (folder / "interface" / "frontend.gui").write_text(f'name = "stnh_version" text = "{version}"', encoding="utf-8")
            self.mods[ed] = str(folder)
            self.assertEqual(locate.edition(folder), ed)
        cfg = {k: str(base / k) for k in ("game_root", "log_dir", "save_root")}
        cfg |= {"mod_root": self.mods[locate.BETA], "mod_beta": self.mods[locate.BETA], "mod_public": self.mods[locate.PUBLIC],
                "mode": "experte", "lang": "de", "moved_told": True, "choose_level": False, "setup_seen": True, "ask_costs": False, "last_mod_version": "aaaa1111", "last_mod_version_public": "bbbb2222"}
        for target, name, value in ((attach.Cli, "find", staticmethod(lambda: "")), (cloud, "_vaults", {k: NoKey("Test") for k in cloud.PROVIDERS}), (gui, "APP_DIR", base), (gui, "CONFIG_FILE", base / "e.json"), (gui.App, "CASES", base / "faelle"),
                                    (gui.App, "SUGGESTIONS", base / "vorschlaege"), (gui.App, "refresh_engines", lambda s: None), (codexcli, "state", lambda exe=None: codexcli.MISSING),
                                    (hardware, "cards", lambda: ["Karte A, 12 GB, driver 1"]), (hardware, "memory", lambda: "64 GB"),
                                    (gui.App, "state", lambda s, *a: "normal"), (gui.locate, "settings", lambda c: {}),
                                    (gui.locate, "editions", lambda d: {}), (gui.brand, "relink", lambda which: False), (gui.tasks, "fetch", lambda: ([], "")), (gui.tasks, "levels", lambda: {})):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.dialogs = []                                   # Meldungsfenster stehen nur hier: Ein echtes hielte den Lauf an und störte beim Arbeiten
        answer = lambda s, **o: self.dialogs.append(s.options | o) or {"ok": "ok", "yesno": "no", "okcancel": "cancel", "yesnocancel": "cancel", "retrycancel": "cancel"}.get(str((s.options | o).get("type", "")), "")
        p = mock.patch.object(commondialog.Dialog, "show", answer)
        p.start()
        self.addCleanup(p.stop)
        real = gui.load_config()
        with mock.patch.object(gui, "load_config", lambda: real | cfg):
            if why := no_window():
                self.skipTest(f"keine Oberfläche: {why}")
            self.app = gui.App()
        self.addCleanup(self.close)
        self.app.withdraw()
        self.app._first_version()

    def close(self):
        for job in self.app.tk.splitlist(self.app.tk.call("after", "info")):
            self.app.tk.call("after", "cancel", job)                       # sonst meldet Tk für jeden offenen Zeitgeber einen Fehler
        tcl = self.app.tk
        self.app.destroy()
        for name in tcl.splitlist(tcl.call("info", "commands", "[0-9]*")):
            tcl.createcommand(name, _nothing)               # Beobachter auf Variablen hält Tcl fest, für Python unsichtbar. Sonst bliebe jedes Werkzeug im Speicher, und jeder Test räumte länger auf
        del tcl, self.app
        gc.collect()                                        # von selbst räumt Python nicht mehr auf, siehe cleaner.py
        AppCase.objects.append(graphic_objects())

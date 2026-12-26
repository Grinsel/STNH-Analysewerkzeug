"""
Name und Zeichen des Werkzeugs. Nur was man sieht: Ordner, Einstellungen, Fälle und Startdatei heißen weiter wie immer.

  dress     Zeichen für alle Fenster, ein einzelnes kann ein eigenes haben (MIDAS, die Großprüfung)
  small     kleines Bild für Kopfzeile und Einstellungen
  shortcut  Verknüpfung auf dem Desktop, nur auf Knopfdruck
  About     Fenster „Über ARGUS“ mit den Langformen
Fehlt eine Bilddatei, bleibt das Zeichen von Python. Das Werkzeug startet trotzdem.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from lang import tr

NAME, DOTTED = "ARGUS", "A.R.G.U.S."
LONG = (("A.R.G.U.S.", "Automated Report Generator & Unified Scanner", "das ganze Werkzeug"),
        ("MIDAS", "Mod Issue Detection & Analysis System", "die Großprüfung"),
        ("SPOCK", "STNH Problem Observation & Checking Kit", "bester Beta-Tester 🖖"))
HERE = Path(__file__).resolve().parent
FOLDER = HERE / "icons"
ICONS = {"cross": "Fadenkreuz", "ring": "Ring"}
FILES = {"cross": "argus-fadenkreuz", "ring": "argus-ring", "midas": "midas"}
APP_ID = "STNH.ARGUS"                            # unter Windows: eigener Platz in der Taskleiste statt des Zeichens von Python
LINK = "ARGUS (STNH).lnk"


def chosen(cfg: dict) -> str:
    return cfg.get("icon") if cfg.get("icon") in ICONS else "cross"


def path(which: str, end: str) -> Path:
    return FOLDER / (FILES[which] + end)


def own_place() -> None:
    """Vor dem ersten Fenster aufrufen."""
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        except (AttributeError, OSError):
            pass


def _kept(root: tk.Misc) -> dict:
    """Bilder dieses Programmlaufs: Ohne eine Referenz löscht Tk sie."""
    return root._root().__dict__.setdefault("brand_images", {})


def _picture(root: tk.Misc, file: Path) -> tk.PhotoImage | None:
    kept = _kept(root)
    if file not in kept:
        try:
            kept[file] = tk.PhotoImage(master=root._root(), file=str(file))
        except tk.TclError:                      # fehlt oder ist kein Bild
            return None
    return kept[file]


def dress(win: tk.Tk | tk.Toplevel, which: str, every: bool = False) -> bool:
    """every: gilt für alle Fenster, auch spätere, die kein eigenes Zeichen haben."""
    try:
        if sys.platform == "win32":
            win.wm_iconbitmap(**{"default" if every else "bitmap": str(path(which, ".ico"))})
            return True
        if img := _picture(win, path(which, ".png")):
            win.wm_iconphoto(every, img)
            return True
    except tk.TclError:
        pass
    return False


def small(root: tk.Misc, which: str, size: int) -> tk.PhotoImage | None:
    """Ungefähr size Pixel hoch. Tk kann nur mit ganzen Zahlen vergrößern und verkleinern."""
    whole = _picture(root, path(which, "-klein.png"))
    if whole is None:
        return None
    part, kept = max(1, round(size * 4 / whole.height())), _kept(root)
    if (which, part) not in kept:
        kept[which, part] = whole.zoom(part).subsample(4) if part != 4 else whole
    return kept[which, part]


# --------------------------------------------------------------------------
# Verknüpfung auf dem Desktop
# --------------------------------------------------------------------------

# Alle Angaben kommen über die Umgebung: So kann kein Zeichen in einem Pfad den Befehl verändern
SCRIPT = ("$ErrorActionPreference = 'Stop'; $f = Join-Path ([Environment]::GetFolderPath('Desktop')) $env:ARGUS_LINK; "
          "$l = (New-Object -ComObject WScript.Shell).CreateShortcut($f); $l.TargetPath = $env:ARGUS_EXE; $l.Arguments = $env:ARGUS_ARGS; "
          "$l.WorkingDirectory = $env:ARGUS_DIR; $l.IconLocation = $env:ARGUS_ICON; $l.Save(); [Console]::Out.Write($f)")


def starter() -> tuple[str, str]:
    """(Programm, Angaben) ohne schwarzes Fenster, in derselben Reihenfolge wie Starten.bat."""
    script = f'"{HERE / "STNH Loc Scanner.pyw"}"'
    if py := shutil.which("pyw"):
        return py, "-3 " + script
    if py := shutil.which("pythonw"):
        return py, script
    return str(Path(sys.executable).with_name("pythonw.exe")), script


def shortcut(which: str) -> str:
    """Legt die Verknüpfung an und nennt ihren Ort. Gibt es sie schon, bekommt sie nur das gewählte Zeichen."""
    exe, args = starter()
    env = os.environ | {"ARGUS_LINK": LINK, "ARGUS_EXE": exe, "ARGUS_ARGS": args, "ARGUS_DIR": str(HERE), "ARGUS_ICON": f"{path(which, '.ico')},0"}
    out = subprocess.run(["powershell", "-NoProfile", "-Command", SCRIPT], capture_output=True, text=True, errors="replace", timeout=30, env=env,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if out.returncode:
        raise OSError(out.stderr.strip().splitlines()[0] if out.stderr.strip() else "powershell")
    return out.stdout.strip()


# --------------------------------------------------------------------------
# Über ARGUS
# --------------------------------------------------------------------------

class About(tk.Toplevel):
    def __init__(self, app, parent=None):
        super().__init__(parent or app)
        self.title("Über ARGUS")
        self.transient(parent or app)
        self.resizable(False, False)
        f = ttk.Frame(self, padding=(20, 16))
        f.pack(fill="both", expand=True)
        for n, (name, words, what) in enumerate(LONG):
            img = small(app, chosen(app.cfg) if n == 0 else "midas", round(48 * app.scale)) if n < 2 else None
            ttk.Label(f, **({"image": img} if img else {})).grid(row=2 * n, column=0, rowspan=2, padx=(0, 14), pady=(0, 12))
            ttk.Label(f, text=name, style="Head.TLabel").grid(row=2 * n, column=1, sticky="sw")
            ttk.Label(f, text=f"{words}  ·  {tr(what)}").grid(row=2 * n + 1, column=1, sticky="nw", pady=(0, 12))
        ttk.Button(f, text="Schließen", style="Accent.TButton", command=self.destroy).grid(row=2 * len(LONG), column=1, sticky="e")
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()

"""
Name und Zeichen des Werkzeugs. Nur was man sieht: Ordner, Einstellungen, Fälle und Startdatei heißen weiter wie immer.

  dress     Zeichen für alle Fenster, ein einzelnes kann ein eigenes haben (MIDAS, die Großprüfung)
  sharpen   dasselbe noch einmal in der Größe, die Windows wirklich braucht. Tk nimmt immer nur die Bilder mit 16 und 32 Pixeln, die zieht Windows bei
            Vergrößerung groß, und sie werden unscharf
  small     Bild für Kopfzeile und Einstellungen, in der nächsten vorhandenen Größe
  shortcut  Verknüpfung auf dem Desktop oder im Startmenü, nur auf Knopfdruck. Sie trägt dieselbe Kennung wie das laufende Werkzeug (mark), sonst
            findet Windows beim Anheften an die Taskleiste nicht zu ihr und nimmt pythonw.exe samt Zeichen von Python
  adopt     dasselbe für das laufende Fenster, falls jemand das anheftet
  about     Langformen und Gruß, unter ⚙ Einstellungen
Fehlt eine Bilddatei, bleibt das Zeichen von Python. Das Werkzeug startet trotzdem.
"""
from __future__ import annotations

import functools
import os
import shutil
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import guard
import newversion
from lang import tr

NAME, DOTTED = "ARGUS", "A.R.G.U.S."
LONG = (("A.R.G.U.S.", "Automated Report Generator & Unified Scanner", "das ganze Werkzeug"),
        ("M.I.D.A.S.", "Mod Issue Detection & Analysis System", "die Großprüfung"),
        ("S.P.O.C.K.", "STNH Problem Observation & Checking Kit", "bester Beta-Tester 🖖"))
HERE = Path(__file__).resolve().parent
FOLDER = HERE / "icons"
ICONS = {"cross": "Fadenkreuz", "ring": "Ring"}
FILES = {"cross": "argus-fadenkreuz", "ring": "argus-ring", "midas": "midas", "spock": "spock"}      # S.P.O.C.K. hat kein Fenster und darum keine .ico
SIZES = (16, 20, 24, 28, 32, 36, 40, 48, 56, 60, 64, 72, 80, 96, 128, 144, 192, 256)      # jede ist eigens gezeichnet, umgerechnet wird nichts
APP_ID = "STNH.ARGUS"                            # unter Windows: eigener Platz in der Taskleiste statt des Zeichens von Python
LINK = "ARGUS (STNH).lnk"
DESKTOP, MENU = "DesktopDirectory", "Programs"    # Namen aus Environment.SpecialFolder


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
    if not every:
        win.brand_icon = which
    try:
        if sys.platform == "win32":
            # Tk lädt immer alle Bilder einer .ico und braucht nur zwei. In dieser stehen nur die, sonst belegte jedes Fenster unnötig Grafikobjekte
            win.wm_iconbitmap(**{"default" if every else "bitmap": str(path(which, "-tk.ico"))})
            return True
        if images := [img for n in (256, 128, 64, 48, 32, 16) if (img := _picture(win, path(which, f"-{n}.png")))]:
            win.wm_iconphoto(every, *images)
            return True
    except tk.TclError:
        pass
    return False


def _windows():
    """user32 mit den Angaben, die 64 Bit braucht. Eine eigene Kopie: Die gemeinsame benutzen auch andere Stellen."""
    import ctypes
    from ctypes import wintypes as w
    u = ctypes.WinDLL("user32", use_last_error=True)
    u.GetParent.argtypes, u.GetParent.restype = [w.HWND], w.HWND
    u.GetDpiForWindow.argtypes, u.GetDpiForWindow.restype = [w.HWND], w.UINT
    u.GetSystemMetricsForDpi.argtypes = [ctypes.c_int, w.UINT]
    u.LoadImageW.argtypes, u.LoadImageW.restype = [w.HINSTANCE, w.LPCWSTR, w.UINT, ctypes.c_int, ctypes.c_int, w.UINT], w.HANDLE
    u.SendMessageW.argtypes, u.SendMessageW.restype = [w.HWND, w.UINT, w.WPARAM, w.LPARAM], ctypes.c_ssize_t
    return u


def wanted(dpi: int, user32=None) -> tuple[int, int]:
    """(Titelleiste, Taskleiste) in Pixeln, die Windows bei dieser Auflösung nimmt."""
    u = user32 or _windows()
    return u.GetSystemMetricsForDpi(49, dpi), u.GetSystemMetricsForDpi(11, dpi)       # SM_CXSMICON, SM_CXICON


_loaded: dict[tuple[str, int], int] = {}         # Icons von Windows gelten für den ganzen Programmlauf


def _icon(u, file: Path, size: int) -> int:
    key = (str(file), size)
    if key not in _loaded:
        _loaded[key] = u.LoadImageW(None, str(file), 1, size, size, 0x10) or 0        # IMAGE_ICON, LR_LOADFROMFILE
    return _loaded[key]


def sharpen(win: tk.Tk | tk.Toplevel, which: str) -> bool:
    """Klappt es nicht, bleibt das Zeichen, das dress gesetzt hat."""
    if sys.platform != "win32":
        return False
    try:
        u = _windows()
        hwnd = u.GetParent(win.winfo_id())
        file, done = path(getattr(win, "brand_icon", which), ".ico"), False
        for kind, size in enumerate(wanted(u.GetDpiForWindow(hwnd) or 96, u)):        # ICON_SMALL = 0, ICON_BIG = 1
            if icon := _icon(u, file, size):
                u.SendMessageW(hwnd, 0x80, kind, icon)                                # WM_SETICON
                done = True
        try:
            adopt(hwnd, which)
        except (AttributeError, OSError):        # dann zählt nur die Verknüpfung
            pass
        return done
    except (AttributeError, OSError, ValueError, tk.TclError):
        return False


def small(root: tk.Misc, which: str, size: int) -> tk.PhotoImage | None:
    """Das Bild, dessen Größe size am nächsten kommt."""
    return _picture(root, path(which, f"-{min(SIZES, key=lambda n: (abs(n - size), n))}.png"))


# --------------------------------------------------------------------------
# Verknüpfung auf dem Desktop und im Startmenü
# --------------------------------------------------------------------------

# Alle Angaben kommen über die Umgebung: So kann kein Zeichen in einem Pfad den Befehl verändern
SCRIPT = ("$ErrorActionPreference = 'Stop'; $f = Join-Path ([Environment]::GetFolderPath($env:ARGUS_PLACE)) $env:ARGUS_LINK; "
          "$l = (New-Object -ComObject WScript.Shell).CreateShortcut($f); $l.TargetPath = $env:ARGUS_EXE; $l.Arguments = $env:ARGUS_ARGS; "
          "$l.WorkingDirectory = $env:ARGUS_DIR; $l.IconLocation = $env:ARGUS_ICON; $l.Save(); [Console]::Out.Write($f)")


def starter() -> tuple[str, str]:
    """(Programm, Angaben) ohne schwarzes Fenster, in derselben Reihenfolge wie Starten.bat."""
    script = f'"{HERE / "STNH Loc Scanner.pyw"}"'
    if own := newversion.runner():               # das mitgelieferte Python, auch wenn es daneben ein anderes gibt
        return str(own), script
    if (py := shutil.which("pyw")) and os.path.isabs(py):      # ohne vollen Pfad läge es im gerade offenen Ordner
        return py, "-3 " + script
    if (py := shutil.which("pythonw")) and os.path.isabs(py):
        return py, script
    return str(Path(sys.executable).with_name("pythonw.exe")), script


def helper(name: str) -> list[str]:
    """Aufruf eines eigenen Skripts neben dem Programm, ohne schwarzes Fenster."""
    if own := newversion.runner():
        return [str(own), str(HERE / name)]
    if (py := shutil.which("pyw")) and os.path.isabs(py):
        return [py, "-3", str(HERE / name)]
    py = shutil.which("pythonw")
    return [py if py and os.path.isabs(py) else str(Path(sys.executable).with_name("pythonw.exe")), str(HERE / name)]


def folder(place: str) -> Path | None:
    """Ordner des Desktops, auch wenn er in OneDrive liegt, oder der Programme im Startmenü dieses Benutzers."""
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        got = ctypes.create_unicode_buffer(260)
        return Path(got.value) if ctypes.WinDLL("shell32").SHGetFolderPathW(None, {DESKTOP: 0x10, MENU: 0x02}[place], None, 0, got) == 0 and got.value else None
    except (AttributeError, OSError):
        return None


def relink(which: str) -> bool:
    """Verknüpfungen, die es schon gibt, bekommen das neue Zeichen und die Kennung. Angelegt wird hier keine."""
    done = False
    for place in (DESKTOP, MENU):
        d = folder(place)
        if d and (d / LINK).is_file():
            try:
                done = bool(shortcut(which, place)) or done
            except (OSError, subprocess.SubprocessError):
                continue
    return done


def shortcut(which: str, place: str = DESKTOP) -> str:
    """Legt die Verknüpfung an und nennt ihren Ort. Gibt es sie schon, bekommt sie nur das gewählte Zeichen."""
    exe, args = starter()
    env = os.environ | {"ARGUS_PLACE": place, "ARGUS_LINK": LINK, "ARGUS_EXE": exe, "ARGUS_ARGS": args, "ARGUS_DIR": str(HERE), "ARGUS_ICON": f"{path(which, '.ico')},0"}
    out = subprocess.run([guard.system("powershell.exe"), "-NoProfile", "-Command", SCRIPT], capture_output=True, text=True, errors="replace", timeout=30, env=env,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if out.returncode:
        raise OSError(out.stderr.strip().splitlines()[0] if out.stderr.strip() else "powershell")
    d = folder(place)                            # nicht aus der Ausgabe: Umlaute im Pfad kämen dort je nach Einstellung falsch an
    if d:
        mark(d / LINK)
    return out.stdout.strip()


def pin(which: str) -> Path:
    """Verknüpfung im Startmenü anlegen oder auffrischen und ihren Ort nennen. Anheften muss der Mensch selbst, Windows lässt es kein Programm heimlich tun."""
    shortcut(which, MENU)
    relink(which)
    return folder(MENU) / LINK


def _shell():
    """shell32 und ole32 für diesen Faden. (shell32, schließen)"""
    import ctypes
    from ctypes import wintypes as w
    ole, shell = ctypes.WinDLL("ole32"), ctypes.WinDLL("shell32")
    started = ole.CoInitializeEx(None, 2) >= 0       # hat der Faden schon eine andere Art, geht es damit genauso
    shell.SHGetPropertyStoreFromParsingName.argtypes = [w.LPCWSTR, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
    shell.SHGetPropertyStoreForWindow.argtypes = [w.HWND, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
    shell.ILCreateFromPathW.argtypes, shell.ILCreateFromPathW.restype = [w.LPCWSTR], ctypes.c_void_p
    shell.ILFree.argtypes, shell.ILFree.restype = [ctypes.c_void_p], None
    shell.SHOpenFolderAndSelectItems.argtypes = [ctypes.c_void_p, w.UINT, ctypes.c_void_p, w.DWORD]
    return shell, ole.CoUninitialize if started else lambda: None


GROUP = "9f4c2855-9f79-4b39-a8d0-e1d42de1d5f3"     # System.AppUserModel, darin:
COMMAND, ICON, LABEL, IDENT = 2, 3, 4, 5


def _properties(shell, get, values: dict[int, str], commit: bool = False, ask: int = 0) -> str:
    """Eigenschaften über IPropertyStore. get(Schnittstelle, wohin) öffnet sie. values: was hineinkommt. ask: diese lesen."""
    import ctypes
    import uuid

    class Key(ctypes.Structure):
        _fields_ = [("id", ctypes.c_byte * 16), ("pid", ctypes.c_uint32)]

    class Value(ctypes.Structure):                   # PROPVARIANT, hier immer ein Text
        _fields_ = [("kind", ctypes.c_ushort), ("_", ctypes.c_ushort * 3), ("text", ctypes.c_wchar_p), ("more", ctypes.c_void_p)]

    def guid(text: str):
        return (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID(text).bytes_le)
    store, said, P = ctypes.c_void_p(), "", ctypes.c_void_p

    def call(n: int, kinds: tuple, *args) -> int:
        """Funktion n der Schnittstelle: 2 Release, 5 GetValue, 6 SetValue, 7 Commit."""
        table = ctypes.cast(ctypes.cast(store, ctypes.POINTER(P))[0], ctypes.POINTER(P))
        return ctypes.WINFUNCTYPE(ctypes.c_long, P, *kinds)(table[n])(store, *args)
    got = get(guid("886d8eeb-8cf2-4446-8d02-cdba1dbdcf99"), ctypes.byref(store))
    if got >= 0:
        for pid, text in values.items():
            key, value = Key(guid(GROUP), pid), Value(31, text=text)      # VT_LPWSTR
            got = call(6, (P, P), ctypes.byref(key), ctypes.byref(value)) if got >= 0 else got
        if commit and got >= 0:
            got = call(7, ())
        if ask and got >= 0:
            key, value = Key(guid(GROUP), ask), Value()
            got = call(5, (P, P), ctypes.byref(key), ctypes.byref(value))
            said = (value.text or "") if got >= 0 and value.kind == 31 else ""
            ctypes.WinDLL("ole32").PropVariantClear(ctypes.byref(value))
        call(2, ())
    if got < 0:
        raise OSError(f"0x{got & 0xffffffff:08x}")
    return said


def mark(link: Path) -> None:
    """Kennung des Werkzeugs in die Verknüpfung schreiben (System.AppUserModel.ID)."""
    shell, close = _shell()
    try:
        _properties(shell, lambda kind, to: shell.SHGetPropertyStoreFromParsingName(str(link), None, 2, kind, to), {IDENT: APP_ID}, commit=True)      # GPS_READWRITE
    finally:
        close()


def carried(link: Path) -> str:
    """Welche Kennung steht wirklich in der Verknüpfung?"""
    shell, close = _shell()
    try:
        return _properties(shell, lambda kind, to: shell.SHGetPropertyStoreFromParsingName(str(link), None, 0, kind, to), {}, ask=IDENT)
    finally:
        close()


@functools.cache
def _command() -> str:
    return '"{}" {}'.format(*starter())


def adopt(hwnd: int, which: str) -> None:
    """Dem Fenster sagen, womit und mit welchem Zeichen es wieder gestartet wird. Sonst nähme Windows pythonw.exe, wenn jemand das laufende Fenster anheftet statt der Verknüpfung."""
    shell, close = _shell()
    try:
        _properties(shell, lambda kind, to: shell.SHGetPropertyStoreForWindow(hwnd, kind, to), {IDENT: APP_ID, COMMAND: _command(), LABEL: LINK.removesuffix(".lnk"), ICON: f"{path(which, '.ico')},0"})
    finally:
        close()


def adopted(hwnd: int, what: int) -> str:
    """Was davon am Fenster steht."""
    shell, close = _shell()
    try:
        return _properties(shell, lambda kind, to: shell.SHGetPropertyStoreForWindow(hwnd, kind, to), {}, ask=what)
    finally:
        close()


def reveal(file: Path) -> bool:
    """Die Datei im Explorer zeigen, schon markiert."""
    shell, close = _shell()
    try:
        item = shell.ILCreateFromPathW(str(file))
        if not item:
            return False
        try:
            return shell.SHOpenFolderAndSelectItems(item, 0, None, 0) >= 0
        finally:
            shell.ILFree(item)
    finally:
        close()


# --------------------------------------------------------------------------
# Über ARGUS
# --------------------------------------------------------------------------

def about(parent, app) -> None:
    """Langformen und Gruß, für die Einstellungen."""
    f = ttk.Frame(parent)
    f.pack(fill="x", pady=(4, 0))
    for n, (name, words, what) in enumerate(LONG):
        img = small(app, (chosen(app.cfg), "midas", "spock")[n], round(48 * app.scale))
        ttk.Label(f, **({"image": img} if img else {})).grid(row=2 * n, column=0, rowspan=2, padx=(0, 14), pady=(0, 12))
        ttk.Label(f, text=name, style="Head.TLabel").grid(row=2 * n, column=1, sticky="sw")
        ttk.Label(f, text=f"{words}  ·  {tr(what)}").grid(row=2 * n + 1, column=1, sticky="nw", pady=(0, 12))
    ttk.Label(f, style="Muted.TLabel", text="Der Log-Analyzer in „Partien“ stammt von Grinsel.").grid(row=2 * len(LONG), column=0, columnspan=2, sticky="w")

"""
Kleine Windows-Helfer für den Weg nach Discord (nur Standardbibliothek):

  copy_files   Dateien in die Zwischenablage legen – Strg + V in Discord hängt sie an, wie Kopieren im Explorer
  Hotkey       Tastenkürzel, das auch wirkt, wenn ein anderes Fenster vorne ist
  open_in_discord   Beitrag in der Discord-App zeigen
  recycle      Dateien und Ordner in den Papierkorb legen
  monitors     Bildschirme mit Lage und Größe
  running      Läuft ein Programm? Nur aus der Liste von Windows, das Programm selbst wird nicht angefasst
  clipboard_image   Bild aus der Zwischenablage als PNG speichern

Es wird nichts an Discord geschickt und keine Taste gedrückt. Einfügen und Absenden macht immer der Mensch.
Auf anderen Systemen geben alle einfach „geht nicht“ zurück.
"""
from __future__ import annotations

import os
import re
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

import guard

CF_HDROP = 15
GMEM_MOVEABLE = 0x0002
WM_HOTKEY, WM_QUIT = 0x0312, 0x0012
MODS = {"alt": 1, "ctrl": 2, "strg": 2, "shift": 4, "umschalt": 4}
MOD_NOREPEAT = 0x4000


def dropfiles(paths: list[Path]) -> bytes:
    """Aufbau, den Windows für kopierte Dateien erwartet (DROPFILES mit UTF-16-Pfaden)."""
    names = "".join(f"{p}\0" for p in paths) + "\0"
    return struct.pack("<IiiII", 20, 0, 0, 0, 1) + names.encode("utf-16-le")


def copy_files(paths: list[Path], hwnd: int = 0) -> bool:
    """True, wenn die Dateien in der Zwischenablage liegen."""
    paths = [Path(p).resolve() for p in paths if Path(p).is_file()]
    if sys.platform != "win32" or not paths:
        return False
    import ctypes
    from ctypes import wintypes as w
    u, k = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)
    k.GlobalAlloc.argtypes, k.GlobalAlloc.restype = [w.UINT, ctypes.c_size_t], w.HGLOBAL
    k.GlobalLock.argtypes, k.GlobalLock.restype = [w.HGLOBAL], w.LPVOID
    k.GlobalUnlock.argtypes = k.GlobalFree.argtypes = [w.HGLOBAL]
    k.GlobalFree.restype = w.HGLOBAL
    u.OpenClipboard.argtypes = [w.HWND]
    u.SetClipboardData.argtypes, u.SetClipboardData.restype = [w.UINT, w.HANDLE], w.HANDLE

    data = dropfiles(paths)
    for _ in range(10):                                    # ein anderes Programm kann sie kurz belegen
        if u.OpenClipboard(hwnd or None):
            break
        time.sleep(0.03)
    else:
        return False
    mem = None
    try:
        mem = k.GlobalAlloc(GMEM_MOVEABLE, len(data))
        ptr = k.GlobalLock(mem) if mem else None
        if not ptr:
            return False
        ctypes.memmove(ptr, data, len(data))
        k.GlobalUnlock(mem)
        u.EmptyClipboard()
        if not u.SetClipboardData(CF_HDROP, mem):
            return False
        mem = None                                         # gehört jetzt Windows
        return True
    finally:
        if mem:
            k.GlobalFree(mem)
        u.CloseClipboard()


def recycle(paths: list[Path]) -> bool:
    """In den Windows-Papierkorb legen, nie endgültig löschen. True, wenn danach alles weg ist."""
    paths = [Path(p).absolute() for p in paths if Path(p).exists()]
    if sys.platform != "win32":
        return False
    if not paths:
        return True
    if any(p.is_symlink() or p.is_junction() for p in paths):       # zeigt woandershin, dort hat das Werkzeug nichts zu löschen
        return False
    import ctypes
    from ctypes import wintypes as w

    class Op(ctypes.Structure):
        _pack_ = 1 if ctypes.sizeof(ctypes.c_void_p) == 4 else 8        # 32 Bit: ohne Lücken
        _layout_ = "ms"
        _fields_ = [("hwnd", w.HWND), ("func", w.UINT), ("source", w.LPCWSTR), ("target", w.LPCWSTR), ("flags", w.WORD),
                    ("aborted", w.BOOL), ("mappings", w.LPVOID), ("title", w.LPCWSTR)]
    names = ctypes.create_unicode_buffer("".join(f"{p}\0" for p in paths) + "\0")
    silent, no_question, undo, no_errors, warn_if_gone = 0x4, 0x10, 0x40, 0x400, 0x4000     # Windows fragt nur, wenn es endgültig wäre
    op = Op(func=3, source=ctypes.cast(names, w.LPCWSTR), flags=silent | no_question | undo | no_errors | warn_if_gone)
    done = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) == 0 and not op.aborted
    return done and not any(p.exists() for p in paths)


def clipboard_serial() -> int:
    """Ändert sich mit jedem neuen Inhalt der Zwischenablage. 0 = unbekannt."""
    if sys.platform != "win32":
        return 0
    import ctypes
    return int(ctypes.windll.user32.GetClipboardSequenceNumber())


def clipboard_image(target: Path) -> bool:
    """Bild aus der Zwischenablage als PNG speichern. False, wenn keines darin ist. Dauert etwa eine Sekunde."""
    if sys.platform != "win32":
        return False
    target.parent.mkdir(exist_ok=True)
    ps = ("Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing; "
          "$i=[System.Windows.Forms.Clipboard]::GetImage(); "
          "if($i){$i.Save($env:ARGUS_TARGET,[System.Drawing.Imaging.ImageFormat]::Png); 'OK'} else {'LEER'}")      # der Pfad ist nie Teil des Befehls
    out = subprocess.run([guard.system("powershell.exe"), "-NoProfile", "-STA", "-Command", ps], capture_output=True, text=True, timeout=20, env=os.environ | {"ARGUS_TARGET": str(target)},
                         creationflags=subprocess.CREATE_NO_WINDOW).stdout
    return "OK" in out and target.is_file()


def stay_awake() -> None:
    """Der PC geht nicht von selbst in den Standby, solange der aufrufende Thread lebt. Der Bildschirm darf ausgehen."""
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # ES_CONTINUOUS | ES_SYSTEM_REQUIRED


def running(name: str) -> bool:
    if sys.platform != "win32":
        return False
    import ctypes
    from ctypes import wintypes as w

    class Entry(ctypes.Structure):
        _fields_ = [("size", w.DWORD), ("usage", w.DWORD), ("pid", w.DWORD), ("heap", ctypes.c_size_t), ("module", w.DWORD), ("threads", w.DWORD),
                    ("parent", w.DWORD), ("priority", w.LONG), ("flags", w.DWORD), ("exe", w.WCHAR * 260)]
    k = ctypes.WinDLL("kernel32")
    k.CreateToolhelp32Snapshot.restype = w.HANDLE
    k.CreateToolhelp32Snapshot.argtypes = [w.DWORD, w.DWORD]
    k.Process32FirstW.argtypes = k.Process32NextW.argtypes = [w.HANDLE, ctypes.POINTER(Entry)]
    k.CloseHandle.argtypes = [w.HANDLE]
    snap = k.CreateToolhelp32Snapshot(2, 0)
    if snap in (None, w.HANDLE(-1).value):
        return False
    try:
        e = Entry(size=ctypes.sizeof(Entry))
        more = k.Process32FirstW(snap, ctypes.byref(e))
        while more:
            if e.exe.lower() == name.lower():
                return True
            more = k.Process32NextW(snap, ctypes.byref(e))
        return False
    finally:
        k.CloseHandle(snap)


def monitor_of(win) -> tuple[int, int, int, int, bool] | None:
    """Der Monitor, auf dem das Fenster steht, wie in monitors(). Gefragt wird Windows: Bei einem maximierten Fenster nennt Tk nicht immer die wirkliche Lage."""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes as w
    u, r = ctypes.WinDLL("user32"), w.RECT()
    u.GetAncestor.argtypes, u.GetAncestor.restype = [w.HWND, w.UINT], w.HWND
    u.GetWindowRect.argtypes = [w.HWND, ctypes.POINTER(w.RECT)]
    if not u.GetWindowRect(u.GetAncestor(win.winfo_id(), 2), ctypes.byref(r)):
        return None
    x, y = (r.left + r.right) // 2, (r.top + r.bottom) // 2
    return next((m for m in monitors() if m[0] <= x < m[2] and m[1] <= y < m[3]), None)


def monitors() -> list[tuple[int, int, int, int, bool]]:
    """(links, oben, rechts, unten, Hauptmonitor) ohne Taskleiste, Hauptmonitor zuerst. Leer, wenn es sich nicht feststellen lässt."""
    if sys.platform != "win32":
        return []
    import ctypes
    from ctypes import wintypes as w

    class Info(ctypes.Structure):
        _fields_ = [("size", w.DWORD), ("whole", w.RECT), ("work", w.RECT), ("flags", w.DWORD)]
    u, out = ctypes.WinDLL("user32"), []
    proc = ctypes.WINFUNCTYPE(w.BOOL, w.HMONITOR, w.HDC, ctypes.POINTER(w.RECT), w.LPARAM)
    u.GetMonitorInfoW.argtypes = [w.HMONITOR, ctypes.POINTER(Info)]
    u.EnumDisplayMonitors.argtypes = [w.HDC, ctypes.POINTER(w.RECT), proc, w.LPARAM]

    def each(handle, *_):
        i = Info(size=ctypes.sizeof(Info))
        if u.GetMonitorInfoW(handle, ctypes.byref(i)):
            out.append((i.work.left, i.work.top, i.work.right, i.work.bottom, bool(i.flags & 1)))
        return True
    try:
        u.EnumDisplayMonitors(None, None, proc(each), 0)
    except OSError:
        return []
    return sorted(out, key=lambda m: not m[4])


def parse_hotkey(text: str) -> tuple[int, int] | None:
    """'F8' oder 'Strg+Alt+N' -> (Zusatztasten, Taste). Einzelne Buchstaben ohne Strg/Alt sind nicht erlaubt."""
    *mods, key = [p.strip().lower() for p in text.split("+")]
    if any(m not in MODS for m in mods):
        return None
    flags = 0
    for m in mods:
        flags |= MODS[m]
    if (f := re.fullmatch(r"f(\d{1,2})", key)) and 1 <= int(f.group(1)) <= 11:     # F12 behält Windows für sich
        return flags, 0x6F + int(f.group(1))
    if re.fullmatch(r"[a-z0-9]", key) and flags & 3:
        return flags, ord(key.upper())
    return None


class Hotkey:
    """callback läuft in einem eigenen Thread – dort nur etwas in die Warteschlange legen, kein Tk anfassen."""

    def __init__(self, text: str, callback):
        self.keys, self.callback = parse_hotkey(text), callback
        self._thread: threading.Thread | None = None
        self._tid = 0

    def start(self) -> bool:
        """False, wenn die Taste ungültig oder schon von einem anderen Programm belegt ist."""
        if sys.platform != "win32" or not self.keys:
            return False
        if self._thread:
            return True
        ready, ok = threading.Event(), []

        def run():
            import ctypes
            from ctypes import wintypes as w
            u, k = ctypes.WinDLL("user32"), ctypes.WinDLL("kernel32")
            msg = w.MSG()
            u.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)          # legt die Nachrichtenschlange an
            self._tid = k.GetCurrentThreadId()
            good = bool(u.RegisterHotKey(None, 1, self.keys[0] | MOD_NOREPEAT, self.keys[1]))
            if good:
                ok.append(True)
            ready.set()
            if not good:
                return
            try:
                while u.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                    if msg.message == WM_HOTKEY:
                        self.callback()
            finally:
                u.UnregisterHotKey(None, 1)

        self._thread = threading.Thread(target=run, daemon=True)
        self._thread.start()
        ready.wait(3)
        if not ok:
            self._thread = None
        return bool(ok)

    def stop(self) -> None:
        t, self._thread = self._thread, None
        if t:
            import ctypes
            ctypes.WinDLL("user32").PostThreadMessageW(self._tid, WM_QUIT, 0, 0)
            t.join(2)


def discord_uri(link: str) -> str:
    """https://discord.com/channels/1/2 -> discord://-/channels/1/2 (öffnet die App statt des Browsers)."""
    return "discord://-/channels/" + link.split("/channels/", 1)[1].rstrip("/")


def open_in_discord(link: str) -> str:
    """Beitrag in der Discord-App öffnen. Leer: Windows hat die Adresse angenommen. Ob Discord danach wirklich etwas zeigt, erfährt niemand. Sonst steht da, warum nicht.
    link muss vorher geprüft sein."""
    if sys.platform != "win32":
        return "nur unter Windows"
    import os
    import winreg
    try:
        winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r"discord\shell\open\command"))
    except OSError:
        return "App nicht eingerichtet"
    try:
        os.startfile(discord_uri(link))
        return ""
    except OSError as exc:
        return f"Fehler {getattr(exc, 'winerror', None) or exc.errno}"

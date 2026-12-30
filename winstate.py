"""
Zustand der eigenen Fenster unter Windows, von außen abgefragt, während das Werkzeug nicht reagiert (crash.py). Nichts davon wartet auf das hängende Fenster.

Titel fremder Fenster fragt das hier nie ab, auch nicht, welches Programm im Vordergrund ist. Nur: ist es das eigene?
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass

MOVES, MENU = 0x2, 0x4 | 0x8 | 0x10              # GUI_INMOVESIZE, GUI_INMENUMODE mit Fenstermenü und Aufklappmenü


@dataclass
class State:
    menu: bool = False                           # ein Menü ist offen
    moving: bool = False                         # das Fenster wird gerade verschoben oder in der Größe geändert
    front: bool = False                          # ein eigenes Fenster ist im Vordergrund
    small: bool = False                          # alle eigenen Fenster sind minimiert
    idle: float = -1                             # Sekunden seit der letzten Eingabe am PC, -1 = unbekannt
    windows: int = 0                             # so viele eigene Fenster sind zu sehen, auch die von Windows (Dateiauswahl, Rückfrage)
    owner: int = 0                               # Fenster, zu dem das Menü gehört

    @property
    def held(self) -> str:
        """Windows wartet auf den Menschen: kein Fehler. Leer, wenn es das nicht ist."""
        return "ein Menü ist offen" if self.menu else "das Fenster wird festgehalten" if self.moving else ""

    def text(self) -> str:
        yes = lambda x: "ja" if x else "nein"
        return (f"Zustand: Menü offen {yes(self.menu)}, Fenster festgehalten {yes(self.moving)}, im Vordergrund {yes(self.front)}, minimiert {yes(self.small)}, "
                f"letzte Eingabe am PC {f'vor {self.idle:.0f} s' if self.idle >= 0 else 'unbekannt'}")


def look(thread: int) -> State | None:
    """thread: Nummer des Fenster-Threads bei Windows. None, wenn es nicht geht."""
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        from ctypes import wintypes as w

        class Info(ctypes.Structure):
            _fields_ = [("size", w.DWORD), ("flags", w.DWORD), *((n, w.HWND) for n in ("active", "focus", "capture", "menu", "move", "caret")), ("rect", w.RECT)]

        class Input(ctypes.Structure):
            _fields_ = [("size", w.UINT), ("time", w.DWORD)]
        u, k = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)
        each = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
        u.GetGUIThreadInfo.argtypes = [w.DWORD, ctypes.POINTER(Info)]
        u.GetForegroundWindow.restype = w.HWND
        u.GetWindowThreadProcessId.argtypes = [w.HWND, ctypes.POINTER(w.DWORD)]
        u.EnumThreadWindows.argtypes = [w.DWORD, each, w.LPARAM]
        u.IsWindowVisible.argtypes = u.IsIconic.argtypes = [w.HWND]
        k.GetTickCount.restype = w.DWORD
        got, info = State(), Info(size=ctypes.sizeof(Info))
        if not u.GetGUIThreadInfo(thread, ctypes.byref(info)):
            return None
        got.menu, got.moving, got.owner = bool(info.flags & MENU), bool(info.flags & MOVES), info.menu or 0
        pid = w.DWORD()
        u.GetWindowThreadProcessId(u.GetForegroundWindow(), ctypes.byref(pid))
        got.front = pid.value == os.getpid()
        shown = []

        def one(hwnd, _):
            if u.IsWindowVisible(hwnd):
                shown.append(bool(u.IsIconic(hwnd)))
            return True
        u.EnumThreadWindows(thread, each(one), 0)
        got.small, got.windows = bool(shown) and all(shown), len(shown)
        last = Input(size=ctypes.sizeof(Input))
        if u.GetLastInputInfo(ctypes.byref(last)):
            got.idle = ((k.GetTickCount() - last.time) & 0xFFFFFFFF) / 1000      # der Zähler fängt nach 49 Tagen neu an
        return got
    except (OSError, AttributeError, ValueError):
        return None

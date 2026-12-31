"""
Kleiner Helfer ohne Fenster: sichert die Spiel-Logs nach jeder Partie, auch wenn A.R.G.U.S. zu ist (gamelogs.py). Er startet mit Windows, wenn der Schalter
„Logs auch im Hintergrund sichern“ an ist, und hört von selbst auf, sobald er aus ist. Etwas anderes tut er nicht, ins Internet geht er nie.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import gamelogs
import winhelp

HERE = Path(__file__).resolve().parent
EVERY, REST = 15, 5                              # Sekunden zwischen zwei Blicken, und so lange schreibt das Spiel nach dem Ende vielleicht noch


def config() -> dict:
    try:
        got = json.loads((HERE / "einstellungen.json").read_text(encoding="utf-8"))
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def alone() -> bool:
    """Läuft schon einer? Windows räumt das Zeichen beim Beenden selbst weg."""
    if sys.platform != "win32":
        return False
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateMutexW.restype = ctypes.c_void_p
    alone.mark = k.CreateMutexW(None, False, "ARGUS_logkeeper")
    return bool(alone.mark) and ctypes.get_last_error() != 183      # ERROR_ALREADY_EXISTS


def loop(running=lambda: winhelp.running("stellaris.exe"), sleep=time.sleep, cfg=config, store=None) -> None:
    store, was = store or gamelogs.Store(HERE / gamelogs.FOLDER), True      # beim Start einmal nachholen
    misses = 0
    while True:
        now = cfg()
        if not now.get(gamelogs.ALWAYS):
            misses += 1
            if misses > 2:                                   # abgeschaltet. Einmal kann die Datei gerade geschrieben werden
                return
        else:
            misses = 0
            on = running()
            if was and not on and now.get("log_dir"):
                sleep(REST)
                try:
                    store.keep(Path(now["log_dir"]), Path(now.get("save_root") or "?"))
                except OSError:                              # Platte voll oder gerade gesperrt: beim nächsten Mal wieder
                    pass
            was = on
        sleep(EVERY)


if __name__ == "__main__":
    if alone():
        loop()

"""
Räumt den Speicher nur im Haupt-Thread auf.

Python sucht von selbst nach Objekten, die sich nur noch gegenseitig festhalten, und zwar in dem Thread, der gerade läuft. Ist darunter eine tk.Variable aus
einem geschlossenen Fenster, ruft ihr Löschen Tk auf. Aus einem Hintergrund-Thread wartet das auf den Haupt-Thread. Wartet der gerade darauf, dass genau
dieser Thread anläuft, stehen beide für immer. Darum ist das selbsttätige Aufräumen aus, und start räumt regelmäßig selbst auf.
"""
from __future__ import annotations

import gc
import time
import tkinter as tk

LEAST = 3.0                                     # Sekunden zwischen zwei Durchgängen
SHARE = 100                                     # höchstens ein Hundertstel der Zeit: Mit eingelesener Mod dauert ein Durchgang rund 0,1 Sekunden


def pause(took: float) -> float:
    return max(LEAST, took * SHARE)


def start(root: tk.Misc) -> None:
    gc.disable()

    def tidy():
        begin = time.perf_counter()
        gc.collect()
        root.after(int(pause(time.perf_counter() - begin) * 1000), tidy)
    root.after(int(LEAST * 1000), tidy)

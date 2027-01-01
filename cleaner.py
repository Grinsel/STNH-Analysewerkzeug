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
FEW, RARE = 2000, 60.0                          # so viele neue Objekte lohnen einen Durchgang, und spätestens nach so vielen Sekunden kommt er doch
SHARE = 100                                     # höchstens ein Hundertstel der Zeit: Mit eingelesener Mod dauert ein Durchgang rund 0,1 Sekunden


def pause(took: float) -> float:
    return max(LEAST, took * SHARE)


def start(root: tk.Misc) -> None:
    gc.disable()

    last = time.monotonic()

    def tidy():
        nonlocal last
        begin = time.perf_counter()
        if gc.get_count()[0] > FEW or time.monotonic() - last > RARE:      # entstand kaum etwas Neues, gibt es auch kaum etwas aufzuräumen
            gc.collect()
            last = time.monotonic()
        root.after(int(pause(time.perf_counter() - begin) * 1000), tidy)
    root.after(int(LEAST * 1000), tidy)

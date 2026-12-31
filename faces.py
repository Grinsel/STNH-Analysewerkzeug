"""
Schriftmaße, die sich merken, was sie schon gemessen haben. Jede Messung ist eine Frage an Tk, und beim Ziehen an einem Fenster wären es Tausende.

  face   Schrift zu einer Angabe wie ("Segoe UI", 13, "bold") oder einem Namen aus dem Stil
  wide   Breite eines Texts
  high   Höhe einer Zeile
  forget alles vergessen, wenn es zu viel wird. Nach einem Wechsel des Aussehens ist es nicht nötig: Eine andere Schrift ist eine andere Angabe
"""
from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont

asked = 0                                        # so oft wurde wirklich gemessen, für die Tests
MOST = 4000                                      # so viele Texte höchstens, sonst wüchse der Speicher mit jedem Titel


def _kept(w: tk.Misc) -> dict:
    root = w._root()
    if not hasattr(root, "faces_kept"):
        root.faces_kept = {}
    return root.faces_kept


def face(w: tk.Misc, font) -> tkfont.Font:
    kept, key = _kept(w), str(font)
    if key not in kept:
        kept[key] = tkfont.Font(w._root(), font=font or "TkDefaultFont")
    return kept[key]


def _ask(w: tk.Misc, key: tuple, how) -> int:
    global asked
    kept = _kept(w)
    if key not in kept:
        if len(kept) > MOST:
            forget(w)
            kept = _kept(w)
        asked += 1
        kept[key] = how()
    return kept[key]


def wide(w: tk.Misc, font, text: str) -> int:
    return _ask(w, (str(font), text), lambda: face(w, font).measure(text))


def high(w: tk.Misc, font) -> int:
    return _ask(w, (str(font),), lambda: face(w, font).metrics("linespace"))


def forget(w: tk.Misc) -> None:
    w._root().faces_kept = {}

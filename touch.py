"""
Mit dem Finger blättern: Wischen rollt, statt etwas auszuwählen. Ausgewählt wird erst, wer ohne zu wischen tippt.

Windows meldet einen Finger wie eine Maus mit gedrückter Taste. In Listen gilt das Wischen darum für beide, dort hat Ziehen mit der Maus sonst keinen
Zweck. In Texten markiert die Maus wie bisher. Ob es ein Finger ist, verrät Windows in einer Zusatzangabe zur Mausmeldung.
"""
from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk

BAR = "Touch.Vertical.TScrollbar"
FAR = 8                                          # so viele Punkte Weg gelten noch als Tippen


def by_finger() -> bool:
    """Kam die letzte Mausmeldung von einem Finger? (Zusatzangabe 0xFF5157.., Bit 7 = Finger statt Stift)"""
    if sys.platform != "win32":
        return False
    import ctypes
    ask = ctypes.windll.user32.GetMessageExtraInfo
    ask.restype = ctypes.c_ssize_t
    info = ask() & 0xFFFFFFFF
    return info & 0xFFFFFF00 == 0xFF515700 and bool(info & 0x80)


class Swipe:
    def __init__(self, w: "tk.Text | ttk.Treeview", scale: float = 1.0, tapped=None):
        """tapped(x, y): getippt oder geklickt, ohne zu wischen. Damit zählt auch schnelles Doppeltippen als zwei einzelne"""
        self.w, self.far, self.tapped = w, max(4, int(FAR * scale)), tapped
        self.on = self.moved = False             # gerade gedrückt? Schon weit genug für ein Wischen?
        self.x = self.y = self.rest = 0
        for seq, fn in (("<ButtonPress-1>", self.press), ("<Double-ButtonPress-1>", self.double), ("<B1-Motion>", self.move), ("<ButtonRelease-1>", self.release)):
            w.bind(seq, fn, add="+")
        for bar in w.master.winfo_children():
            if isinstance(bar, ttk.Scrollbar):
                bar.configure(style=BAR)
                bar.pack_configure(side="right", before=w)      # bekommt ihren Platz zuerst, in schmalen Fenstern war sie sonst abgeschnitten

    @property
    def list(self) -> bool:
        return isinstance(self.w, ttk.Treeview)

    def press(self, e):
        self.on = by_finger() if not self.list else self.w.identify_region(e.x, e.y) not in ("heading", "separator")
        self.moved, self.x, self.y, self.rest = False, e.x, e.y, 0
        return "break" if self.on else None

    def double(self, e):
        """Doppelt getippt oder geklickt: wie immer, z. B. eine Überschrift auf- und zuklappen."""
        self.on = False
        if self.tapped:
            return self.press(e)

    def move(self, e):
        if not self.on:
            return None
        if not self.moved and abs(e.y - self.y) < self.far:
            return "break"
        self.moved = True
        self.rest += self.y - e.y
        self.y = e.y
        if self.list:
            high = self.row_height()
            rows = int(self.rest / high)         # zur Null hin gerundet, der Rest zählt beim nächsten Mal
            if rows:
                self.w.yview_scroll(rows, "units")
                self.rest -= rows * high
        elif self.rest:
            self.w.yview_scroll(int(self.rest), "pixels")
            self.rest = 0
        return "break"

    def release(self, e):
        if not self.on:
            return None
        self.on = False
        if not self.moved:
            self.tap()
        return "break"

    def tap(self):
        """Nicht gewischt: Jetzt geschieht, was sonst beim Drücken geschieht."""
        if self.list:
            self.w.tk.call("ttk::treeview::Press", self.w._w, self.x, self.y)
            self.w.tk.call("ttk::treeview::Release", self.w._w, self.x, self.y)
            if self.tapped:
                self.tapped(self.x, self.y)
        else:
            self.w.focus_set()
            self.w.mark_set("insert", f"@{self.x},{self.y}")
            self.w.tag_remove("sel", "1.0", "end")

    def row_height(self) -> int:
        shown = next((box for i in self._rows() if (box := self.w.bbox(i))), None)
        return max(8, shown[3]) if shown else 24

    def _rows(self):
        for i in self.w.get_children():
            yield i
            yield from self.w.get_children(i)

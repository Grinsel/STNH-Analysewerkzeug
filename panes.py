"""
Ziehbare Grenzen, bei denen nichts verschwindet. ttk.PanedWindow kennt keine Mindesthöhe je Teil und schiebt die Grenzen dahinter mit, holt sie beim Zurückziehen aber nicht wieder.

  Panes     hält je Teil eine Mindestgröße. Was beim Ziehen mitgeschoben wird, kommt beim Zurückziehen wieder. Ein Doppelklick stellt die übliche Aufteilung her
  settle    rechnet die Grenzen aus
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

WIDE, HIGH = 200, 80                             # so viel bleibt von einem Teil wenigstens übrig, bei Vergrößerung 1


def fair(least: list[int], room: int) -> list[int]:
    """Passen nicht einmal die Mindestgrößen, bekommt jeder Teil anteilig weniger."""
    need = sum(least)
    return least if need <= room or not need else [x * max(room, 0) // need for x in least]


def settle(at: list[int], least: list[int], room: int, thick: int, moved: int | None = None) -> list[int]:
    """Grenzen, bei denen jeder Teil seine Mindestgröße hat. at: gewünschte Anfänge der Griffe, moved: Nummer des gerade gezogenen, er geht vor."""
    n = len(at)
    least = fair(least, room - n * thick)
    lo = [sum(least[:k + 1]) + k * thick for k in range(n)]
    hi = [room - sum(least[k + 1:]) - (n - k) * thick for k in range(n)]
    out = [min(max(a, lo[k]), hi[k]) for k, a in enumerate(at)]
    first = 0 if moved is None else moved
    for k in range(first + 1, n):
        out[k] = max(out[k], out[k - 1] + thick + least[k])
    for k in range(first - 1, -1, -1):
        out[k] = min(out[k], out[k + 1] - thick - least[k + 1])
    return out


class Panes:
    """least: Mindestgröße je Teil (Teil -> Zahl oder Funktion). want: gewünschte Anfänge der Griffe für eine Größe, sonst bleibt es bei der Verteilung von ttk.
    moved: danach, wenn von Hand gezogen wurde. usual: vor der üblichen Aufteilung, z. B. um Gemerktes zu vergessen."""

    def __init__(self, pan: ttk.PanedWindow, scale: float = 1.0, least: dict | None = None, want=None, moved=None, usual=None):
        self.pan, self.scale, self.least, self.want, self.moved, self.usual = pan, scale, least or {}, want, moved, usual
        self.flat = str(pan.cget("orient")) == "horizontal"
        self._from: list[int] | None = None                  # Grenzen beim Anfassen
        self._which, self._off, self._job = None, 0, None
        pan.panes_kept = self
        pan.bind("<Configure>", lambda e: self.soon(), add="+")
        pan.bind("<Map>", lambda e: self.soon(), add="+")
        pan.bind("<ButtonPress-1>", self._press)
        pan.bind("<B1-Motion>", self._drag)
        pan.bind("<ButtonRelease-1>", self._release)
        pan.bind("<Double-Button-1>", self._double)

    # ---------- Maße ----------
    def parts(self) -> list[tk.Misc]:
        return [self.pan.nametowidget(str(x)) for x in self.pan.panes()]

    def room(self) -> int:
        return self.pan.winfo_width() if self.flat else self.pan.winfo_height()

    def thick(self) -> int:
        """So dick ist ein Griff."""
        style = str(self.pan.cget("style")) or "TPanedwindow"
        return int(float(str(ttk.Style(self.pan).lookup(f"{style}.{'Vertical' if self.flat else 'Horizontal'}.Sash", "sashthickness") or 5)))

    def mins(self) -> list[int]:
        out = []
        for p in self.parts():
            x = self.least.get(p, round((WIDE if self.flat else HIGH) * self.scale))
            out.append(int(x() if callable(x) else x))
        return out

    def at(self) -> list[int]:
        return [int(self.pan.sashpos(k)) for k in range(len(self.pan.panes()) - 1)]

    # ---------- Einhalten ----------
    def soon(self) -> None:
        if self._job is None:
            self._job = self.pan.after_idle(self.hold)

    def hold(self) -> None:
        self._job = None
        try:
            if not self.pan.winfo_exists() or not self.pan.winfo_ismapped() or self.room() <= 1 or self._from is not None:
                return
            now = self.at()
            if now:
                self.put(settle(self.want(self.room()) if self.want else now, self.mins(), self.room(), self.thick()))
        except tk.TclError:                                  # Fenster ist schon zu
            return

    def put(self, at: list[int]) -> None:
        for _ in range(2):                                   # ttk schiebt beim Setzen den Nachbarn mit
            if at != self.at():
                for k, x in enumerate(at):
                    self.pan.sashpos(k, x)

    # ---------- Ziehen ----------
    def sash(self, e) -> int | None:
        got = self.pan.identify(e.x, e.y)
        got = got[0] if isinstance(got, (tuple, list)) and got else got
        at = e.x if self.flat else e.y
        if str(got).isdigit():
            return int(got)
        return next((k for k, x in enumerate(self.at()) if x <= at <= x + self.thick()), None)

    def _press(self, e):
        self._which = self.sash(e)
        self._from = None if self._which is None else self.at()
        if self._from is None:
            return None
        self._off = (e.x if self.flat else e.y) - self._from[self._which]
        return "break"

    def _drag(self, e):
        if self._from is None:
            return None
        at = list(self._from)                                # immer vom Anfassen aus gerechnet: So kommt Mitgeschobenes beim Zurückziehen wieder
        at[self._which] = (e.x if self.flat else e.y) - self._off
        self.put(settle(at, self.mins(), self.room(), self.thick(), self._which))
        return "break"

    def _release(self, e):
        if self._from is None:
            return None
        changed, self._from = self.at() != self._from, None
        if changed and self.moved and sum(self.mins()) <= self.room() - len(self.at()) * self.thick():      # aus einem zu kleinen Fenster wird nichts gemerkt
            self.moved()
        return "break"

    def _double(self, e):
        if self.sash(e) is None:
            return None
        self._from = None
        if self.usual:
            self.usual()
        self.put(settle(self.want(self.room()) if self.want else self.natural(), self.mins(), self.room(), self.thick()))
        return "break"

    def natural(self) -> list[int]:
        """Wie beim ersten Öffnen: Jeder Teil so groß, wie er möchte, der Rest nach Gewicht."""
        parts, thick = self.parts(), self.thick()
        size = [p.winfo_reqwidth() if self.flat else p.winfo_reqheight() for p in parts]
        weight = [int(str(self.pan.pane(p, "weight"))) for p in parts]
        free = self.room() - sum(size) - thick * (len(parts) - 1)
        share = weight if free > 0 and sum(weight) else size
        size = [s + free * w // max(1, sum(share)) for s, w in zip(size, share)]
        out, at = [], 0
        for s in size[:-1]:
            out.append(at + s)
            at += s + thick
        return out

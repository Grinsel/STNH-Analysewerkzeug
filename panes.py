"""
Ziehbare Grenzen, bei denen nichts verschwindet. ttk.PanedWindow kennt keine Mindesthöhe je Teil und schiebt die Grenzen dahinter mit, holt sie beim Zurückziehen aber nicht wieder.

  need      so hoch muss ein Teil wenigstens sein, aus seinem Inhalt gerechnet
  Panes     hält je Teil eine Mindestgröße, ohne Angabe die aus dem Inhalt. Was beim Ziehen mitgeschoben wird, kommt beim Zurückziehen wieder. Ein Doppelklick stellt die übliche Aufteilung her
  settle    rechnet die Grenzen aus
"""
from __future__ import annotations

import tkinter as tk
import weakref
from tkinter import font as tkfont
from tkinter import ttk

WIDE, HIGH = 300, 80                             # so viel bleibt von einem Teil wenigstens übrig, bei Vergrößerung 1
STEPS = ((3, 2), (2, 2), (2, 1), (1, 1))         # Zeilen je Tabelle und je Textfeld, die immer zu sehen sind. Passt das nicht, die nächste Stufe


def _pad(v) -> int:
    """Abstand oben und unten zusammen."""
    v = v if isinstance(v, (tuple, list)) else str(v).split()
    v = [int(float(str(x))) for x in v] or [0]
    return v[0] + v[-1]


def _kids(w: tk.Misc, high) -> int | None:
    """Höhe des Inhalts, wenn jedes Kind so hoch ist, wie high sagt. None: hat keinen, der sich so rechnen lässt."""
    if kids := w.pack_slaves():
        out = used = 0
        for k in kids:
            i = k.pack_info()
            h = high(k) + _pad(i["pady"]) + 2 * int(str(i["ipady"]))
            if i["side"] in ("top", "bottom"):
                used += h
            else:
                out = max(out, used + h)
        return max(out, used)
    if kids := w.grid_slaves():
        rows: dict[int, int] = {}
        for k in kids:
            i = k.grid_info()
            rows[int(i["row"])] = max(rows.get(int(i["row"]), 0), high(k) + _pad(i["pady"]) + 2 * int(str(i["ipady"])))
        return sum(rows.values())
    return None


def _wrapped(w: ttk.Label, wide: int) -> int:
    """Höhe eines umbrechenden Texts bei dieser Breite, gemessen. Auf einem Reiter, der noch nie offen war, ist er einen Bildpunkt breit und meldet das Zigfache."""
    var = str(w.cget("textvariable"))
    text, f = str(w.tk.globalgetvar(var) if var else w.cget("text")), tkfont.Font(font=w.cget("font") or ttk.Style(w).lookup(str(w.cget("style")) or "TLabel", "font") or "TkDefaultFont")
    n = 0
    for part in text.split("\n"):
        n, used = n + 1, 0
        for word in part.split(" "):
            long = f.measure(word + " ")
            if used and used + long > wide:
                n, used = n + 1, 0
            used += long
    return n * f.metrics("linespace") + 4


def need(w: tk.Misc, rows: int = 3, lines: int = 2, wide: int = 0) -> int:
    """So hoch muss ein Teil sein, damit jede Überschrift und jeder Knopf ganz zu sehen ist, dazu so viele Zeilen je Tabelle und je Textfeld.
    wide: so breit ist der Teil. Damit zählen auch Seiten richtig, die gerade verdeckt sind."""
    want = w.winfo_reqheight()
    if wide and isinstance(w, ttk.Label) and str(w.cget("wraplength")) not in ("", "0") and not w.winfo_viewable():
        return min(want, _wrapped(w, wide))
    if isinstance(w, tk.Text):
        return want - max(0, int(str(w.cget("height"))) - lines) * tkfont.Font(font=w.cget("font")).metrics("linespace")
    if isinstance(w, ttk.Treeview):
        row = int(float(str(ttk.Style(w).lookup(str(w.cget("style")) or "Treeview", "rowheight") or 20)))
        return want - max(0, int(str(w.cget("height"))) - rows) * row
    if isinstance(w, ttk.Notebook):
        pages = [w.nametowidget(t) for t in w.tabs()]
        return want - max((p.winfo_reqheight() for p in pages), default=0) + max((need(p, rows, lines, wide) for p in pages), default=0)
    if isinstance(w, (tk.Canvas, ttk.PanedWindow)):          # rollt, oder hält seine Teile selbst
        return want if isinstance(w, tk.Canvas) and not str(w.cget("scrollregion")) else 0
    full = _kids(w, lambda k: k.winfo_reqheight())
    return want if full is None else max(0, want - full) + _kids(w, lambda k: need(k, rows, lines, wide))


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
    moved: danach, wenn von Hand gezogen wurde. usual: vor der üblichen Aufteilung, z. B. um Gemerktes zu vergessen. wide: Mindestbreite bei Teilen nebeneinander."""

    def __init__(self, pan: ttk.PanedWindow, scale: float = 1.0, least: dict | None = None, want=None, moved=None, usual=None, wide: int = WIDE):
        self.pan, self.scale, self.least, self.want, self.moved, self.usual, self.wide = pan, scale, least or {}, want, moved, usual, wide
        self.flat = str(pan.cget("orient")) == "horizontal"
        self._from: list[int] | None = None                  # Grenzen beim Anfassen
        self._which, self._off, self._job, self._mins = None, 0, None, []
        self._fresh, self._books = True, weakref.WeakSet()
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
        if self._mins:                                       # beim Ziehen ändert sich der Inhalt nicht
            return self._mins
        for step in STEPS:
            out = [self._least(p, step) for p in self.parts()]
            if self.flat or sum(out) + (len(out) - 1) * self.thick() <= self.room():
                break
        return out

    def _least(self, p: tk.Misc, step: tuple[int, int]) -> int:
        x = self.least.get(p)
        if x is None:
            return round(self.wide * self.scale) if self.flat else max(round(HIGH * self.scale), need(p, *step, self.inner()))
        return int(x() if callable(x) else x)

    def inner(self) -> int:
        """Breite für Texte in einem Teil, wenn er über die ganze Breite geht."""
        return max(200, self.pan.winfo_width() - round(40 * self.scale))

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
            self._watch()
            now = self.at()
            if self._fresh and not self.flat and not self.want:      # ttk hat nach den gemeldeten Höhen verteilt, und die stimmen auf verdeckten Seiten nicht
                now = self.natural()
            self._fresh = False
            if now:
                self.put(settle(self.want(self.room()) if self.want else now, self.mins(), self.room(), self.thick()))
        except tk.TclError:                                  # Fenster ist schon zu
            return

    def _watch(self) -> None:
        """Eine Seite, die zum ersten Mal aufgeht, ordnet sich erst dann: danach noch einmal nachrechnen."""
        todo = self.parts()
        while todo:
            w = todo.pop()
            todo += w.winfo_children()
            if isinstance(w, ttk.Notebook) and w not in self._books:
                self._books.add(w)
                w.bind("<<NotebookTabChanged>>", lambda e: self.pan.after(60, self.soon), add="+")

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
        self._mins = self.mins()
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
        changed, self._from, self._mins = self.at() != self._from, None, []
        if changed and self.moved and sum(self.mins()) <= self.room() - len(self.at()) * self.thick():      # aus einem zu kleinen Fenster wird nichts gemerkt
            self.moved()
        return "break"

    def _double(self, e):
        if self.sash(e) is None:
            return None
        self._from, self._mins = None, []
        if self.usual:
            self.usual()
        self.put(settle(self.want(self.room()) if self.want else self.natural(), self.mins(), self.room(), self.thick()))
        return "break"

    def natural(self) -> list[int]:
        """Wie beim ersten Öffnen: Jeder Teil so groß, wie er möchte, der Rest nach Gewicht."""
        parts, thick = self.parts(), self.thick()
        size = [p.winfo_reqwidth() if self.flat else need(p, 999, 999, self.inner()) for p in parts]
        weight = [int(str(self.pan.pane(p, "weight"))) for p in parts]
        free = self.room() - sum(size) - thick * (len(parts) - 1)
        share = weight if free > 0 and sum(weight) else size
        size = [s + free * w // max(1, sum(share)) for s, w in zip(size, share)]
        out, at = [], 0
        for s in size[:-1]:
            out.append(at + s)
            at += s + thick
        return out

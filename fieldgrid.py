"""
Felder in Blöcken mit gleich breiten Spalten: Beschriftung klein darüber, lange Felder über mehrere Spalten.

  Sheet   die Blöcke untereinander. fold(Block) klappt einen zu, sein Kopf bleibt stehen. show(Schlüssel) zeigt nur diese Felder, die anderen rücken auf, ein leerer Block verschwindet
  place   reine Rechnung: welches Feld in welche Reihe und Spalte kommt

Wie viele Spalten es sind (drei, zwei oder eine), richtet sich nach dem Platz und nach dem breitesten Feld, also auch nach Sprache und Vergrößerung.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import flow

MOST = 3                                         # Spalten


def place(spans: list[int], columns: int) -> list[tuple[int, int, int]]:
    """Je Feld (Reihe, Spalte, Breite in Spalten). Das letzte einer Reihe füllt sie aus, damit rechts nichts frei bleibt."""
    out, row, col = [], 0, 0
    for n, want in enumerate(spans):
        span = min(want, columns)
        if col + span > columns:
            row, col = row + 1, 0
        after = min(spans[n + 1], columns) if n + 1 < len(spans) else columns + 1
        if col + span + after > columns:
            span = columns - col
        out.append((row, col, span))
        col += span
    return out


class Cell(ttk.Frame):
    """Beschriftung und darunter die Bedienung. Beides hängt die Seite hier hinein: erst in head, dann in body."""

    def __init__(self, parent, name: str, least: int = 0):
        """least: so breit muss es wenigstens sein, wenn sein Inhalt umbricht"""
        super().__init__(parent)
        self.least = least
        self.head, self.body = ttk.Frame(self), ttk.Frame(self)
        self.head.pack(fill="x")
        self.body.pack(fill="both", expand=True, pady=(1, 0))
        ttk.Label(self.head, text=name, style="Muted.TLabel", font=("Segoe UI", 9)).pack(side="left")

    def wide(self) -> int:
        return max(self.head.winfo_reqwidth(), self.least or self.body.winfo_reqwidth())


class Sheet(flow.Calm, ttk.Frame):
    def __init__(self, parent, scale: float = 1.0):
        super().__init__(parent)
        self.gap, self._job, self._last = round(12 * scale), None, None
        self.blocks: list[tuple[ttk.Frame, ttk.Frame, list[str]]] = []      # (Block, Kopf, Schlüssel seiner Felder)
        self.cells: dict[str, tuple[Cell, int]] = {}         # Schlüssel -> (Feld, Spalten)
        self.on: set[str] | None = None                      # sichtbare Felder, None = alle
        self.closed: set[str] = set()                        # zugeklappte Blöcke
        self.names: dict[ttk.Frame, str] = {}
        self.columns = 0
        self.bind("<Configure>", lambda e: self.later())

    def block(self, name: str) -> ttk.Frame:
        """Neuer Block. Ergebnis: seine Kopfzeile, rechts ist Platz für einen Knopf."""
        box = ttk.Frame(self)
        head = ttk.Frame(box)
        head.loose = True                                    # der Knopf rechts kommt und geht
        head.grid(row=0, column=0, columnspan=MOST, sticky="ew")
        ttk.Label(head, text=name, style="Head.TLabel").pack(side="left")
        self.blocks.append((box, head, []))
        self.names[box] = name
        return head

    def cell(self, key: str, name: str, span: int = 1, least: int = 0) -> Cell:
        """Nächstes Feld im letzten Block. Die Reihenfolge ist auch die der Tabulatortaste."""
        box, _, keys = self.blocks[-1]
        c = Cell(box, name, least)
        keys.append(key)
        self.cells[key] = c, span
        c.head.bind("<Configure>", lambda e: self.later(), add="+")      # andere Sprache: andere Breite
        return c

    def show(self, keys: set[str] | None):
        self.on = keys
        self._last = None
        self.layout()

    def fold(self, name: str, closed: bool):
        if closed != (name in self.closed):
            self.closed ^= {name}
            self._last = None
            self.layout()

    def shown(self) -> set[str]:
        return {k for k, (c, _) in self.cells.items() if c.winfo_manager()}

    def fitting(self, room: int) -> int:
        """So viele Spalten passen nebeneinander."""
        widest = max((c.wide() / span for k, (c, span) in self.cells.items() if self.on is None or k in self.on), default=1)
        return next((n for n in range(MOST, 1, -1) if n * widest + (n - 1) * self.gap <= room), 1)

    def layout(self) -> None:
        self._job = None
        try:
            room = self.winfo_width()
        except tk.TclError:                                  # Fenster ist schon zu
            return
        columns = self.fitting(room) if room > 1 else self.columns or MOST
        if (columns, self.on) == self._last:                 # fold() setzt _last zurück
            return
        self._last = columns, self.on
        self.columns = columns
        for box, _, keys in self.blocks:
            wanted = [k for k in keys if self.on is None or k in self.on]
            mine = [] if self.names[box] in self.closed else wanted
            for k in keys:
                if k not in mine:
                    self.cells[k][0].grid_remove()
            for n in range(MOST):
                box.columnconfigure(n, weight=int(n < columns), uniform="x" if n < columns else "")
            for k, (row, col, span) in zip(mine, place([self.cells[k][1] for k in mine], columns)):
                self.cells[k][0].grid(row=row + 1, column=col, columnspan=span, sticky="new", padx=(0, self.gap if col + span < columns else 0), pady=(3, 0))
            if wanted:
                box.pack_forget()
                box.pack(fill="x", pady=(0, self.gap))
            else:
                box.pack_forget()

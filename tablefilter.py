"""
Filter für Tabellen, wie man ihn aus Excel kennt. Einmal für alle Listen.

  ▾ an der Überschrift   öffnet Pick: jeder Wert mit Haken und Anzahl
  Bar                    Zeile über der Liste: was gerade gefiltert ist, jedes mit ✕, dazu „Alle Filter löschen“

Mehrere Haken in einer Spalte heißt „eins davon“, mehrere Spalten „alles zugleich“. Hat eine Zelle mehrere Werte (Tags), zählt jeder einzeln.
Welche Spalten sich filtern lassen, sagt die Tabelle (tables.Table.picks). Nach einem Neustart ist nichts gefiltert.
"""
from __future__ import annotations

import tkinter as tk
from collections import Counter
from tkinter import ttk

import flow
from lang import tr

EMPTY = "(leer)"
MANY = 10                                        # ab so vielen Werten gibt es ein Suchfeld
MOST = 300                                       # so viele stehen höchstens untereinander


def fits(cells, want: dict[str, set[str]], but: str = "") -> bool:
    """cells(Spalte) -> Werte der Zeile. but: diese Spalte zählt nicht mit."""
    return all(set(cells(col) or [""]) & values for col, values in want.items() if col != but)


class Pick(tk.Toplevel):
    """Haken für die Werte einer Spalte. Jeder Klick wirkt sofort."""

    def __init__(self, table, col: str):
        app = table.tree._root()
        super().__init__(table.tree)
        self.table, self.col, self.app = table, col, app
        table.open_pick = self
        s = app.scale
        self.title("Filter")
        self.transient(table.tree.winfo_toplevel())
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=table.title(col), style="Head.TLabel").pack(anchor="w", pady=(0, 6))
        self.values = table.counts(col)                      # Wert -> Anzahl, in der Reihenfolge der Anzeige
        self.var = tk.StringVar(self)
        self.entry = None
        if len(self.values) > MANY:
            line = ttk.Frame(f)
            line.pack(fill="x", pady=(0, 6))
            ttk.Label(line, text="Suche:").pack(side="left", padx=(0, 6))
            self.entry = ttk.Entry(line, textvariable=self.var)
            self.entry.pack(side="left", fill="x", expand=True)
            self.var.trace_add("write", lambda *_: self.fill())
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Alle", command=lambda: self.every(True)).pack(side="left")
        ttk.Button(low, text="Keine", command=lambda: self.every(False)).pack(side="left", padx=6)
        ttk.Button(low, text="Fertig", style="Accent.TButton", command=self.destroy).pack(side="right", padx=(24, 0))
        self.area = flow.Scroll(f, s)
        self.area.canvas.configure(height=round(min(12, len(self.values) + 1) * 26 * s), bg=app.pal["bg"])
        self.area.pack(fill="both", expand=True)
        self.boxes: dict[str, tk.BooleanVar] = {}
        self.fill()
        for key in ("<Escape>", "<Return>"):
            self.bind(key, lambda e: self.destroy())
        app.apply_theme()
        self.geometry(f"+{max(0, app.winfo_pointerx() - 40)}+{max(0, app.winfo_pointery() + 12)}")
        first = self.entry or next((w for w in self.area.body.winfo_children()), None)
        if first:
            first.focus_set()

    def fill(self):
        for w in self.area.body.winfo_children():
            w.destroy()
        words, want = self.var.get().casefold().split(), self.table.filters.get(self.col)
        self.boxes = {}
        for v, n in self.values.items():
            name = self.table.label(self.col, v)
            if len(self.boxes) < MOST and all(w in name.casefold() for w in words):
                var = self.boxes[v] = tk.BooleanVar(self, want is None or v in want)
                ttk.Checkbutton(self.area.body, text=f"{name} ({n}) ", variable=var, command=self.changed).pack(anchor="w", pady=1)      # mit Leerzeichen: ist schon übersetzt

    def every(self, on: bool):
        """Alle oder keine, bei einer Suche nur die gefundenen."""
        for var in self.boxes.values():
            var.set(on)
        self.changed()

    def changed(self):
        want = self.table.filters.get(self.col)
        now = set(self.values) if want is None else set(want)
        now = (now - set(self.boxes)) | {v for v, var in self.boxes.items() if var.get()}
        self.table.pick(self.col, None if now >= set(self.values) else now)


class Bar(ttk.Frame):
    """Was gerade gefiltert ist. Ohne Filter ist sie weg."""

    def __init__(self, table):
        super().__init__(table.tree.master, padding=(4, 4, 4, 4))
        self.table, self.line = table, None

    def show(self, visible: int):
        table = self.table
        if self.line:
            self.line.destroy()
            self.line = None
        if not table.filters:
            self.pack_forget()
            return
        self.line = flow.Flow(self, table.tree._root().scale)
        self.line.pack(fill="x")
        for col, want in table.filters.items():
            names = [table.label(col, v) for v in table.sorted_values(col, want)]
            text = ", ".join(names[:3]) + (f" (+{len(names) - 3})" if len(names) > 3 else "") if names else tr("nichts")
            self.line.add(ttk.Button(self.line, text=f"{tr(table.title(col))}: {text}  ✕", style="Small.TButton", command=lambda c=col: table.pick(c, None)))
        self.line.add(ttk.Button(self.line, text="Alle Filter löschen", style="Small.TButton", command=table.clear))
        if not visible:
            self.line.add(ttk.Label(self.line, text="Kein Eintrag passt zu diesen Filtern."))
        if not self.winfo_manager():
            self.pack(side="top", fill="x", before=table.tree.master.pack_slaves()[0])

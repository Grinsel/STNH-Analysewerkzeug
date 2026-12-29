"""
Tabulator: ins nächste Feld, mit Umschalt ins vorige, so wie man liest. Tk selbst geht danach, in welcher Reihenfolge die Felder gebaut wurden, das springt kreuz und quer.

  order    alle Felder eines Fensters, die gerade zu sehen und zu bedienen sind, von links oben nach rechts unten
  go       weiter oder zurück, am Ende wieder von vorn
  install  einmal für das ganze Werkzeug
  field    für ein mehrzeiliges Feld: Tab schreibt darin keinen Tabulator mehr. Der Editor der Testmod ruft das nicht auf
"""
from __future__ import annotations

import tkinter as tk

SLACK = 3                                        # Pixel, um die sich zwei Reihen überlappen dürfen


def _cut(items: list[tuple], a: int, b: int) -> list[list[tuple]]:
    """items: (x0, y0, x1, y1, Feld). Trennen, wo zwischen zwei Teilen eine Lücke ist. a, b: Anfang und Ende in dieser Richtung."""
    out: list[list[tuple]] = []
    end = None
    for x in sorted(items, key=lambda i: i[a]):
        if end is None or x[a] >= end - SLACK:
            out.append([])
        out[-1].append(x)
        end = x[b] if end is None else max(end, x[b])
    return out


def read(items: list[tuple]) -> list[tuple]:
    """Erst in Reihen teilen, dann jede Reihe in Spalten und so weiter."""
    if len(items) < 2:
        return items
    for a, b in ((1, 3), (0, 2)):
        parts = _cut(items, a, b)
        if len(parts) > 1:
            return [y for p in parts for y in read(p)]
    return sorted(items, key=lambda i: (i[1], i[0]))


def _boxes(w) -> list:
    kids = []
    for c in w.winfo_children():
        if not isinstance(c, (tk.Toplevel, tk.Menu)) and c.winfo_ismapped():
            x, y = c.winfo_rootx(), c.winfo_rooty()
            kids.append((x, y, x + c.winfo_width(), y + c.winfo_height(), c))
    out = []
    for *_, c in read(kids):
        out += [c] if _takes(c) else []
        out += _boxes(c)
    return out


def _takes(w) -> bool:
    try:
        return bool(w.tk.getboolean(w.tk.call("tk::FocusOK", w)))      # dieselbe Regel wie Tk: sichtbar, nicht gesperrt, für die Tastatur gedacht
    except tk.TclError:
        return False


def order(w) -> list:
    return _boxes(w.winfo_toplevel())


def go(w, step: int):
    """Ergebnis: das Feld, das jetzt dran ist."""
    rows = order(w)
    if not rows:
        return None
    if w in rows:
        goal = rows[(rows.index(w) + step) % len(rows)]
    else:                                                    # steht gerade in etwas, das selbst nicht dabei ist
        goal = rows[0 if step > 0 else -1]
    w.tk.call("tk::TabToWindow", goal)                       # markiert den Inhalt eines einzeiligen Felds, wie man es kennt
    return goal


def _move(e, step: int):
    if e.state & 0x4:                                        # Strg + Tab wechselt Reiter
        return None
    w = e.widget
    if isinstance(w, str):                                   # aufgeklappte Liste einer Auswahl
        return None
    return "break" if go(w, step) else None


def install(root: tk.Tk) -> None:
    root.bind_all("<<NextWindow>>", lambda e: _move(e, 1))
    root.bind_all("<<PrevWindow>>", lambda e: _move(e, -1))


def field(t: tk.Text) -> None:
    t.bind("<Tab>", lambda e: _move(e, -1 if e.state & 1 else 1))
    t.bind("<<PrevWindow>>", lambda e: _move(e, -1))

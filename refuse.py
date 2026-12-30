"""
Ein Klick, auf den nichts folgt, sagt warum: ein kleiner Zettel beim Mauszeiger, der von selbst wieder geht. Er nimmt niemandem die Tastatur weg.

  why   der Grund, dazu wie bisher in der Zeile unten. In einer laufenden Reihe nur dort
  tell  derselbe Zettel für etwas, das geklappt hat, mit einem Knopf für den anderen Weg
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from lang import tr

STAYS = 7000                                     # Millisekunden


class Note(tk.Toplevel):
    def __init__(self, app, text: str, colour: str = "warn", way: tuple | None = None):
        """way: (Beschriftung, Befehl) für einen Knopf unter dem Text"""
        super().__init__(app)
        self.withdraw()
        self.overrideredirect(True)
        p, self.text = app.pal, text
        self.configure(bg=p[colour])
        self.lbl = tk.Label(self, text=tr(text), bg=p["field"], fg=p["fg"], font=("Segoe UI", 10), padx=12, pady=8, justify="left", wraplength=int(420 * app.scale))
        self.lbl.pack(padx=2, pady=(2, 0 if way else 2), fill="x")
        self.btn = None
        if way:
            row = tk.Frame(self, bg=p["field"])
            row.pack(fill="x", padx=2, pady=(0, 2))
            self.btn = ttk.Button(row, text=way[0], style="Small.TButton", command=lambda: (self.destroy(), way[1]()))
            self.btn.pack(padx=12, pady=(0, 10), anchor="w")
        self.update_idletasks()
        w, h, x, y = self.winfo_reqwidth(), self.winfo_reqheight(), self.winfo_pointerx() + 12, self.winfo_pointery() + 18
        left, top = app.winfo_rootx(), app.winfo_rooty()     # im Fenster des Werkzeugs, auch auf einem zweiten Bildschirm
        x = max(left, min(x, left + app.winfo_width() - w - 8))
        y = max(top, min(y, top + app.winfo_height() - h - 8))
        self.geometry(f"+{x}+{y}")
        self.attributes("-topmost", True)
        self.deiconify()
        for x in (self, self.lbl):
            x.bind("<Button-1>", lambda e: self.destroy())
        self.after(STAYS, self.destroy)


def tell(app, text: str, label: str, command) -> None:
    why(app, text, "accent", (label, command))


def why(app, text: str, colour: str = "warn", way: tuple | None = None) -> None:
    app.var_info.set(text)
    old = getattr(app, "_refused", None)
    if old and old.winfo_exists():
        old.destroy()
    app._refused = None
    if not app.batch and app.winfo_viewable():
        app._refused = Note(app, text, colour, way)

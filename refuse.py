"""
Ein Klick, auf den nichts folgt, sagt warum: ein kleiner Zettel beim Mauszeiger, der von selbst wieder geht. Er nimmt niemandem die Tastatur weg.

  why   der Grund, dazu wie bisher in der Zeile unten. In einer laufenden Reihe nur dort
"""
from __future__ import annotations

import tkinter as tk

from lang import tr

STAYS = 7000                                     # Millisekunden


class Note(tk.Toplevel):
    def __init__(self, app, text: str):
        super().__init__(app)
        self.withdraw()
        self.overrideredirect(True)
        p, self.text = app.pal, text
        self.configure(bg=p["warn"])
        self.lbl = tk.Label(self, text=tr(text), bg=p["field"], fg=p["fg"], font=("Segoe UI", 10), padx=12, pady=8, justify="left", wraplength=int(420 * app.scale))
        self.lbl.pack(padx=2, pady=2)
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


def why(app, text: str) -> None:
    app.var_info.set(text)
    old = getattr(app, "_refused", None)
    if old and old.winfo_exists():
        old.destroy()
    app._refused = None
    if not app.batch and app.winfo_viewable():
        app._refused = Note(app, text)

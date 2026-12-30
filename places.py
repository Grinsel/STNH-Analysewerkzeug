"""
Fenster merken sich Monitor, Lage und Größe, und Texte lassen sich in ein eigenes Fenster holen, zum Beispiel auf den zweiten Monitor.

  place     gemerkte Lage, oder der Hauptmonitor, wenn der Monitor fehlt
  remember  Fenster an seinen gemerkten Platz setzen und den Platz weiter mitschreiben (cfg["windows"])
  Mirror    zeigt laufend denselben Text wie ein Feld des Werkzeugs, nur zum Lesen
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

import winhelp
import zoom


def place(geometry: str, monitors: list, size: tuple[int, int]) -> str:
    """Gemerkte Lage, wenn die Titelleiste dort noch auf einem Monitor zu sehen ist, sonst mitten auf dem Hauptmonitor."""
    m = re.fullmatch(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", geometry or "")
    w, h = (int(m.group(1)), int(m.group(2))) if m else size
    if m:
        x, y = int(m.group(3)), int(m.group(4))
        if not monitors or any(a <= x + w // 2 < c and b - 10 <= y < d - 40 for a, b, c, d, _ in monitors):
            return geometry
    if not monitors:
        return f"{w}x{h}"
    a, b, c, d, _ = monitors[0]
    w, h = min(w, c - a), min(h, d - b - 40)
    return f"{w}x{h}+{a + (c - a - w) // 2}+{b + (d - b - 40 - h) // 2}"


def remember(app, win, key: str, size: tuple[int, int] | None = None) -> bool:
    """size: Größe beim ersten Mal, None = das Fenster richtet sich nach dem Inhalt und merkt sich nur die Stelle.
    Ergebnis: Gab es schon einen gemerkten Platz?"""
    stored = app.cfg.get("windows")
    stored = stored if isinstance(stored, dict) else {}
    app.cfg["windows"] = stored
    old = stored.get(key) if isinstance(stored.get(key), dict) else {}
    geo = str(old.get("geometry", ""))
    monitors = winhelp.monitors()
    geo = zoom.grown(geo, zoom.factor(app, old.get("scale")), monitors)
    if size and monitors:
        a, b, c, d = monitors[0][:4]
        size = min(size[0], c - a), min(size[1], d - b - zoom.TITLE)
    at = place(geo, monitors, size or (1, 1)) if re.fullmatch(r"\d+x\d+\+-?\d+\+-?\d+", geo) else ""
    if at:
        win.geometry(at if size else re.sub(r"^\d+x\d+", "", at))
    elif size:
        win.geometry(f"{size[0]}x{size[1]}")
    if at and at == geo and old.get("zoomed"):                   # nur, wenn der Monitor noch da ist
        win.after(50, lambda: win.winfo_exists() and win.state("zoomed"))
    seen: list = [None]

    def settled():
        if win.winfo_exists():
            seen[0] = (win.geometry(), win.state())

    def moved(e):
        """Erst eine Änderung von Hand zählt. Wer nur ersatzweise auf dem Hauptmonitor steht, behält seinen gemerkten Platz."""
        if e.widget is win and seen[0] and (now := (win.geometry(), win.state())) != seen[0] and now[1] in ("normal", "zoomed"):
            seen[0] = now
            stored[key] = {"geometry": now[0], "zoomed": now[1] == "zoomed", "scale": round(app.scale, 3)}

    def gone(e):
        if e.widget is win and win is not app:
            app.save_cfg()
    win.after(700, settled)
    win.bind("<Configure>", moved, add="+")
    win.bind("<Destroy>", gone, add="+")
    return bool(at)


class Mirror(tk.Toplevel):
    """Nicht an das Hauptfenster gebunden: Es bleibt stehen, wenn das Werkzeug verkleinert ist."""
    EVERY = 400

    def __init__(self, app, source: tk.Text, key: str, title: str):
        super().__init__(app)
        self.app, self.source, self.text = app, source, None
        self.title(title)
        s = app.scale
        self.minsize(int(320 * s), int(200 * s))
        f = ttk.Frame(self, padding=8)
        f.pack(fill="both", expand=True)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.txt = app._textbox(f)
        self.txt.configure(font=source.cget("font"), state="disabled")
        self.txt.master.pack(fill="both", expand=True)
        remember(app, self, key, (int(760 * s), int(700 * s)))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.follow()

    def follow(self):
        if not self.winfo_exists():
            return
        new, old = self.source.get("1.0", "end-1c"), self.text
        if new != old:
            t, top, low = self.txt, *self.txt.yview()
            t.configure(state="normal")
            if old and new.startswith(old):                       # eine KI schreibt gerade weiter: Was gelesen wird, bleibt stehen
                t.insert("end", new[len(old):])
                if low >= 0.999:
                    t.see("end")
            else:
                t.delete("1.0", "end")
                t.insert("1.0", new)
                t.yview_moveto(top if old and len(new) == len(old) else 0)
            t.configure(state="disabled")
            self.text = new
        self.after(self.EVERY, self.follow)


def mirror(app, source: tk.Text, key: str, title: str) -> Mirror:
    """Eigenes Fenster öffnen oder das offene nach vorn holen."""
    win = app.mirrors.get(key)
    if win and win.winfo_exists():
        if win.state() == "iconic":
            win.deiconify()
        win.lift()
        return win
    win = app.mirrors[key] = Mirror(app, source, key, title)
    return win

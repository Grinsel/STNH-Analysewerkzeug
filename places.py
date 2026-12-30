"""
Fenster merken sich Monitor, Lage und Größe, und Texte lassen sich in ein eigenes Fenster holen, zum Beispiel auf den zweiten Monitor.

  place     gemerkte Lage, oder der Hauptmonitor, wenn der Monitor fehlt
  back      dasselbe samt „war maximiert“: Dann zählt nur der Monitor, und es wird wieder maximiert
  fit       kein Fenster bleibt größer als sein Monitor
  remember  Fenster an seinen gemerkten Platz setzen und den Platz weiter mitschreiben (cfg["windows"])
  Mirror    zeigt laufend denselben Text wie ein Feld des Werkzeugs, nur zum Lesen
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

import winhelp
import zoom


SHAPE = re.compile(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)")


def bar(app) -> int:
    """So hoch ist die Titelleiste ungefähr. Die Größe eines Fensters zählt in Tk ohne sie."""
    return round(zoom.TITLE * max(1.0, app.natural))


def inside(w: int, h: int, x: int, y: int, monitor, title: int) -> str:
    """Höchstens so groß wie der Monitor. Passt das Fenster, bleibt es genau, wo es war."""
    a, b, c, d = monitor[:4]
    if w > c - a:
        w, x = c - a, a
    if h > d - b - title:
        h, y = d - b - title, b
    return f"{w}x{h}+{x}+{y}"


def middle(w: int, h: int, monitor, title: int) -> str:
    a, b, c, d = monitor[:4]
    w, h = min(w, c - a), min(h, d - b - title)
    return f"{w}x{h}+{a + (c - a - w) // 2}+{b + (d - b - title - h) // 2}"


def place(geometry: str, monitors: list, size: tuple[int, int], title: int = 40) -> str:
    """Gemerkte Lage, wenn die Titelleiste dort noch auf einem Monitor zu sehen ist, sonst mitten auf dem Hauptmonitor. Nie größer als der Monitor."""
    m = SHAPE.fullmatch(geometry or "")
    w, h = (int(m[1]), int(m[2])) if m else size
    if not monitors:
        return geometry if m else f"{w}x{h}"
    if m:
        x, y = int(m[3]), int(m[4])
        if at := next((k for k in monitors if k[0] <= x + w // 2 < k[2] and k[1] - 10 <= y < k[3] - 40), None):
            return inside(w, h, x, y, at, title)
    return middle(w, h, monitors[0], title)


def home(geometry: str, monitors: list, named=None) -> tuple | None:
    """Monitor eines maximierten Fensters: der gemerkte, sonst der mit der Mitte des Fensters, sonst der Hauptmonitor. Der Rand oben zählt nicht, er liegt bei
    einem maximierten Fenster außerhalb."""
    if not monitors:
        return None
    if isinstance(named, (list, tuple)) and (got := next((k for k in monitors if list(k[:4]) == list(named)), None)):
        return got
    m = SHAPE.fullmatch(geometry or "")
    x, y = (int(m[3]) + int(m[1]) // 2, int(m[4]) + int(m[2]) // 2) if m else (None, None)
    return next((k for k in monitors if m and k[0] <= x < k[2] and k[1] <= y < k[3]), monitors[0])


def back(app, kept: dict, monitors: list, size: tuple[int, int] | None) -> tuple[str, bool]:
    """kept: gemerkt als geometry, zoomed, scale, monitor. Ergebnis: Lage beim Öffnen (leer = nichts Brauchbares gemerkt), und ob das Fenster danach maximiert wird."""
    geo = str(kept.get("geometry", ""))
    if not (m := SHAPE.fullmatch(geo)):
        return "", False
    if kept.get("zoomed"):                                   # erst normal auf den richtigen Monitor, dann maximieren. So groß ist es auch, wenn man es verkleinert
        at = home(geo, monitors, kept.get("monitor"))
        return middle(*(size or (int(m[1]), int(m[2]))), at, bar(app)) if at else geo, True
    return place(zoom.grown(geo, zoom.factor(app, kept.get("scale")), monitors), monitors, size or (1, 1), max(40, bar(app))), False


def fit(app, win) -> None:
    """Nach dem Öffnen: Ein Fenster, das größer als sein Monitor geraten ist, wird kleiner, auch wenn seine Mindestgröße dagegen spricht."""
    if not win.winfo_exists() or not win.winfo_ismapped() or win.state() != "normal":
        return
    monitors = winhelp.monitors()
    at = home(win.geometry(), monitors)
    if not at:
        return
    wide, high = at[2] - at[0], at[3] - at[1] - bar(app)
    w, h = win.winfo_width(), win.winfo_height()
    if w <= wide and h <= high:
        return
    least = win.minsize()
    win.minsize(min(least[0], wide), min(least[1], high))
    win.geometry(inside(w, h, win.winfo_x(), win.winfo_y(), at, bar(app)))


def remember(app, win, key: str, size: tuple[int, int] | None = None, first: bool = True) -> bool:
    """size: Größe beim ersten Mal, None = das Fenster richtet sich nach dem Inhalt und merkt sich nur die Stelle. first: False = beim ersten Mal nichts vorgeben.
    Ergebnis: Gab es schon einen gemerkten Platz?"""
    stored = app.cfg.get("windows")
    stored = stored if isinstance(stored, dict) else {}
    app.cfg["windows"] = stored
    old = stored.get(key) if isinstance(stored.get(key), dict) else {}
    monitors = winhelp.monitors()
    if size and monitors:
        a, b, c, d = monitors[0][:4]
        size = min(size[0], c - a), min(size[1], d - b - bar(app))
    at, zoomed = back(app, old, monitors, size)
    if at:
        win.geometry(at if size else re.sub(r"^\d+x\d+", "", at))
    elif size and first:
        win.geometry(f"{size[0]}x{size[1]}")
    if zoomed:
        win.after(50, lambda: win.winfo_exists() and win.state("zoomed"))
    if at or size and first:
        win.after(120, lambda: fit(app, win))
    seen: list = [None]

    def settled():
        if win.winfo_exists():
            seen[0] = (win.geometry(), win.state())

    def moved(e):
        """Erst eine Änderung von Hand zählt. Wer nur ersatzweise auf dem Hauptmonitor steht, behält seinen gemerkten Platz."""
        if e.widget is win and seen[0] and (now := (win.geometry(), win.state())) != seen[0] and now[1] in ("normal", "zoomed"):
            seen[0] = now
            stored[key] = {"geometry": now[0], "zoomed": now[1] == "zoomed", "scale": round(app.scale, 3)}
            if now[1] == "zoomed" and (there := winhelp.monitor_of(win)):
                stored[key]["monitor"] = list(there[:4])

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

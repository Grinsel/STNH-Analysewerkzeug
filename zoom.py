"""
Größe der Oberfläche, zusätzlich zur Vergrößerung von Windows (cfg["zoom"], in Prozent). Sie gilt ab dem nächsten Start.

  start     stellt sie ein, bevor das erste Fenster entsteht. Schrift, Abstände und Tabellen richten sich danach
  most      was höchstens auf den Bildschirm passt: Ein zu großes Fenster ließe sich nicht mehr bedienen, auch die Einstellung nicht mehr ändern
  clamp     kein Fenster größer als der Bildschirm
  grown     gemerkte Fenstergröße für eine andere Vergrößerung
  again     startet das Werkzeug neu, wenn es zu ist
"""
from __future__ import annotations

import re
import subprocess
import sys
import tkinter as tk
from pathlib import Path

import winhelp

LEVELS = (80, 90, 100, 110, 125, 150)
NEED = (1000, 672)                               # so viel braucht das Fenster „Einstellungen“ höchstens, bei Vergrößerung 1
TITLE = 32                                       # Titelleiste von Windows
SCRIPT = Path(__file__).resolve().parent / "STNH Loc Scanner.pyw"

_natural: list[float] = []                       # Wert von Tk ohne eigene Vergrößerung. Er gilt für den ganzen Programmlauf, nicht je Fenster


def area(win: tk.Misc) -> tuple[int, int, int, int]:
    """Hauptmonitor ohne Taskleiste: links, oben, rechts, unten"""
    got = winhelp.monitors()
    return got[0][:4] if got else (0, 0, win.winfo_screenwidth(), win.winfo_screenheight() - 40)


def most(room: tuple[int, int], natural: float) -> int:
    """Größte Stufe, bei der noch alles auf den Bildschirm passt. 100 % geht immer, das ist die Größe von Windows."""
    fits = [n for n in LEVELS if NEED[0] * natural * n / 100 <= room[0] and NEED[1] * natural * n / 100 + TITLE * natural <= room[1]]
    return max([100, *fits])


def start(app) -> float:
    """Ergebnis: app.scale. Setzt auch app.natural (nur Windows) und app.zoom (wirklich benutzt, in Prozent)."""
    if not _natural:
        _natural.append(float(app.tk.call("tk", "scaling")))
    app.tk.call("tk", "scaling", _natural[0])
    app.natural = app.winfo_fpixels("1i") / 96
    a, b, c, d = area(app)
    wish = app.cfg.get("zoom")
    app.zoom = min(wish if wish in LEVELS else 100, most((c - a, d - b), app.natural))
    if app.zoom != 100:
        hold(app)
    return app.winfo_fpixels("1i") / 96


def hold(app) -> None:
    """Steckt man einen Monitor um, stellt Tk den Wert von Windows wieder her. Neue Schriften wären dann anders groß als der Rest."""
    want = _natural[0] * app.zoom / 100
    if abs(float(app.tk.call("tk", "scaling")) - want) > .01:
        app.tk.call("tk", "scaling", want)
    app.after(3000, lambda: hold(app))


def clamp(app, win) -> None:
    """Nur mit eigener Vergrößerung, sonst bleibt alles, wie es war."""
    if app.zoom <= 100 or not win.winfo_exists():
        return
    a, b, c, d = area(app)
    wide, high = c - a, d - b - round(TITLE * app.natural)
    least = win.minsize()
    if least[0] > wide or least[1] > high:
        win.minsize(min(least[0], wide), min(least[1], high))
    if win.state() == "normal" and (win.winfo_width() > wide or win.winfo_height() > high):
        win.geometry(f"{min(win.winfo_width(), wide)}x{min(win.winfo_height(), high)}+{a}+{b}")


def grown(geometry: str, factor: float, monitors: list) -> str:
    """Gemerkte Lage und Größe, mit factor malgenommen. Das Fenster bleibt dabei ganz auf seinem Monitor."""
    m = re.fullmatch(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", geometry or "")
    if not m or abs(factor - 1) < .01:
        return geometry
    w, h, x, y = map(int, m.groups())
    at = next((k for k in monitors if k[0] <= x + w // 2 < k[2] and k[1] - 10 <= y < k[3]), None)
    w, h = round(w * factor), round(h * factor)
    if at:
        a, b, c, d = at[:4]
        w, h = min(w, c - a), min(h, d - b - TITLE)
        x, y = max(a, min(x, c - w)), max(b, min(y, d - h - TITLE))
    return f"{w}x{h}+{x}+{y}"


def factor(app, old) -> float:
    """old: Vergrößerung, bei der die Größe gemerkt wurde. Früher stand sie nicht dabei, da galt nur die von Windows."""
    return app.scale / (old if isinstance(old, (int, float)) and .3 < old < 10 else app.natural)


def again() -> None:
    """Dasselbe Programm mit derselben Datei, ohne Angaben von außen."""
    subprocess.Popen([sys.executable, str(SCRIPT)], cwd=str(SCRIPT.parent))

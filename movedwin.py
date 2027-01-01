"""
Der Umzug zu Version 2: Beim ersten Start danach zeigt ein Fenster, wo das Frühere jetzt ist. Vorher wird einmal gesichert.

  OLD      früher -> jetzt. Der Schlüssel ist ein Ort der Suche (finder.spots), ein Klick führt dorthin
  due      steht der Umzug noch aus? Wer neu anfängt, kennt den alten Platz nicht
  keep     Fälle, Vorschläge, Testpläne und Einstellungen in einen Ordner _sicherung_…, wie vor einer neuen Version (newversion.put). Es wird nur gelesen und kopiert
  started  nach dem Start: das Fenster, höchstens einmal. Später geht es über die Suche auf
"""
from __future__ import annotations

import shutil
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import areas
import caseview
import finder
import flow
import newversion
import places
from lang import tr

TOLD = "moved_told"                              # Einstellung: Das Fenster war schon da
WHAT = ("faelle", "vorschlaege", "testplaene", "testplan*.json", "einstellungen.json")
OLD = (                                          # früher, Ort der Suche, was dazu zu sagen ist
    ("🔎 Fehlersuche", "bug", ""),
    ("📝 Bugreport", "rep", ""),
    ("📋 Meldungen", "cases", ""),
    ("📄 Log-Fehler", "log", ""),
    ("🌐 Lokalisierung", "loc", ""),
    ("🧩 Events & Flags", "audit", ""),
    ("🧪 Testmod", "test", ""),
    ("👁 Texte & Vorschau", "text", ""),
    ("🔄 Mod-Versionen", "news", ""),
    ("🔬 MIDAS", "midas", "Auch als Karte auf „Start“."),
    ("✅ Testplan", "plan", "Auch als Karte auf „Start“."),
    ("🎮 Partien", "plays", ""),
    ("🪐 Stellaris-Fassungen", "vanilla", ""),
    ("📊 Benchmarks", "bench", "Das Modell wählst du bei „Analysieren“."),
)

NEW = {"bug": caseview.WRITE, "rep": caseview.REPORT}      # im Fall heißen die Seiten wie die Schritte


def due(cfg: dict) -> bool:
    return not cfg.get(TOLD) and not cfg.get("choose_level")


def keep(folder: Path, cfg: dict) -> Path | None:
    """Vor dem ersten Start mit der neuen Oberfläche. Wohin gesichert wurde, None = nicht nötig oder nicht gelungen."""
    folder = Path(folder)
    if not due(cfg) or not (folder / "einstellungen.json").is_file():
        return None
    to = folder / f"{newversion.KEPT}_{time.strftime('%Y-%m-%d_%H%M%S')}"
    try:
        to.mkdir()
    except OSError:
        return None
    try:
        for f in (f for n in WHAT for f in folder.glob(n)):
            shutil.copytree(f, to / f.name) if f.is_dir() else shutil.copy2(f, to / f.name)
    except (OSError, shutil.Error):
        shutil.rmtree(to, ignore_errors=True)                # eine halbe Sicherung sähe aus wie eine ganze
        return None
    return to


def started(app, kept: Path | None) -> bool:
    """Ergebnis: Ist das Fenster jetzt offen?"""
    if not due(app.cfg):
        return False
    app.set_option(TOLD, True)
    if app.mode == "anfaenger":                              # dort gab es die Reiter nie
        return False
    Window(app, kept)
    return True


class Window(tk.Toplevel):
    def __init__(self, app, kept: Path | None = None):
        super().__init__(app)
        self.app = app
        s = app.scale
        self.title("Was ist jetzt wo?")
        places.remember(app, self, "moved", (int(760 * s), int(640 * s)))
        self.minsize(int(520 * s), int(360 * s))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="Was früher dort war, ist jetzt hier", style="Head.TLabel").pack(anchor="w")
        app._wrapped(ttk.Label(f, text="Aus neun Reitern sind sechs Bereiche geworden. Es fehlt nichts. Ein Klick führt hin, und die Suche oben im Fenster findet alles auch unter dem alten Namen.")).pack(fill="x", pady=(4, 10))
        row = ttk.Frame(f)
        row.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(row, text="Verstanden", style="Accent.TButton", command=self.destroy).pack(side="right")
        said = "Deine Fälle, Testpläne und Einstellungen sind unverändert."
        if kept:
            said += f" Eine Sicherung liegt in „{kept.name}“."
        app._wrapped(ttk.Label(f, text=said, style="Muted.TLabel")).pack(side="bottom", fill="x", pady=(10, 0))
        box = flow.Scroll(f, s)
        box.pack(fill="both", expand=True)
        body = box.body
        body.columnconfigure(2, weight=1)
        ttk.Label(body, text="Früher", style="Muted.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(body, text="Jetzt", style="Muted.TLabel").grid(row=0, column=1, sticky="w", padx=14)
        there = {x.key: x for x in finder.spots(app)}
        self.btns = {}
        for n, (old, key, more) in enumerate(OLD, 1):
            x = there[key]
            if x.expert and not app.expert:                  # die gibt es in dieser Stufe nicht, damals wie heute
                continue
            ttk.Label(body, text=old).grid(row=n, column=0, sticky="w", pady=3)
            b = self.btns[key] = ttk.Button(body, text=self.where(x), command=lambda k=key: self.go(k))
            b.grid(row=n, column=1, sticky="ew", padx=14, pady=3)
            ttk.Label(body, text=more, style="Muted.TLabel").grid(row=n, column=2, sticky="w")
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()

    def where(self, x: finder.Spot) -> str:
        """„Bereich › Seite“, wie es heute dort steht."""
        a = areas.of(x.key)
        place = tr(self.app.areas.german(a.key)).partition(" ")[2] if a else tr(x.where)      # bei Entwicklern heißt „Meldungen“ anders
        name = tr(caseview.STEPS[NEW[x.key]]) if x.key in NEW else tr(x.name).partition(" ")[2]
        return " › ".join(dict.fromkeys((place, name)))

    def go(self, key: str) -> None:
        self.destroy()
        finder.go(self.app, key)

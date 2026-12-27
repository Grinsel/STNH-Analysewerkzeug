"""
Tags wie im Bug-Forum auf Discord.

  names     Liste aus den Einstellungen, sonst DEFAULT. Die Schreibweise ist genau die im Forum
  suggest   Vorschlag aus dem, was schon im Fall steht, ohne KI
  Picker    kleines Fenster zum Ankreuzen, für den Bugreport und für mehrere markierte Fälle

Namen von Tags werden nie übersetzt. Ein Vorschlag steht erst im Fall, wenn der Tester ihn ändert, mit „Fertig“ übernimmt oder den Beitrag einträgt.
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

from lang import tr

DEFAULT = ("Bug", "Crash", "Localization (Text)", "UI (Interface)", "Event", "Economy", "Generation (Map)", "3D (Models)", "2D (Icons)", "To be Categorized")
OPEN = "Open"                                    # gibt im Forum an, dass der Beitrag neu ist
MOST = 5                                         # so viele Tags erlaubt Discord je Beitrag, „Open“ zählt mit
ECONOMY = re.compile(r"common/(?:pop_|economic_|strategic_resources|districts|zones|buildings|production_|trade_|deposits|colony_types|megastructures|market)", re.I)
MAP = re.compile(r"^map/|common/(?:solar_system_initializers|planet_classes|star_classes|galacti|asteroid_belts|random_names/.*(?:star|planet))|_initializers", re.I)


def names(cfg: dict) -> list[str]:
    got = cfg.get("tags")
    got = [str(x).strip() for x in got if str(x).strip()] if isinstance(got, list) else []
    return list(dict.fromkeys(got)) or list(DEFAULT)


def parse(text: str) -> list[str]:
    """Eingabe in den Einstellungen, mit Komma getrennt. Leer = wieder die Standardliste."""
    return list(dict.fromkeys(x for x in (" ".join(p.split()) for p in text.split(",")) if x and x != OPEN))


PATH = re.compile(r"(?<!\w)(?:common|events|gfx|interface|localisation|map)/[\w./\-]+", re.I)


def paths(text: str) -> list[str]:
    """Dateien der Mod, die in einem Text genannt sind."""
    return [p.rstrip(".-") for p in PATH.findall(text.replace("\\", "/"))]


def topics(kind: str = "", files=(), event: str = "") -> list[str]:
    """Themen, wie sie in DEFAULT heißen."""
    files = [f.replace("\\", "/") for f in files if f]
    has = lambda rx: any(re.search(rx, f, re.I) for f in files)
    want = []
    if kind == "crash":
        want.append("Crash")
    if kind == "text" or has(r"^localisation/"):
        want.append("Localization (Text)")
    if event or kind == "event" or has(r"^events/"):
        want.append("Event")
    if has(r"^interface/|\.gui$"):
        want.append("UI (Interface)")
    if any(ECONOMY.search(f) for f in files):
        want.append("Economy")
    if any(MAP.search(f) for f in files):
        want.append("Generation (Map)")
    if has(r"\.(?:mesh|anim|asset)$|^gfx/models/"):
        want.append("3D (Models)")
    if has(r"\.dds$|\.gfx$|^gfx/interface/"):
        want.append("2D (Icons)")
    return want


def suggest(known: list[str], kind: str = "", files=(), event: str = "", what: str = "", cause: str = "") -> list[str]:
    """known: Liste aus den Einstellungen. Hat das Team einen Tag umbenannt, zählt das erste Wort. files: Treffer der Fehlersuche.
    what: „Was / Wo“, zählt wie ein Treffer. cause: nennt manchmal auch Dateien am Rand, füllt deshalb nur auf, was noch Platz hat."""
    want = topics(kind, [*files, *paths(what)], event)
    want += [t for t in topics(files=paths(cause)) if t not in want]
    first = lambda s: re.split(r"[\s(/&]", s.casefold())[0]
    out = []
    for w in ["Bug", *want]:                                 # kein Thema erkannt: nur „Bug“. „To be Categorized“ wählt man bei Bedarf von Hand
        real = next((k for k in known if k.casefold() == w.casefold()), None) or next((k for k in known if first(k) == first(w)), None)
        if real and real not in out:
            out.append(real)
    return out[:MOST - 1]


def of_case(known: list[str], d: dict) -> list[str]:
    """Vorschlag zu einem gespeicherten Fall, aus denselben Angaben wie beim offenen."""
    rep = d.get("bugreport") if isinstance(d.get("bugreport"), dict) else {}
    fields, texts = rep.get("vars") or {}, rep.get("txt") or {}
    files = [str(h.get("file", "")) for h in d.get("hits") or [] if h.get("art") in ("Event", "Objekt")][:12]
    return suggest(known, str(rep.get("kind") or ""), files, str(fields.get("recent_event") or "").strip(), str(fields.get("what_where") or "").strip(), str(texts.get("cause") or ""))


def warning(chosen: list[str]) -> str:
    n = len(chosen) + 1
    return "" if n <= MOST else f"Discord erlaubt höchstens {MOST} Tags je Beitrag, „{OPEN}“ zählt mit. Bitte {n - MOST} weniger."


class Picker(tk.Toplevel):
    def __init__(self, app, chosen: list[str], some: list[str], changed, head: str, proposal: list[str] | None = None, each=None, done=None):
        """chosen: angekreuzt. some: nur bei einem Teil der Fälle gesetzt. changed(Tag, an) nach jedem Klick, Rückgabe: jetzt angekreuzte Tags.
        proposal: Vorschlag des Werkzeugs, None = es gibt keinen. each(): bei mehreren Fällen, gibt jedem seinen eigenen.
        done(): „Fertig“, übernimmt auch einen Vorschlag, an dem nichts geändert wurde. Esc und das X schließen nur."""
        super().__init__(app)
        self.app, self.changed, self.vars, self.done = app, changed, {}, done
        self.title("Tags")
        self.transient(app)
        self.resizable(False, False)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=head, style="Head.TLabel", wraplength=int(420 * app.scale)).pack(anchor="w", pady=(0, 6))
        # Ein Tag, den es in der Liste nicht mehr gibt, bleibt sichtbar, sonst ließe er sich nicht abwählen
        for name in dict.fromkeys([*names(app.cfg), *chosen, *some]):
            v = tk.BooleanVar(self, name in chosen)
            b = ttk.Checkbutton(f, text=name + " ", variable=v, command=lambda n=name, v=v: self.toggle(n, v.get()))      # mit Leerzeichen: Tags werden nicht übersetzt
            b.pack(anchor="w", pady=1)
            if name in some:
                b.state(["alternate"])
            self.vars[name] = v
        self.lbl = ttk.Label(f, wraplength=int(420 * app.scale), justify="left")
        self.lbl.pack(anchor="w", pady=(8, 0))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(10, 0))
        ttk.Button(row, text="Fertig", style="Accent.TButton", command=self.finish).pack(side="right")
        if proposal is not None:
            ttk.Button(row, text="Vorschlag nehmen", command=lambda: self.show(self.changed(None, proposal))).pack(side="left")
        elif each is not None:
            ttk.Button(row, text="Vorschlag nehmen", command=lambda: (each(), self.destroy())).pack(side="left")
            ttk.Label(f, text="„Vorschlag nehmen“ gibt jedem Fall ohne Tags seinen eigenen Vorschlag. Vorhandene Tags bleiben.", style="Muted.TLabel", wraplength=int(420 * app.scale), justify="left").pack(anchor="w", pady=(8, 0))
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Return>", lambda e: self.finish())
        app.apply_theme()
        self.geometry(f"+{app.winfo_pointerx() - 40}+{max(0, app.winfo_pointery() - 60)}")
        self.show(chosen)

    def finish(self):
        if self.done:
            self.done()
        self.destroy()

    def toggle(self, name: str, on: bool):
        self.show(self.changed(name, on))

    def show(self, chosen: list[str]):
        for name, v in self.vars.items():
            if v.get() != (name in chosen):
                v.set(name in chosen)
        self.lbl.configure(text=warning(chosen), foreground=self.app.pal["warn"])


def with_open(chosen: list[str]) -> str:
    """Für den letzten Schritt vor dem Forum: genau das, was man anklickt."""
    return ", ".join(f"„{t}“" for t in [OPEN, *chosen])


def label(chosen: list[str], own: bool) -> str:
    return (", ".join(chosen) or "–") + ("" if own or not chosen else f"  ({tr('Vorschlag')})")

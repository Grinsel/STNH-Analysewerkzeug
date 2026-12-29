"""
Was nicht eingerichtet ist, ist ausgegraut, und ein Klick darauf sagt, was fehlt.

  lacks    was fehlt für diese KI? Name des Schritts in „Experte einrichten“, leer = nichts
  Button   Knopf, der eine KI braucht. Er sperrt sich selbst, solange sie fehlt, und wird von allein wieder benutzbar
  answer   kleines Fenster: Das fehlt, und hier geht es zum passenden Schritt

Solange noch gesucht wird, ist nichts grau. Gefragt wird hier keine KI, es zählt nur, was die Suche beim Start, nach ↻ oder in „Experte einrichten“ gefunden hat.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import ais
import cloud
from tips import Tip

PICTURE = "picture"                              # Bild lesen: das Bildmodell oder Claude
SAYS = {
    "ollama": ("Ollama ist nicht eingerichtet.", "Ollama ist das Programm, mit dem eine KI auf deinem PC läuft. Entweder fehlt es, oder es ist gerade nicht gestartet."),
    "model": ("Es ist kein lokales Modell da.", "Ollama läuft, aber es hat noch kein Modell. Das Modell ist die eigentliche KI."),
    "picture": ("Das Bildmodell fehlt.", "Es liest den Text aus deinen Bildern vor. Mit Claude Code ginge es auch, das fehlt ebenfalls."),
    "claude": ("Claude Code ist nicht eingerichtet.", "Claude Code ist ein Programm von Anthropic und braucht ein bezahltes Konto."),
    "gemini": ("Für Gemini fehlt der Schlüssel.", "Den Schlüssel trägst du unter ⚙ Einstellungen, „KI“ ein."),
}


def lacks(app, engine: str) -> str:
    """Schritt aus setupwin.STEPS, leer = bereit oder noch nicht nachgesehen."""
    if ais.online(engine):
        return "" if cloud.ready(engine) else engine
    if not app.engines_known:
        return ""
    models, claude = app._engines
    local = "" if models else "model" if app.ollama_runs else "ollama"
    if engine == PICTURE:
        return "" if claude or app.has_vision() else "ollama" if local == "ollama" else PICTURE
    return ("" if claude else engine) if engine == ais.CLAUDE else local


class Button(ttk.Button):
    """needs: „ollama“, „claude“, „picture“ oder der Name eines Anbieters. why(): sonstiger Grund, warum er gerade gesperrt ist, leer = keiner"""

    def __init__(self, parent, app, needs: str, **kw):
        self.app, self.needs, self.want = app, needs, str(kw.pop("state", "normal"))
        self.why = lambda: ""
        super().__init__(parent, **kw)
        self._tip = Tip(self, "")
        app.ai_parts.append(self)
        self.bind("<Destroy>", lambda e: e.widget is self and self in app.ai_parts and app.ai_parts.remove(self), add="+")
        self.bind("<Button-1>", self._clicked, add="+")
        self.show()

    def configure(self, cnf=None, **kw):
        """state ist nur der Wunsch: Fehlt die KI, bleibt der Knopf gesperrt."""
        if "state" in kw:
            self.want = str(kw["state"])
            kw["state"] = self._state()
        return super().configure(cnf, **kw)

    config = configure

    def _state(self) -> str:
        return "disabled" if self.lacking else self.want

    @property
    def lacking(self) -> str:
        return lacks(self.app, self.needs)

    def show(self) -> None:
        super().configure(state=self._state())

    def told(self) -> str:
        """Hinweis beim Darüberfahren, solange etwas fehlt."""
        return SAYS[key][0] if (key := self.lacking) else self.why()

    def _clicked(self, _=None):
        if not self.instate(["disabled"]):
            return None
        if key := self.lacking:
            self.after_idle(lambda: answer(self.app, key, self.winfo_toplevel()))
        elif not self.app._busy and (why := self.why()):
            self.after_idle(lambda: self.app.notice("Dieser Knopf geht gerade nicht", why))
        return None


class Answer(tk.Toplevel):
    def __init__(self, app, key: str, over: tk.Misc):
        super().__init__(over)
        self.key = key
        self.title("Noch nicht eingerichtet")
        self.resizable(False, False)
        self.transient(over)
        f = ttk.Frame(self, padding=18)
        f.pack(fill="both", expand=True)
        wrap = int(420 * app.scale)
        head, more = SAYS[key]
        ttk.Label(f, text=head, style="Head.TLabel", wraplength=wrap, justify="left").pack(anchor="w")
        ttk.Label(f, text=more, wraplength=wrap, justify="left").pack(anchor="w", pady=(6, 14))
        row = ttk.Frame(f)
        row.pack(fill="x")
        self.btn = ttk.Button(row, text="🧭 Schritt für Schritt einrichten", style="Accent.TButton", command=self.go)
        self.btn.pack(side="left")
        ttk.Button(row, text="Schließen", command=self.destroy).pack(side="right", padx=(12, 0))
        self.app = app
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Return>", lambda e: self.go())
        app.apply_theme()
        self.geometry(f"+{over.winfo_rootx() + int(80 * app.scale)}+{over.winfo_rooty() + int(120 * app.scale)}")
        self.btn.focus_set()

    def go(self):
        import setupwin
        self.destroy()
        setupwin.show(self.app, self.key)


def answer(app, key: str, over: tk.Misc | None = None) -> Answer | None:
    """Nur eines zugleich. Führt eine Reihe von Entwürfen, sitzt niemand davor."""
    if app.batch or key not in SAYS:
        return None
    if (old := getattr(app, "_missing", None)) and old.winfo_exists():
        old.destroy()
    app._missing = Answer(app, key, over or app)
    return app._missing

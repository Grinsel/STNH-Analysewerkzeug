"""
Was nicht eingerichtet ist, ist ausgegraut, und ein Klick darauf sagt, was fehlt.

  lacks    was fehlt für diese KI? Name des Schritts in „Experte einrichten“, leer = nichts
  Button   Knopf, der eine KI braucht. Er sperrt sich selbst, solange sie fehlt, und wird von allein wieder benutzbar
  Pair     zwei Knöpfe für dieselbe Aufgabe, lokal und Claude. Hat der Tester eine Reihenfolge festgelegt, steht dort seine Hauptkraft und daneben ein Menü mit den übrigen
  More     Menü „Andere KI“ neben einem einzelnen Knopf: alle übrigen, die eingeschaltet sind. Fehlt noch etwas, steht es grau dabei
  answer   kleines Fenster: Das fehlt, und hier geht es zum passenden Schritt

Welche KI hinter einem Knopf steckt, sagt ais.pick. Benutzt der Tester diese KI nicht, ist der Knopf nicht grau, sondern weg (gate, siehe level.Shelf).

Solange noch gesucht wird, ist nichts grau. Gefragt wird hier keine KI, es zählt nur, was die Suche beim Start, nach ↻ oder in „Experte einrichten“ gefunden hat.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import ais
import cloud
from lang import tr
from tips import Tip

PICTURE = "picture"                              # Bild lesen: das Bildmodell oder Claude
SAYS = {
    "ollama": ("Ollama ist nicht eingerichtet.", "Ollama ist das Programm, mit dem eine KI auf deinem PC läuft. Entweder fehlt es, oder es ist gerade nicht gestartet."),
    "model": ("Es ist kein lokales Modell da.", "Ollama läuft, aber es hat noch kein Modell. Das Modell ist die eigentliche KI."),
    "picture": ("Das Bildmodell fehlt.", "Es liest den Text aus deinen Bildern vor. Mit Claude Code ginge es auch, das fehlt ebenfalls."),
    "claude": ("Claude Code ist nicht eingerichtet.", "Claude Code ist ein Programm von Anthropic und braucht ein bezahltes Konto."),
    "chatgpt_missing": ("Codex ist nicht eingerichtet.", "Codex ist das Programm von OpenAI, mit dem das Werkzeug ChatGPT fragt. Es braucht ein bezahltes ChatGPT-Konto. Ohne geht weiter „Prompt kopieren“ und „KI-Antwort einfügen“."),
    "chatgpt_signed_out": ("Codex ist nicht angemeldet.", "Öffne die Eingabeaufforderung, gib „codex login“ ein und melde dich im Browser an. Danach hier auf ↻ klicken. Das Werkzeug sieht dein Passwort nie."),
    "chatgpt_unsafe": ("Codex lässt sich auf diesem PC nicht sicher eingrenzen.", "Das Werkzeug fragt ChatGPT nur, wenn Windows dafür sorgt, dass es nur Mod, Spiel und Fallordner lesen kann. Dafür braucht es Windows 11 mit Version 24H2 oder neuer und ein aktuelles Codex. „Prompt kopieren“ und „KI-Antwort einfügen“ gehen weiter."),
    "gemini": ("Für Gemini fehlt der Schlüssel.", "Den Schlüssel trägst du unter ⚙ Einstellungen, „KI“ ein."),
}


def lacks(app, engine: str) -> str:
    """Schritt aus setupwin.STEPS, leer = bereit oder noch nicht nachgesehen."""
    if ais.online(engine):
        return "" if cloud.ready(engine) else engine
    if not app.engines_known:
        return ""
    if engine == ais.CHATGPT:
        return f"chatgpt_{app.codex_state}" if app.codex_state else ""
    models, claude = app._engines
    local = "" if models else "model" if app.ollama_runs else "ollama"
    if engine == PICTURE:
        return "" if claude and ais.used(app, ais.CLAUDE) or app.has_vision() else "ollama" if local == "ollama" else PICTURE
    return ("" if claude else engine) if engine == ais.CLAUDE else local


class Button(ttk.Button):
    """needs: „ollama“, „claude“, „picture“ oder der Name eines Anbieters. why(): sonstiger Grund, warum er gerade gesperrt ist, leer = keiner
    other: Text für eine andere KI, ihr Name kommt in Klammern dahinter. Ohne ihn wird „Claude“ im Text durch ihren Namen ersetzt. fixed: bleibt bei dieser KI, was auch immer der Tester wählt."""

    def __init__(self, parent, app, needs: str, other: str = "", fixed: bool = False, **kw):
        self.app, self.usual, self.other, self.fixed, self.want = app, needs, other, fixed or needs == PICTURE, str(kw.pop("state", "normal"))
        self.needs, self.own_text = needs, str(kw.get("text", ""))
        self.why = lambda: ""
        super().__init__(parent, **kw)
        self._tip = Tip(self, "")
        app.ai_parts.append(self)
        self.bind("<Destroy>", lambda e: e.widget is self and self in app.ai_parts and app.ai_parts.remove(self), add="+")
        self.bind("<Button-1>", self._clicked, add="+")
        self.follow()
        self.show()

    def gate(self) -> bool:
        return bool(self.needs) and (self.needs == PICTURE and (ais.used(self.app, ais.LOCAL) or bool(ais.boss(self.app))) or ais.used(self.app, self.needs))

    def follow(self) -> None:
        """Nach einem Wechsel in den Einstellungen: andere KI, anderer Text."""
        if self.fixed:
            return
        self.needs = ais.pick(self.app, self.usual)
        if self.needs and self.own_text:
            super().configure(text=self.own_text if self.needs == self.usual else f"{'🖥' if ais.local(self.needs) else '☁'}  {tr(self.other)} ({named(self.needs)})" if self.other else ais.say(self.own_text, self.needs))

    def configure(self, cnf=None, **kw):
        """state ist nur der Wunsch: Fehlt die KI, bleibt der Knopf gesperrt."""
        if "text" in kw:
            self.own_text = str(kw["text"])
            if self.needs not in ("", self.usual):           # der Text nennt noch die KI von immer
                kw["text"] = ais.say(self.own_text, self.needs)
        if "state" in kw:
            self.want = str(kw["state"])
            kw["state"] = self._state()
        return super().configure(cnf, **kw)

    config = configure

    def _state(self) -> str:
        return "disabled" if self.lacking else self.want

    @property
    def lacking(self) -> str:
        return lacks(self.app, self.needs) if self.needs else ""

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


def named(engine: str) -> str:
    """So steht sie auf einem Knopf."""
    return tr("lokal") if ais.local(engine) else a.name if (a := ais.get(engine)) else engine


def add_to(m: tk.Menu, app, engine: str, label: str, go, on: bool, over: tk.Misc) -> None:
    """Eine KI im Menü „Andere KI“. Ist sie noch nicht eingerichtet, steht sie grau da, und ein Klick sagt, was fehlt. Sonst meint man, sie sei nicht vorgesehen."""
    if gone := lacks(app, engine):
        m.add_command(label=f"{label} · {tr('noch nicht eingerichtet')}", foreground=app.pal["muted"], command=lambda: answer(app, gone, over))
    else:
        m.add_command(label=label, command=lambda: go(engine), state="normal" if on else "disabled")


class Pair:
    """first: Knopf für die lokale KI oder die Hauptkraft. second: Claude, solange es keine eigene Reihenfolge gibt. more: alle übrigen, nur mit eigener Reihenfolge."""

    def __init__(self, parent, app, local: str, claude: str, go, menu: bool = True):
        """local, claude: die beiden Texte. go(KI)"""
        self.app, self.texts, self.go = app, (local, claude), go
        self.first = Button(parent, app, ais.LOCAL, fixed=True, text=local, command=lambda: go(self.first.needs))
        self.second = Button(parent, app, ais.CLAUDE, fixed=True, text=claude, command=lambda: go(self.second.needs))
        self.more = ttk.Menubutton(parent, text="Andere KI")
        self.more.menu = tk.Menu(self.more, tearoff=False)
        self.more.menu.configure(postcommand=self._fill)
        self.more.configure(menu=self.more.menu)
        self.parts = (self.first, self.second, *((self.more,) if menu else ()))
        self.first.gate = lambda: bool(self.first.needs) and ais.used(app, self.first.needs)
        self.second.gate = lambda: not ais.ranked(app) and ais.used(app, ais.CLAUDE)
        self.more.gate = lambda: bool(self.rest())
        self.first.follow = self.follow
        self.follow()

    def rest(self) -> list[str]:
        return ais.order(self.app)[1:] if ais.ranked(self.app) else []

    def text(self, engine: str) -> str:
        return self.texts[0] if ais.local(engine) else ais.say(self.texts[1], engine)

    def follow(self) -> None:
        rows = ais.order(self.app)
        self.first.needs = (rows[0] if rows else "") if ais.ranked(self.app) else ais.LOCAL
        if self.first.needs:
            ttk.Button.configure(self.first, text=self.text(self.first.needs))

    def _fill(self):
        m, p = self.more.menu, self.app.pal
        m.delete(0, "end")
        m.configure(bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"], disabledforeground=p["muted"])
        for e in self.rest():
            add_to(m, self.app, e, tr(self.text(e)), self.go, str(self.first.want) != "disabled", self.more.winfo_toplevel())

    def place(self, shelf, **how) -> None:
        """Nebeneinander packen und gleich zeigen, was gebraucht wird."""
        for w in self.parts:
            w.pack(side="left", **how)
        shelf.add(*self.parts)
        shelf.show(shelf.on)


class More(ttk.Menubutton):
    """button: der Knopf für die übliche KI. go(KI). Gibt es keine andere, ist das Menü weg."""

    def __init__(self, parent, app, button: Button, text: str, go):
        super().__init__(parent, text="Andere KI")
        self.app, self.button, self.words, self.go = app, button, text, go
        self.menu = tk.Menu(self, tearoff=False, postcommand=self.fill)
        self.configure(menu=self.menu)
        self.gate = lambda: bool(self.rest())
        app.ai_menus.append(self)
        self.bind("<Destroy>", lambda e: e.widget is self and self in app.ai_menus and app.ai_menus.remove(self), add="+")

    def rest(self) -> list[str]:
        """Eingeschaltet und eingerichtet, dazu die gewählten, denen noch etwas fehlt."""
        return [e for e in ais.order(self.app) if e != self.button.needs and (ais.there(self.app, e) or ais.offered(self.app, e) and lacks(self.app, e))]

    def fill(self) -> None:
        m, p = self.menu, self.app.pal
        m.delete(0, "end")
        m.configure(bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"], disabledforeground=p["muted"])
        for e in self.rest():
            add_to(m, self.app, e, f"{'🖥' if ais.local(e) else '☁'}  {tr(self.words)} ({named(e)})", self.go, str(self.button.want) != "disabled", self.winfo_toplevel())

    def show(self) -> None:
        self.app.shelf.look(self)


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
        setupwin.show(self.app, "chatgpt" if self.key.startswith("chatgpt") else self.key)


def answer(app, key: str, over: tk.Misc | None = None) -> Answer | None:
    """Nur eines zugleich. Führt eine Reihe von Entwürfen, sitzt niemand davor."""
    if app.batch or key not in SAYS:
        return None
    if (old := getattr(app, "_missing", None)) and old.winfo_exists():
        old.destroy()
    app._missing = Answer(app, key, over or app)
    return app._missing

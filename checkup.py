"""
„Läuft alles?“: prüft die Einrichtung auf Knopfdruck. Nur lesend und ohne Kosten, es geht keine Frage an eine KI.

  rows    je Zeile: Zeichen, Name, Messwert und bei ✗, was zu tun ist. Läuft im Hintergrund und braucht darum kein Fenster
  Window  zeigt die Zeilen, sobald sie da sind

„–“ heißt: nicht eingerichtet. Das ist kein Fehler, das Werkzeug geht auch ohne.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import threading
import time
import tkinter as tk
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from tkinter import ttk

import cases as cs
import cloud
import codexcli
import lang
import locate
import places
import settings
import versions as vs
from lang import tr

GOOD, BAD, NONE = "✓", "✗", "–"
SPACE = 2 * 1024 ** 3                            # so viel sollte frei sein: Fälle mit Spielständen und Bildern brauchen Platz


@dataclass
class Row:
    mark: str
    name: str
    value: str = ""
    todo: str = ""

    def text(self) -> str:
        return f"{self.mark}  {tr(self.name)}" + (f": {tr(self.value)}" if self.value else "") + (f"\n     → {tr(self.todo)}" if self.todo else "")


@dataclass
class Setup:
    """Was nur der Hauptthread weiß, einmal abgeschrieben."""
    cfg: dict
    model: str
    app_dir: Path
    cases: Path
    beta: str                                    # Version der Mod, wie sie im Hauptmenü steht
    claude: bool
    cloud: list[tuple[str, bool]] = field(default_factory=list)      # KI im Internet, Schlüssel hinterlegt?
    spell: bool = True                           # eingeschaltet?
    books: list[str] = field(default_factory=list)
    codex: object = None                         # codexcli.state, None = nicht nachsehen. Es startet Codex für eine kurze Probe, fragt aber nichts
    ai: bool = True                              # Stufe „Experte“? Sonst fragt hier niemand nach Ollama oder Claude


def tags(url: str) -> tuple[list[str] | None, int]:
    """(Modelle, Millisekunden). None, wenn Ollama nicht antwortet."""
    began = time.monotonic()
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/api/tags", timeout=4) as r:
            found = [str(m.get("name", "")) for m in json.loads(r.read(4_000_000).decode("utf-8")).get("models", [])]
    except (urllib.error.URLError, OSError, ValueError, AttributeError, TypeError):
        found = None
    return found, round(1000 * (time.monotonic() - began))


def installed() -> bool:
    return bool(shutil.which("ollama")) or (Path(os.environ.get("LOCALAPPDATA") or "?") / "Programs" / "Ollama").is_dir()


def has(models: list[str], name: str) -> bool:
    return name in models or f"{name}:latest" in models


def folders(s: Setup):
    for name, key, sub in (settings.MOD, *settings.FOLDERS):
        path = str(s.cfg.get(key) or "")
        yield Row(GOOD, name, path) if settings.folder_ok(path, sub) else Row(
            BAD, name, path or "nicht eingetragen", "Einmal das Spiel starten, dann legt es den Ordner an. Sonst unter ⚙ Einstellungen, „Ordner“ wählen." if key in ("log_dir", "save_root") else
            "Unter ⚙ Einstellungen, „Ordner“ den richtigen wählen.")


def mod(s: Setup):
    root = Path(s.cfg.get("mod_root") or "?")
    beta = locate.edition(str(root)) == locate.BETA
    git = vs.find_git()
    last = vs.recent_versions(root, 1) if beta else []       # liest den Verlauf auch ohne git.exe
    if git:
        yield Row(GOOD, "Git", git)
    elif not beta:
        yield Row(NONE, "Git", "nicht eingerichtet, für die öffentliche Fassung nicht nötig")
    elif last:
        yield Row(NONE, "Git", "nicht gefunden, nicht nötig: Der Verlauf der Mod ist auch so lesbar")
    else:
        yield Row(BAD, "Git", "Der Verlauf der Mod ist nicht lesbar", "Die Beta mit Fork oder Git für Windows neu holen (klonen). Ohne ihren Verlauf kennt das Werkzeug keine Änderungen zwischen zwei Mod-Versionen.")
    if last:
        yield Row(GOOD, "Stand der Mod", f"{last[0][0]} vom {last[0][1]}")
    elif s.beta:
        yield Row(GOOD, "Stand der Mod", s.beta)
    else:
        yield Row(BAD, "Stand der Mod", "nicht lesbar", "In diesem Ordner liegt keine vollständige Mod. Neu herunterladen oder den Ordner ändern.")


def models(s: Setup):
    use = s.cfg.get("ai_use")
    if not s.ai or isinstance(use, dict) and use.get("ollama") is False:      # der Tester will keine lokale KI
        return
    url = str(s.cfg.get("ollama_url") or "")
    found, ms = tags(url)
    local = any(x in url for x in ("localhost", "127.0.0.1"))
    if found is None:
        yield Row(BAD, "Ollama", "antwortet nicht", "Ollama starten, danach oben im Hauptfenster auf ↻ klicken.") if installed() or not local else Row(NONE, "Ollama", "nicht eingerichtet, die lokale KI geht dann nicht")
    else:
        yield Row(GOOD, "Ollama", f"antwortet nach {ms} ms, {len(found)} Modelle")
        yield Row(GOOD, "Gewähltes Modell", s.model) if has(found, s.model) else Row(
            BAD, "Gewähltes Modell", f"{s.model or '?'} fehlt", "Oben im Hauptfenster ein vorhandenes wählen oder in der Eingabeaufforderung „ollama pull“ mit diesem Namen eingeben.")
    other = str(s.cfg.get("vision_url") or "")
    if other and other.rstrip("/") != url.rstrip("/"):
        found, ms = tags(other)
        if found is None:
            yield Row(BAD, "Bildmodell", "der eingetragene PC antwortet nicht", "Den anderen PC einschalten und dort Ollama starten.")
            return
    name = str(s.cfg.get("vision_model") or "")
    if found is not None and name and has(found, name):
        yield Row(GOOD, "Bildmodell", name)
    else:
        yield Row(NONE, "Bildmodell", "nicht eingerichtet, Screenshots liest dann nur Claude")


def assistants(s: Setup):
    # KI außerhalb dieses PCs. Gefragt wird keine
    if not s.ai:
        return
    use = s.cfg.get("ai_use") if isinstance(s.cfg.get("ai_use"), dict) else {}
    if use.get("claude") is not False:
        yield Row(GOOD, "Claude Code", "gefunden, nicht gefragt") if s.claude else Row(NONE, "Claude Code", "nicht eingerichtet")
    if s.codex and use.get("chatgpt") is not False:
        said = s.codex()
        yield Row(GOOD, "ChatGPT", "Codex gefunden, angemeldet und sicher eingegrenzt, nicht gefragt") if not said else Row(NONE, "ChatGPT", {
            "signed_out": "Codex ist nicht angemeldet, dafür „codex login“ eingeben", "unsafe": "Windows kann Codex auf diesem PC nicht sicher eingrenzen, darum bleibt es aus"}.get(said, "nicht eingerichtet"))
    for name, has_key in s.cloud:
        if use.get(name.lower()) is False:
            continue
        yield Row(GOOD, name, "Schlüssel hinterlegt, nicht gefragt") if has_key else Row(NONE, name, "nicht eingerichtet")


def rest(s: Setup):
    if not s.spell:
        yield Row(NONE, "Wörterbücher", "ausgeschaltet")
    elif any(b.startswith("de") for b in s.books):
        yield Row(GOOD, "Wörterbücher", ", ".join(s.books))
    else:
        yield Row(NONE, "Wörterbücher", "Windows hat kein deutsches, Tippfehler werden nicht unterstrichen")
    try:
        free = shutil.disk_usage(s.app_dir).free
        size = f"{lang.num(free / 1024 ** 3)} GB"
        yield Row(GOOD, "Freier Platz", size) if free >= SPACE else Row(BAD, "Freier Platz", size, "Platz schaffen, zum Beispiel mit „Debug-Ordner aufräumen“ und „Gleiche Spielstände zusammenlegen“ unter „Wartung“.")
    except OSError:
        yield Row(BAD, "Freier Platz", "nicht lesbar", "Nachsehen, ob das Laufwerk noch da ist.")
    files, bad = [*s.cases.glob("*.json"), *(s.cases / "_archiv").glob("*.json")], []
    for f in files:
        try:
            if not isinstance(json.loads(f.read_text(encoding="utf-8")), dict):
                raise ValueError
        except (OSError, ValueError):
            bad.append(f.name)
    yield Row(BAD, "Fälle", f"{len(bad)} von {len(files)} nicht lesbar: {', '.join(bad[:5])}", "Die Dateien nicht löschen, sondern eine Kopie aufheben und melden.") if bad else Row(GOOD, "Fälle", f"{len(files)}, alle lesbar")


PARTS = [folders, mod, models, assistants, rest]


def rows(s: Setup):
    """Ein Teil, der selbst nicht klappt, hält die übrigen nicht auf."""
    for part in PARTS:
        try:
            yield from part(s)
        except Exception as exc:  # noqa: BLE001 – die Prüfung soll gerade dann etwas sagen, wenn etwas kaputt ist
            yield Row(BAD, "Prüfung", f"{type(exc).__name__}: {exc}", "Das ist ein Fehler im Werkzeug. Bitte diesen Text kopieren und melden.")


def report(found: list[Row], version: str) -> str:
    return cs.private("\n".join([f"A.R.G.U.S. {version}, Python {sys.version.split()[0]}", "", *(r.text() for r in found)]))


class Window(tk.Toplevel):
    def __init__(self, app, version: str, claude: bool):
        super().__init__(app)
        self.app, self.version, self.claude, self.found, self.run = app, version, claude, [], 0
        s = app.scale
        self.title("Läuft alles?")
        places.remember(app, self, "checkup", (int(820 * s), int(560 * s)))
        self.minsize(int(520 * s), int(320 * s))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.lbl = app._wrapped(ttk.Label(f, text=""))
        self.lbl.pack(fill="x", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.btn_copy = ttk.Button(low, text="📋 Als Text kopieren", command=lambda: app.copy_text(self.txt))
        self.btn_copy.pack(side="right", padx=8)
        self.btn = ttk.Button(low, text="Noch einmal prüfen", command=self.start)
        self.btn.pack(side="left")
        self.txt = app._textbox(f, height=16, mono=False)
        self.txt.master.pack(fill="both", expand=True)
        self.txt.configure(state="disabled")
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.start()

    def start(self):
        app = self.app
        self.found, self.run = [], self.run + 1
        for b in (self.btn, self.btn_copy):
            b.configure(state="disabled")
        self.show()
        words = app.spell.words
        s, run = Setup(dict(app.cfg), app.model(), app.app_dir, app.CASES, app.version_now(), self.claude, [(p.name, cloud.ready(p.id)) for p in cloud.PROVIDERS.values()], app.spell.on, sorted(words.books) if words else [], codex=codexcli.state, ai=app.expert), self.run

        def work():
            for r in rows(s):
                app.q.put(("callback", lambda r=r: self.add(run, r)))
            app.q.put(("callback", lambda: self.add(run, None)))
        threading.Thread(target=work, daemon=True).start()

    def add(self, run: int, row: Row | None):
        if not self.winfo_exists() or run != self.run:
            return
        if row:
            self.found.append(row)
        else:
            for b in (self.btn, self.btn_copy):
                b.configure(state="normal")
        self.show(row is None)

    def show(self, done: bool = False):
        bad, p, t = sum(r.mark == BAD for r in self.found), self.app.pal, self.txt
        self.lbl.configure(text="Prüfe … Du kannst solange weiterarbeiten." if not done else "Alles in Ordnung. „–“ heißt nur: nicht eingerichtet." if not bad else
                           "1 Punkt braucht dich." if bad == 1 else f"{bad} Punkte brauchen dich.")
        t.configure(state="normal")
        self.app._set_text(t, report(self.found, self.version))
        for mark, colour in ((GOOD, "ok"), (BAD, "bad"), (NONE, "muted")):
            t.tag_configure(mark, foreground=p[colour], font=("Segoe UI", 10, "bold"))
            at = "1.0"
            while at := t.search(f"^{mark}  ", at, "end", regexp=True):
                t.tag_add(mark, at, f"{at}+1c")
                at = f"{at} lineend"
        t.configure(state="disabled")

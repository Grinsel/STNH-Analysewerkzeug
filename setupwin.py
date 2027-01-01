"""
Einrichtung Schritt für Schritt.

  Cards    beim allerersten Start: welche Stufe? Kommt einmal, wer das Werkzeug schon benutzt, sieht es nie
  Window   „Experte einrichten“: Ollama, Modell, Bildmodell, Claude Code, Gemini, je Schritt eine Seite. Jeder lässt sich überspringen
  need     etwas aus „Experte“ fehlt: sagen, was, und genau diesen Schritt öffnen
  pull     ein Modell über Ollama laden, nur auf Klick, mit Fortschritt und Abbrechen
  choices  welches Modell passt zu Grafikkarte und Platz?

Geprüft wird mit checkup.py, eine zweite Prüfung gibt es nicht. Das Werkzeug installiert keine Programme, meldet niemanden an und zeigt keine Befehle, die ein Skript aus dem Netz ausführen.
Es öffnet nur die offiziellen Seiten. Zugangsschlüssel trägt man weiter unter ⚙ Einstellungen, „KI“ ein, hier steht nie einer.
"""
from __future__ import annotations

import http.client
import json
import os
import re
import shutil
import threading
import tkinter as tk
import urllib.parse
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from tkinter import ttk

import autosync
import bench
import checkup
import cloud
import codexcli
import followup
import hardware
import lang
import level
import places
import role
from lang import num, tr

GB = 1000 ** 3                                   # Ollama rechnet Downloads so
SPARE = 3 * GB                                   # so viel soll danach noch frei sein


@dataclass(frozen=True)
class Model:
    name: str
    size: float                                  # Download in GB, nachgesehen bei registry.ollama.ai am 28.12.2026
    card: int                                    # ab so viel Grafikspeicher in GB
    note: str


# Nur das erste ist mit echten Fällen gemessen. Bei den kleineren ist der Bedarf aus der Größe geschätzt, dazu Platz für lange Anfragen
MODELS = (Model("qwen3.8:27b", 17.7, 24, "Mit echten Fällen gemessen, das empfohlene Modell"), Model("qwen3:14b", 9.3, 16, "Kleiner. Mit diesem Werkzeug nicht gemessen"), Model("qwen3:8b", 5.2, 10, "Am kleinsten. Mit diesem Werkzeug nicht gemessen, bei schwierigen Fällen hilft es wenig"))
PICTURE = Model("qwen3-vl:8b-instruct", 6.2, 8, "Liest Event-ID und Text aus Bildern")

# Seiten der Anbieter. Nachgesehen am 28.12.2026
OLLAMA, CLAUDE = "https://ollama.com/download/windows", "https://code.claude.com/docs/en/setup"
CODEX = "https://learn.chatgpt.com/docs/codex/cli"      # nachgesehen am 30.12.2026

STEPS = {
    "ollama": ("Ollama", "Ollama ist ein kostenloses Programm. Es lässt eine KI auf deinem PC laufen, ohne Konto. Deine Texte bleiben dabei hier.\n\nDu brauchst Windows 10 (22H2) oder neuer, etwa 4 GB Platz und für ein brauchbares Tempo eine Grafikkarte mit viel Speicher. "
                         "Administratorrechte sind nicht nötig. Auf der Seite „Download“ klicken, die Datei öffnen und hierher zurückkommen."),
    "model": ("Lokales Modell", "Das Modell ist die eigentliche KI. Je größer, desto besser die Antworten, aber es muss in den Speicher deiner Grafikkarte passen. Sonst wird es sehr langsam."),
    "picture": ("Bildmodell", "Nicht nötig. Es liest den Text aus deinen Bildern vor und schreibt ihn in die Beschreibung. Ohne es tippst du das Wichtigste selbst ab."),
    "claude": ("Claude Code", "Claude findet schwierige Ursachen am besten und prüft, was die lokale KI sagt. Claude Code ist ein Programm von Anthropic. Es braucht ein bezahltes Konto (zum Beispiel Pro oder Max), und jede Anfrage kostet Kontingent. "
                              "Das Werkzeug fragt vorher.\n\nAuf der Seite steht, wie man es installiert. Danach einmal das Programm „claude“ starten und im Browser anmelden. Das Werkzeug meldet dich nirgends an."),
    "chatgpt": ("ChatGPT", "Nicht nötig. Das Werkzeug fragt ChatGPT über Codex, das Programm von OpenAI. Es braucht ein bezahltes ChatGPT-Konto, das kostenlose reicht dafür nicht. Jede Anfrage zählt auf dein Kontingent, das Werkzeug fragt vorher.\n\n"
                           "Auf der Seite steht, wie man Codex installiert. Danach in der Eingabeaufforderung „codex login“ eingeben und im Browser anmelden. Das Werkzeug fasst deine Anmeldung nicht an.\n\n"
                           "Es benutzt Codex nur, wenn Windows es sicher eingrenzen kann. Das probiert es vorher selbst aus, ohne eine Anfrage. Nötig ist Windows 11 mit Version 24H2 oder neuer."),
    "gemini": ("Gemini", "Nicht nötig. Gemini ist die KI von Google und braucht einen eigenen Schlüssel. Ausschnitte der Mod und deine Beschreibung gehen dabei an Google. Je nach Konto darf Google sie weiterverwenden, die Bedingungen stehen unter ⚙ Einstellungen, „KI“. Dort trägst du auch den Schlüssel ein."),
}
KEYS = tuple(STEPS)
LATER = "Übersprungen. Später geht es hier weiter: unten im Hauptfenster auf den Namen einer KI klicken, oder ⚙ Einstellungen, „KI“, „🧭 Experte einrichten …“."
ROWS = {"ollama": "Ollama", "model": "Gewähltes Modell", "picture": "Bildmodell", "claude": "Claude Code", "chatgpt": "ChatGPT"}      # so heißen die Zeilen in checkup.py
FINE, MISSING, SKIPPED, LOOKING = "✓ schon da", "– fehlt", "übersprungen", "wird geprüft …"


def card_size(cards: list[str]) -> int:
    """Speicher der größten Grafikkarte in GB, 0 = unbekannt."""
    return max((int(m[1]) for c in cards if (m := re.search(r", (\d+) GB", c))), default=0)


def folder() -> Path:
    """Dorthin lädt Ollama seine Modelle."""
    return Path(os.environ.get("OLLAMA_MODELS") or Path.home() / ".ollama" / "models")


def free(at: Path) -> int:
    """Freier Platz auf diesem Laufwerk in Bytes, -1 = lässt sich nicht sagen."""
    while not at.exists() and at != at.parent:
        at = at.parent
    try:
        return shutil.disk_usage(at).free
    except OSError:
        return -1


def choices(memory: int) -> tuple[Model, str]:
    """(Vorschlag, ein Satz dazu)"""
    if not memory:
        return MODELS[-1], "Wie viel Speicher deine Grafikkarte hat, ließ sich nicht lesen. Vorgeschlagen ist das kleinste Modell."
    fit = next((m for m in MODELS if m.card <= memory), None)
    if fit is None:
        return MODELS[-1], f"Deine Grafikkarte hat {memory} GB. Auch das kleinste Modell passt nicht ganz hinein und wird langsam sein. „Experte“ geht auch ohne lokale KI."
    return fit, f"Deine Grafikkarte hat {memory} GB, dazu passt {fit.name}."


def measured(app, name: str) -> str:
    """Eigenes Ergebnis aus den Benchmarks, leer ohne eines."""
    runs = [r for r in bench.load_all(app.app_dir / "benchmarks" / "ergebnisse") if r.d.get("model") == name]
    if not runs:
        return ""
    got = bench.summary(runs[-1])
    return followup.join(f"In deinen Benchmarks fand es {got['found']} von {got['faults']} Fehlern." if got["faults"] else "", f"{got['right']} von {got['analyses']} Analysen waren richtig." if got["analyses"] else "")


class Stopped(Exception):
    pass


def pull(url: str, name: str, tell, stopped) -> None:
    """Modell laden. tell(Stand, geladen, gesamt). Es fragt nur das eingestellte Ollama. Abgebrochenes setzt Ollama beim nächsten Mal selbst fort."""
    at = urllib.parse.urlsplit(url.rstrip("/") + "/api/pull")
    conn = (http.client.HTTPSConnection if at.scheme == "https" else http.client.HTTPConnection)(at.netloc, timeout=120)
    try:
        conn.request("POST", at.path, json.dumps({"model": name, "stream": True}).encode("utf-8"), {"Content-Type": "application/json"})
        with conn.getresponse() as r:
            if r.status >= 400:
                raise RuntimeError(f"Ollama meldet: {r.read(300).decode('utf-8', 'replace')}")
            last = ""
            while line := r.readline(100_000):
                if stopped():
                    raise Stopped
                d = json.loads(line.decode("utf-8", "replace") or "{}")
                if d.get("error"):
                    raise RuntimeError(f"Ollama meldet: {str(d['error'])[:300]}")
                last = str(d.get("status") or last)
                tell(last, int(d.get("completed") or 0), int(d.get("total") or 0))
            if last != "success":
                raise RuntimeError("Ollama hat den Download nicht abgeschlossen. Bitte noch einmal versuchen, er geht dort weiter.")
    except (OSError, http.client.HTTPException, ValueError) as exc:
        raise RuntimeError(f"Ollama nicht erreichbar ({exc}). Läuft Ollama?") from exc
    finally:
        conn.close()


# --------------------------------------------------------------------------
# Experte einrichten
# --------------------------------------------------------------------------

class Window(tk.Toplevel):
    def __init__(self, app, step: str = "", why: str = ""):
        super().__init__(app)
        self.app, self.why, self.run = app, why, 0
        self.state_: dict[str, checkup.Row] = {}
        self.loading: str = ""                               # Modell, das gerade lädt
        self.stop = False
        self.title("Experte einrichten")
        s = app.scale
        places.remember(app, self, "setup", (int(760 * s), int(540 * s)))
        self.minsize(int(600 * s), int(440 * s))
        self.transient(app)
        f = ttk.Frame(self, padding=16)
        f.pack(fill="both", expand=True)
        self.lbl_way = app._wrapped(ttk.Label(f, style="Muted.TLabel"))
        self.lbl_way.pack(fill="x")
        self.lbl_head = ttk.Label(f, style="Title.TLabel")
        self.lbl_head.pack(anchor="w", pady=(8, 2))
        self.lbl_state = ttk.Label(f, style="Head.TLabel")
        self.lbl_state.pack(anchor="w", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(12, 0))
        self.btn_back = ttk.Button(low, text="◀ Zurück", command=lambda: self.go(self.at - 1))
        self.btn_back.pack(side="left")
        ttk.Button(low, text="Schließen", command=self.close).pack(side="left", padx=8)
        self.btn_next = ttk.Button(low, style="Accent.TButton", command=self.next)
        self.btn_next.pack(side="right")
        self.btn_skip = ttk.Button(low, text="Überspringen", command=self.skip)
        self.btn_skip.pack(side="right", padx=8)
        self.btn_look = ttk.Button(low, text="Noch einmal prüfen", command=self.look)
        self.btn_look.pack(side="right")
        self.lbl = app._wrapped(ttk.Label(f, style="Muted.TLabel"))
        self.lbl.pack(side="bottom", fill="x", pady=(8, 0))
        self.lbl_text = app._wrapped(ttk.Label(f))
        self.lbl_text.pack(fill="x")
        self.box = ttk.Frame(f)                              # was zu diesem Schritt gehört
        self.box.pack(fill="both", expand=True, pady=(12, 0))
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        kept = app.cfg.get("setup_step")
        self.at = KEYS.index(step if step in KEYS else kept if kept in KEYS else KEYS[0])
        self.go(self.at)
        self.look()

    # ---------- Stand ----------
    @property
    def key(self) -> str:
        return KEYS[self.at]

    @property
    def skipped(self) -> list[str]:
        got = self.app.cfg.get("setup_skipped")
        return [k for k in got if k in KEYS] if isinstance(got, list) else []

    def there(self, key: str) -> bool:
        return cloud.ready("gemini") if key == "gemini" else (r := self.state_.get(ROWS[key])) is not None and r.mark == checkup.GOOD

    def told(self, key: str) -> str:
        if key != "gemini" and ROWS[key] not in self.state_ and self.run and self.looking:
            return LOOKING
        return FINE if self.there(key) else SKIPPED if key in self.skipped else MISSING

    looking = False

    def look(self):
        """Dieselbe Prüfung wie „Einrichtung prüfen“, nur der Teil zur KI. Sie fragt keine KI etwas."""
        app = self.app
        self.run += 1
        self.looking, self.state_, run = True, {}, self.run
        s = checkup.Setup(dict(app.cfg), app.model(), app.app_dir, app.CASES, "", app.engine_ready("claude"), codex=codexcli.state)
        self.show()

        def work():
            found = {}
            for part in (checkup.models, checkup.assistants):
                try:
                    found |= {r.name: r for r in part(s)}
                except Exception as exc:  # noqa: BLE001 – dann fehlt nur dieser Teil
                    found |= {"": checkup.Row(checkup.BAD, "Prüfung", str(exc))}
            app.q.put(("callback", lambda: self.looked(run, found)))
        threading.Thread(target=work, daemon=True).start()

    def looked(self, run: int, found: dict):
        if self.winfo_exists() and run == self.run:
            self.looking, self.state_ = False, found
            self.app.refresh_engines()                       # auch das Hauptfenster soll es wissen
            self.go(self.at)

    # ---------- Seiten ----------
    def go(self, at: int):
        self.at = max(0, min(at, len(KEYS) - 1))
        self.app.set_option("setup_step", self.key)
        for w in self.box.winfo_children():
            w.destroy()
        getattr(self, "_page_" + self.key)(self.box)
        self.show()

    def show(self):
        name, text = STEPS[self.key]
        said, p = self.told(self.key), self.app.pal
        self.lbl_way.configure(text="   ".join(f"{'●' if k == self.key else '○'} {tr(STEPS[k][0])}: {tr(self.told(k))}" for k in KEYS))
        self.lbl_head.configure(text=name)
        self.lbl_state.configure(text=said, foreground=p["ok"] if said == FINE else p["muted"] if said in (SKIPPED, LOOKING) else p["warn"])
        self.lbl_text.configure(text=text)
        self.btn_back.configure(state="normal" if self.at else "disabled")
        self.btn_next.configure(text="✓ Fertig" if self.at == len(KEYS) - 1 else "Weiter ▶")
        self.btn_look.configure(state="disabled" if self.looking else "normal")
        self.btn_skip.configure(state="disabled" if said in (FINE, SKIPPED) else "normal")
        row = self.state_.get(ROWS.get(self.key, ""))
        self.lbl.configure(text=followup.join(self.why, "" if row is None else f"{tr(row.name)}: {tr(row.value)}." if row.mark == checkup.GOOD else ""))

    def next(self):
        self.why = ""
        if self.at == len(KEYS) - 1:
            self.app.set_option("setup_step", KEYS[0])
            self.close()
            return
        self.go(self.at + 1)

    def skip(self):
        first = not self.skipped                             # einmal sagen, wo es später weitergeht
        self.app.set_option("setup_skipped", list(dict.fromkeys([*self.skipped, self.key])))
        self.next()
        if first and self.winfo_exists():
            self.why = LATER
            self.show()
        elif not self.winfo_exists():
            self.app.var_info.set(LATER)

    def _open(self, box, url: str, text: str):
        ttk.Button(box, text=text, style="Accent.TButton", command=lambda: webbrowser.open(url)).pack(anchor="w")
        self.app._wrapped(ttk.Label(box, text=url, style="Muted.TLabel")).pack(fill="x", pady=(4, 0))

    def _page_ollama(self, box):
        self._open(box, OLLAMA, "↗ Seite von Ollama öffnen")

    def _page_claude(self, box):
        self._open(box, CLAUDE, "↗ Anleitung von Anthropic öffnen")

    def _page_chatgpt(self, box):
        self._open(box, CODEX, "↗ Anleitung von OpenAI öffnen")

    def _page_gemini(self, box):
        ttk.Button(box, text="⚙ Einstellungen, „KI“ öffnen", style="Accent.TButton", command=lambda: self.app.show_settings("ai")).pack(anchor="w")

    def _page_model(self, box):
        app = self.app
        memory = card_size(hardware.cards())
        best, why = choices(memory)
        now = app.model()
        have = list(getattr(app, "_engines", ([], False))[0])
        if have:
            row = ttk.Frame(box)
            row.pack(fill="x", pady=(0, 8))
            ttk.Label(row, text="Schon auf diesem PC:").pack(side="left")
            cmb = ttk.Combobox(row, state="readonly", values=have, width=30)
            cmb.set(now if now in have else have[0])
            cmb.pack(side="left", padx=8)

            def use():
                app.use_model(cmb.get())
                self.look()
            ttk.Button(row, text="Dieses benutzen", command=use).pack(side="left")
        app._wrapped(ttk.Label(box, text=why)).pack(fill="x", pady=(0, 6))
        self._loader(box, MODELS, best, "ollama_model", memory)

    def _page_picture(self, box):
        self._loader(box, (PICTURE,), PICTURE, "vision_model", card_size(hardware.cards()))

    def _loader(self, box, models: tuple, best: Model, option: str, memory: int):
        app = self.app
        self.pick = tk.StringVar(self, best.name)
        for m in models:
            ttk.Radiobutton(box, text=f"{m.name}, {num(m.size)} GB", value=m.name, variable=self.pick, command=lambda: self._room(models)).pack(anchor="w")
            app._wrapped(ttk.Label(box, style="Muted.TLabel", text=followup.join(m.note + ".", f"Ab {m.card} GB Grafikspeicher.", measured(app, m.name)))).pack(fill="x", padx=(24, 0))
        row = ttk.Frame(box)
        row.pack(fill="x", pady=(10, 0))
        self.btn_load = ttk.Button(row, text="⬇ Herunterladen", style="Accent.TButton", command=lambda: self.load(next(m for m in models if m.name == self.pick.get()), option))
        self.btn_load.pack(side="left")
        self.btn_stop = ttk.Button(row, text="Abbrechen", style="Stop.TButton", command=self.halt, state="disabled")
        self.btn_stop.pack(side="left", padx=8)
        self.bar = ttk.Progressbar(row, maximum=100)
        self.bar.pack(side="left", fill="x", expand=True)
        self.lbl_load = app._wrapped(ttk.Label(box))
        self.lbl_load.pack(fill="x", pady=(6, 0))
        self._room(models)

    def _room(self, models: tuple):
        """Reicht der Platz, und läuft Ollama?"""
        m, space = next(m for m in models if m.name == self.pick.get()), free(folder())
        enough = space < 0 or space >= m.size * GB + SPARE
        ready = self.there("ollama") and enough and not self.loading
        self.btn_load.configure(state="normal" if ready else "disabled")
        if not self.loading:
            self.lbl_load.configure(text="Dafür muss Ollama laufen, siehe den ersten Schritt." if not self.there("ollama") else f"Zu wenig Platz: frei sind {num(space / GB)} GB, nötig {num((m.size * GB + SPARE) / GB)} GB." if not enough else
                                    f"Frei sind {num(space / GB)} GB. Geladen wird erst mit dem Klick." if space >= 0 else "Geladen wird erst mit dem Klick.", foreground=self.app.pal["warn" if not enough else "muted"])

    # ---------- Laden ----------
    def load(self, m: Model, option: str):
        if self.loading or not self.there("ollama"):
            return
        app, self.loading, self.stop = self.app, m.name, False
        url = (app.cfg.get("vision_url") or app.cfg["ollama_url"]) if option == "vision_model" else app.cfg["ollama_url"]
        self.btn_load.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        app.activity.note("Einrichtung", f"lädt {m.name}")
        kept = [0.0, 0.0]                                    # höchster Stand: Ollama lädt in Teilen und zählt jeden für sich

        def tell(status: str, done: int, total: int):
            if total >= kept[1]:
                kept[:] = done, total
                app.q.put(("callback", lambda: self._told(done, total)))

        def work():
            try:
                pull(url, m.name, tell, lambda: self.stop)
                why = ""
            except Stopped:
                why = "Abgebrochen. Beim nächsten Mal geht es dort weiter."
            except RuntimeError as exc:
                why = str(exc)
            app.q.put(("callback", lambda: self._loaded(m, option, why)))
        threading.Thread(target=work, daemon=True).start()

    def _told(self, done: int, total: int):
        if self.winfo_exists() and self.loading and self.key in ("model", "picture"):
            self.bar.configure(value=100 * done / max(1, total))
            self.lbl_load.configure(text=f"{self.loading}: {num(done / GB)} von {num(total / GB)} GB", foreground=self.app.pal["fg"])

    def _loaded(self, m: Model, option: str, why: str):
        app, self.loading = self.app, ""
        app.activity.note("Einrichtung", f"{m.name}: {'geladen' if not why else 'nicht geladen'}")
        if not why:
            app.use_model(m.name) if option == "ollama_model" else app.set_option(option, m.name)
        if not self.winfo_exists():
            app.refresh_engines()
            app.var_info.set(why or f"{m.name} ist geladen.")
            return
        self.look()
        self.after_idle(lambda: self.winfo_exists() and hasattr(self, "lbl_load") and self.lbl_load.winfo_exists() and self.lbl_load.configure(text=why or f"{m.name} ist geladen."))

    def halt(self):
        self.stop = True

    def close(self):
        """Mittendrin geschlossen geht es beim nächsten Mal hier weiter. Ein laufender Download endet mit dem Fenster."""
        self.stop = True
        self.destroy()


def show(app, step: str = "", why: str = "") -> Window:
    app.set_option("setup_seen", True)
    old = next((w for w in app.winfo_children() if isinstance(w, Window)), None)
    if old:
        old.why = why
        if step:
            old.go(KEYS.index(step))
        old.lift()
        return old
    return Window(app, step, why)


def need(app, engine: str) -> bool:
    """True, wenn diese KI bereit ist. Sonst steht da, was fehlt, und der passende Schritt geht auf."""
    if app.engine_ready(engine):
        return True
    if app.batch:                                            # niemand sitzt davor
        return False
    if not app.expert:
        return level.asked(app) and need(app, engine)
    show(app, {"claude": "claude", "ollama": "ollama", "chatgpt": "chatgpt"}.get(engine, "gemini"),
         "Dafür fehlt Codex, oder es ist noch nicht angemeldet." if engine == "chatgpt" else "Dafür fehlt Claude Code." if engine == "claude" else "Dafür fehlt die lokale KI: Entweder läuft Ollama nicht, oder es ist noch kein Modell da." if engine == "ollama" else "Dafür fehlt der Schlüssel für Gemini.")
    return False


# --------------------------------------------------------------------------
# Allererster Start
# --------------------------------------------------------------------------

CARDS = (("anfaenger", "Anfänger", "Fehler melden, Schritt für Schritt.", "Mehr brauchst du nicht zu installieren."), ("fortgeschritten", "Fortgeschritten", "Selbst suchen, viele Meldungen verwalten.", "Mehr brauchst du nicht zu installieren."),
         ("experte", "Experte", "Mit KI, für die Fehlersuche im Code.", "Braucht weitere Programme."))


class Cards(ttk.Frame):
    def __init__(self, app, chosen):
        """chosen(Stufe)"""
        super().__init__(app, padding=(40, 30))
        s = app.scale
        ttk.Label(self, text="Willkommen bei A.R.G.U.S.", style="Title.TLabel").pack(pady=(10, 4))
        app._wrapped(ttk.Label(self, text="Das Werkzeug hilft dir, Fehler in Star Trek: New Horizons zu finden und zu melden. Wie möchtest du anfangen? Umschalten geht jederzeit.", anchor="center")).pack(fill="x", pady=(0, 24))
        row = ttk.Frame(self)
        row.pack()
        self.btns = {}
        for n, (mode, name, what, needs) in enumerate(CARDS):
            card = ttk.LabelFrame(row, padding=int(18 * s))
            card.grid(row=0, column=n, padx=int(10 * s), sticky="nsew")
            row.columnconfigure(n, uniform="card")
            ttk.Label(card, text=name, style="Title.TLabel").pack(anchor="w")
            ttk.Label(card, text=what, wraplength=int(230 * s), justify="left").pack(anchor="w", pady=(8, 4))
            ttk.Label(card, text=needs, style="Muted.TLabel", wraplength=int(230 * s), justify="left").pack(anchor="w", pady=(0, 16))
            self.btns[mode] = b = ttk.Button(card, text="Hier anfangen" if not n else "Auswählen", style="Accent.TButton" if not n else "TButton", command=lambda mode=mode: chosen(mode))
            b.pack(side="bottom", fill="x")
        who = ttk.Frame(self)
        who.pack(pady=(24, 0))
        ttk.Label(who, text="Ich bin:").pack(side="left", padx=(0, 8))
        self.var_role = tk.StringVar(self, role.of(app.cfg))
        self.lbl_role = ttk.Label(self, style="Muted.TLabel")

        def told():
            app.cfg["role"] = self.var_role.get()
            app.role_changed()
            self.lbl_role.configure(text=role.WHAT[self.var_role.get()])
        for key, name in role.ROLES.items():
            ttk.Radiobutton(who, text=name, value=key, variable=self.var_role, command=told).pack(side="left", padx=8)
        self.lbl_role.configure(text=role.WHAT[self.var_role.get()])
        self.lbl_role.pack(pady=(6, 0))
        ttk.Button(self, text="❓ Anleitung für Anfänger", command=app.show_guide).pack(pady=(24, 0))
        app._wrapped(ttk.Label(self, text="Zu jeder Stufe gibt es eine eigene. Später öffnet sie der Knopf „❓ Anleitung“.", style="Muted.TLabel", anchor="center")).pack(fill="x", pady=(6, 0))
        app._wrapped(ttk.Label(self, text=autosync.TOLD, style="Muted.TLabel", anchor="center")).pack(fill="x", pady=(18, 0))
        self.picker = lang.Picker(self, app._flags, app.set_language, lambda: app.pal)      # die Einstellungen gibt es hier noch nicht
        self.picker.place(relx=1, y=0, anchor="ne")
        self.btns["anfaenger"].bind("<Return>", lambda e: chosen("anfaenger"))
        self.btns["anfaenger"].focus_set()

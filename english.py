"""
Eigene Texte mit der lokalen KI ins Englische bringen: für den Bugreport (pages.py) und für Nachmeldungen (followup.py).

  mask, unmask   Code, `Schlüssel` und Spieltexte in „…“ bekommen eine Marke und bleiben so unverändert
  prompt         der Auftrag an die KI. Hinein geht nur, was übersetzt werden soll
  far            dasselbe mit Claude oder einer anderen KI im Internet
  ask            fragt Ollama. Läuft im Hintergrund, darum ohne Zugriff auf Felder des Fensters
"""
from __future__ import annotations

import json
import re
import tkinter as tk
import urllib.request
from tkinter import ttk

import ais
import lang

# Die Längen sind begrenzt: Ein Text aus lauter öffnenden Zeichen hielte das Werkzeug sonst minutenlang an
PROTECT = re.compile(r"```.{0,20000}?```|`[^`\n]{1,2000}`|„[^“”\n]{0,2000}[“”]|»[^«\n]{0,2000}«|«[^»\n]{0,2000}»|“[^”\n]{0,2000}”|\"[^\"\n]{1,2000}\"", re.S)
MARK = re.compile(r"⟦(\d+)⟧")


def mask(text: str, store: list[str]) -> str:
    def rep(m):
        store.append(m.group(0))
        return f"⟦{len(store) - 1}⟧"
    return PROTECT.sub(rep, text)


def marks(masked: str) -> list[str]:
    return [m.group(0) for m in MARK.finditer(masked)]


def worth(masked: str) -> bool:
    """Gibt es außer Marken und Zahlen überhaupt etwas zu übersetzen?"""
    return re.search(r"[^\W\d_]{2,}", MARK.sub("", masked)) is not None


def unmask(answer, tokens: list[str], store: list[str]) -> str:
    """Übersetzung mit den geschützten Teilen. Leer, wenn die KI eine Marke verändert oder nichts geliefert hat."""
    if not isinstance(answer, str) or not answer.strip() or sorted(marks(answer)) != sorted(tokens):
        return ""
    return MARK.sub(lambda m: store[int(m.group(1))], answer).strip()


# Sprache der Oberfläche auf Englisch: In ihr schreibt der Tester vermutlich. Gemessen ist nur Deutsch
WRITTEN = {"fi": "Finnish", "fr": "French", "es": "Spanish", "it": "Italian", "pt": "Brazilian Portuguese", "pl": "Polish", "ru": "Russian", "cy": "Welsh"}


def prompt(fields: dict[str, str]) -> str:
    return (f"Translate the values of this JSON from German (or {WRITTEN.get(lang.current, 'Finnish')}) to clear, concise British English for a bug report in the "
            "Discord forum of the Stellaris mod 'Star Trek New Horizons'. Markers like ⟦0⟧ stand for code or "
            "quoted in-game text: copy every marker exactly once, unchanged, at the matching place. "
            "Keep file paths, keys, event IDs and [commands] unchanged. Do not add information. "
            "Keep 'title' under 80 characters. Return ONLY the JSON with the same keys.\n\n"
            + json.dumps(fields, ensure_ascii=False, indent=1))


def model(app) -> str:
    """Wer übersetzt: das eingestellte lokale Modell oder der Name der gewählten KI. Leer, wenn sie nicht da ist, und außerhalb von „Experte“."""
    engine = ais.pick(app, ais.LOCAL)
    if engine and not ais.local(engine):
        return ais.get(engine).name if app.engine_ready(engine) else ""
    return app.model() if app.expert and getattr(app, "_engines", ([], False))[0] else ""


def read(answer: str) -> dict:
    """Das JSON aus einer Antwort, auch wenn eine KI etwas darum herum schreibt."""
    m = re.search(r"\{.*\}", answer or "", re.S)
    try:
        out = json.loads(m[0]) if m else {}
    except ValueError:
        return {}
    return out if isinstance(out, dict) else {}


def far(app, engine: str, fields: dict[str, str], done, failed) -> bool:
    """Mit einer KI, die nicht auf diesem PC läuft, nach der üblichen Rückfrage. done(Felder) im Fenster, failed() wenn nichts kam. Ergebnis: Ist die Anfrage unterwegs?"""
    if not app.may_ask(engine):
        return False
    raw = tk.Text(app)                                       # was die KI gerade schreibt, bleibt unsichtbar
    app._ai_case, app._extra_dirs, got = "", [], []

    def job(complete) -> str:
        try:
            got.append(complete(engine, prompt(fields)))
            return got[0]
        finally:
            if not got:
                app.q.put(("callback", failed))
    app.run_ai(engine, "", raw, ttk.Label(app), lambda answer: done(read(answer)), job=job, apart=True)
    return True


def ask(cfg: dict, name: str, abilities, fields: dict[str, str]) -> dict:
    quick = {"think": False} if "thinking" in abilities else {}      # Übersetzen braucht kein Nachdenken
    body = json.dumps(quick | {"model": name, "stream": False, "format": "json", "keep_alive": cfg.get("ollama_keep_alive", "3m"),
                               "messages": [{"role": "user", "content": prompt(fields)}], "options": {"temperature": 0.1, "num_ctx": 16384}}).encode()
    req = urllib.request.Request(cfg["ollama_url"].rstrip("/") + "/api/chat", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        data = json.loads(r.read().decode("utf-8"))
    out = json.loads(data.get("message", {}).get("content", "{}"))
    return out if isinstance(out, dict) else {}

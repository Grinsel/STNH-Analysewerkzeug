"""
Absturzbericht: vermutliche Ursache zum neuesten Eintrag der drei Protokolle. Nur was der Eintrag selbst hergibt, sonst „unbekannt“.
"""
from __future__ import annotations

import re

HEAD = re.compile(r"=== (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)")
# Zwischen zwei Fehlern steht, ob der erste den zweiten ausgelöst hat. Nur dann zählt er mit
LINK = re.compile(r"^The above exception was the direct cause of the following exception:$|^(During handling of the above exception, another exception occurred:)$", re.M)
OLLAMA = "Ollama war nicht erreichbar. Läuft es, und stimmt die Adresse?"

# (Muster, Satz) für die letzte Zeile eines Programmfehlers. Das erste passende gilt
ERRORS = tuple((re.compile(rx), told) for rx, told in (
    (r"Ollama nicht erreichbar", OLLAMA),
    (r"WinError (?:32|33)\b", "Eine Datei war gesperrt: Ein anderes Programm hatte sie gerade offen."),
    (r"^PermissionError|WinError 5\b|Errno 13\b", "Eine Datei war gesperrt oder das Werkzeug darf dort nicht schreiben."),
    (r"Errno 28\b|WinError 112\b|No space left", "Die Festplatte ist voll."),
    (r"^MemoryError|^(?:_tkinter\.)?TclError: (?:not enough free store|out of memory)|WinError (?:8|14|1455)\b|Errno 12\b", "Der Arbeitsspeicher war voll."),
    (r"^FileNotFoundError|WinError [23]\b|Errno 2\b", "Eine Datei oder ein Ordner fehlt."),
))
# für harte Abstürze
ENDS = tuple((re.compile(rx), told) for rx, told in (
    (r"mit einem Bluescreen abgestürzt", "Windows ist mit einem Bluescreen abgestürzt. Das liegt am PC oder an einem Treiber, nicht am Werkzeug."),
    (r"ohne Herunterfahren aus", "Der PC ging ohne Herunterfahren aus, zum Beispiel durch Stromausfall."),
    (r"von außen beendet", "Das Werkzeug wurde von außen beendet, zum Beispiel über den Task-Manager oder beim Abmelden."),
    (r"MemoryError|out of memory|exception: code 0xc0000017", "Der Arbeitsspeicher war voll."),
))


def last_line(part: str) -> str:
    """„PermissionError: …“ am Ende eines Tracebacks, auch wenn die Meldung mehrere Zeilen hat."""
    lines = part.strip().splitlines()
    deep = max((n for n, x in enumerate(lines) if x.startswith(" ")), default=-1)
    return lines[deep + 1] if deep + 1 < len(lines) and re.match(r"[A-Za-z_][\w.]*(?::|$)", lines[deep + 1]) else ""


def failure(entry: str) -> str:
    """Programmfehler: der letzte, dann das, was ihn ausgelöst hat."""
    parts, chain = LINK.split(entry), []
    for n in range(len(parts) - 1, -1, -2):                  # jeder zweite Teil ist das, was LINK eingeklammert hat
        chain.append(last_line(parts[n]))
        if n and parts[n - 1]:
            break
    for line in chain:
        for rx, told in ERRORS:
            if rx.search(line):
                return told
        if re.search(r"ConnectionRefusedError|URLError|WinError 10061", line) and re.search(r"in _?\w*ollama|:11434", entry):
            return OLLAMA
    return f"Ein Fehler im Werkzeug selbst ({chain[0].split(':')[0]})." if chain[0] else ""


def cause(kind: str, entry: str) -> str:
    """Ein Satz, oder „unbekannt“."""
    if kind == "Hänger":
        return "Das Fenster hat eine Weile nicht reagiert" + (", danach ging es weiter." if "reagiert wieder" in entry else ".")
    if kind == "Programmfehler":
        return failure(entry) or "unbekannt"
    return next((told for rx, told in ENDS if rx.search(entry)), "unbekannt")


def line(logs: list[tuple[str, str]]) -> str:
    """logs: (Art, letzter Eintrag). Leer, wenn es keinen gibt."""
    found = [(m.group(1), kind, entry) for kind, entry in logs if (m := HEAD.match(entry))]
    if not found:
        return ""
    when, kind, entry = max(found, key=lambda x: x[0])
    return f"Vermutliche Ursache: {cause(kind, entry)}\n(neuester Eintrag: {kind}, {when})"

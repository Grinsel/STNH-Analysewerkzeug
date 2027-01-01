"""
Was für offene Berichte überall gleich gilt: für „Aufgaben“ (tasks.py), die Startseite und den Zugang für Claude Code (mcpserver.py). Ohne Fenster.
"""
from __future__ import annotations

OPEN = ("open", "seen", "confirmed", "question", "to be fixed")      # so heißt es im Berichte-Repo. Danach ist die Arbeit im Code getan
TAKEN = ("to be fixed", "fixed in dev")
CRASH, OTHER = "Crash", "To be Categorized"
KINDS = (CRASH, "Event", "Economy", "UI (Interface)", "Localization (Text)", "Generation (Map)", "3D (Models)", "2D (Icons)")


def area(r: dict) -> str:
    """Der Bereich aus den Tags, der wichtigste zuerst."""
    there = [t for t in r.get("tags") if isinstance(t, str)] if isinstance(r.get("tags"), list) else []
    return next((k for k in KINDS if k in there), OTHER)


# Schwere: So heißt sie im Berichte-Repo, die schlimmste zuerst. Gilt, bis labels.json gelesen ist (online.severities), und für die deutschen Wörter
SEVERITY = {"high": ("High", "The game crashes or hangs, a save game breaks, or an empire cannot go on"), "medium": ("Medium", "Something does not work, but the game goes on"),
            "low": ("Low", "Only looks or reads wrong: text, icon, small display error")}
GERMAN = {"high": ("Hoch", "Das Spiel stürzt ab oder hängt, ein Spielstand geht kaputt oder ein Reich kommt nicht weiter."), "medium": ("Mittel", "Etwas geht nicht, das Spiel läuft aber weiter."),
          "low": ("Niedrig", "Sieht nur falsch aus oder liest sich falsch: Text, Bild, kleiner Anzeigefehler.")}
SIGNS = {"high": "▲", "medium": "◆", "low": "▽"}


def severity(r: dict) -> str:
    """Nie geraten. Fehlt das Feld oder steht dort etwas Fremdes, ist es nicht eingeschätzt."""
    v = r.get("severity")
    return v.strip().lower()[:20] if isinstance(v, str) else ""


def asked(word: str) -> str:
    """Welcher Bereich ist gemeint? „events“ und „text“ reichen. Leer = keiner"""
    w = word.strip().lower()
    return next((k for k in (*KINDS, OTHER) if len(w) > 1 and (k.lower().startswith(w) or w.rstrip("s") in k.lower())), "")

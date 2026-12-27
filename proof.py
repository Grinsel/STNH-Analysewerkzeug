"""
Ist ein Fund bestätigt? Vom Werkzeug angelegte Fälle sind zuerst nur ein Verdacht. Damit niemand für nichts prüft, geht so einer erst hinaus, wenn ihn
jemand bestätigt hat.

  of        Nachweis eines gespeicherten Falls: leer = keiner, ANYWAY = der Tester will ihn trotzdem melden
  unproven  trägt der Fall das Schild „Unbestätigt“?
Eigene Beobachtungen des Testers sind nie gesperrt.
"""
from __future__ import annotations

import cases as cs

SURE, CLAUDE, SEEN, ANYWAY = "sicher", "Claude", "im Spiel gesehen", "trotzdem"
SIGN = "Unbestätigt"
WHY = "Unbestätigter Verdacht: Zuerst von Claude prüfen lassen, im Spiel testen oder verwerfen."


def of(d: dict) -> str:
    """Fälle bis 1.144.2 haben die Angabe nicht, dort steht es in der Beschreibung."""
    if isinstance(d.get("proof"), str):
        return d["proof"]
    desc = str(d.get("desc") or "")
    return SURE if "steht so in den Dateien" in desc else CLAUDE if "von Claude gegengeprüft: bestätigt" in desc else ""


def unproven(auto: str, status: str, link: str, got: str) -> bool:
    """Schon Gemeldetes bleibt, wie es ist."""
    return bool(auto) and status in cs.UNSENT and not link and got in ("", ANYWAY)

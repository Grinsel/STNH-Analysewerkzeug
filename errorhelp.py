"""
Bekannte Meldungen aus dem error.log in einfachen Worten. Hier steht nur, was die Meldung selbst sagt, keine Vermutung über die Ursache.
Was nicht dabei ist, bleibt ohne Erklärung.
"""
from __future__ import annotations

import re

YES, NO, MAYBE = "ja", "eher nicht", "nur wenn dir im Spiel etwas auffällt"

# (Muster, Erklärung, lohnt sich ein Entwurf?). Das erste passende gilt
KNOWN = tuple((re.compile(rx, re.I), text, worth) for rx, text, worth in (
    (r"Repaired savegame, cleared \d+ invalid deposits?", "Beim Laden hat das Spiel Lagerstätten aus dem Spielstand entfernt, die es für ungültig hielt. Das hat es selbst erledigt.", MAYBE),
    (r"is in interstellar space without MIA; sending MIA return home", "Eine Flotte stand außerhalb jedes Systems. Das Spiel schickt sie von selbst nach Hause.", NO),
    (r"Invalid supported_version in\s+file", "In der genannten Mod-Datei (.mod) steht keine gültige Spielversion. Das betrifft nur diese Datei, nicht deine Partie.", NO),
    (r"modifiers for table .* is never used from script", "Ein Hinweis für Modder: Ein automatisch gebildeter Wert wird im Skript nirgends benutzt.", NO),
    (r"Trying to remove undefined event target", "Ein Skript wollte ein gemerktes Ziel löschen, das es nicht gab. Gelöscht wurde also nichts.", MAYBE),
    (r"Ship name is too long", "Ein Schiffsname ist dem Spiel zu lang.", MAYBE),
    (r"Failed to find entity", "Das Spiel findet das genannte 3D-Modell nicht.", YES),
    (r"Name list \[.*?\] failed to generate a ship class name", "Die Namensliste in Klammern hat keinen Klassennamen für diese Schiffsgröße.", YES),
    (r"Failed to find a random portrait for species class", "Für die genannte Spezies-Klasse fand das Spiel kein Porträt.", YES),
    (r"Can't assign to Council position that doesn't exist in government", "Ein Skript wollte einen Ratsposten besetzen, den die Regierung nicht hat.", YES),
    (r"Invalid (?:module|building) slot for starbase", "Ein Skript wollte an einer Sternenbasis einen Platz belegen, den sie nicht hat.", YES),
    (r"is not designable but design .* was provided", "Ein Skript nennt einen Schiffsentwurf für eine Größe, die sich nicht entwerfen lässt.", YES),
    (r"cannot build any component in the component set", "Ein Reich kann für den genannten Schiffsentwurf kein Teil der verlangten Art bauen.", MAYBE),
))


def explain(text: str) -> tuple[str, str]:
    """(Erklärung, lohnt sich ein Entwurf?), beides leer bei unbekannten Meldungen."""
    first = text.split("\n")[0]
    return next(((told, worth) for rx, told, worth in KNOWN if rx.search(first)), ("", ""))

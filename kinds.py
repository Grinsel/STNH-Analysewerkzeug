"""
Vorlagen je Fehlerart: Welche Felder des Bugreports braucht ein Textfehler, welche ein Absturz? Dazu, was in der Ampel zählt.

Ohne Fehlerart (leer) ist alles wie immer: alle Felder, alle Hinweise.
"""
from __future__ import annotations

NAMES = {"": "alle Felder", "text": "Text", "event": "Event", "crash": "Absturz", "balance": "Balance", "graphics": "Grafik"}

ALWAYS = {"title", "title_en", "mod_version", "area"}
FIELDS = {"text": ALWAYS | {"what_where", "recent_event"},
          "event": ALWAYS | {"game_version", "save_start_version", "empire", "year", "what_where", "recent_action", "recent_event", "game_mode"},
          "crash": ALWAYS | {"game_version", "save_start_version", "year", "map", "recent_action", "system", "store", "game_mode", "gpu", "ram"},
          "balance": ALWAYS | {"game_version", "empire", "year", "what_where"},
          "graphics": ALWAYS | {"game_version", "what_where", "system", "store", "gpu", "ram"}}

# Was in der Ampel als Lücke zählt
NEEDS = {"": {"save", "shot", "steps"}, "text": {"shot"}, "event": {"save", "shot", "steps"}, "crash": {"save", "steps", "log"}, "balance": {"save"}, "graphics": {"shot", "steps"}}
HARDWARE = ("crash", "graphics")


def shown(kind: str, filled: set[str], everything: set[str], unfolded: bool) -> set[str]:
    """Sichtbare Felder. Was schon ausgefüllt ist, wird nie versteckt."""
    return set(everything) if unfolded or kind not in FIELDS else (FIELDS[kind] | filled) & everything

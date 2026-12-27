"""
Bereich „Ratsposten“ der Großprüfung (sweep.py): alle Posten im Rat, die zu keinem Staatselement gehören, zum Beispiel Forschung,
Verteidigung und die Posten der Herrscher. Posten mit „civic = …“ prüft civics.py beim Staatselement mit.

Die Posten der Herrscher haben „possible = { always = no }“ und sind trotzdem in Benutzung: Die Regierungsform holt sie über
ruler_council_position. Abgeschaltet ist ein Posten also nur, wenn ihn keine Regierungsform nennt.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import sweepbase
from civics import (GEBAEUDE, MODIFIKATOR, ONLY_AI, SEAT_TOOLTIPS, SEATS, buildings_of, check_name, closed, collect, head, modifier_key, modifiers, named_buildings, shown_modifiers, tail, tooltips, vanilla_texts,
                    wrong_building)
from sweepbase import TEXT, Finding, Item, acting, check_text, said, variables

NAME, ENGLISH = "Ratsposten", "Council position"
KINDS = (TEXT, MODIFIKATOR, GEBAEUDE)
RULER = re.compile(r"\bruler_council_position\s*=\s*\"?(\w+)")
# is_councilor_type = x, COUNCILOR = x, value:councilor_level|TYPE|x|. Wer den Posten nur besetzt (set_council_position), zählt nicht
ASKED = re.compile(r"(?:\bis_councilor_type\s*=\s*\"?|\b[A-Z][A-Z0-9_]*\s*=\s*\"?|\|)(councilor_\w+)")


@dataclass
class World(sweepbase.World):
    rulers: set[str] = field(default_factory=set)                       # Posten, die eine Regierungsform dem Herrscher gibt
    used: dict[str, list[str]] = field(default_factory=dict)            # Posten -> Dateien, die danach fragen
    vanilla: dict[str, str] = field(default_factory=dict)               # Posten, die es im Grundspiel auch gibt -> englische Beschreibung dort
    buildings: dict[str, bool] = field(default_factory=dict)            # Gebäude -> abgeschaltet?


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex. Dateien des Grundspiels, die die Mod nicht ersetzt, gelten im Spiel mit."""
    every = {k: s for k, s in collect(ix.lines, SEATS).items() if not s.get("civic")}
    rulers, used = set(), {}
    for rel, lines in ix.lines.items():
        if not rel.endswith(".txt") or rel.startswith(SEATS):
            continue
        asked: dict[int, list[str]] = {}
        for no, line in enumerate(lines, 1):
            if "councilor_" in line:
                code = line.split("#", 1)[0]
                rulers.update(RULER.findall(code))
                if hit := [x for x in ASKED.findall(code) if x in every] if not rel.startswith(ONLY_AI) else []:
                    asked[no] = hit
        for no in sorted(acting(lines, set(asked))) if asked else ():
            for seat in asked[no]:
                if rel not in used.setdefault(seat, []):
                    used[seat].append(rel)
    w = World({k: s for k, s in every.items() if k in rulers or not closed(s.body)}, index.entries, ix.lines, variables(ix.lines), rulers=rulers, used=used)
    w.skipped = len(every) - len(w.items)
    w.buildings, w.vanilla = buildings_of(ix.lines), vanilla_texts(Path(game_root), SEATS, "councilor_")
    return w


def sure(w: World) -> list[Finding]:
    out: list[Finding] = []
    for s in w.items.values():
        tips = tooltips(s, SEAT_TOOLTIPS)
        out += check_name(w, s) + check_text(w, s, s.key + "_desc", "Die Beschreibung", True)
        for key in tips:
            out += check_text(w, s, key, "Der Tooltip", True)
        for name in shown_modifiers(s):
            if key := modifier_key(w, name):
                out += check_text(w, s, key, "Der Name eines Modifikators", False, MODIFIKATOR)
        for ref in dict.fromkeys(b for key in (s.key + "_desc", *tips) for b in named_buildings(w, key)):
            note, english = wrong_building(w, ref)
            if note:
                out.append(Finding(GEBAEUDE, s.key, f"gebäude {ref}", note, english))
    return out


# --------------------------------------------------------------------------
# Für die lokale KI
# --------------------------------------------------------------------------

# Kennbuchstabe -> (Art in der Tabelle, Frage, Titel im Bericht)
CHECKS = {
    "A": ("Text und Wirkung", "Widerspricht der Text (Name, Beschreibung, Tooltip) der Wirkung im Skript? Zum Beispiel anderer Rohstoff, anderes Vorzeichen, andere Zahl.", "text does not match the effect"),
    "B": ("Aus Vanilla", "Nur bei Herkunft Grundspiel: Nennt der Text Dinge, die es in Star Trek nicht gibt, ist er also ein Überbleibsel aus dem normalen Stellaris?", "leftover from vanilla, does not fit Star Trek"),
}
CONTEXT = """Es geht um Posten im Rat eines Sternenreichs. Der Wert im modifier gilt im ganzen Reich, je Stufe des Anführers, der den Posten hat.
Werte mit _mult sind Anteile: 0.05 heißt +5 %. Bei Kosten, Unterhalt (upkeep) und Zeit ist ein negativer Wert gut.
Normal und kein Fehler: Die Beschreibung erzählt nur, was der Posten tut, und nennt nicht jede Wirkung. Fragen andere Skripte nach dem Posten, kann die Wirkung dort stehen. „-10 %“ im Text und -0.1 im Skript sind dasselbe. Was in [ ] steht, ersetzt das Spiel.
Allgemeine Wörter wie Rat, Handel, Einheit, Verteidigung oder Priester passen zu Star Trek."""


def tell(w: World, s: Item) -> str:
    return "\n".join(head(w, s, tooltips(s, SEAT_TOOLTIPS)) + (["Posten des Herrschers"] if s.key in w.rulers else []) + tail(w, s, modifiers(s)))


def excused(w: World, s: Item, letter: str) -> bool:
    """Behauptungen, die sich nachrechnen lassen und nicht stimmen. Ohne eigenen Modifikator steht die Wirkung dort, wo nach dem Posten gefragt wird."""
    return letter == "A" and not modifiers(s) and s.key in w.used or letter == "B" and s.key not in w.vanilla

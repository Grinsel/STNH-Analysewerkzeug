"""
Bereich „Ursprünge“ der Großprüfung (sweep.py): alle Ursprünge der Mod (is_origin = yes) und die vorgegebenen Reiche (prescripted_countries).

Texte und Wirkung prüfen dieselben Bausteine wie bei den Staatselementen (civics.py), die den Ursprüngen verwandt sind. Dazu kommt, was den Start betrifft:
Startsystem, Startflagge, Eigenschaften, und ob es die Technologien, Gebäude und Events gibt, die ein Reich mit diesem Ursprung beim Start bekommt.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import civics as cv
from sweepbase import MAYBE, TEXT, Finding, Item, check_text, parse, said, short, variables

NAME, ENGLISH = "Ursprünge", "Origin"
START, REICH = "Start", "Vorgegebenes Reich"
KINDS = (TEXT, cv.MODIFIKATOR, cv.GEBAEUDE, cv.WIRKUNG, START, REICH)
ASKED = re.compile(r"\b(?:has_\w*origin\w*|[A-Z][A-Z0-9_]*)\s*=\s*\"?(origin_\w+)")
COUNTRIES = "prescripted_countries/"
GIVES = {"flags", "traits", "initializers", "advanced_start", "starting_colony", "has_secondary_species", "habitability_preference", "preferred_planet_class_neighbor", "non_colonizable_planet_class_neighbor", "swap_type"}
NOISE = ("is_origin", "icon", "picture", "random_weight", "ai_weight", "potential", "possible", "playable", "ai_playable", "description", "negative_description", "max_once_global", "portrait", "room", "city_graphical_culture")
# Angabe im vorgegebenen Reich -> (was es ist, Ordner, in dem es stehen muss)
NEEDS = {"origin": ("Ursprung", "common/governments/civics/"), "authority": ("Herrschaftsform", "common/governments/authorities/"), "government": ("Regierungsform", "common/governments/"),
         "initializer": ("Startsystem", "common/solar_system_initializers/"), "ethic": ("Ethik", "common/ethics/"), "species_class": ("Speziesklasse", "common/species_classes/"), "trait": ("Eigenschaft", "common/traits/"),
         "planet_class": ("Planetenklasse", "common/planet_classes/"), "civics": ("Staatselement", "common/governments/civics/")}


@dataclass
class World(cv.World):
    names: dict[str, set[str]] = field(default_factory=dict)           # Ordner -> was dort festgelegt ist
    countries: set[str] = field(default_factory=set)                   # Schlüssel der vorgegebenen Reiche
    techs: set[str] = field(default_factory=set)
    events: set[str] = field(default_factory=set)
    read: set[str] = field(default_factory=set)                        # Flaggen, nach denen irgendein Skript fragt


def tops(files: dict[str, list[str]], folder: str) -> set[str]:
    """Namen der obersten Blöcke in einem Ordner, ohne Unterordner mit anderer Bedeutung."""
    out = set()
    for rel, lines in files.items():
        if rel.startswith(folder) and (folder != "common/governments/" or rel.count("/") == 2):
            depth = 0
            for line in lines:
                code = line.split("#", 1)[0]
                if not depth and (m := re.match(r"\s*\"?([\w.:\-]+)\"?\s*=\s*\{", code)):
                    out.add(m[1])
                depth = max(0, depth + code.count("{") - code.count("}"))
    return out


def make(lines: dict[str, list[str]], vanilla: set[str], texts: dict, game_texts: dict[str, str], same: set[str] = frozenset()) -> World:
    """game_texts: Ursprünge des Grundspiels -> englische Beschreibung dort."""
    mod = {rel: x for rel, x in lines.items() if rel not in vanilla}
    every = {k: t for k, t in cv.collect(mod).items() if ("is_origin", "yes") in t.body}
    lands = {}
    for rel in sorted(mod):
        if rel.startswith(COUNTRIES) and rel.endswith(".txt"):
            for key, body, a, b in parse("\n".join(mod[rel])):
                if isinstance(body, list) and key not in every:
                    lands.setdefault(key, Item(key, rel, a, b, body, key))
    on = {k: t for k, t in every.items() if not cv.closed(t.body)}
    w = World(on | lands, texts, lines, variables(lines))
    w.skipped, w.countries = len(every) - len(on), set(lands)
    w.buildings, w.vanilla, w.same = cv.buildings_of(lines), game_texts, set(same)
    w.used = cv.askers(lines, on, w.shown, ASKED, "origin_")
    w.start = cv.given_at_start(lines, on, r"has_\w*origin\w*", "origin_")
    w.names = {folder: tops(lines, folder) for _, folder in NEEDS.values()}
    w.techs = tops(lines, "common/technology/")
    for rel, x in lines.items():
        for line in x:
            if "_flag" in line:
                w.read.update(re.findall(r"\bhas_(?:country_)?flag\s*=\s*\"?(\w+)", line.split("#", 1)[0]))
            if rel.startswith("events/") and "id" in line and (m := re.match(r"\s*(?:\w+_event\s*=\s*\{\s*)?id\s*=\s*\"?([\w]+\.\d+)", line)):
                w.events.add(m[1])
    return w


def build(ix, index, game_root) -> World:
    root = Path(game_root)
    w = make(ix.lines, ix.vanilla, index.entries, cv.vanilla_texts(root, cv.FOLDER, "origin_"))
    w.same = cv.unchanged(w, root)
    return w


# --------------------------------------------------------------------------
# Ohne KI
# --------------------------------------------------------------------------

def listed(body, name: str) -> list[str]:
    """„name = x“, „name = { a b }“ und „name = { key = x }“"""
    out = []
    for k, v in body:
        if k == name:
            out += [v] if isinstance(v, str) else [x for _, x in v if isinstance(x, str)]
    return out


def acts(t: Item) -> bool:
    return bool(cv.modifiers(t)) or any(k in GIVES and v for k, v in t.body)


def _start(w: World, t: Item) -> list[Finding]:
    """Was den Start betrifft."""
    out = []
    systems, traits = w.names[NEEDS["initializer"][1]], w.names[NEEDS["trait"][1]]
    for x in listed(t.body, "initializers"):
        if x not in systems:
            out.append(Finding(START, t.key, f"system {x}", f"Das Startsystem {x} gibt es nicht.", f"start system `{x}` does not exist"))
    for x in listed(t.body, "traits"):
        if x not in traits:
            out.append(Finding(START, t.key, f"eigenschaft {x}", f"Die Eigenschaft {x} gibt es nicht.", f"trait `{x}` does not exist"))
    for x in listed(t.body, "flags"):
        if x not in w.read:
            out.append(Finding(START, t.key, f"flagge {x}", f"Nach der Startflagge {x} fragt kein Skript. Vielleicht ein Rest, vielleicht ein Tippfehler.", f"no script checks the start flag `{x}`", level=MAYBE))
    for gift in w.start.get(t.key, ()):
        if gift.startswith(cv.PRESET):
            continue
        for rx, there, what, en in ((r"\btech = \"?(\w+)|\btechnology = \"?(\w+)", w.techs, "Die Technologie", "technology"), (r"\b(building_\w+)", w.buildings, "Das Gebäude", "building"), (r"\bid = \"?(\w+\.\d+)", w.events, "Das Event", "event")):
            for m in re.finditer(rx, gift):
                name = next(g for g in m.groups() if g)
                if name not in there and name not in ("random", "yes", "no"):
                    out.append(Finding(START, t.key, f"start {name}", f"{what} {name} gibt es nicht, das Reich soll es beim Start bekommen.", f"start gift `{name}` ({en}) does not exist"))
    return out


def _country(w: World, t: Item) -> list[Finding]:
    out, body = [], list(t.body)
    for k, v in t.body:                                      # Eigenschaften und Klasse stehen auch in species = { … }
        if k in ("species", "secondary_species") and isinstance(v, list):
            body += v
    for name, (what, folder) in NEEDS.items():
        for x in dict.fromkeys(listed(body, name)):
            if x and w.names[folder] and x not in w.names[folder] and x != "random":
                out.append(Finding(REICH, t.key, f"{name} {x}", f"{what} {x} gibt es nicht.", f"{name} `{x}` does not exist"))
    return out


def sure(w: World) -> list[Finding]:
    out: list[Finding] = []
    for t in w.items.values():
        if t.key in w.countries:
            out += _country(w, t)
            continue
        out += cv.check_name(w, t) + check_text(w, t, t.key + "_desc", "Die Beschreibung", True)
        for key in cv.tooltips(t):
            out += check_text(w, t, key, "Der Tooltip", True)
        for name in cv.shown_modifiers(t):
            if key := cv.modifier_key(w, name):
                out += check_text(w, t, key, "Der Name eines Modifikators", False, cv.MODIFIKATOR)
        for ref in dict.fromkeys(b for key in (t.key + "_desc", *cv.tooltips(t)) for b in cv.named_buildings(w, key)):
            note, english = cv.wrong_building(w, ref)
            if note:
                out.append(Finding(cv.GEBAEUDE, t.key, f"gebäude {ref}", note, english))
        out += _start(w, t)
        if not acts(t) and not w.used.get(t.key) and cv.promises(w, t):
            out.append(Finding(cv.WIRKUNG, t.key, t.key, "Ein Tooltip ist da, aber keine Wirkung zu finden: kein Modifikator, nichts zum Start, und kein Skript fragt danach, außer für Anzeigen und die KI-Reiche.",
                               "has a tooltip but no effect was found: no modifier, nothing at the start, and no script checks for it", level=MAYBE))
    seen: set[tuple] = set()
    return [f for f in out if (f.key, f.cause) not in seen and not seen.add((f.key, f.cause))]


# --------------------------------------------------------------------------
# Für die lokale KI
# --------------------------------------------------------------------------

CHECKS = {
    "A": ("Text und Start", "Widerspricht der Text (Name, Beschreibung, Tooltip) dem, was das Reich wirklich bekommt: Modifikator, Startsystem, Eigenschaften, Gaben beim Start? Zum Beispiel anderer Rohstoff, anderes Vorzeichen, andere Zahl.", "text does not match what the empire gets"),
    "B": ("Aus Vanilla", "Nur bei Herkunft Grundspiel: Nennt der Text Dinge, die es in Star Trek nicht gibt, ist er also ein Überbleibsel aus dem normalen Stellaris?", "leftover from vanilla, does not fit Star Trek"),
}
CONTEXT = """Es geht um Ursprünge: die Vorgeschichte, mit der ein Sternenreich beginnt. Sie bestimmt, womit es startet.
Werte mit _mult sind Anteile: 0.05 heißt +5 %. Bei Kosten, Unterhalt (upkeep) und Zeit ist ein negativer Wert gut.
Normal und kein Fehler: Die Beschreibung erzählt eine Geschichte und nennt nicht jede Wirkung. Fragen andere Skripte nach dem Ursprung, kann die Wirkung dort stehen."""


def asks(w: World, t: Item) -> bool:
    """Bei den vorgegebenen Reichen steht alles in den Dateien."""
    return t.key not in w.countries


def tell(w: World, t: Item) -> str:
    out = cv.head(w, t, cv.tooltips(t))
    got = [x for x in w.start.get(t.key, ()) if not x.startswith(cv.PRESET)]
    if got:
        out.append("Beim Start bekommt das Reich damit: " + cv.cut("; ".join(got), 700))
    if used := sorted(w.used.get(t.key, [])):
        out.append(f"Andere Skripte fragen danach: {', '.join(used[:5])}" + (" und weitere" if len(used) > 5 else ""))
    if script := short(t.body, NOISE):
        out += ["Skript:", cv.cut(script, 1200)]
    named = [f"{n} = {x}" for n in cv.modifiers(t) if (key := cv.modifier_key(w, n)) and (x := said(w, "english", key))]
    return "\n".join(out + (["Bedeutung: " + "; ".join(named[:10])] if named else []))


def excused(w: World, t: Item, letter: str) -> bool:
    return letter == "B" and t.key not in w.vanilla

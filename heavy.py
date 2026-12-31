"""
Bereich „Leistung“ der Großprüfung (sweep.py), ohne KI: Skripte, die oft laufen und dabei viel durchgehen. Immer nur ein Verdacht, sortiert nach vermutetem Gewicht
(wie oft im Jahr mal wie viel). Ob es wirklich Zeit kostet, zeigt nur eine Messung: Das Spiel kann das selbst, siehe HOW.

  ALWAYS   Event ohne is_triggered_only: Das Spiel prüft es dauernd für alles, was es treffen könnte
  LOOP     eine Schleife in einer Schleife, in etwas, das jeden Monat oder jedes Jahr läuft
  LATE     in einer Bedingung steht Teures vor einer billigen Prüfung, die es oft erspart hätte
  FAST     Planeten-, System-, Basen-, Anführer- und Bevölkerungs-Events an einem Auslöser, ohne pre_triggers
  LOG      schreibt regelmäßig ins game.log

Quellen: SOURCES. Macht das Grundspiel es in derselben Datei genauso, ist es kein Fund.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import cards
import sweepbase
from sweepbase import MAYBE, Finding, Item, parse, variables

NAME, ENGLISH = "Leistung", "Script"
ALWAYS, LOOP, LATE, FAST, LOG = KINDS = ("Läuft dauernd", "Schleife in Schleife", "Teures zuerst", "Ohne schnelle Vorprüfung", "Schreibt oft ins Log")
CHECKS: dict = {}                                # nichts zu fragen: Wie lange etwas rechnet, weiß keine KI
SOURCES = {
    ALWAYS: "Paradox, Entwicklertagebuch 182 und 232 (Stellaris): Events lieber über on_actions auslösen. Ein vergessenes is_triggered_only lief dort jeden Tag auf jedem Planeten",
    LOOP: "Paradox, Entwicklertagebuch 182 und 232 (Stellaris): Prüfungen über alle Bevölkerungsgruppen oder Schiffe waren die teuersten",
    LATE: "Paradox, Entwicklertagebuch 232 (Stellaris), und events/crime_events.txt im Grundspiel: „early out before the expensive count_owned_pop“",
    FAST: "Paradox, common/on_actions/99_README_ON_ACTIONS.txt im Grundspiel: pre_triggers werden vor den übrigen geprüft",
    LOG: "Gemessen an game.log aus STNH: Am 1. Januar schreiben die Testausgaben tausende Zeilen",
}
HOW = "Messen kann es das Spiel selbst: In der Konsole script_profiler eingeben, ein Jahr laufen lassen, noch einmal script_profiler eingeben. Danach steht in script_profiling.log, was wie lange gebraucht hat."
CONTEXT = "Es geht darum, welche Skripte viel Rechenzeit kosten könnten. " + HOW
# So viele Einträge geht eine Schleife ungefähr durch, in einer späten Partie. Nur zum Sortieren
MANY = (("galaxy_pop", 20000), ("galaxy_planet", 3000), ("galaxy_fleet", 2000), ("galaxy_species", 300), ("ship", 60), ("pop", 60), ("system_within_border", 40), ("system_planet", 8), ("system", 1000), ("country", 200), ("relation", 60),
        ("species", 40), ("fleet", 30), ("planet", 20), ("leader", 15), ("deposit", 8), ("subject", 4))
ONCE = ("list", "random_list", "situation", "agreement")      # keine Schleife über die Welt
STEP = re.compile(r"(every|any|count|ordered|random)_(\w+)")
TYPES = {"country_event": 200, "planet_event": 3000, "pop_event": 20000, "pop_group_event": 5000, "ship_event": 6000, "fleet_event": 2000, "system_event": 1000, "starbase_event": 1000, "leader_event": 2000, "first_contact_event": 50, "event": 1}
FIRST = {"planet_event", "system_event", "starbase_event", "leader_event", "pop_event", "pop_group_event"}
PULSE = re.compile(r"on_(?:\w*?)(monthly|bi_yearly|yearly|five_year|decade)(?:_random)?_pulse(\w*)")
TIMES = {"monthly": 12.0, "yearly": 1.0, "bi_yearly": 0.5, "five_year": 0.2, "decade": 0.1}      # im Jahr
CHEAP = re.compile(r"(?:has_\w*flag|is_ai|is_country_type|is_planet_class|has_origin|has_valid_civic|has_civic|is_homicidal|always|has_global_flag|is_scope_valid|is_capital|exists|has_ethic|is_same_value|years_passed)$")
EVENT_ID = re.compile(r"(?<![\w.])([A-Za-z_]\w*\.\d+)(?![\w.])")
GATE = 20                                        # so viel seltener läuft, was eine billige Bedingung davor hat, grob geschätzt
HEAVY, SOME = 20000, 1000                        # ab hier heißt das vermutete Gewicht hoch oder mittel


@dataclass
class World(sweepbase.World):
    runs: dict[str, float] = field(default_factory=dict)      # Event -> so oft im Jahr, über alle Reiche zusammen
    hooks: dict[str, str] = field(default_factory=dict)       # Event -> Auslöser, der es am häufigsten ruft
    types: dict[str, str] = field(default_factory=dict)       # Event -> Art
    game: dict[str, str] = field(default_factory=dict)        # Event -> Text im Grundspiel, wenn es dort dasselbe gibt


def size(name: str) -> int:
    """So viele Einträge geht every_X, any_X und so weiter durch. 0 = keine Schleife."""
    m = STEP.fullmatch(name)
    if not m or m[2] in ONCE or m[1] == "random" and m[2] == "list":
        return 0
    n = next((n for word, n in MANY if word in m[2]), 10)
    return max(1, n // 2) if m[1] == "any" else n             # any hört beim ersten Treffer auf


def loops(body: list, outer: int = 1, depth: int = 0, one: int = 0) -> tuple[int, list[str]]:
    """(größtes Produkt ineinander liegender Schleifen, ihre Namen). one: Der Block gehört zu random_X, das unter so vielen auswählt. Sein limit läuft für alle, der Rest nur für den einen, der drankommt."""
    best, names = (outer if depth else 0), []
    for k, v in body:
        if isinstance(v, list):
            n, now = size(k), outer
            if one and k not in ("limit", "weights"):
                now = max(1, outer // one)
            got, inside = loops(v, now * n if n else now, depth + bool(n), n if k.startswith("random_") and n else 0)
            if got > best:
                best, names = got, ([k] if n else []) + inside
    return best, names


def late(body: list) -> tuple[str, str] | None:
    """(teure Prüfung, billige dahinter) in demselben Block, in dem alles zutreffen muss."""
    for k, v in body:
        if not isinstance(v, list):
            continue
        if k in ("trigger", "limit", "potential", "allow", "AND"):
            heavy = ""
            for a, b in v:
                if isinstance(b, list) and STEP.fullmatch(a) and a.startswith(("any_", "count_")) and size(a) >= 15:
                    heavy = heavy or a
                elif heavy and isinstance(b, str) and CHEAP.fullmatch(a):
                    return heavy, a
        if got := late(v):
            return got
    return None


def pulses(files: dict[str, list[str]]) -> tuple[dict[str, float], dict[str, str]]:
    """Event -> wie oft im Jahr, und über welchen Auslöser."""
    runs, hooks = {}, {}
    for rel, lines in files.items():
        if not rel.startswith("common/on_actions/") or not rel.endswith(".txt"):
            continue
        for name, body, _, _ in parse("\n".join(lines)):
            m = PULSE.fullmatch(name)
            if not m or not isinstance(body, list):
                continue
            times = TIMES[m[1]] * (3000 if "colony" in name else 200 if m[2].startswith("_country") else 1)
            for k, v in body:
                for a, b in v if isinstance(v, list) and k in ("events", "random_events") else ():
                    if isinstance(b, str) and EVENT_ID.fullmatch(b.strip()) and times > runs.get(b, 0):
                        runs[b], hooks[b] = times, name
    return runs, hooks


def events(text: str) -> list[tuple[str, str, list, int, int]]:
    """[(ID, Art, Inhalt, erste Zeile, letzte Zeile)]"""
    out = []
    for kind, body, a, b in parse(text):
        if kind in TYPES and isinstance(body, list) and (i := next((v for k, v in body if k == "id" and isinstance(v, str)), "")):
            out.append((i, kind, body, a, b))
    return out


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex."""
    w = World({}, index.entries, ix.lines, variables(ix.lines))
    w.runs, w.hooks = pulses(ix.lines)
    for rel in sorted(ix.lines):
        if rel.startswith("events/") and rel.endswith(".txt") and rel not in ix.vanilla:
            for i, kind, body, a, b in events("\n".join(ix.lines[rel])):
                w.items.setdefault(i, Item(i, rel, a, b, body, i))
                w.types.setdefault(i, kind)
            try:                                             # dieselbe Datei im Grundspiel: Was dort genauso steht, ist nicht Sache der Mod
                there = (Path(game_root) / rel).read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            w.game |= {i: repr(body) for i, _, body, _, _ in events(there)}
    todo = list(w.runs)                                      # was ein solches Event ruft, läuft höchstens genauso oft, meistens viel seltener
    while todo:
        i = todo.pop()
        for x in calls(w.items[i].body) if i in w.items else ():
            if x in w.items and w.runs.get(x, 0) < w.runs[i] / 5:
                w.runs[x], w.hooks[x] = w.runs[i] / 5, w.hooks[i]
                todo.append(x)
    return w


def calls(body: list) -> set[str]:
    out: set[str] = set()
    for k, v in body:
        if isinstance(v, list):
            if k in TYPES:
                out |= {x for a, x in v if a == "id" and isinstance(x, str)}
            out |= calls(v)
    return out


def yes(body: list, name: str) -> bool:
    return any(k == name and v == "yes" for k, v in body)


def gated(body: list) -> bool:
    """Steht vor allem anderen eine billige Bedingung, die meistens nicht zutrifft? Dann läuft der Rest nur für wenige."""
    for k, v in body:
        if k in ("trigger", "pre_triggers") and isinstance(v, list):
            for a, b in v:
                if isinstance(b, list) and size(a):
                    return False                             # das Teure kommt schon vorher
                if isinstance(b, str) and CHEAP.fullmatch(a) and not a.startswith(("is_ai", "always", "is_scope_valid", "years_passed")):
                    return True
    return False


def writes(body: list) -> int:
    return sum(writes(v) if isinstance(v, list) else k == "log" for k, v in body)


def level(weight: float) -> str:
    return "hoch" if weight >= HEAVY else "mittel" if weight >= SOME else "niedrig"


def sure(w: World) -> list[Finding]:
    found: list[tuple[float, Finding]] = []

    def add(kind: str, t: Item, cause: str, weight: float, note: str, english: str):
        text = w.lines[t.file]
        found.append((weight, Finding(kind, t.key, cause, f"Vermutetes Gewicht: {level(weight)}. {note}. Quelle: {SOURCES[kind]}", english, f"{t.file}:{t.line}", MAYBE, spots=[(f"{t.file}:{t.line}", cards.excerpt(text, t.line, min(t.end, t.line + 25)), False)], clear=True)))
    for t in w.items.values():
        if w.game.get(t.key) == repr(t.body):
            continue
        kind, runs, hook = w.types[t.key], w.runs.get(t.key, 0.0), w.hooks.get(t.key, "")
        if not yes(t.body, "is_triggered_only"):
            if yes(t.body, "fire_only_once") and kind in ("country_event", "event") or any(k == "mean_time_to_happen" for k, _ in t.body) and kind == "event":
                pass
            else:
                many = TYPES[kind]
                add(ALWAYS, t, f"dauernd {t.key}", many * 36.0, f"Das Event hat kein is_triggered_only. Das Spiel prüft es immer wieder für alles, was es treffen könnte (rund {many})", "has no `is_triggered_only`, so the game keeps checking it for every possible scope")
        if not runs:
            continue
        few = gated(t.body)
        n, names = loops(t.body)
        runs = runs / GATE if few else runs
        if len(names) > 1 and n >= 400 and runs * n >= SOME:
            chain = " → ".join(names)
            add(LOOP, t, f"schleife {t.key}", runs * n, f"Läuft über {hook} und geht dabei Schleifen ineinander durch: {chain}", f"runs from `{hook}` and nests loops: `{'` > `'.join(names)}`")
        if got := late(t.body):
            add(LATE, t, f"reihenfolge {t.key}", runs * size(got[0]), f"Läuft über {hook}. In einer Bedingung steht {got[0]} vor {got[1]}. Andersherum entfiele die teure Prüfung oft", f"runs from `{hook}`: `{got[0]}` is checked before the cheap `{got[1]}`")
        if kind in FIRST and any(k == "trigger" for k, _ in t.body) and not any(k == "pre_triggers" for k, _ in t.body) and runs >= 100 and not few:
            add(FAST, t, f"vorprüfung {t.key}", runs, f"Läuft über {hook} und hat Bedingungen, aber keine pre_triggers", f"runs from `{hook}` and has a trigger but no `pre_triggers`")
        if (k := writes(t.body)) and runs * k >= 500:
            add(LOG, t, f"log {t.key}", runs * k / 10, f"Läuft über {hook} und schreibt an {k} Stellen ins game.log", f"runs from `{hook}` and has {k} `log` lines")
    return [f for _, f in sorted(found, key=lambda x: (-x[0], x[1].key))]


def said(w: World, lang: str, key: str) -> str:
    return sweepbase.said(w, lang, key)


def tell(w: World, t: Item) -> str:
    return f"Eintrag: {t.key} ({t.file})\n" + sweepbase.short(t.body)[:2000]


def excused(w, item, letter: str) -> bool:
    return False

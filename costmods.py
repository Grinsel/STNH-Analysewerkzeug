"""
Bereich „Kosten ohne Wirkung“ der Großprüfung (sweep.py), ohne KI: Modifikatoren für Kosten, Unterhalt und Ertrag, die im Tooltip stehen, aber vielleicht nichts tun (Regel R12).

Was etwas kostet, rechnet das Spiel über die Wirtschaftskategorie (common/economic_categories). Aus ihr entstehen die Namen, die wirklich zählen: <Kategorie>_cost_mult und so weiter.
  STATION  shipclass_X_build_cost_mult für eine Station des Bergbaus oder der Forschung. Ihr Preis folgt der Kategorie ihres Bauteils. Einmal im Spielstand nachgezählt
  GAME     dasselbe für militärische Stationen. Hier könnte der Wert wirken, das zeigt erst das Spiel
  UNKNOWN  keine Kategorie erzeugt den Namen, er ist nirgends definiert, und das Grundspiel benutzt ihn nie
Immer nur ein Verdacht: Als sicher gilt es erst mit einem nachgezählten Wert im Spielstand. Dass das Grundspiel etwas anderes benutzt, ist ein Hinweis, kein Beweis: Auch dort stehen wirkungslose Werte.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import cards
import sweepbase
from sweepbase import MAYBE, Finding, Item, parse, variables

NAME, ENGLISH = "Kosten ohne Wirkung", "Modifier"
STATION, GAME, UNKNOWN = KINDS = ("Angezeigt, wirkt aber nicht", "Erst im Spiel prüfen", "Unbekannter Modifikator")
CHECKS: dict = {}                                # keine Fragen an die lokale KI: Ob ein Wert eingerechnet wird, steht in keiner Codestelle
CONTEXT = """Es geht um Modifikatoren für Kosten, Unterhalt (upkeep) und Ertrag (produces). Der Preis folgt der Wirtschaftskategorie in common/economic_categories: Aus ihr entstehen <Kategorie>_cost_mult, <Kategorie>_<Rohstoff>_cost_mult und so weiter, aber nur, was dort unter generate_mult_modifiers steht.
Dass ein Modifikator im Tooltip mit Namen und Wert erscheint, beweist nicht, dass er wirkt. Auch im Grundspiel stehen wirkungslose Werte. Sicher ist nur, was im Spielstand nachgezählt wurde."""
CLASS = re.compile(r"(shipclass_\w+?)_build_cost_mult")
USED = re.compile(r"(?<![\w:@$|.])([A-Za-z]\w*_(?:cost|upkeep|produces)_mult)\s*=\s*(?![{\s])")
CIVIL = ("shipclass_mining_station", "shipclass_research_station")
SKIP = ("common/scripted_modifiers/", "common/economic_categories/", "common/scripted_loc/")


@dataclass
class World(sweepbase.World):
    places: list = field(default_factory=list)               # (Modifikator, Eintrag, Datei, Zeile), nur aus der Mod
    made: set[str] = field(default_factory=set)              # klein: von einer Kategorie erzeugt oder als eigener Modifikator definiert
    game: set[str] = field(default_factory=set)              # klein: benutzt auch das Grundspiel irgendwo
    categories: dict[str, Item] = field(default_factory=dict)
    prices: dict[str, list[str]] = field(default_factory=dict)      # Schiffsklasse -> Kategorien ihrer Bauteile


def entries(lines: dict[str, list[str]], folder: str) -> dict[str, Item]:
    out = {}
    for rel in sorted(lines):
        if rel.startswith(folder) and rel.endswith(".txt"):
            for key, body, a, b in parse("\n".join(lines[rel])):
                if isinstance(body, list):
                    out[key] = Item(key, rel, a, b, body, key)
    return out


def names_of(category: Item, resources: list[str]) -> set[str]:
    """Alle Modifikatoren, die aus einer Kategorie entstehen."""
    out: set[str] = set()

    def both(stem: str, what: str):
        out.add(f"{stem}_{what}_mult")
        out.update(f"{stem}_{r}_{what}_mult" for r in resources)
    for k, v in category.body:
        if k == "generate_mult_modifiers" and isinstance(v, list):
            for _, what in v:
                if isinstance(what, str):
                    both(category.key, what)
        elif (m := re.fullmatch(r"triggered_(cost|upkeep|produces)_modifier", k)) and isinstance(v, list):
            for a, key in v:
                if a == "key" and isinstance(key, str):
                    both(key, m[1])
    return {x.lower() for x in out}


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex."""
    w = World({}, index.entries, ix.lines, variables(ix.lines))
    w.categories = entries(ix.lines, "common/economic_categories/")
    resources = list(entries(ix.lines, "common/strategic_resources/"))
    w.made = {k.lower() for k in entries(ix.lines, "common/scripted_modifiers/")}
    for c in w.categories.values():
        w.made |= names_of(c, resources)
    for t in entries(ix.lines, "common/ship_sizes/").values():
        cls = next((v for k, v in t.body if k == "class" and isinstance(v, str)), "")
        got = [x for k, v in t.body if k == "resources" and isinstance(v, list) for a, x in v if a == "category" and isinstance(x, str)]
        w.prices[cls] = list(dict.fromkeys(w.prices.get(cls, []) + got))
    for sub in ("common", "events"):
        for p in sorted((Path(game_root) / sub).rglob("*.txt")):
            try:
                text = p.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            if "_mult" in text:
                w.game |= {m.lower() for line in text.splitlines() if "_mult" in line for m in USED.findall(line.split("#", 1)[0])}
    for rel, lines in ix.lines.items():
        if rel in ix.vanilla or not rel.startswith("common/") or not rel.endswith(".txt") or rel.startswith(SKIP):
            continue
        hits = [(m, n) for n, line in enumerate(lines, 1) if "_mult" in line for m in USED.findall(line.split("#", 1)[0])]
        wanted = [(m, n) for m, n in hits if m.lower() not in w.made and (CLASS.fullmatch(m) or m.lower() not in w.game)]
        if not wanted:
            continue
        tops = [(k, a, b, body if isinstance(body, list) else []) for k, body, a, b in parse("\n".join(lines))]
        for m, n in wanted:
            k, a, b, body = next((x for x in tops if x[1] <= n <= x[2]), (rel.rpartition("/")[2], n, n, []))
            if k.startswith("@"):
                continue
            w.items.setdefault(k, Item(k, rel, a, b, body, k))
            w.places.append((m, k, rel, n))
    return w


def _instead(w: World, cls: str) -> tuple[str, str, Item | None]:
    """(deutsch, englisch, Kategorie): womit sich der Preis ändern ließe."""
    for name in w.prices.get(cls, ()):
        c = w.categories.get(name)
        if c is None:
            continue
        if f"{name}_cost_mult".lower() in w.made:
            return f"Der Preis folgt der Kategorie {name}, wirken müsste also {name}_cost_mult. Den gibt es", f"the price follows the economic category `{name}`, so `{name}_cost_mult` should work", c
        return (f"Der Preis folgt der Kategorie {name}. Sie erzeugt keinen Modifikator für Kosten, umbenennen allein reicht also nicht: Bei ihr fehlt cost in generate_mult_modifiers",
                f"the price follows the economic category `{name}`, which has no `cost` in `generate_mult_modifiers`. Renaming alone is not enough", c)
    return "Zu welcher Kategorie der Preis gehört, ließ sich nicht feststellen", "its economic category could not be found", None


def sure(w: World) -> list[Finding]:
    out = []
    files: dict[tuple[str, str], list[str]] = {}
    for m, key, rel, _ in w.places:
        files.setdefault((m, key), []).append(rel)
    for m, key, rel, line in w.places:
        twice = len(set(files[m, key])) > 1
        text = w.lines[rel]
        spots = [(f"{rel}:{line}", cards.excerpt(text, max(1, line - 4), line + 4), False)]
        note, english, kind = f"{m} stammt aus keiner Wirtschaftskategorie, ist nirgends definiert, und das Grundspiel benutzt ihn nie. Vielleicht kennt das Spiel ihn gar nicht", f"`{m}` comes from no economic category, is not defined and never used by the base game", UNKNOWN
        if c := CLASS.fullmatch(m):
            de, en, category = _instead(w, c[1])
            station = c[1].endswith("_station")
            if station and c[1] not in CIVIL:
                de = f"Die Preise dieser Bauteile folgen den Kategorien {', '.join(w.prices.get(c[1], ())) or '?'}"
                en = f"the prices follow the economic categories `{'`, `'.join(w.prices.get(c[1], ()))}`"
            if station:
                kind = STATION if c[1] in CIVIL else GAME
            if station or m.lower() in w.game:
                note = f"{m} steht im Tooltip. {de}" + ("" if kind == STATION else ". Ob der Wert hier trotzdem wirkt, ist ungeprüft")
                english = f"`{m}` shows in the tooltip but probably does nothing: {en}" if kind == STATION else f"`{m}` may do nothing, not checked in the game yet: {en}"
            if category:
                spots.append((f"{category.file}:{category.line}", cards.excerpt(w.lines[category.file], category.line, category.end), False))
            if not station and m.lower() in w.game:          # andere Schiffe: Das Grundspiel macht es genauso
                continue
        if there := w.shelf.spot(rel.rpartition("/")[0], key) if w.shelf else None:
            if m in there.text:
                note += ". Im Grundspiel steht es an derselben Stelle genauso"
                english += ". The base game has the same line here"
                spots.append((there.place, there.text, True))
        if twice:
            note += ". Der Eintrag steht in mehreren Dateien der Mod, im Spiel gilt nur einer davon"
            english += " (defined in more than one file of the mod, only one of them applies)"
        out.append(Finding(kind, key, m if kind == UNKNOWN else f"{m} {key}", note, english, f"{rel}:{line}", MAYBE, spots=spots, clear=True))
    return out


def said(w: World, lang: str, key: str) -> str:
    return sweepbase.said(w, lang, key)


def tell(w: World, t: Item) -> str:
    """Ändert sich der Eintrag, wird neu gefragt."""
    return f"Eintrag: {t.key} ({t.file})\n" + sweepbase.short(t.body)[:1200]


def excused(w, item, letter: str) -> bool:
    return False

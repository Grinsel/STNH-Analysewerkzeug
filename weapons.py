"""
Bereich „Waffen“ der Großprüfung (sweep.py): alle weapon_component_template der Mod.

Die Kampfwerte stehen nicht im Skript, sondern in weapon_components.csv und mutation_weapon_components.csv im selben Ordner, außer bei Waffen, die
ihre Werte selbst nennen (damage = …). Name: der Schlüssel der Waffe, sonst ihr component_set. Beschreibung: component_set mit _DESC.

S, M, L und die Stufen einer Waffe gehören zusammen (component_set, upgrades_to) und kommen in dasselbe Häppchen.
Was schwächer aussieht als erwartet, ist immer nur ein Verdacht: Es kann so gewollt sein.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import sweepbase
from sweepbase import TEXT, Finding, Item, MAYBE, NUMBER, check_text, parse, said, short, variables

NAME, ENGLISH = "Waffen", "Weapon"
FOLDER = "common/component_templates/"
TABLES = ("weapon_components.csv", "mutation_weapon_components.csv")
WERTE, VERWEIS, ICON, STUFE, GROESSE = "Werte", "Gibt es nicht", "Icon", "Stufe", "Größe"
KINDS = (TEXT, WERTE, VERWEIS, ICON, STUFE, GROESSE)
SKIPPED = "Unsichtbare Waffen, ihre Texte und Icons werden nicht geprüft: {}."
SIZES = ("point_defence", "small", "medium", "large", "extra_large", "titanic")
SPRITE = re.compile(r'\bname\s*=\s*"?(GFX_[^\s"{}#=]+)')
WEAKER = .9                                      # erst unter 90 % des Vorgängers gilt eine Waffe als schwächer
SHOWN = (("min_damage", "Schaden mindestens"), ("max_damage", "Schaden höchstens"), ("cooldown", "Nachladen in Tagen"), ("range", "Reichweite"), ("accuracy", "Treffsicherheit"), ("tracking", "Zielverfolgung"),
         ("shield_damage", "Faktor gegen Schilde"), ("armor_damage", "Faktor gegen Panzerung"), ("hull_damage", "Faktor gegen Rumpf"), ("shield_penetration", "Anteil durch Schilde"), ("armor_penetration", "Anteil durch Panzerung"))


@dataclass
class World(sweepbase.World):
    values: dict[str, dict[str, float]] = field(default_factory=dict)      # Waffe -> Spalte -> Wert
    alone: set[str] = field(default_factory=set)                           # Zeilen der Tabelle ohne Waffe
    every: set[str] = field(default_factory=set)                           # alle Bauteile, auch die des Grundspiels
    techs: set[str] = field(default_factory=set)
    sprites: set[str] = field(default_factory=set)
    game: set[str] = field(default_factory=set)                            # Waffen, die im Grundspiel Kampfwerte haben
    before: dict[str, Item] = field(default_factory=dict)                  # Waffe -> die Stufe davor


def one(t: Item, name: str) -> str:
    return next((v for v in t.get(name) if isinstance(v, str)), "")


def table(text: str) -> dict[str, tuple[int, dict[str, float]]]:
    """Schlüssel -> (Zeile, Spalte -> Zahl). Die Spalten nennt die Zeile, die mit „key“ beginnt."""
    head, out = [], {}
    for no, line in enumerate(text.splitlines(), 1):
        cells = [c.strip() for c in line.split(";")]
        if not cells[0] or cells[0].startswith("#"):
            continue
        if cells[0].lower() == "key":
            head = [c.lower() for c in cells]
        elif head:
            out.setdefault(cells[0], (no, {h: float(c) for h, c in zip(head[1:], cells[1:]) if NUMBER.fullmatch(c)}))
    return out


def read(root: Path, name: str) -> str:
    try:
        return (Path(root) / FOLDER / name).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def sprites(*roots) -> set[str]:
    out = set()
    for root in roots:
        for p in (Path(root) / "interface").rglob("*.gfx"):
            try:
                out.update(SPRITE.findall(p.read_text(encoding="utf-8-sig", errors="replace")))
            except OSError:
                continue
    return out


def weapons(files: dict[str, list[str]]) -> tuple[dict[str, Item], set[str]]:
    """(Waffen, Schlüssel aller Bauteile)"""
    out, every = {}, set()
    for rel, lines in files.items():
        if rel.startswith(FOLDER) and rel.endswith(".txt"):
            for name, body, a, b in parse("\n".join(lines)):
                if isinstance(body, list) and (key := next((v for k, v in body if k == "key" and isinstance(v, str)), "")):
                    every.add(key)
                    if name == "weapon_component_template":
                        out[key] = Item(key, rel, a, b, body, key)
    return out, every


def families(items: dict[str, Item]) -> None:
    """base: gemeinsame Kennung von Größen und Stufen einer Waffe, tier: die wievielte Stufe."""
    up = {k: k for k in items}

    def root(k: str) -> str:
        while up[k] != k:
            up[k] = up[up[k]]
            k = up[k]
        return k
    sets: dict[str, str] = {}
    for k, t in items.items():
        for other in (sets.setdefault(s, k) if (s := one(t, "component_set")) else k, n if (n := one(t, "upgrades_to")) in items else k):
            a, b = root(k), root(other)
            if a != b:
                up[max(a, b)] = min(a, b)
    for k, t in items.items():
        t.base = root(k)


def make(lines: dict[str, list[str]], vanilla: set[str], texts: dict, tables: list[str], found_sprites: set[str], game: set[str]) -> World:
    mine, _ = weapons({rel: x for rel, x in lines.items() if rel not in vanilla})
    every, parts = weapons(lines)
    rows: dict[str, tuple[str, int, dict[str, float]]] = {}
    for name, text in zip(TABLES, tables):
        for key, (no, values) in table(text).items():
            rows.setdefault(key, (FOLDER + name, no, values))
    w = World(dict(mine), texts, lines, variables(lines), values={k: v for k, (_, _, v) in rows.items()}, every=parts, sprites=found_sprites, game=game)
    w.techs = {m[1] for rel, x in lines.items() if rel.startswith("common/technology/") for line in x if (m := re.match(r"\s*([\w.\-]+)\s*=\s*\{", line))}
    for key, (rel, no, _) in rows.items():
        if key not in parts:
            w.alone.add(key)
            w.items[key] = Item(key, rel, no, no, [], key)
    families(mine)
    for t in mine.values():
        if (n := one(t, "upgrades_to")) in mine and n != t.key:
            w.before.setdefault(n, t)
    for t in mine.values():                                  # wie viele Stufen davor
        seen, at = {t.key}, t
        while (at := w.before.get(at.key)) and at.key not in seen:
            seen.add(at.key)
        t.tier = len(seen)
    w.skipped = sum(hidden(t) for t in mine.values())
    return w


def build(ix, index, game_root: Path) -> World:
    mod, game = Path(ix.s.mod_root), Path(game_root)
    return make(ix.lines, ix.vanilla, index.entries, [read(mod, n) or read(game, n) for n in TABLES], sprites(game, mod), {k for n in TABLES for k in table(read(game, n))})


# --------------------------------------------------------------------------
# Ohne KI
# --------------------------------------------------------------------------

def hidden(t: Item) -> bool:
    return one(t, "hidden") == "yes"


def inline(t: Item) -> bool:
    """Nennt die Waffe ihre Werte selbst?"""
    return bool(t.get("damage"))


def name_key(w: World, t: Item) -> str:
    """Schlüssel, unter dem der Name wirklich steht."""
    has = lambda k: k and any(w.text(x, k) is not None for x in ("english", "german"))
    return next((k for k in (t.key, one(t, "component_set")) if has(k)), t.key)


def desc_key(w: World, t: Item) -> str:
    """Schlüssel der Beschreibung, leer, wenn es keine gibt."""
    return next((k for base in (one(t, "component_set"), t.key) if base for k in (base + "_DESC", base + "_desc") if any(w.text(x, k) is not None for x in ("english", "german"))), "")


def power(v: dict[str, float]) -> float:
    """Schaden je Tag, Trefferchance eingerechnet, über Schilde, Panzerung und Rumpf gemittelt."""
    days = v.get("cooldown", 0) + (v.get("min_windup", 0) + v.get("max_windup", 0)) / 2
    against = [v[k] for k in ("shield_damage", "armor_damage", "hull_damage") if k in v]
    return (v.get("min_damage", 0) + v.get("max_damage", 0)) / 2 * v.get("accuracy", 1) * (sum(against) / len(against) if against else 1) / (days or 1)


def prerequisites(t: Item) -> list[str]:
    return [v for block in t.get("prerequisites") if isinstance(block, list) for k, v in block if not k and isinstance(v, str)]


def _number(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def compared(w: World, t: Item, other: Item, kind: str, de: str, en: str) -> list[Finding]:
    a, b = w.values.get(other.key), w.values.get(t.key)
    if not a or not b or not power(a) or power(b) >= WEAKER * power(a):
        return []
    return [Finding(kind, t.key, t.key, f"{de} {other.key}: {_number(power(b))} statt {_number(power(a))} Schaden je Tag, Trefferchance eingerechnet. Das kann gewollt sein.",
                    f"weaker than {en} `{other.key}`: {power(b):.2f} instead of {power(a):.2f} damage per day (accuracy included), may be intended", level=MAYBE)]


def sure(w: World) -> list[Finding]:
    out: list[Finding] = []
    for key in sorted(w.alone):
        out.append(Finding(WERTE, key, f"zeile {key}", "Zeile in der Wertetabelle, aber keine Waffe mit diesem Namen. Vielleicht ein Rest, vielleicht ein Tippfehler im Namen.", f"`{key}` has values but there is no such weapon", level=MAYBE))
    sizes: dict[str, dict[str, Item]] = {}
    for t in w.items.values():
        if t.key in w.alone:
            continue
        if t.key not in w.values and not inline(t):
            lost = t.key in w.game                           # die Tabelle der Mod ersetzt die des Grundspiels ganz
            out.append(Finding(WERTE, t.key, f"werte {t.key}", "Keine Kampfwerte: Die Waffe steht in keiner Wertetabelle und nennt selbst keine." + (" Im Grundspiel hat sie welche, die Tabelle der Mod ersetzt die des Grundspiels." if lost else ""),
                               f"`{t.key}` has no combat values in the tables and none in the script" + (", the base game has a row for it, but the mod's table replaces that file" if lost else "")))
        v = w.values.get(t.key, {})
        if v.get("min_damage", 0) > v.get("max_damage", 0):
            out.append(Finding(WERTE, t.key, f"schaden {t.key}", f"Mindestschaden {_number(v['min_damage'])} liegt über dem Höchstschaden {_number(v['max_damage'])}.", f"min damage {v['min_damage']:g} is above max damage {v['max_damage']:g}", level=MAYBE))
        for tech in prerequisites(t):
            if tech not in w.techs:
                out.append(Finding(VERWEIS, t.key, f"tech {tech}", f"Die Technologie {tech} gibt es nicht, die Waffe lässt sich nie erforschen.", f"prerequisite `{tech}` does not exist"))
        if (n := one(t, "upgrades_to")) and n not in w.every:
            out.append(Finding(VERWEIS, t.key, f"stufe {n}", f"Nächste Stufe {n} gibt es nicht.", f"upgrades_to `{n}` does not exist"))
        if not hidden(t):
            if w.sprites and (icon := one(t, "icon")).startswith("GFX_") and icon not in w.sprites:
                out.append(Finding(ICON, t.key, f"icon {icon}", f"Das Icon {icon} gibt es nicht.", f"icon `{icon}` is not defined"))
            out += check_text(w, t, name_key(w, t), "Der Name", True)
            if d := desc_key(w, t):
                out += check_text(w, t, d, "Die Beschreibung", True)
        if t.key in w.before:
            out += compared(w, t, w.before[t.key], STUFE, "Schwächer als die Stufe davor,", "the previous tier")
        if (s := one(t, "component_set")) and one(t, "size") in SIZES:
            sizes.setdefault(s, {}).setdefault(one(t, "size"), t)
    for group in sizes.values():
        row = [group[s] for s in SIZES if s in group]
        for small, big in zip(row, row[1:]):
            out += compared(w, big, small, GROESSE, "Schwächer als die kleinere Ausführung", "the smaller size")
    seen: set[tuple] = set()
    return [f for f in out if (f.kind, f.key, f.cause) not in seen and not seen.add((f.kind, f.key, f.cause))]


# --------------------------------------------------------------------------
# Für die lokale KI
# --------------------------------------------------------------------------

CHECKS = {
    "A": ("Text und Werte", "Widerspricht die Beschreibung den Werten? Zum Beispiel „stark gegen Schilde“, aber der Faktor gegen Schilde liegt unter 1, oder „große Reichweite“ bei der kürzesten der Gruppe.", "text does not match the combat values"),
    "B": ("Falsche Waffe", "Beschreibt der Text erkennbar eine andere Waffenart als der Name, zum Beispiel einen Torpedo bei einem Strahl?", "description belongs to another weapon"),
}
CONTEXT = """Es geht um Schiffswaffen. Die Faktoren gegen Schilde, Panzerung und Rumpf sind Vielfache: 1 ist normal, 0.5 halb so viel, 1.5 anderthalbmal so viel.
„Anteil durch Schilde“ 1 heißt: Der Schaden geht ganz an den Schilden vorbei.
Normal und kein Fehler: Ein Text, der nur eine Geschichte erzählt und nichts über Stärken sagt. Ob eine Waffe gut ausbalanciert ist, wird nicht gefragt."""


def asks(w: World, t: Item) -> bool:
    """Gibt es etwas zu fragen? Ohne Beschreibung oder ohne Werte nicht. Größen mit demselben Text und denselben Faktoren zählen einmal."""
    if t.key in w.alone or hidden(t) or not (d := desc_key(w, t)) or not w.values.get(t.key):
        return False
    if "first" not in w.low:
        firsts: dict[tuple, str] = {}
        for x in w.items.values():
            if x.key not in w.alone and not hidden(x) and (k := desc_key(w, x)) and (v := w.values.get(x.key)):
                firsts.setdefault((said(w, "english", k), *(v.get(c) for c, _ in SHOWN[6:])), x.key)
        w.low["first"] = set(firsts.values())
    return t.key in w.low["first"]


def tell(w: World, t: Item) -> str:
    v, name, d = w.values.get(t.key, {}), name_key(w, t), desc_key(w, t)
    out = [f"Schlüssel: {t.key}", f"Name: {said(w, 'english', name)} | {said(w, 'german', name)}", f"Größe: {one(t, 'size')}, Art: {one(t, 'type')}"]
    for lang, label in (("english", "Beschreibung (Englisch)"), ("german", "Beschreibung (Deutsch)")):
        if d and (text := said(w, lang, d)):
            out.append(f"{label}: {text[:700]}")
    out.append("Werte: " + (", ".join(f"{label} {v[c]:g}" for c, label in SHOWN if c in v) if v else "im Skript" if inline(t) else "keine"))
    if mods := [short(b, (), 1) for k, b in t.body if k.endswith("modifier") and isinstance(b, list)]:
        out.append("Dazu: " + "; ".join(mods)[:300])
    return "\n".join(out)


def excused(w: World, t: Item, letter: str) -> bool:
    """Ohne Beschreibung gibt es keinen Widerspruch."""
    return not desc_key(w, t)

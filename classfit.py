"""
Passt es zusammen? Wer eine Anführereigenschaft bekommt, ob er sie haben darf und ob es sie gibt. Gehört zum Bereich „Anführereigenschaften“ (traits.py), ohne KI.

  given   jede Stelle, an der die Mod eine Eigenschaft vergibt: create_leader mit seiner Klasse, add_trait und Verwandte
  sure    R1  create_leader mit fester Klasse vergibt eine Eigenschaft, die diese Klasse nicht haben darf
          R2  vergebene Eigenschaft, die nirgends definiert ist. Eine auskommentierte Definition zählt nicht, eine Datei der Mod ersetzt die gleichnamige des Grundspiels ganz
  doubt   R3 bis R7, immer nur ein Verdacht. Was im Grundspiel genauso ist, fehlt
          R3  die nächste Stufe gilt für weniger Klassen als die davor          R4  die Bedingung schließt einen Teil der Klassen ganz aus
          R5  add_trait dort, wo die Klasse feststeht, passt nicht dazu         R6  die ganze Wirkung nützt einer erlaubten Klasse nichts
          R7  das Symbol zeigt eine Klasse, für die sie nicht gilt
Kampfwerte beim Forscher sind kein Widerspruch: Die Erkundungsschiffe der Mod zählen als Wissenschaftsschiffe und haben Waffen.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import scanner
from levelup import SUBCLASS, holds, many, one
from sweepbase import MAYBE, SURE, Finding, Item

KLASSE, FEHLT = "Passt nicht zur Klasse", "Gibt es nicht"
SAME = {"general": "commander", "admiral": "commander"}      # alte Namen, das Spiel nimmt sie noch
NAMES = {"commander": ("Kommandant", "a commander"), "official": ("Beamter", "an official"), "scientist": ("Forscher", "a scientist"), "legend": ("legendärer Anführer", "a legend")}
ONLY = {"commander": "Kommandanten", "official": "Beamte", "scientist": "Forscher", "legend": "legendäre Anführer"}
GIVES = re.compile(r"add_(?:\w+_)?trait(?:_\w+)?")
CHANCE = re.compile(r"random_\w+")                          # random_traits, random_common …: Das Spiel sucht selbst aus
PLAIN = re.compile(r"[A-Za-z_]\w*")
PLAYED = ("commander", "official", "scientist")             # legendäre Anführer haben eine dieser Aufgaben
STAY = {"if", "else", "else_if", "hidden_effect", "random_list", "while", "switch", "random", "custom_tooltip", "tooltip"}      # Blöcke, in denen es weiter um denselben Anführer geht
# Was nur einem Einsatz nützt: Flotten und Armeen führt kein Beamter, Armeen kein Forscher. Flotten schon: Erkundungsschiffe der Mod haben Waffen
FLEET, ARMY = re.compile(r"(?:ship|ships|shipclass|shipsize|fleet|fleets|weapon|command_limit|science_ship)_"), re.compile(r"(?:army|armies)_")
SKIP = ("common/traits/", "common/name_lists/", "common/random_names/")


@dataclass(frozen=True)
class Given:
    trait: str
    file: str
    line: int                                    # Zeile von create_leader oder add_trait
    cls: str = ""                                # Klasse, so wie sie dasteht. Leer außerhalb von create_leader
    name: str = ""                               # Name des Anführers


def tree(lines: list[str]) -> list[tuple[str, object, int]]:
    """Skript als [(Name, Wert oder Liste, Zeile)], ineinander. sweepbase.parse kennt nur die Zeilen der obersten Einträge."""
    toks, at = scanner.tokenize("\n".join(lines))
    top: list = []
    stack, now, i = [], top, 0
    while i < len(toks):
        tok, line = toks[i], at[i]
        i += 1
        if tok == "}":
            now = stack.pop() if stack else top
        elif tok == "{":
            new: list = []
            now.append(("", new, line))
            stack.append(now)
            now = new
        elif i < len(toks) and toks[i] in ("=", "<", ">", "<=", ">=", "!=", "=="):
            i += 1
            if i < len(toks) and toks[i] == "{":
                i += 1
                new = []
                now.append((scanner.unquote(tok), new, line))
                stack.append(now)
                now = new
            elif i < len(toks) and toks[i] != "}":
                now.append((scanner.unquote(tok), scanner.unquote(toks[i]), line))
                i += 1
        else:
            now.append(("", scanner.unquote(tok), line))
    return top


def walk(body: list):
    todo = [iter(body)]
    while todo:
        x = next(todo[-1], None)
        if x is None:
            todo.pop()
            continue
        yield x
        if isinstance(x[1], list):
            todo.append(iter(x[1]))


def value(body: list, name: str) -> str:
    """Einfacher Wert, oder bei name = { key = … } der Schlüssel."""
    for k, v, _ in body:
        if k == name:
            return v if isinstance(v, str) else next((x for a, x, _ in v if a == "key" and isinstance(x, str)), "")
    return ""


def given(files: dict[str, list[str]]) -> list[Given]:
    """files: nur Dateien der Mod. Was erst beim Spielen feststeht ($CLASS$, random_common), fehlt."""
    out = []
    for rel, lines in files.items():
        if not rel.endswith(".txt") or rel.startswith(SKIP) or not any("create_leader" in x or "trait" in x for x in lines):
            continue
        for k, v, line in walk(tree(lines)):
            if k == "create_leader" and isinstance(v, list):
                cls, name = value(v, "class"), value(v, "name")
                out += [Given(x, rel, line, cls, name) for a, b, _ in v if a == "traits" and isinstance(b, list) for _, x, _ in b if isinstance(x, str) and _real(x)]
            elif GIVES.fullmatch(k):
                out += [Given(x, rel, line) for x in ([v] if isinstance(v, str) else [y for a, y, _ in v if a.lower() == "trait" and isinstance(y, str)]) if _real(x)]
    return out


def _real(name: str) -> bool:
    return PLAIN.fullmatch(name) is not None and name not in ("yes", "no") and not CHANCE.fullmatch(name)


def defined(files: dict[str, list[str]]) -> set[str]:
    """Alle Eigenschaften, auch die von Spezies, klein geschrieben. files: Mod und was vom Grundspiel daneben noch geladen wird."""
    return {k.lower() for rel, lines in files.items() if rel.startswith("common/traits/") and "documentation" not in rel for k, v, _ in tree(lines) if k and isinstance(v, list)}


def copied(files, game_root: Path) -> set[str]:
    """Dateien der Mod, die es unter demselben Namen auch im Grundspiel gibt: Von dort übernommen, vieles darin läuft in der Mod vielleicht nie."""
    return {rel for rel in files if (Path(game_root) / rel).is_file()}


def sure(w, every: dict[str, Item], places: list[Given], known: set[str], old: set[str]) -> list[Finding]:
    """every: alle Anführereigenschaften, known: alle definierten Eigenschaften, old: Dateien aus dem Grundspiel."""
    out, missing = [], {}
    for g in places:
        t = every.get(g.trait)
        if t is None:
            if g.trait.lower() not in known:
                missing.setdefault(g.trait, []).append(g)
            continue
        cls, may = SAME.get(g.cls, g.cls), many(t, "leader_class")
        if cls not in NAMES or not may or cls in may or "all" in may:
            continue
        w.ghosts.setdefault(t.key, t)                        # falls sie nur im Grundspiel steht
        who = w.text("english", g.name) or g.name or "?"
        only = lambda n: [x if n else ONLY[x] for x in may if x in NAMES] or may
        out.append(Finding(KLASSE, t.key, f"klasse {t.key} {cls}", f"{who} wird als {NAMES[cls][0]} angelegt, die Eigenschaft ist aber nur für {' · '.join(only(0))}",
                           f"`create_leader` makes {who} {NAMES[cls][1]}, but this trait is only for: {', '.join(only(1))}", f"{g.file}:{g.line}"))
    for name, gs in missing.items():
        w.ghosts[name] = Item(name, gs[0].file, gs[0].line, gs[0].line, [], name)
        # Nur in übernommenen Dateien: vielleicht erreicht die Mod die Stelle nie
        level = MAYBE if all(g.file in old for g in gs) else SURE
        out += [Finding(FEHLT, name, f"undefiniert {name}", f"{name} wird hier vergeben, ist aber nirgends definiert" + (". Die Datei stammt aus dem Grundspiel, vielleicht wird die Stelle nie erreicht" if g.file in old else ""),
                        f"`{name}` is given here but not defined anywhere" + (" (file taken over from the base game)" if g.file in old else ""), f"{g.file}:{g.line}", level) for g in gs]
    return out


# --------------------------------------------------------------------------
# Nur ein Verdacht
# --------------------------------------------------------------------------

def classes(t: Item | None) -> set[str]:
    got = {SAME.get(x, x) for x in many(t, "leader_class")} if t else set()
    return set(NAMES) if "all" in got else got & set(NAMES)


def shut(t: Item | None, traits: dict[str, Item]) -> set[str]:
    """Klassen, die leader_class erlaubt, die Bedingung in leader_potential_add aber nie. Ganz abgeschaltet (always = no) hat nichts mit der Klasse zu tun."""
    if not t:
        return set()
    asked = [b for b in t.get("leader_potential_add") if isinstance(b, list)]
    if any(holds(b, {}, set(), set()) is False for b in asked):
        return set()
    subs = {k: classes(x) for k, x in traits.items() if one(x, "leader_trait_type") == SUBCLASS}
    return {c for c in classes(t) & set(PLAYED) if any(holds(b, {"leader_class": c}, set(), {k for k, may in subs.items() if c not in may}) is False for b in asked)}


def useless(t: Item | None) -> set[str]:
    """Klassen, bei denen keine einzige Wirkung je gilt. Sobald etwas dabei ist, das überall wirken kann oder nicht zu deuten ist, keine."""
    if not t:
        return set()
    where: set[str] = set()
    for k, v in t.body:
        if k in ("triggered_desc", "ai_weight", "selectable_weight", "leader_potential_add", "species_potential_add", "opposites", "replace_traits", "allowed_ethics", "allowed_origins", "forbidden_origins", "allowed_archetypes", "prerequisites", "leader_class", "initial"):
            continue
        if k == "inline_script":
            if not (isinstance(v, list) and any(a == "script" and str(x).startswith("trait/icon") for a, x in v) or str(v).startswith("trait/icon")):
                return set()
        elif k in ("fleet_modifier", "triggered_fleet_modifier"):
            where.add("fleet")
        elif k in ("army_modifier", "triggered_army_modifier"):
            where.add("army")
        elif k == "modifier" and isinstance(v, list):
            for name, _ in v:
                where.add("fleet" if FLEET.match(name) else "army" if ARMY.match(name) else "?")
        elif isinstance(v, list) or k in ("ftl_inhibitor", "fleet_specialization_tag", "immortal_leaders", "custom_tooltip", "custom_tooltip_with_modifiers"):
            return set()                                     # im Rat, auf Planeten, beim Anführer selbst, über ein Skript …
    if not where or "?" in where:
        return set()
    return classes(t) & ({"official"} | ({"scientist"} if where == {"army"} else set()))


def icon(t: Item) -> str:
    """Klasse, die das Symbol zeigt, leer = keine bestimmte."""
    for k, v in t.body:
        if k == "inline_script" and isinstance(v, list) and any(a == "script" and str(x).startswith("trait/icon") for a, x in v):
            said = next((x for a, x in v if a == "CLASS" and isinstance(x, str)), "")
            return SAME.get(said, said)
    return ""


def later(files: dict[str, list[str]]) -> list[tuple[str, str, int, str]]:
    """[(Eigenschaft, Datei, Zeile, Klasse)]: add_trait, wo das Skript die Klasse schon festgelegt hat. Nach change_leader_class zählt die neue."""
    out = []

    def limits(body) -> set[str]:
        """Klassen, die eine Bedingung verlangt, leer = sagt nichts."""
        got: set[str] = set()
        for k, v, _ in body:
            if k == "leader_class" and isinstance(v, str):
                got = {SAME.get(v, v)}
            elif k == "OR" and isinstance(v, list) and v and all(a == "leader_class" and isinstance(x, str) for a, x, _ in v):
                got = got or {SAME.get(x, x) for _, x, _ in v}
        return got
    for rel, lines in files.items():
        if not rel.endswith(".txt") or rel.startswith(SKIP) or not any("leader_class" in x or "create_leader" in x for x in lines):
            continue
        todo: list[tuple[list, set[str]]] = [(tree(lines), set())]
        while todo:
            body, now = todo.pop()
            for k, v, _ in body:
                if k == "limit" and isinstance(v, list):
                    now = limits(v) or now
            for k, v, line in body:
                if k == "change_leader_class":
                    said = v if isinstance(v, str) else value(v, "class") or value(v, "leader_class")
                    now = {SAME.get(said, said)}
                elif GIVES.fullmatch(k) and now and now <= set(NAMES):
                    out += [(x, rel, line, " ".join(sorted(now))) for x in ([v] if isinstance(v, str) else [y for a, y, _ in v if a.lower() == "trait" and isinstance(y, str)]) if _real(x)]
                if isinstance(v, list) and k != "limit":
                    if k == "create_leader":
                        said = SAME.get(value(v, "class"), value(v, "class"))
                        todo += [(b, {said} if said in NAMES else set()) for a, b, _ in v if a == "effect" and isinstance(b, list)]
                    else:
                        todo.append((v, now if k.lower() in STAY or not k or k.isdigit() else set()))
    return out


def doubt(w, every: dict[str, Item], old: dict[str, Item], places: list[tuple[str, str, int, str]]) -> list[Finding]:
    out = []
    word = lambda cs, n=0: (" · " if not n else ", ").join((ONLY[c] if not n else c) for c in NAMES if c in cs)
    for t in w.items.values():
        was = old.get(t.key)
        gives = "no" in t.get("randomized")
        before = [every[x] for x in many(t, "replace_traits") if x in every]
        if len(before) == 1 and not gives and (lost := (classes(before[0]) - classes(t)) if classes(t) else set()):
            wasb = old.get(before[0].key)
            if not (was and wasb and classes(wasb) - classes(was) == lost):
                out.append(Finding(KLASSE, t.key, f"stufe {t.base}", f"Die Stufe davor ({before[0].key}) gilt auch für {word(lost)}, diese nicht mehr. Sie bleiben dort stehen", f"the tier before (`{before[0].key}`) is open to {word(lost, 1)}, this one is not", level=MAYBE))
        if (never := shut(t, every)) and never != shut(was, old):
            out.append(Finding(KLASSE, t.key, f"bedingung {t.base}", f"Gilt laut leader_class auch für {word(never)}, ihre Bedingung schließt sie aber immer aus", f"`leader_class` allows {word(never, 1)}, but its conditions can never be met by them", level=MAYBE))
        if not gives and "yes" not in t.get("starting_ruler_trait") and not t.get("force_councilor_trait") and (vain := useless(t)) and vain != useless(was):
            out.append(Finding(KLASSE, t.key, f"nutzlos {t.base}", f"Nützt {word(vain)} nichts: Alles daran wirkt nur in Flotten oder Armeen, die sie nicht führen", f"has no use for {word(vain, 1)}: every effect needs a fleet or army they never lead", level=MAYBE))
        shown = icon(t)
        if shown in NAMES and classes(t) and shown not in classes(t) and not (was and icon(was) == shown and shown not in classes(was)):
            out.append(Finding(KLASSE, t.key, f"symbol {t.base}", f"Das Symbol zeigt {word({shown})}, sie gilt aber nur für {word(classes(t))}", f"the icon shows {word({shown}, 1)}, but the trait is only for {word(classes(t), 1)}", level=MAYBE))
    for name, rel, line, cls in places:
        t = every.get(name)
        now = set(cls.split())
        if t and classes(t) and not now & classes(t):
            w.ghosts.setdefault(t.key, t)
            out.append(Finding(KLASSE, t.key, f"später {t.key} {cls}", f"Wird hier vergeben, wo nur {word(now)} gemeint sind, gilt aber nur für {word(classes(t))}", f"is added here to {word(now, 1)}, but it is only for {word(classes(t), 1)}", f"{rel}:{line}", MAYBE))
    return out

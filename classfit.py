"""
Passt es zusammen? Wer eine Anführereigenschaft bekommt, ob er sie haben darf und ob es sie gibt. Gehört zum Bereich „Anführereigenschaften“ (traits.py), ohne KI.

  given   jede Stelle, an der die Mod eine Eigenschaft vergibt: create_leader mit seiner Klasse, add_trait und Verwandte
  sure    R1  create_leader mit fester Klasse vergibt eine Eigenschaft, die diese Klasse nicht haben darf
          R2  vergebene Eigenschaft, die nirgends definiert ist. Eine auskommentierte Definition zählt nicht, eine Datei der Mod ersetzt die gleichnamige des Grundspiels ganz
Kampfwerte beim Forscher sind kein Widerspruch: Die Erkundungsschiffe der Mod zählen als Wissenschaftsschiffe und haben Waffen.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import scanner
from levelup import many
from sweepbase import MAYBE, SURE, Finding, Item

KLASSE, FEHLT = "Passt nicht zur Klasse", "Gibt es nicht"
SAME = {"general": "commander", "admiral": "commander"}      # alte Namen, das Spiel nimmt sie noch
NAMES = {"commander": ("Kommandant", "a commander"), "official": ("Beamter", "an official"), "scientist": ("Forscher", "a scientist"), "legend": ("legendärer Anführer", "a legend")}
ONLY = {"commander": "Kommandanten", "official": "Beamte", "scientist": "Forscher", "legend": "legendäre Anführer"}
GIVES = re.compile(r"add_(?:\w+_)?trait(?:_\w+)?")
CHANCE = re.compile(r"random_\w+")                          # random_traits, random_common …: Das Spiel sucht selbst aus
PLAIN = re.compile(r"[A-Za-z_]\w*")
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
        if cls not in NAMES or not may or cls in may:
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

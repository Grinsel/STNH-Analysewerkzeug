"""
Wirkt eine Änderung erst in einem neuen Spiel? Der Reiter „Mod-Versionen“ und der Haken am Fall fragen hier nach.

  need          Schild zu einer geänderten Definition: sicher (Karte), wahrscheinlich (Reiche, Startsysteme, Ursprünge, Events beim Start) oder nichts
  start_events  Events, die nur beim Spielstart laufen
  scenario      zwei Fassungen einer Karte zusammengefasst, sie ist ein einziger Block mit über tausend Systemen

Steht nichts da, heißt das nur: Das Werkzeug weiß es nicht. Es behauptet nie, ein altes Spiel reiche.
"""
from __future__ import annotations

import re
from pathlib import Path

SURE, MAYBE = "Neues Spiel nötig", "Wahrscheinlich neues Spiel nötig"
CALL = re.compile(r"(?<![\w.])id\s*=\s*\"?([A-Za-z_]\w*\.\d+)")
LISTED = re.compile(r"(?<![\w.])([A-Za-z_]\w*\.\d+)(?![\w.])")
SAID = re.compile(r"\bnew (?:game|save|campaign|playthrough)\b|\bneue[sn]? (?:Spiel|Kampagne|Partie)\b|\bneuer (?:Spielstand|Durchgang)\b", re.I)
SIGN = "🆕"                                      # vor dem Status in „Meldungen“
SHOWN = 40                                       # so viele Systeme je Gruppe werden genannt


def said(text: str) -> bool:
    """Schreibt jemand, dass es ein neues Spiel braucht?"""
    return SAID.search(text) is not None


def need(path: str, name: str, *blocks: str, start: frozenset | set = frozenset()) -> tuple[str, str]:
    """(Schild, Grund) zu einer geänderten Definition."""
    if path.startswith("map/"):
        return SURE, "Karte"
    if path.startswith("prescripted_countries/"):
        return MAYBE, "vorgegebenes Reich"
    if path.startswith("common/solar_system_initializers/"):
        return MAYBE, "Startsystem"
    if path.startswith("common/governments/civics/") and any(re.search(r"\bis_origin\s*=\s*yes\b", b) for b in blocks):
        return MAYBE, "Ursprung"
    if path.startswith("events/") and name in start:
        return MAYBE, "Event beim Spielstart"
    return "", ""


def advice(flag: bool, begun: str, now: str) -> str:
    """Satz zum Nachtesten. begun: Mod-Version, mit der der Spielstand begann, leer = unbekannt."""
    if not flag or begun and begun == now:
        return ""
    return f"Dieser Spielstand begann mit {begun}. Zum Nachtesten ein neues Spiel starten." if begun else "Zum Nachtesten ein neues Spiel starten."


def _code(text: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def start_events(on_actions: dict[str, str], events: dict[str, str], others: set[str] = frozenset()) -> set[str]:
    """on_actions: Name -> Block, events: ID -> Block, others: Events, die sonst irgendwo gerufen werden.
    Ergebnis: Was beim Spielstart läuft oder von dort gerufen wird, und von nirgendwo sonst."""
    calls = {e: set(CALL.findall(_code(b))) - {e} for e, b in events.items()}
    first, late = set(), set(others)
    for name, block in on_actions.items():
        got = set(LISTED.findall(_code(block)))
        if name.startswith("on_game_start"):
            first |= got
        else:
            late |= got
    found, todo = set(), [e for e in first if e in events]
    while todo:
        e = todo.pop()
        if e not in found:
            found.add(e)
            todo += [x for x in calls[e] if x in events]
    callers: dict[str, set[str]] = {}
    for e, to in calls.items():
        for x in to:
            callers.setdefault(x, set()).add(e)
    out = [e for e in found if e in late or callers.get(e, set()) - found]      # läuft auch später
    while out:
        e = out.pop()
        if e in found:
            found.discard(e)
            out += [x for x in calls[e] if x in found]
    return found


def read_start_events(mod: Path, definitions) -> set[str]:
    """Aus dem Mod-Ordner. definitions(Text) -> Name -> Block."""
    text = lambda f: f.read_text(encoding="utf-8-sig", errors="replace")
    actions: dict[str, str] = {}
    events: dict[str, str] = {}
    others: set[str] = set()
    for f in sorted((mod / "common").rglob("*.txt")):
        try:
            t = text(f)
        except OSError:
            continue
        if f.parent.name == "on_actions":
            for name, block in definitions(t).items():
                name = re.sub(r" \(\d+\)$", "", name)
                actions[name] = actions.get(name, "") + "\n" + block
        elif "id" in t:
            others |= set(CALL.findall(_code(t)))
    for f in sorted((mod / "events").rglob("*.txt")):
        try:
            events |= definitions(text(f))
        except OSError:
            continue
    return start_events(actions, events, others)


# --------------------------------------------------------------------------
# Karten
# --------------------------------------------------------------------------

def _inner(text: str) -> tuple[dict[str, str], list[str]]:
    """(System-ID -> Block, alles andere) aus einer Karte."""
    systems, rest, depth, buf = {}, [], 0, []
    for line in text.splitlines():
        code = re.sub(r'"[^"\n]*"', '""', line).split("#", 1)[0]
        if depth == 0 or depth == 1 and not buf and not re.match(r"\s*\w+\s*=\s*\{", code):
            if code.strip():
                rest.append(" ".join(line.split("#", 1)[0].split()))
            depth = max(0, depth + code.count("{") - code.count("}"))
            continue
        buf.append(line)
        depth = max(0, depth + code.count("{") - code.count("}"))
        if depth <= 1:
            block = re.sub(r"\s*=\s*", " = ", " ".join("\n".join(x.split("#", 1)[0] for x in buf).split()))
            m = re.match(r"system = \{.*?\bid = \"?([\w.\-]+)\"?", block)
            if m:
                systems[m[1]] = block
            else:
                rest.append(block)
            buf = []
    return systems, rest


def _part(block: str, key: str) -> str:
    """Wert hinter key, bei einer Klammer mit allem darin."""
    m = re.search(rf"\b{key} = ", block)
    if not m:
        return ""
    if not block[m.end():].startswith("{"):
        return re.match(r'"[^"]*"|\S+', block[m.end():])[0].strip('"')
    depth = 0
    for i in range(m.end(), len(block)):
        depth += {"{": 1, "}": -1}.get(block[i], 0)
        if not depth:
            return block[m.end():i + 1]
    return block[m.end():]


def scenario(old: str, new: str) -> tuple[str, str]:
    """(Kurzfassung, Einzelheiten). Beides leer, wenn sich nur Kommentare oder Leerzeichen unterscheiden."""
    (a, rest_a), (b, rest_b) = _inner(old), _inner(new)
    name = lambda i, s: f"{i}" + (f" {n}" if (n := _part(s[i], "name") or _part(s[i], "initializer")) else "")
    both = [i for i in b if i in a and a[i] != b[i]]
    moved = [i for i in both if _part(a[i], "position") != _part(b[i], "position")]
    groups = (("Systeme neu", [name(i, b) for i in b if i not in a]), ("Systeme entfernt", [name(i, a) for i in a if i not in b]),
              ("Systeme verschoben", [name(i, b) for i in moved]), ("Systeme sonst geändert", [name(i, b) for i in both if i not in moved]))
    left = [x for x in rest_b if x not in set(rest_a)], [x for x in rest_a if x not in set(rest_b)]
    short = [f"{label}: {len(got)}" for label, got in groups if got] + ([f"andere Angaben: {len(left[0]) + len(left[1])}"] if any(left) else [])
    text = [f"{label} ({len(got)}): " + ", ".join(got[:SHOWN]) + (f" … (+{len(got) - SHOWN})" if len(got) > SHOWN else "") for label, got in groups if got]
    text += [f"- {x[:200]}" for x in left[1][:SHOWN]] + [f"+ {x[:200]}" for x in left[0][:SHOWN]]
    return ", ".join(short), "\n".join(text)

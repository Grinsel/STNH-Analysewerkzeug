"""
Stufenaufstieg der Anführer, gehört zum Bereich „Anführereigenschaften“ (traits.py). Texte, Wirkung und Gewicht prüft traits.py selbst.

Bei jeder Stufe wählt der Spieler eine Eigenschaft, ab Stufe 4 die Unterklasse, ab Stufe 8 die Bestimmung (LEADER_… in common/defines). Gefragt wird hier:
Führt replace_traits lückenlos von Stufe zu Stufe? Bleibt irgendwo die Auswahl leer, auch bei Undine und Borg? Kann eine Eigenschaft nie erscheinen?

Bedingungen lassen sich ohne Spiel nur zum Teil ausrechnen: wahr, falsch oder unbekannt. Unbekanntes zählt immer zugunsten der Mod. Gemeldet wird nur,
was sicher falsch ist, und auch das als Verdacht: Es kann an anderer Stelle geregelt sein.
"""
from __future__ import annotations

import re

from sweepbase import MAYBE, Finding, Item

AUFSTIEG = "Aufstieg"
SUBCLASS, VETERAN, DESTINY = "subclass", "veteran", "destiny"
COMMON = {"has_paragon_dlc": "yes", "is_hero": "no", "is_heir": "no", "exists": "owner"}
# Name -> was für dieses Reich feststeht
EMPIRES = {"gewöhnliches Reich": COMMON | {"is_gestalt": "no", "is_assimilator": "no", "is_undine_empire": "no", "is_machine_empire": "no", "has_synthetic_drone_authority": "no", "is_hive_empire": "no"},
           "Undine": COMMON | {"is_undine_empire": "yes", "is_assimilator": "no", "is_machine_empire": "no", "has_synthetic_drone_authority": "no"},
           "Borg": COMMON | {"is_assimilator": "yes", "is_undine_empire": "no", "has_authority": "auth_cybernetic_consciousness"}}
SCOPES = {"owner", "from", "root", "this", "prev"}       # dieselben Bedingungen für das Reich dahinter
CHOICES = 2                                      # DEFAULT_TRAIT_OPTIONS_ON_LEVEL_UP
CLASSES = ("commander", "official", "scientist")
NAMES = {"commander": "Kommandanten", "official": "Beamte", "scientist": "Forscher"}


def one(t: Item, name: str) -> str:
    return next((v for v in t.get(name) if isinstance(v, str)), "")


def many(t: Item, name: str) -> list[str]:
    return [x for v in t.get(name) for x in ([v] if isinstance(v, str) else [y for _, y in v if isinstance(y, str)])]


def holds(body, facts: dict[str, str], has: set[str], known: set[str], how: str = "AND") -> bool | None:
    """True, False oder None = lässt sich hier nicht sagen. has: Eigenschaften des Anführers, known: Unterklassen, bei denen auch „hat er nicht“ feststeht."""
    got: list[bool | None] = []
    for k, v in body:
        low = k.lower()
        if isinstance(v, list):
            if low in ("or", "and", "nor", "nand", "not"):
                got.append(holds(v, facts, has, known, k.upper()))
            elif low in SCOPES:
                got.append(holds(v, facts, has, known))
            else:
                got.append(None)
        elif k in ("has_trait", "has_leader_trait"):
            got.append(True if v in has else False if v in known else None)
        elif k == "leader_class" and k in facts:             # ein Anführer hat genau eine Klasse
            got.append(facts[k] == v)
        elif k == "always":
            got.append(v == "yes")
        elif k in facts and k != "exists":
            same = facts[k] == v
            got.append(same if v in ("yes", "no") or same else None)
        elif k == "exists" and v == "owner":
            got.append(True)
        else:
            got.append(None)
    if how in ("AND", "NAND"):
        out = False if False in got else None if None in got else True
    else:
        out = True if True in got else None if None in got else False
    return out if how in ("AND", "OR") or out is None else not out


def can(t: Item, facts: dict[str, str], cls: str, has: set[str], known: set[str]) -> bool:
    """Könnte die Eigenschaft hier angeboten werden?"""
    facts = facts | {"leader_class": cls}
    for k, v in ((k, v) for b in t.get("leader_potential_add") if isinstance(b, list) for k, v in b):
        if k == "leader_class" and v != cls:
            return False
    return cls in many(t, "leader_class") and all(holds(b, facts, has, known) is not False for b in t.get("leader_potential_add") if isinstance(b, list))


def offered(t: Item, weight) -> bool:
    """Kommt sie in die zufällige Auswahl?"""
    return one(t, "randomized") != "no" and weight(t) != 0


def _chains(traits: dict[str, Item]) -> list[Finding]:
    """Führt replace_traits lückenlos von Stufe zu Stufe?"""
    out = []
    for t in traits.values():
        before = many(t, "replace_traits")
        for x in before:
            if x not in traits:
                out.append(Finding(AUFSTIEG, t.key, f"ersetzt {x}", f"Ersetzt {x}, das gibt es nicht. Diese Stufe ist so nicht zu erreichen.", f"replaces `{x}`, which does not exist"))
            elif lost := [c for c in many(t, "leader_class") if c in CLASSES and c not in many(traits[x], "leader_class")] if len(before) == 1 else []:
                out.append(Finding(AUFSTIEG, t.key, f"klasse {t.key}", f"Gilt auch für {', '.join(NAMES[c] for c in lost)}, die Stufe davor ({x}) aber nicht. Für sie ist diese Stufe nicht zu erreichen.",
                                   f"is open to {', '.join(lost)}, but the tier before (`{x}`) is not", level=MAYBE))
        if m := re.fullmatch(r"(.+)_(\d+)", t.key):
            n = int(m[2])
            lower = f"{m[1]}_{n - 1}" if n > 2 else m[1]
            if n > 1 and lower in traits and not before and one(t, "leader_trait_type") == one(traits[lower], "leader_trait_type"):
                out.append(Finding(AUFSTIEG, t.key, f"kette {t.key}", f"Heißt wie Stufe {n} von {m[1]}, ersetzt die Stufe davor aber nicht (replace_traits fehlt). Ein Anführer könnte beide haben.",
                                   f"looks like tier {n} but has no replace_traits for `{lower}`", level=MAYBE))
    return out


def _choice(traits: dict[str, Item], weight) -> list[Finding]:
    """Gibt es auf jeder Stufe etwas zu wählen?"""
    out, subs = [], {k for k, t in traits.items() if one(t, "leader_trait_type") == SUBCLASS}
    if not subs:                                             # ohne Unterklassen gibt es auch keinen solchen Aufstieg
        return []
    pool: dict[str, list[Item]] = {}
    for t in traits.values():
        if offered(t, weight) and not many(t, "replace_traits"):
            pool.setdefault(one(t, "leader_trait_type"), []).append(t)
    for empire, facts in EMPIRES.items():
        for cls in CLASSES:
            mine = [t for t in pool.get(SUBCLASS, []) if can(t, facts, cls, set(), subs)]
            early = [t for t in pool.get("", []) if can(t, facts, cls, set(), subs)]
            anchor = next((t.key for t in mine or early), "")
            if not anchor:
                continue
            if len(early) < CHOICES:
                out.append(Finding(AUFSTIEG, anchor, f"früh {empire} {cls}", f"{empire}, {NAMES[cls]}: Vor der Unterklasse gibt es nur {len(early)} wählbare Eigenschaften, das Spiel zeigt {CHOICES}.", f"{cls}s have only {len(early)} trait options before the subclass ({empire})", level=MAYBE))
            if not mine:
                out.append(Finding(AUFSTIEG, anchor, f"unterklasse {empire} {cls}", f"{empire}, {NAMES[cls]}: Auf Stufe 4 gibt es keine Unterklasse zu wählen.", f"no subclass available for {cls}s ({empire})", level=MAYBE))
            for s in mine:
                for kind, least, what, en in ((VETERAN, CHOICES, "Veteranen-Eigenschaften", "veteran traits"), (DESTINY, 1, "Bestimmungen ab Stufe 8", "destiny traits")):
                    n = sum(can(t, facts, cls, {s.key}, subs) for t in pool.get(kind, []))
                    if n < least:
                        out.append(Finding(AUFSTIEG, s.key, f"{kind} {empire} {s.key} {cls}", f"{empire}, {NAMES[cls]} mit dieser Unterklasse: {n} {what} zu wählen.", f"only {n} {en} for this subclass ({empire}, {cls})", level=MAYBE))
    return out


GESTALT = {"Gestaltbewusstsein": COMMON | {"is_gestalt": "yes", "is_assimilator": "no", "is_undine_empire": "no"}}
SPECIAL = re.compile(r"is_?\w*_?leader", re.I)              # is_medical_leader, isBajoranReligiousLeader …: trifft nur auf besondere Anführer zu


def weighed(t: Item, facts: dict[str, str], known: set[str], vars_: dict[str, str]) -> bool:
    """Hat die KI für diese Unterklasse noch ein Gewicht über 0? Was sich nicht sagen lässt, zählt als ja."""
    for v in t.get("ai_weight"):
        if isinstance(v, str):
            return vars_.get(v, v) not in ("0", "0.0")
        for k, x in v:
            if k in ("weight", "base") and isinstance(x, str) and vars_.get(x, x) in ("0", "0.0"):
                return False
            if k == "modifier" and isinstance(x, list) and any(a == "factor" and isinstance(b, str) and vars_.get(b, b) in ("0", "0.0") for a, b in x):
                if holds([(a, b) for a, b in x if a != "factor"], facts, set(), known) is True:
                    return False
    return True


def seats(traits: dict[str, Item], vars_: dict[str, str]) -> dict[tuple[str, str, bool], str]:
    """(Reich, Klasse, im Rat?) -> eine Unterklasse dieser Klasse, wenn für einen gewöhnlichen Anführer keine mit Gewicht übrig bleibt."""
    subs = {k: t for k, t in traits.items() if one(t, "leader_trait_type") == SUBCLASS}
    asked = {k for t in subs.values() for b in t.get("leader_potential_add") + t.get("ai_weight") if isinstance(b, list) for k in _asked(b) if SPECIAL.fullmatch(k) and k != "is_pool_leader"}
    out = {}
    for empire, facts in (EMPIRES | GESTALT).items():
        for cls in CLASSES:
            mine = [t for t in subs.values() if cls in many(t, "leader_class")]
            for seat in (True, False):
                now = facts | dict.fromkeys(asked, "no") | {"is_councilor": "yes" if seat else "no"}
                there = [t for t in mine if can(t, now, cls, set(), set(traits))]      # gar keine: Das meldet schon _choice
                if there and not any(weighed(t, now | {"leader_class": cls}, set(traits), vars_) for t in there):
                    out[empire, cls, seat] = mine[0].key
    return out


def _asked(body) -> list[str]:
    return [x for k, v in body for x in ([k] + _asked(v) if isinstance(v, list) else [k])]


def _seats(traits: dict[str, Item], vars_: dict[str, str], old, old_vars: dict[str, str]) -> list[Finding]:
    same = seats(old, old_vars) if isinstance(old, dict) else {}
    out = []
    for (empire, cls, seat), key in seats(traits, vars_).items():
        if (empire, cls, seat) not in same:
            where, en = ("im Rat", "on the council") if seat else ("ohne Sitz im Rat", "without a council seat")
            out.append(Finding(AUFSTIEG, key, f"gewicht {empire} {cls} {seat}", f"{empire}, {NAMES[cls]} {where}: Für die KI hat keine passende Unterklasse ein Gewicht über 0. Vielleicht bekommen sie auf Stufe 4 keine.",
                               f"for the AI no subclass is left with a weight above 0: {cls}s {en} ({empire})", level=MAYBE))
    return out


def _never(traits: dict[str, Item], mentioned: set[str], old) -> list[Finding]:
    """Eigenschaften, die niemand je bekommen kann."""
    out, subs = [], {k: t for k, t in traits.items() if one(t, "leader_trait_type") == SUBCLASS}
    for t in traits.values():
        if t.key in mentioned or one(t, "starting_ruler_trait") == "yes" or t.get("force_councilor_trait") or t.get("ethic_destiny_trait"):
            continue
        if one(t, "randomized") == "no":
            rest = t.key in old                              # eine einzige Zeile für alle: Es ist dieselbe Ursache
            out.append(Finding(AUFSTIEG, t.key, "nie, aus dem Grundspiel" if rest else f"nie {t.base}", "Kommt nie in die Auswahl (randomized = no), und kein Skript vergibt sie." + (" Sie stammt aus dem Grundspiel, die Mod hat wohl die Stelle ersetzt, die sie vergibt." if rest else ""),
                               "is never offered (randomized = no) and no script grants it" + (", probably a leftover from the base game" if rest else ""), level=MAYBE))
        elif t.get("leader_potential_add") and one(t, "leader_trait_type") != SUBCLASS:
            classes = [c for c in many(t, "leader_class") if c in CLASSES]
            if classes and not any(can(t, facts, c, {s}, set(subs)) for facts in ({}, *EMPIRES.values()) for c in classes for s in (*(k for k, x in subs.items() if c in many(x, "leader_class")), "-")):
                out.append(Finding(AUFSTIEG, t.key, f"nie {t.base}", "Kann nie erscheinen: Ihre Bedingungen passen zu keiner Unterklasse ihrer Anführerklasse.", "can never appear, its conditions fit no subclass of its leader class", level=MAYBE))
    return out


def mentions(lines: dict[str, list[str]], traits: dict[str, Item]) -> set[str]:
    """Eigenschaften, die irgendwo vergeben oder genannt werden, auch zusammengesetzt (leader_trait_$NAME$) oder von einer anderen Eigenschaft."""
    word, built, out = re.compile(r"[A-Za-z_]\w+"), set(), set()
    for rel, x in lines.items():
        if not rel.startswith("common/traits/"):
            for line in x:
                if "trait" in line or "subclass" in line:
                    code = line.split("#", 1)[0]
                    out.update(w for w in word.findall(code) if w in traits)
                    if "$" in code:
                        built.update(m for m in re.findall(r"[\w$]*(?:trait|subclass)_[\w$]*", code) if "$" in m)
    for m in built:
        rx = re.compile("".join(re.escape(p) if n % 2 == 0 else r"\w+" for n, p in enumerate(re.split(r"\$(\w+)\$", m))))
        out.update(k for k in traits if rx.fullmatch(k))

    def walk(body, own):
        for k, v in body:
            if isinstance(v, list):
                if k not in ("opposites", "replace_traits"):
                    walk(v, own)
            elif v in traits and v != own:
                out.add(v)
    for t in traits.values():
        walk(t.body, t.key)
    return out


def sure(traits: dict[str, Item], lines: dict[str, list[str]], weight, old=(), vars_: dict[str, str] | None = None, old_vars: dict[str, str] | None = None) -> list[Finding]:
    """weight(Eigenschaft) -> Grundgewicht, None = unbekannt. old: Eigenschaften, die es im Grundspiel auch gibt"""
    return _chains(traits) + _choice(traits, weight) + _seats(traits, vars_ or {}, old, old_vars or {}) + _never(traits, mentions(lines, traits), old)

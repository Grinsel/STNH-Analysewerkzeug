"""
Bereich „Traditionen“ der Großprüfung (sweep.py): Traditionen, ihre Kategorien und die Aufstiegsvorteile (ascension_perks).

Eine Tradition hat oft Varianten je Reich (tradition_swap). inherit_name / inherit_effects = no heißt: Die Variante bringt Namen und Wirkung selbst mit.
Ohne eigene Wirkung kann eine Tradition trotzdem etwas tun: Andere Skripte fragen nach ihr. Darum ist „keine Wirkung“ immer nur ein Verdacht.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import sweepbase
from civics import ONLY_AI, closed, collect, cut, modifier_key, modifiers
from sweepbase import CODE, MAYBE, SURE, TEXT, Finding, Item, acting, check_text, said, short, variables

NAME, ENGLISH = "Traditionen", "Tradition"
FOLDERS = {"common/traditions/": "Tradition", "common/tradition_categories/": "Kategorie", "common/ascension_perks/": "Aufstiegsvorteil"}
TRADITION, CATEGORY, PERK = FOLDERS.values()
WIRKUNG, VERWEIS, LEER, VARIANTE, UNBEKANNT = "Keine Wirkung", "Gibt es nicht", "Leerer Tooltip", "Variante", "Modifikator"
KINDS = (TEXT, WIRKUNG, VERWEIS, LEER, VARIANTE, UNBEKANNT)
NOISE = ("ai_weight", "weight", "possible", "potential", "trigger", "on_modify", "tree_template", "inherit_icon", "swap_type", "icon", "sort_order", "traditions", "desc", "description")
GIVES = re.compile(r"modifier$|^on_enabled$|^on_disabled$|^unlocks|^resources$|^on_|^effect$")
ASKED = re.compile(r"\bhas_(?:active_)?(?:tradition|ascension_perk|tradition_perk)\s*=\s*\"?(\w+)|\b(?:TRADITION|PERK|AP)\w*\s*=\s*\"?(\w+)|\b(?:tradition|ascension_perk)\s*=\s*\"?((?:tr|ap)_\w+)")
TIPS = ("custom_tooltip", "custom_tooltip_with_modifiers", "description")


@dataclass
class World(sweepbase.World):
    sort: dict[str, str] = field(default_factory=dict)                 # Schlüssel -> Art, siehe FOLDERS
    every: dict[str, str] = field(default_factory=dict)                # dasselbe, auch für das Grundspiel
    used: dict[str, list[str]] = field(default_factory=dict)           # Schlüssel -> Dateien, in denen etwas davon abhängt
    where: dict[str, list[str]] = field(default_factory=dict)          # Tradition -> Kategorien, in denen sie steht
    known: set[str] = field(default_factory=set)                       # Wörter aus den Skripten des Grundspiels, und eigene Modifikatoren
    game: dict[str, Item] = field(default_factory=dict)                # dieselben Einträge im Grundspiel


def every(files: dict[str, list[str]]) -> dict[str, tuple[str, Item]]:
    return {k: (sort, t) for folder, sort in FOLDERS.items() for k, t in collect(files, folder).items()}


def names(body, name: str) -> list[str]:
    """Namen aus „name = x“ oder „name = { a b }“"""
    out = []
    for k, v in body:
        if k == name:
            out += [v] if isinstance(v, str) else [x for kk, x in v if not kk and isinstance(x, str)]
    return out


def swaps(t: Item) -> list[Item]:
    """Varianten als eigene Einträge"""
    out = []
    for block in t.get("tradition_swap") + t.get("ascension_perk_swap"):
        if isinstance(block, list) and (name := next((v for k, v in block if k == "name" and isinstance(v, str)), "")):
            out.append(Item(name, t.file, t.line, t.end, [x for x in block if x[0] != "name"], t.key))
    return out


def make(lines: dict[str, list[str]], vanilla: set[str], texts: dict, game: dict[str, list[str]]) -> World:
    mine, all_ = every({rel: x for rel, x in lines.items() if rel not in vanilla}), every(lines)
    on = {k: t for k, (_, t) in mine.items() if not closed(t.body)}
    w = World(on, texts, lines, variables(lines), sort={k: mine[k][0] for k in on}, every={k: s for k, (s, _) in all_.items()})
    w.skipped = len(mine) - len(on)
    w.game = {k: t for k, (_, t) in every(game).items()}
    for k, (sort, t) in all_.items():
        if sort == CATEGORY:
            for x in names(t.body, "traditions") + names(t.body, "adoption_bonus") + names(t.body, "finish_bonus"):
                w.where.setdefault(x, []).append(k)
    swapped = {s.key: t.key for t in on.values() for s in swaps(t)}
    for rel, x in lines.items():
        if not rel.endswith(".txt") or rel.startswith(ONLY_AI):
            continue
        asked: dict[int, list[str]] = {}
        for no, line in enumerate(x, 1):
            if "tr_" in line or "ap_" in line:
                if hit := [n for m in ASKED.finditer(line.split("#", 1)[0]) if (n := next(g for g in m.groups() if g)) in on or n in swapped]:
                    asked[no] = hit
        for no in sorted(acting(x, set(asked))) if asked else ():
            for n in asked[no]:
                if rel not in w.used.setdefault(n, []):
                    w.used[n].append(rel)
    word = re.compile(r"[A-Za-z_]\w+")
    for rel, x in game.items():
        if rel.startswith(("common/", "events/")):
            for line in x:
                if "_" in line:
                    w.known.update(word.findall(line.split("#", 1)[0]))
    for rel, x in lines.items():
        if rel.startswith("common/scripted_modifiers/"):
            w.known.update(m[1] for line in x if (m := re.match(r"\s*(\w+)\s*=\s*\{", line)))
    return w


def build(ix, index, game_root) -> World:
    from pathlib import Path
    game = {}
    for sub in ("common", "events"):
        for p in sorted((Path(game_root) / sub).rglob("*.txt")):
            game[p.relative_to(game_root).as_posix()] = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    return make(ix.lines, ix.vanilla, index.entries, game)


# --------------------------------------------------------------------------
# Ohne KI
# --------------------------------------------------------------------------

def gives(t: Item) -> bool:
    """Steht im Eintrag selbst eine Wirkung?"""
    return bool(modifiers(t)) or any(GIVES.search(k) and not k.endswith("modifier") and v for k, v in t.body)


def blank(w: World, key: str) -> bool:
    """Gibt es den Text, und zeigt er nichts?"""
    got = [w.text(x, key) for x in ("english", "german")]
    return any(x is not None for x in got) and not any(CODE.sub("", x or "").strip() for x in got)      # „\\n“ allein ist auch nichts


def tips(t: Item) -> list[str]:
    return list(dict.fromkeys(v for k, v in t.body if k in TIPS and isinstance(v, str) and v))


def descriptions(t: Item) -> list[str]:
    """Texte aus desc = x und desc = { trigger … text = x }"""
    out = []
    for v in t.get("desc") + t.get("description"):
        out += [v] if isinstance(v, str) else [x for k, x in v if k == "text" and isinstance(x, str)]
    return list(dict.fromkeys(out))


def _texts(w: World, item: Item, t: Item, what: str) -> list[Finding]:
    """Name, Beschreibung und Tooltips eines Eintrags oder einer Variante."""
    out = []
    if t is item or "no" in t.get("inherit_name"):
        out += check_text(w, item, t.key, f"Der Name {what}".strip(), not item.key.endswith(("_adopt", "_finish")))      # die heißen im Spiel wie ihre Kategorie
    for key in descriptions(t) or [t.key + "_desc"]:
        out += check_text(w, item, key, f"Die Beschreibung {what}".strip(), bool(descriptions(t)))
    for key in tips(t):
        if blank(w, key):
            if gives(t) and "custom_tooltip" in [k for k, v in t.body if v == key]:
                seen = modifiers(t) or [k for k, v in t.body if GIVES.search(k) and v]
                n = len(seen)
                out.append(Finding(LEER, item.key, f"leer {t.key}", f"Der Tooltip {what} ist leer ({key}) und verdeckt {n} Wirkung{'en' if n > 1 else ''}: {', '.join(seen[:3])}.".replace("  ", " "),
                                   f"`{t.key}` uses the empty tooltip `{key}`, its effects are not shown", level=MAYBE))
        else:
            out += check_text(w, item, key, f"Der Tooltip {what}".strip(), True)
    return out


def sure(w: World) -> list[Finding]:
    out: list[Finding] = []
    for t in w.items.values():
        sort, level = w.sort[t.key], MAYBE if t.key in w.game else SURE      # was das Grundspiel selbst so hat, ist wohl kein Fehler der Mod
        out += _texts(w, t, t, "")
        if sort == CATEGORY:
            for field_ in ("traditions", "adoption_bonus", "finish_bonus"):
                for x in names(t.body, field_):
                    if w.every.get(x) != TRADITION:
                        out.append(Finding(VERWEIS, t.key, f"tradition {x}", f"Die Tradition {x} gibt es nicht.", f"tradition `{x}` in {field_} does not exist", level=level))
            continue
        forms = swaps(t)
        for s in forms:
            out += _texts(w, t, s, f"der Variante {s.key}")
        if sort == TRADITION and t.key not in w.where:
            out.append(Finding(VERWEIS, t.key, f"kategorie {t.key}", "Steht in keiner Kategorie, im Spiel ist sie nicht zu wählen.", "is in no tradition category, so it can never be picked", level=level))
        for x in dict.fromkeys(m for body in (t.body,) for m in asked_for(body)):
            if x not in w.every and not any(x == s.key for s in forms):
                out.append(Finding(VERWEIS, t.key, f"verweis {x}", f"Verlangt {x}, das gibt es nicht.", f"asks for `{x}`, which does not exist", level=level))
        for one in (t, *forms):
            for name in modifiers(one):
                if name not in w.known and not name.endswith("_species_trait_points_add") and not modifier_key(w, name):      # die bildet das Spiel je Art selbst
                    out.append(Finding(UNBEKANNT, t.key, f"modifikator {name}", f"Den Modifikator {name} kennt das Grundspiel nicht, und er hat keinen Namen. Vielleicht ein Tippfehler.", f"unknown modifier `{name}`, probably a typo", level=MAYBE))
        acting_forms = [s for s in forms if "no" in s.get("inherit_effects")]
        lazy = [s for s in acting_forms if not gives(s) and s.key not in w.used]
        if not gives(t) and t.key not in w.used and not any(gives(s) or s.key in w.used for s in forms):
            out.append(Finding(WIRKUNG, t.key, t.key, "Keine Wirkung zu finden: kein Modifikator, nichts beim Aktivieren, und kein anderes Skript fragt danach, außer für Anzeigen und die KI-Reiche.",
                               "no effect found: no modifier, nothing on activation, and no script checks for it", level=MAYBE))
        elif lazy and (gives(t) or any(gives(s) for s in acting_forms)):
            for s in lazy:
                out.append(Finding(VARIANTE, t.key, f"variante {s.key}", f"Die Variante {s.key} übernimmt keine Wirkung und bringt selbst keine mit, andere Reiche bekommen hier eine.",
                                   f"variant `{s.key}` has no effect of its own (inherit_effects = no), other empires get one", level=MAYBE))
    seen: set[tuple] = set()
    return [f for f in out if (f.kind, f.key, f.cause) not in seen and not seen.add((f.kind, f.key, f.cause))]


def asked_for(body) -> list[str]:
    """Traditionen und Vorteile, nach denen ein Eintrag selbst fragt."""
    out = []
    for k, v in body:
        if isinstance(v, list):
            out += asked_for(v)
        elif k in ("has_tradition", "has_active_tradition", "has_ascension_perk"):
            out.append(v)
    return out


# --------------------------------------------------------------------------
# Für die lokale KI
# --------------------------------------------------------------------------

CHECKS = {
    "A": ("Text und Wirkung", "Widerspricht der Text (Name, Beschreibung, Tooltip) der Wirkung im Skript, auch in einer Variante? Zum Beispiel anderer Rohstoff, anderes Vorzeichen, andere Zahl.", "text does not match the effect"),
    "B": ("Text der Variante", "Beschreibt der Text einer Variante erkennbar ein anderes Reich oder eine andere Wirkung als die Variante selbst?", "variant text belongs to something else"),
}
CONTEXT = """Es geht um Traditionen und Aufstiegsvorteile eines Sternenreichs. Eine Variante gilt für bestimmte Reiche und ersetzt dort Name, Text oder Wirkung.
Werte mit _mult sind Anteile: 0.05 heißt +5 %. Bei Kosten, Unterhalt (upkeep) und Zeit ist ein negativer Wert gut.
Normal und kein Fehler: Das Spiel listet die Modifikatoren von selbst auf, der Text muss sie nicht nennen. Fragen andere Skripte danach, kann die Wirkung dort stehen."""


def asks(w: World, t: Item) -> bool:
    """Ohne Text und ohne Wirkung gibt es nichts zu vergleichen."""
    if w.sort[t.key] == CATEGORY:
        return False
    return any(said(w, "english", k) for one in (t, *swaps(t)) for k in (one.key + "_desc", *descriptions(one), *tips(one))) and any(modifiers(one) for one in (t, *swaps(t)))


def tell(w: World, t: Item) -> str:
    out = [f"Schlüssel: {t.key} ({w.sort[t.key]})"]

    def texts(one: Item, what: str):
        for label, key in ((what + "Name", one.key), *((what + "Beschreibung", k) for k in descriptions(one) or [one.key + "_desc"]), *((what + "Tooltip", k) for k in tips(one)[:2])):
            for lang, word in (("english", "EN"), ("german", "DE")):
                if text := said(w, lang, key):
                    out.append(f"{label} {word}: {cut(text, 400)}")
    texts(t, "")
    if script := short([x for x in t.body if x[0] not in ("tradition_swap", "ascension_perk_swap")], NOISE):
        out.append("Skript: " + cut(script.replace("\n", " "), 600))
    for s in swaps(t)[:6]:
        out.append(f"Variante {s.key}, gilt wenn: " + cut(" ".join(short(b, (), 1) for b in s.get("trigger") if isinstance(b, list)), 160))
        texts(s, "Variante ")
        out.append("Skript der Variante: " + (cut(short(s.body, (*NOISE, "inherit_name", "inherit_effects")).replace("\n", " "), 300) or ("wie oben" if "no" not in s.get("inherit_effects") else "nichts")))
    if used := sorted(w.used.get(t.key, [])):
        out.append(f"Andere Skripte fragen danach: {', '.join(used[:4])}" + (" und weitere" if len(used) > 4 else ""))
    named = [f"{n} = {x}" for n in dict.fromkeys(n for one in (t, *swaps(t)) for n in modifiers(one)) if (key := modifier_key(w, n)) and (x := said(w, "english", key))]
    return "\n".join(out + (["Bedeutung: " + "; ".join(named[:10])] if named else []))


def excused(w: World, t: Item, letter: str) -> bool:
    return letter == "B" and not swaps(t)

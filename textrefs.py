"""
Bereich „Verweise in Texten“ der Großprüfung (sweep.py), ganz ohne KI: Zeigt ein Text auf etwas, das es nicht gibt?

  ['art:schlüssel']   ein Ding aus common, z. B. ['building:building_x']. Es fehlt oder ist abgeschaltet (always = no)
  ['concept_x']       ein Begriff aus common/game_concepts, auch über einen Zweitnamen (alias)
  $schlüssel$         ein anderer Text. Platzhalter, die das Spiel selbst füllt ($NAME$, $VALUE$), sind kein Fehler

Derselbe falsche Verweis steht oft in vielen Texten: Eine Zeile der Tabelle ist ein Ziel, nicht ein Text. „sicher“ ist nur, was die Mod selbst geschrieben
oder geändert hat und was vermutlich jemand zu sehen bekommt. Der Rest ist ein „Verdacht“ und steht hinten: Die Mod liefert viele Texte des Grundspiels
unverändert mit, auch zu Dingen, die es in ihr nicht gibt.
Arten, die KINDS_OF nicht kennt, werden nicht geraten, sondern gezählt.
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from pathlib import Path

import scanner
import sweepbase
from civics import closed
from sweepbase import MAYBE, SURE, Finding, Item, parse

NAME, ENGLISH = "Verweise in Texten", "Text reference"
GONE, OFF, NO_TEXT, WRONG = "Gibt es nicht", "Abgeschaltet", "Text fehlt", "Auf Deutsch falsch"
KINDS = (GONE, OFF, NO_TEXT, WRONG)
CHECKS: dict = {}                                # keine Fragen an die lokale KI: Nachsehen ist hier genauer
CONTEXT = """Es geht um Verweise in den Texten (localisation): ['art:schlüssel'] zeigt auf ein Ding aus common, ['concept_…'] auf einen Begriff aus common/game_concepts, $schlüssel$ auf einen anderen Text.
Frage bei jedem: Bekommt ein Spieler der Mod diesen Text zu sehen, und fehlt das Ziel wirklich?"""
SKIPPED = "Verweise, die sich nicht prüfen lassen, weil ihre Art unbekannt ist oder erst das Spiel sie einsetzt: {}."

LINK = re.compile(r"\['([^'\]]+)'")
# Art -> (Ordner in common, davor steht beim angezeigten Namen)
KINDS_OF = {"trait": ("traits", ""), "leader_trait": ("traits", ""), "building": ("buildings", ""), "civic": ("governments/civics", ""), "job": ("pop_jobs", "job_"), "edict": ("edicts", "edict_"),
            "technology": ("technology", ""), "authority": ("governments/authorities", ""), "modifier": ("static_modifiers", ""), "tradition": ("traditions", ""),
            "tradition_category": ("tradition_categories", ""), "agenda": ("council_agendas", ""), "scripted_action": ("scripted_actions", ""), "policy": ("policies", "policy_"),
            "ascension_perk": ("ascension_perks", ""), "district": ("districts", ""), "starbase_module": ("starbase_modules", "sm_"), "starbase_building": ("starbase_buildings", "sb_"),
            "megastructure": ("megastructures", ""), "ethic": ("ethics", ""), "relic": ("relics", ""), "deposit": ("deposits", ""), "resource": ("strategic_resources", "")}
ENDS = ("_desc", "_plural", "_tooltip", "_tooltip_delayed", "_tt", "_effects", "_effect", "_effect_desc", "_effects_desc", "_title", "_short", "_name", "_delayed")
STARTS = ("mod_", "job_", "edict_", "policy_", "sm_", "sb_", "requires_", "trait_")
WORD = re.compile(r"[\w.\-]+")
OBJECT = re.compile(r"([A-Za-z0-9_.\-]+)\s*=\s*\{")


@dataclass
class World(sweepbase.World):
    things: dict[str, dict[str, Item]] = field(default_factory=dict)    # Ordner -> Schlüssel -> Eintrag
    concepts: set[str] = field(default_factory=set)                     # mit Zweitnamen
    known: set[str] = field(default_factory=set)                        # was $…$ einsetzen kann, klein
    words: set[str] = field(default_factory=set)                        # alle Wörter der Skripte, klein
    vanilla: dict[str, dict] = field(default_factory=dict)              # Sprache -> Schlüssel -> LocEntry im Grundspiel
    linked: set[str] = field(default_factory=set)                       # Texte und Begriffe, die ein anderer Text einbindet, klein


def said(w, lang: str, key: str) -> str:
    """In der Tabelle steht der Schlüssel: Diese Texte sind oft mehrere Absätze lang."""
    return ""


def tell(w: World, item: Item) -> str:
    return "\n".join([f"Text: {item.key} ({item.file}:{item.line})"] + [f"{word}: {t[:700]}" for lang, word in (("english", "EN"), ("german", "DE")) if (t := w.text(lang, item.key))])


def excused(w, item, letter: str) -> bool:
    return False


def things_of(files: dict[str, list[str]], folder: str) -> dict[str, Item]:
    out: dict[str, Item] = {}
    start = f"common/{folder}/"
    for rel in sorted(files):
        if rel.startswith(start) and rel.endswith(".txt"):
            for key, body, a, b in parse("\n".join(files[rel])):
                if isinstance(body, list):
                    out.setdefault(key, Item(key, rel, a, b, body, key))
    return out


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex."""
    texts = {}
    for lang in ("english", "german"):
        for key, e in index.entries.get(lang, {}).items():
            if e.source == "mod" and ("['" in e.text or "$" in e.text):
                texts.setdefault(key, Item(key, e.file, e.line, e.line, [], key))
    w = World(texts, index.entries, ix.lines, {})
    before = scanner.LocIndex()
    for lang in ("english", "german"):
        scanner.load_loc_dir(Path(game_root), lang, "vanilla", before)
    w.vanilla = before.entries
    w.things = {folder: things_of(ix.lines, folder) for folder in {f for f, _ in KINDS_OF.values()}}
    concepts = things_of(ix.lines, "game_concepts")
    w.concepts = set(concepts) | {v for c in concepts.values() for part in c.get("alias") if isinstance(part, list) for _, v in part if isinstance(v, str)}
    w.known = set(index.vanilla_refs)
    for lang in index.lower.values():
        w.known |= set(lang)
    for rel, lines in ix.lines.items():
        for line in lines:
            w.words.update(x.lower() for x in WORD.findall(line.split("#", 1)[0]))
            if rel.startswith("common/") and (m := OBJECT.match(line)):
                w.known.add(m.group(1).lower())
    for lang in ("english", "german"):
        for key, e in index.entries.get(lang, {}).items():
            for ref in scanner.VAR_REF.findall(e.text) + LINK.findall(e.text):
                if (ref := ref.lower()) != key.lower() and not key.lower().startswith(ref + "_"):
                    w.linked.add(ref)
    w.skipped = sum(1 for key in texts for ref in links(w, key) if target(w, ref) is None)
    return w


# --------------------------------------------------------------------------
# Nachsehen
# --------------------------------------------------------------------------

def links(w: World, key: str) -> list[str]:
    return list(dict.fromkeys(r for lang in ("english", "german") for r in LINK.findall(w.text(lang, key) or "")))


def target(w: World, ref: str) -> tuple[str, Item | None] | None:
    """(Schlüssel, Eintrag oder None = gibt es nicht). None = lässt sich nicht sagen."""
    if "$" in ref:
        return None
    if ":" not in ref:
        if not ref.startswith("concept_"):
            return None
        return ref, Item(ref, "", 0, 0) if {ref, ref.removesuffix("_plural")} & w.concepts else None
    kind, key, *more = ref.split(":")
    if kind not in KINDS_OF:
        return None
    folder, before = KINDS_OF[kind]
    have = w.things[folder]
    plain = key.removeprefix(before) if before else key
    found = next((have[k] for k in (key, key.removesuffix("_plural"), plain, plain.removesuffix("_plural"), before + key) if k in have), None)
    if found and kind == "policy" and more and more[0] not in [n for o in found.get("option") if isinstance(o, list) for k, n in o if k == "name"]:
        return more[0], None
    return key, found


def meant(w: World, ref: str) -> str:
    """Was vermutlich gemeint ist: dasselbe mit gleichem Namen, sonst ein sehr ähnlicher Schlüssel. Leer, wenn nichts passt."""
    kind, _, key = ref.partition(":")
    if kind not in KINDS_OF:
        near = difflib.get_close_matches(ref, sorted(w.concepts), 1, 0.9)
        return near[0] if near else ""
    folder, before = KINDS_OF[kind]
    key = key.split(":")[0]
    names = w.low.setdefault("names " + folder, {})
    if not names:
        for k, item in w.things[folder].items():
            if not closed(item.body, ("potential", "possible", "allow")) and (t := (w.text("english", before + k) or w.text("english", k) or "").strip().lower()):
                names.setdefault(t, []).append(k)
    plain = key.removeprefix(before).removesuffix("_plural")
    label = (w.text("english", before + plain) or w.text("english", key) or "").strip().lower()
    if label and (same := [k for k in names.get(label, []) if k != plain]):
        return sorted(same)[0]
    near = difflib.get_close_matches(plain, [k for k in w.things[folder] if k != plain and k[:4] == plain[:4]], 1, 0.92)
    return near[0] if near and re.sub(r"\d+", "", near[0]) != re.sub(r"\d+", "", plain) else ""


def used(w: World, key: str) -> bool:
    """Bekommt den Text vermutlich jemand zu sehen? Texte ganz in Großbuchstaben holt das Spiel selbst, die gelten immer."""
    if key == key.upper():
        return True
    low = key.lower()
    if low in w.words or low in w.linked:
        base = low
    else:
        stems = {low}
        for end in ENDS:
            stems |= {s.removesuffix(end) for s in list(stems)}
        for start in STARTS:
            stems |= {s.removeprefix(start) for s in list(stems)}
        stems = [s for s in stems if s and s != low]
        if low.startswith("concept_"):
            return any(s in w.linked for s in stems if s.startswith("concept_"))
        base = next((s for s in sorted(stems, key=len, reverse=True) if s in w.words), "")
    if not base:
        return False
    owners = [t[k] for t in w.things.values() for k in (base, base.removesuffix("_effects"), base.removesuffix("_desc")) if k in t]
    return not owners or any(not closed(o.body, ("potential", "possible", "allow", "playable")) for o in owners)


def loose(w: World, key: str) -> list[tuple[str, str, str]]:
    """(Art, Name, gemeint) je Verweis $…$ ins Leere."""
    en, de = w.text("english", key) or "", w.text("german", key) or ""
    a, b = (list(dict.fromkeys(scanner.VAR_REF.findall(t))) for t in (en, de))
    out = []
    for name in dict.fromkeys(a + b):
        if name.lower() in w.known:
            continue
        other = [x for x in a if x not in b] if name in b and name not in a else []
        if other:                                            # auf Englisch steht an dieser Stelle etwas anderes: übersetzt oder vertippt
            near = difflib.get_close_matches(name, other, 1, 0) or other
            out.append((WRONG, name, near[0]))
        elif "_" in name and (name != name.upper() or name.startswith("MOD_")):
            out.append((NO_TEXT, name, ""))
    return out


def sure(w: World) -> list[Finding]:
    out: list[Finding] = []
    for item in w.items.values():
        key, seen = item.key, None
        place = lambda ref: next((f"{e.file}:{e.line}" for lang in ("english", "german") if (e := w.texts.get(lang, {}).get(key)) and ref in e.text), "")

        def add(kind, ref, note, english):
            nonlocal seen
            seen = used(w, key) if seen is None else seen
            old = all((e := w.texts.get(lang, {}).get(key)) is None or ref not in e.text or (v := w.vanilla.get(lang, {}).get(key)) is not None and v.text == e.text for lang in ("english", "german"))
            more = (" · Der Text ist unverändert aus dem Grundspiel", ". The text is unchanged from the base game") if old else ("", "")
            more = more if seen else (more[0] + " · Vermutlich ist er nirgends zu sehen", more[1] + ". It is probably never shown")
            out.append(Finding(kind, key, ref, note + more[0], english + more[1], place(ref), SURE if seen and not old else MAYBE))
        for ref in links(w, key):
            if (got := target(w, ref)) is None:
                continue
            name, thing = got
            off = thing is not None and closed(thing.body, ("potential", "possible", "allow"))
            if thing is not None and not off:
                continue
            twin = meant(w, ref)
            add(OFF if off else GONE, ref, f"Der Text verweist auf {ref}, das " + ("ist abgeschaltet (always = no)" if off else "gibt es nicht") + (f" · Gemeint ist vielleicht {twin}" if twin else ""),
                f"the text links to `{ref}`, which " + ("is disabled (always = no)" if off else "does not exist") + (f". Maybe `{twin}` is meant" if twin else ""))
        for kind, name, twin in loose(w, key):
            if kind == WRONG:
                add(kind, name, f"Auf Deutsch steht ${name}$, auf Englisch ${twin}$ · ${name}$ gibt es nicht", f"the German text uses `${name}$`, the English one `${twin}$`. `${name}$` does not exist")
            else:
                add(kind, name, f"Der Text bindet ${name}$ ein, das gibt es nicht · Im Spiel fehlt die Stelle oder zeigt den Schlüssel", f"the text embeds `${name}$`, which does not exist")
    return out

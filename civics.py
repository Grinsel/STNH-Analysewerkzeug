"""
Bereich „Staatselemente“ der Großprüfung (sweep.py), im Spiel unter „Regierung reformieren“. Ursprünge gehören nicht dazu.

  collect   alle Staatselemente aus common/governments/civics; abgeschaltete (always = no) werden nur gezählt
  sure      was sich ohne KI sagen lässt: Texte, Namen der Modifikatoren, Ratsposten, genannte Gebäude. Ganz ohne Wirkung ist nur ein Verdacht
  tell      ein Staatselement als Text für die KI, mit Ratsposten, Herkunft und den Skripten, die danach fragen
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import scanner
import sweepbase
from sweepbase import MAYBE, NUMBER, TEXT, Finding, Item, check_text, parse, said, short, variables

NAME, ENGLISH = "Staatselemente", "Civic"
FOLDER, SEATS, BUILDINGS = "common/governments/civics/", "common/governments/councilors/", "common/buildings/"
POSTEN, MODIFIKATOR, GEBAEUDE, WIRKUNG = "Ratsposten", "Modifikator", "Gebäude", "Keine Wirkung"
KINDS = (TEXT, MODIFIKATOR, POSTEN, GEBAEUDE, WIRKUNG)
GATES = ("playable", "potential", "possible")
NOISE = {*GATES, "ai_playable", "random_weight", "ai_weight", "icon", "picture", "alternate_civic_version", "pickable_at_start", "modification", "max_once_global", "flags", "description", "negative_description",
         "leader_class", "is_leader_possible", "ai_hiring_weight", "ai_priority", "civic", "optional"}
SEAT_TOOLTIPS = ("custom_tooltip", "custom_tooltip_with_modifiers", "conditional_tooltip", "custom_unlock_title")
CONDITIONS = {"potential", "trigger", "possible", "limit"}   # darin stehen Abfragen, keine Modifikatoren
NO_MODIFIER = {"mult", "weight", "factor", "days", "key"}
ASKED = re.compile(r"\b(?:has_\w*civic\w*|[A-Z][A-Z0-9_]*)\s*=\s*\"?(civic_\w+)")
# Hier wird zwar nach einem Staatselement gefragt, für den Spieler ändert sich dadurch nichts
ONLY_AI = ("common/personalities/", "common/ai_budget/", "common/economic_plans/", "common/name_lists/", "common/random_names/", "common/scripted_loc/", "common/governments/")
CONCEPT = re.compile(r"['\"]building:(building_\w+)")      # ['building:building_x'] verlinkt ein Gebäude im Text
NO_BUILDING = re.compile(r"_(?:desc|tooltip|tt|effects?)$")                  # solche Verweise sind weitere Texte, keine Gebäude
IDLE = "Wirkung: Das Skript hat keinen Modifikator und keinen Ratsposten, und kein anderes Skript fragt danach"
NO_PROMISE = "Der Text verspricht keine Wirkung, oder alles ist wie im Grundspiel: Frage B entfällt"


@dataclass
class World(sweepbase.World):
    seats: dict[str, list[Item]] = field(default_factory=dict)          # Staatselement -> Ratsposten, die es freischaltet
    used: dict[str, list[str]] = field(default_factory=dict)            # Staatselement -> Dateien, die danach fragen
    vanilla: dict[str, str] = field(default_factory=dict)               # Staatselemente, die es im Grundspiel auch gibt -> englische Beschreibung dort
    buildings: dict[str, bool] = field(default_factory=dict)            # Gebäude -> abgeschaltet?
    before: set[str] = field(default_factory=set)                       # Staatselemente, die im Grundspiel etwas bewirken
    shown: dict[str, list[str]] = field(default_factory=dict)           # Staatselement -> Dateien, die nur für eine Anzeige danach fragen
    start: dict[str, list[str]] = field(default_factory=dict)           # Staatselement -> was das Reich damit beim Start bekommt
    same: set[str] = field(default_factory=set)                         # Staatselemente, an denen die Mod nichts geändert hat


def closed(body: list, gates=GATES) -> bool:
    return any(k in gates and v == [("always", "no")] for k, v in body)


def collect(files: dict[str, list[str]], folder: str = FOLDER) -> dict[str, Item]:
    """files: Pfad -> Zeilen. Steht ein Name mehrfach da, zählt der erste."""
    out: dict[str, Item] = {}
    for rel in sorted(files):
        if rel.startswith(folder) and rel.endswith(".txt"):
            for key, body, a, b in parse("\n".join(files[rel])):
                if isinstance(body, list):
                    out.setdefault(key, Item(key, rel, a, b, body, key))
    return out


def buildings_of(files: dict[str, list[str]]) -> dict[str, bool]:
    """Gebäude -> abgeschaltet?"""
    return {k: closed(b.body, ("potential", "possible", "allow")) for k, b in collect(files, BUILDINGS).items()}


def vanilla_texts(root: Path, folder: str, prefix: str) -> dict[str, str]:
    """Was es im Grundspiel in diesem Ordner gibt -> englische Beschreibung dort."""
    out = {key: "" for p in sorted((root / folder).glob("*.txt")) for key, *_ in parse(p.read_text(encoding="utf-8-sig", errors="replace"))}
    for p in sorted((root / "localisation" / "english").rglob("*.yml")):
        for line in p.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            if line.lstrip().startswith(prefix) and (m := scanner.LOC_LINE.match(line)) and (key := m.group(2).removesuffix("_desc")) != m.group(2) and key in out:
                out[key] = m.group(3)
    return out


def seats_of(files: dict[str, list[str]]) -> dict[str, list[Item]]:
    out: dict[str, list[Item]] = {}
    for seat in collect(files, SEATS).values():
        for civic in seat.get("civic"):
            out.setdefault(civic, []).append(seat)
    return out


def askers(files: dict[str, list[str]], known, shown: dict[str, list[str]] | None = None, asked_by=ASKED, word: str = "civic_") -> dict[str, list[str]]:
    """Staatselement -> Dateien, in denen etwas davon abhängt. asked_by und word: für Ursprünge andere (origins.py). shown: bekommt die Dateien, in denen es nur um eine Anzeige oder das Verhalten der KI-Reiche geht."""
    out: dict[str, list[str]] = {}
    for rel, lines in files.items():
        if rel.endswith(".txt") and not rel.startswith(ONLY_AI):
            asked: dict[int, list[str]] = {}
            for no, line in enumerate(lines, 1):
                if word in line:
                    if hit := [c for c in asked_by.findall(line.split("#", 1)[0]) if c in known]:
                        asked[no] = hit
            real = sweepbase.acting(lines, set(asked)) if asked else set()
            for no, found in asked.items():
                for civic in found:
                    where = out if no in real else shown
                    if where is not None and rel not in where.setdefault(civic, []):
                        where[civic].append(rel)
    if shown is not None:
        for civic in out:
            shown.pop(civic, None)
    return out


STARTS = re.compile(r"initiali[sz]|start_of_game|game_start|on_actions/|create_\w+_country", re.I)
PRESET = "vorgegebenes Reich"
GIVEN = {"set_country_flag", "set_timed_country_flag", "set_planet_flag", "give_technology", "add_research_option", "add_trait", "add_trait_no_notify", "add_modifier", "force_add_civic", "add_resource", "create_leader", "add_deposit", "add_building",
         "create_pop_group", "create_pop", "create_ship", "create_fleet"}


def given_at_start(files: dict[str, list[str]], known, asks: str = r"has_\w*civic\w*", word: str = "civic_") -> dict[str, list[str]]:
    """Staatselement -> was ein Reich damit gleich beim Start bekommt: Flaggen, Technologien, Eigenschaften und mehr."""
    out: dict[str, list[str]] = {}

    def asked(body) -> set[str]:
        """Bedingungen, die erfüllt sein müssen, also nichts aus NOT und NOR."""
        got = set()
        for k, v in body:
            if isinstance(v, list):
                got |= asked(v) if k not in ("NOT", "NOR", "NAND") else set()
            elif re.fullmatch(asks, k) and v in known:
                got.add(v)
        return got

    def gifts(body) -> list[str]:
        got = []
        for k, v in body:
            if k in GIVEN:
                got.append(f"{k} = {v}" if isinstance(v, str) else f"{k} = {{ {short(v, (), 1)} }}")
            elif isinstance(v, list) and k not in ("limit", "trigger", "if", "else_if", "else"):
                got += gifts(v)
        return got

    def preset(body, made):
        """Ein fest vorgegebenes Reich: Eigenschaften seiner Art und was es beim Anlegen bekommt."""
        name = next((v for k, v in made if k == "name" and isinstance(v, str)), "?")
        traits_ = [f"trait = {x}" for k, v in body if k == "create_species" and isinstance(v, list) for kk, vv in v if kk == "traits" and isinstance(vv, list) for _, x in vv if isinstance(x, str)]
        got = traits_ + [g for k, v in made if k == "effect" and isinstance(v, list) for g in gifts(v)] + gifts([x for x in body if x[0] in GIVEN])
        for k, v in made:
            if k == "civics" and isinstance(v, list):
                for _, civic in v:
                    if isinstance(civic, str) and civic in known and got:
                        text = f"{PRESET} {name}: " + ", ".join(list(dict.fromkeys(got))[:12])
                        if text not in out.setdefault(civic, []):
                            out[civic].append(text)

    def walk(body, rel):
        for k, v in body:
            if k == "create_country" and isinstance(v, list):
                preset(body, v)
        for k, v in body:
            if isinstance(v, list):
                if who := {c for name, cond in v if name == "limit" and isinstance(cond, list) for c in asked(cond)}:
                    for civic in who:
                        for g in gifts([x for x in v if x[0] != "limit"]):
                            if g not in out.setdefault(civic, []):
                                out[civic].append(g[:160])
                walk(v, rel)
    for rel, lines in files.items():
        if rel.endswith(".txt") and STARTS.search(rel) and any(word in x for x in lines):
            for _, body, *_ in parse("\n".join(lines)):
                walk(body if isinstance(body, list) else [], rel)
    return {k: v for k, v in out.items() if v}


def _worked_before(root: Path, keys: set[str]) -> set[str]:
    """Welche davon im Grundspiel etwas bewirken. Gelesen wird das Grundspiel selbst, die Mod ersetzt viele seiner Dateien."""
    files = {}
    for sub in ("common", "events") if keys else ():
        for p in sorted((root / sub).rglob("*.txt")):
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            if "civic_" in text:
                files[p.relative_to(root).as_posix()] = text.splitlines()
    seats, used = seats_of(files), askers(files, keys)
    return {k for k, c in collect(files).items() if k in keys and (acts(c) or seats.get(k) or used.get(k))}


def unchanged(w: World, root: Path) -> set[str]:
    """Skript und Beschreibung wie im Grundspiel."""
    old = collect({p.relative_to(root).as_posix(): p.read_text(encoding="utf-8-sig", errors="replace").splitlines() for p in sorted((root / FOLDER).glob("*.txt"))})
    return {k for k, c in w.items.items() if k in old and short(c.body) == short(old[k].body) and (w.text("english", k + "_desc") or "").strip() == w.vanilla.get(k, "").strip()}


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex."""
    mod = {rel: lines for rel, lines in ix.lines.items() if rel not in ix.vanilla}
    every = {k: c for k, c in collect(mod).items() if ("is_origin", "yes") not in c.body}
    w = World({k: c for k, c in every.items() if not closed(c.body)}, index.entries, ix.lines, variables(ix.lines))
    w.skipped = len(every) - len(w.items)
    w.seats = seats_of(ix.lines)
    w.buildings = buildings_of(ix.lines)
    w.vanilla = vanilla_texts(Path(game_root), FOLDER, "civic_")
    w.used = askers(ix.lines, w.items, w.shown)
    w.start = given_at_start(ix.lines, w.items)
    w.same = unchanged(w, Path(game_root))
    w.before = _worked_before(Path(game_root), {k for k, c in w.items.items() if k in w.vanilla and idle(w, c)})
    return w


# --------------------------------------------------------------------------
# Ohne KI
# --------------------------------------------------------------------------

def modifiers(item: Item) -> list[str]:
    """Namen der Modifikatoren, auch aus triggered_…_modifier."""
    out: list[str] = []

    def walk(body):
        for k, v in body:
            if isinstance(v, list):
                if k not in CONDITIONS:
                    walk(v)
            elif k and k not in NO_MODIFIER and (NUMBER.fullmatch(v) or v.startswith("@")):
                out.append(k)
    for k, v in item.body:
        if k.endswith("modifier") and isinstance(v, list):
            walk(v)
    return list(dict.fromkeys(out))


def shown_modifiers(item: Item) -> list[str]:
    """Nur, was im Tooltip steht: Ein eigener Tooltip ersetzt die Liste."""
    return [] if item.get("custom_tooltip") or "yes" in item.get("hide_modifiers") else modifiers(item)


def modifier_key(w: World, name: str) -> str:
    """Schlüssel des angezeigten Namens. Leer, wenn es keinen gibt: Manche bildet das Spiel erst selbst."""
    return next((k for k in (f"mod_{name}", f"MOD_{name}", f"MOD_{name}".upper(), f"mod_{name}".lower()) if any(w.text(x, k) is not None for x in ("english", "german"))), "")


def tooltips(item: Item, names=("description", "negative_description", "custom_tooltip", "custom_tooltip_with_modifiers")) -> list[str]:
    return list(dict.fromkeys(v for k, v in item.body if k in names and isinstance(v, str) and v))


def named_buildings(w: World, key: str, depth: int = 0) -> list[str]:
    """Gebäude, auf die ein Text verweist ($building_…$), auch über andere Texte."""
    out: list[str] = []
    for lang in ("english", "german"):
        text = w.text(lang, key) or ""
        for ref in CONCEPT.findall(text) + scanner.VAR_REF.findall(text):
            if ref.startswith("building_") and not NO_BUILDING.search(ref):
                out.append(ref)
            elif depth < 3:
                out += named_buildings(w, ref, depth + 1)
    return list(dict.fromkeys(out))


def wrong_building(w: World, ref: str) -> tuple[str, str]:
    """(Bemerkung, englisch), leer, wenn mit dem Verweis alles stimmt."""
    if ref not in w.buildings:
        ref = ref.removesuffix("_plural")
    gone, off = ref not in w.buildings, w.buildings.get(ref, False)
    if not (gone or off):
        return "", ""
    if not w.low.get("buildings"):
        w.low["buildings"] = {f"{b}|{said(w, lang, b).lower()}" for b, closed_ in w.buildings.items() if not closed_ for lang in ("english", "german")}
    shown = {x for lang in ("english", "german") if (x := said(w, lang, ref).lower())}
    twin = sorted(b for b, _, text in (x.partition("|") for x in w.low["buildings"]) if text in shown and b != ref)
    label = said(w, "german", ref) or said(w, "english", ref) or ref
    return (f"Der Text nennt das Gebäude „{label}“ ({ref}), " + ("das gibt es unter diesem Schlüssel nicht" if gone else "das ist abgeschaltet (always = no)")
            + (f". Denselben Namen hat {twin[0]}, vermutlich ist nur der Verweis falsch" if twin else ""),
            f"the text refers to `{ref}`, " + ("which does not exist" if gone else "which is disabled (always = no)") + (f". `{twin[0]}` has the same name, probably just a wrong reference" if twin else ""))


def check_name(w: World, c: Item) -> list[Finding]:
    """„Tal Shiar“ und „Carpe Diem“ heißen auf Deutsch auch so: Ein gleicher Name ist nur mit englischen Wörtern wie „of“ sicher ein Fehler."""
    english = set(re.findall(r"[a-z]+", (w.text("english", c.key) or "").lower())) & scanner.EN_STOPWORDS
    return [f for f in check_text(w, c, c.key, "Der Name", True) if english or not f.cause.startswith("englisch ")]


def promises(w: World, c: Item) -> bool:
    """Verspricht ein Tooltip überhaupt etwas, und hat die Mod hier etwas geändert? Sonst fehlt auch keine Wirkung."""
    return c.key not in w.same and any(said(w, lang, t) for t in tooltips(c) for lang in ("english", "german"))


def given(w: World, c: Item) -> bool:
    """Bekommt ein vorgegebenes Reich beim Start genau die Eigenschaft, die der Tooltip nennt?"""
    tips = " ".join(said(w, "english", t) for t in tooltips(c)).lower()
    return any((name := said(w, "english", t).lower()) and name in tips for x in w.start.get(c.key, ()) for t in re.findall(r"\btrait = (\w+)", x))


def _no_effect(w: World, c: Item) -> Finding:
    """Nur ein Verdacht. Ursache ist der Schlüssel wie bei den Funden der KI (Frage B), so bleibt es eine Zeile."""
    game = ("Im Grundspiel hat es eine", "It has one in the base game") if c.key in w.before else ("Im Grundspiel ist auch keine zu finden", "None in the base game either") if c.key in w.vanilla else ("Im Grundspiel gibt es das Staatselement nicht", "The civic is not in the base game")
    return Finding(WIRKUNG, c.key, c.key, "Ein Tooltip ist da, aber keine Wirkung zu finden. " + game[0]
                   + ". Geprüft: kein Modifikator, kein Ratsposten, und kein Skript fragt danach, außer für Namen und das Verhalten der KI-Reiche. Die Wirkung kann trotzdem an anderer Stelle stecken, zum Beispiel in einem Event oder einer Technologie",
                   f"has a tooltip but no effect was found. {game[1]}. No modifier, no council position, and no script checks for it. The effect may still be elsewhere, e.g. in an event or a technology", level=MAYBE)


def sure(w: World) -> list[Finding]:
    out: list[Finding] = []
    for c in w.items.values():
        out += check_name(w, c) + check_text(w, c, c.key + "_desc", "Die Beschreibung", True)
        for key in tooltips(c):
            out += check_text(w, c, key, "Der Tooltip", True)
        for name in shown_modifiers(c):
            if key := modifier_key(w, name):
                out += check_text(w, c, key, "Der Name eines Modifikators", False, MODIFIKATOR)
        for seat in w.seats.get(c.key, []):
            place = f"{seat.file}:{seat.line}"
            out += check_text(w, c, seat.key, "Der Name des Ratspostens", True, POSTEN, place)
            for key in tooltips(seat, SEAT_TOOLTIPS):
                out += check_text(w, c, key, "Ein Tooltip des Ratspostens", True, POSTEN, place)
            for name in shown_modifiers(seat):
                if key := modifier_key(w, name):
                    out += check_text(w, c, key, "Der Name eines Modifikators", False, MODIFIKATOR, place)
        refs = [b for key in (c.key + "_desc", *tooltips(c), *(k for seat in w.seats.get(c.key, []) for k in tooltips(seat))) for b in named_buildings(w, key)]
        for ref in dict.fromkeys(refs):
            note, english = wrong_building(w, ref)
            if note:
                out.append(Finding(GEBAEUDE, c.key, f"gebäude {ref}", note, english))
        if idle(w, c) and promises(w, c) and not given(w, c):
            out.append(_no_effect(w, c))
    seen: set[tuple] = set()                                 # derselbe Modifikator im Staatselement und im Ratsposten
    return [f for f in out if (f.key, f.cause) not in seen and not seen.add((f.key, f.cause))]


# --------------------------------------------------------------------------
# Für die lokale KI
# --------------------------------------------------------------------------

# Kennbuchstabe -> (Art in der Tabelle, Frage, Titel im Bericht)
CHECKS = {
    "A": ("Text und Wirkung", "Widerspricht der Text (Name, Beschreibung, Tooltip) der Wirkung im Skript oder im Ratsposten? Zum Beispiel anderer Rohstoff, anderes Vorzeichen, andere Zahl.", "text does not match the effect"),
    "B": ("Keine Wirkung", "Steht beim Eintrag, dass kein anderes Skript danach fragt und das eigene nichts bewirkt, obwohl der Text eine Wirkung verspricht? Nennt der Eintrag etwas, das ein Reich beim Start bekommt, zählt das als Wirkung.", "no effect found"),
    "C": ("Aus Vanilla", "Nur bei Herkunft Grundspiel: Nennt der Text Dinge, die es in Star Trek nicht gibt, ist er also ein Überbleibsel aus dem normalen Stellaris?", "leftover from vanilla, does not fit Star Trek"),
}
CONTEXT = """Es geht um Staatselemente (civics) eines Sternenreichs. Sie wirken über modifier (gilt im ganzen Reich), über einen Ratsposten (Wert je Stufe des Anführers) oder über andere Skripte, die nach dem Staatselement fragen.
Werte mit _mult sind Anteile: 0.05 heißt +5 %. Bei Kosten, Unterhalt (upkeep) und Zeit ist ein negativer Wert gut.
Normal und kein Fehler: Der Text nennt nicht jede Wirkung. Nennt der Text etwas, das nicht im Skript steht, und fragen andere Skripte nach dem Staatselement, dann steht die Wirkung dort. „-10 %“ im Text und -0.1 im Skript sind dasselbe. Was in [ ] steht, ersetzt das Spiel.
Allgemeine Wörter wie Rat, Handel, Einheit, Kaserne oder Priester passen zu Star Trek."""


def cut(text: str, n: int) -> str:
    return text if len(text) <= n else text[:n].rstrip() + " …"


def head(w: World, c: Item, tips: list[str]) -> list[str]:
    """Texte und Herkunft."""
    out = [f"Schlüssel: {c.key}"]
    for what, key, n in (("Name", c.key, 350), ("Beschreibung", c.key + "_desc", 350), *(("Tooltip", t, 500) for t in tips[:3])):
        for lang, word in (("english", "EN"), ("german", "DE")):
            if t := said(w, lang, key):
                out.append(f"{what} {word}: {cut(t, n)}")
    same = (w.text("english", c.key + "_desc") or "").strip() == w.vanilla.get(c.key, "").strip()
    return out + ["Herkunft: " + (("Grundspiel, " + ("Beschreibung unverändert" if same else "Beschreibung für die Mod geändert")) if c.key in w.vanilla else "nur in dieser Mod")]


def tail(w: World, c: Item, names: list[str]) -> list[str]:
    """Wer danach fragt, das Skript und was die Modifikatoren heißen."""
    used = sorted(w.used.get(c.key, []))
    out = [f"Andere Skripte fragen danach: {', '.join(used[:5])}" + (" und weitere" if len(used) > 5 else "")] if used else []
    if script := short(c.body, NOISE):
        out += ["Skript:", cut(script, 1200)]
    named = [f"{n} = {t}" for n in dict.fromkeys(names) if (key := modifier_key(w, n)) and (t := said(w, "english", key))]
    return out + (["Bedeutung: " + "; ".join(named[:10])] if named else [])


def tell(w: World, c: Item) -> str:
    out = head(w, c, tooltips(c))
    names = modifiers(c)
    for seat in w.seats.get(c.key, [])[:2]:
        out.append(f"Ratsposten: {said(w, 'english', seat.key) or seat.key}: " + cut(short([(k, v) for k, v in seat.body if k.endswith("modifier")]).replace("\n", " ") or "ohne Modifikator", 400))
        names = names + modifiers(seat)
    nothing = idle(w, c)
    out += [IDLE] if nothing else []
    out += [NO_PROMISE] if nothing and not promises(w, c) else []
    out += [f"Nur für eine Anzeige fragt danach: {', '.join(sorted(got)[:3])}"] if (got := w.shown.get(c.key)) else []
    got = [x for x in w.start.get(c.key, ()) if nothing or not x.startswith(PRESET)]      # ein vorgegebenes Reich hilft nur weiter, wo sonst nichts zu finden ist
    out += ["Beim Start bekommt das Reich damit: " + cut("; ".join(got), 600)] if got else []
    return "\n".join(out + tail(w, c, names))


def acts(c: Item) -> bool:
    """Bewirkt der Eintrag selbst etwas?"""
    return bool(modifiers(c)) or any(k not in NOISE and k not in ("modifier", "swap_type") for k, _ in c.body)


def idle(w: World, c: Item) -> bool:
    """Nichts gefunden, was im Spiel etwas bewirkt."""
    return not (acts(c) or w.seats.get(c.key) or w.used.get(c.key))


def excused(w: World, c: Item, letter: str) -> bool:
    """Behauptungen, die sich nachrechnen lassen und nicht stimmen."""
    return letter == "B" and not (idle(w, c) and promises(w, c)) or letter == "C" and c.key not in w.vanilla

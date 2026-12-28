"""
Bereich „Anführereigenschaften“ der Großprüfung (sweep.py): auflisten, ohne KI prüfen, für die lokale KI aufbereiten.

  collect   alle Eigenschaften für Anführer aus common/traits der Mod, höhere Stufen bei ihrer ersten
  sure      was sich ohne KI sicher sagen lässt: Texte, Wirkung, Grundgewicht
  tell      eine Eigenschaft als Text für die KI, more dazu: wo Events und Skriptwerte sie abfragen
Was beim Stufenaufstieg zu wählen ist, prüft levelup.py. Wer eine Eigenschaft bekommt und ob er sie haben darf, prüft classfit.py. Ob jede Reichsart etwas davon hat, prüft realmfit.py.

Höhere Stufen ohne eigenen Text sind kein Fehler: Das Spiel nimmt dort den Text der ersten Stufe.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import classfit
import levelup
import realmfit
import realmjobs
import sweepbase
from sweepbase import acting, MAYBE, NUMBER, TEXT, Finding, Item, check_text, parse, said, short, values, variables

NAME, ENGLISH = "Anführereigenschaften", "Leader trait"
FOLDER = "common/traits/"
CLASSES = {"commander": "Kommandant", "official": "Beamter", "scientist": "Forscher", "legend": "legendär"}
WIRKUNG, GEWICHT, DOPPELT, ERSETZT = "Keine Wirkung", "Grundgewicht", "Doppelter Wert", "Falsche Vorstufe"
KINDS = (TEXT, WIRKUNG, GEWICHT, DOPPELT, ERSETZT, classfit.KLASSE, classfit.FEHLT, levelup.AUFSTIEG, realmfit.REICH)
FAR = 3.0                                        # so viel mehr oder weniger als im Grundspiel gilt als starke Abweichung
# Blöcke und Angaben, die im Spiel etwas bewirken. Wer nichts davon hat, zeigt höchstens Text an
EFFECTS = re.compile(r"modifier$|^on_gained_effect$|^(?:immortal_leaders|ftl_inhibitor|can_retreat|assembly_score|fleet_specialization_tag)$")
TOOLTIPS = ("custom_tooltip", "custom_tooltip_with_modifiers", "custom_subtitle")
# Für die Frage „Passt der Text zur Wirkung?“ unwichtig, kostet nur Platz in der Anfrage
NOISE = {"inline_script", "icon", "selectable_weight", "ai_weight", "trade_acceptance_weight", "opposites", "leader_potential_add", "sorting_priority", "allowed_archetypes"}
# Eine Abfrage kann die Wirkung sein: has_trait = x, oder x als Parameter eines Auslösers. Wer sie nur vergibt (add_trait, 4 = x), zählt nicht
ASKED = re.compile(r"\b(?:has_\w*trait\w*|[A-Z][A-Z0-9_]*)\s*=\s*\"?([A-Za-z_]\w*)")
ACTS = ("events/", "common/on_actions/", "common/scripted_effects/", "common/script_values/")
MENTION = re.compile(r"#.*?\b([\w\-]+\.txt)\b")


Trait = Item


def for_leaders(body) -> bool:
    if not isinstance(body, list):
        return False
    names = {k for k, _ in body}
    return bool(names & {"leader_class", "leader_trait_type", "starting_ruler_trait", "councilor_modifier"}) or any(_icon(v) for k, v in body if k == "inline_script")


def _icon(v) -> bool:
    return v == "trait/icon" or (isinstance(v, list) and ("script", "trait/icon") in v)


def collect(files: dict[str, list[str]]) -> dict[str, Trait]:
    """files: Pfad -> Zeilen. Steht ein Name mehrfach da, zählt der erste."""
    out: dict[str, Trait] = {}
    for rel in sorted(files):
        if rel.startswith(FOLDER) and "documentation" not in rel:
            for key, body, a, b in parse("\n".join(files[rel])):
                if for_leaders(body):
                    out.setdefault(key, Trait(key, rel, a, b, body))
    for t in out.values():
        before = next((v for old in t.get("replace_traits") if isinstance(old, list) for _, v in old if v in out and v != t.key), "")
        stem = re.sub(r"_\d+$", "", t.key)
        t.base = before or (stem if stem != t.key and stem in out else t.key)
        t.tier = int(m.group(1)) if (m := re.search(r"_(\d+)$", t.key)) and t.base != t.key else 1
    for t in out.values():                                   # Stufe 3 ersetzt Stufe 2, gemeint ist immer die erste
        seen = {t.key}
        while t.base not in seen and out[t.base].base != t.base:
            seen.add(t.base)
            t.base = out[t.base].base
    return out


def weight(t: Trait, known: dict[str, str]) -> tuple[str, float | None]:
    """(so steht es da, Zahl). None, wenn kein Grundgewicht dasteht oder es sich nicht ausrechnen lässt."""
    for v in t.get("selectable_weight"):
        said = v if isinstance(v, str) else next((x for k, x in v if k in ("weight", "base") and isinstance(x, str)), "")
        value = known.get(said, said)
        return said, float(value) if NUMBER.fullmatch(value) else None
    return "", None


@dataclass
class World(sweepbase.World):
    old: dict[str, Trait] = field(default_factory=dict)      # Eigenschaften des Grundspiels
    old_vars: dict[str, str] = field(default_factory=dict)
    used: dict[str, str] = field(default_factory=dict)       # Eigenschaft -> Stelle, die sie außerhalb von common/traits nennt
    given: list = field(default_factory=list)                # classfit.Given: wo die Mod eine Eigenschaft vergibt
    every: dict[str, Trait] = field(default_factory=dict)    # auch die, die nur im Grundspiel stehen
    known: set[str] = field(default_factory=set)             # alle definierten Eigenschaften, auch von Spezies
    later: list = field(default_factory=list)                # classfit.later: add_trait, wo die Klasse schon feststeht
    jobs: realmjobs.Jobs | None = None                       # welche Reichsart welche Stelle hat
    copied: set[str] = field(default_factory=set)            # Dateien, die es unter demselben Namen auch im Grundspiel gibt
    acted: dict[str, list[tuple[str, int]]] = field(default_factory=dict)      # Eigenschaft -> Stellen in Events, Skripteffekten und Skriptwerten, die etwas von ihr abhängig machen

    @property
    def traits(self) -> dict[str, Trait]:
        return self.items


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex."""
    mod = {rel: lines for rel, lines in ix.lines.items() if rel not in ix.vanilla}
    game = {}
    for sub in ("common/traits", "common/scripted_variables"):
        for p in sorted((Path(game_root) / sub).glob("*.txt")):
            game[p.relative_to(game_root).as_posix()] = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    w = World(collect(mod), index.entries, ix.lines, variables(ix.lines), old=collect(game), old_vars=variables(game))
    names = {t.lower(): t for t in w.traits}
    for rel, lines in ix.lines.items():
        if rel.startswith((FOLDER, "common/name_lists/", "common/random_names/")) or not rel.endswith(".txt"):
            continue
        asked: dict[int, list[str]] = {}
        for no, line in enumerate(lines, 1):
            if "trait" in line.lower():
                for said in ASKED.findall(line.split("#", 1)[0]):
                    if (key := names.get(said.lower())) and key not in w.used:
                        asked.setdefault(no, []).append(key)
        for no in sorted(acting(lines, set(asked))) if asked else ():      # nur, wo auch etwas davon abhängt
            for key in asked[no]:
                w.used.setdefault(key, f"{rel}:{no}")
                if rel.startswith(ACTS):
                    w.acted.setdefault(key, []).append((rel, no))
    w.given, w.every, w.known = classfit.given(mod), collect(ix.lines), classfit.defined(ix.lines)
    w.later = classfit.later(mod)
    w.jobs = realmjobs.Jobs(ix.lines)
    w.copied = classfit.copied({g.file for g in w.given}, game_root)
    gone = _off(w)
    w.items = {k: t for k, t in w.items.items() if k not in gone}
    w.skipped = len(gone)
    return w


def _off(w: World) -> set[str]:
    """Abgeschaltet: „randomized = no“, ohne Wirkung, und kein Skript nennt sie. Nur ganze Familien, sonst wäre eine Stufe noch zu bekommen."""
    families: dict[str, list[Trait]] = {}
    for t in w.traits.values():
        families.setdefault(t.base, []).append(t)
    idle = {b: f for b, f in families.items() if all("no" in t.get("randomized") and "yes" not in t.get("starting_ruler_trait") and t.key not in w.used and not _acts(w, t) for t in f)}
    if not idle:
        return set()
    names = {t.key.lower(): b for b, f in idle.items() for t in f}
    word = re.compile(r"(?<!\w)(?:" + "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + r")(?!\w)", re.I)
    for rel, lines in w.lines.items():
        if rel.endswith(".txt") and not rel.startswith((FOLDER, "common/name_lists/", "common/random_names/")):
            text = "\n".join(lines)
            if word.search(text):                            # Kommentare zählen nicht
                for line in lines:
                    for m in word.finditer(line.split("#", 1)[0]):
                        idle.pop(names[m[0].lower()], None)
    return {t.key for f in idle.values() for t in f}


def twice(body: list) -> list[tuple[str, str, list[str]]]:
    """[(Block, Name, verschiedene Werte)]: derselbe Wert mehrmals im selben Block mit Modifikatoren."""
    out = []
    for k, v in body:
        if isinstance(v, list) and k.endswith("modifier"):
            seen: dict[str, list[str]] = {}
            for name, x in v:
                if name and isinstance(x, str) and (NUMBER.fullmatch(x) or x.startswith("@")):
                    seen.setdefault(name, []).append(x)
            out += [(k, name, list(dict.fromkeys(xs))) for name, xs in seen.items() if len(set(xs)) > 1]
    return out


def replaced(w: World, t: Trait) -> tuple[list[str], str]:
    """(was sie ersetzt, was sie ersetzen müsste). Nur bei nummerierten Stufen: Ohne Nummer ist eine andere Vorstufe oft gewollt."""
    old = [v for x in t.get("replace_traits") for v in ([x] if isinstance(x, str) else [y for _, y in x if isinstance(y, str)])]
    m = re.fullmatch(r"(.+)_(\d+)", t.key)
    if not old or not m or int(m[2]) < 2:
        return old, ""
    want = f"{m[1]}_{int(m[2]) - 1}"
    want = want if want in w.traits else m[1] if m[2] == "2" and m[1] in w.traits else ""
    return old, want if want and want not in old else ""


def tooltip_keys(t: Trait) -> list[str]:
    out = [v for k, v in t.body if k in TOOLTIPS and isinstance(v, str)]
    for v in t.get("triggered_desc"):
        out += [x for k, x in v if k == "text" and isinstance(x, str)] if isinstance(v, list) else []
    return list(dict.fromkeys(out))


def _acts(w: World, t: Trait) -> bool:
    for k, v in t.body:
        if EFFECTS.search(k) and v not in ([], "no"):
            return True
        if k == "inline_script" and not _icon(v):            # könnte alles Mögliche enthalten: nachsehen, sonst nichts behaupten
            name = v if isinstance(v, str) else next((x for a, x in v if a == "script"), "")
            lines = w.lines.get(f"common/inline_scripts/{name}.txt")
            if lines is None or any("modifier" in x or "effect" in x for x in lines):
                return True
    return False


def _promised(w: World, t: Trait) -> str:
    """„# Trait effects in x.txt“: Steht sie dort wirklich?"""
    for line in w.lines[t.file][t.line - 1:t.end]:
        if m := MENTION.search(line):
            files = [rel for rel in w.lines if rel.endswith("/" + m.group(1))]
            if not any(re.search(rf"\b{re.escape(t.key)}\b", x.split("#", 1)[0]) for rel in files for x in w.lines[rel]):
                return f". Ein Kommentar verweist auf {m.group(1)}, dort kommt sie nicht vor"
    return ""


def sure(w: World) -> list[Finding]:
    out: list[Finding] = []
    en, de = (lambda k: w.text("english", k)), (lambda k: w.text("german", k))
    check = lambda t, key, what, must: out.extend(check_text(w, t, key, what, must))
    families: dict[str, list[Trait]] = {}
    for t in w.traits.values():
        families.setdefault(t.base, []).append(t)
    for base, family in families.items():
        first = w.traits[base]
        check(first, base, "Der Name", True)
        check(first, base + "_desc", "Die Beschreibung", False)          # viele Eigenschaften haben auch im Grundspiel keine
        for t in family:
            if t is not first:
                for key, what in ((t.key, "Der Name"), (t.key + "_desc", "Die Beschreibung")):
                    if en(key) is not None or de(key) is not None:       # ohne eigenen Text gilt der der ersten Stufe
                        check(t, key, what, False)
            for key in tooltip_keys(t):
                check(t, key, "Der Untertitel" if key in t.get("custom_subtitle") else "Der Tooltip", True)
        idle = [t for t in family if not _acts(w, t)]
        seen = _promised(w, first)
        if idle and not any(t.key in w.used for t in family):
            tip = [t for t in idle if tooltip_keys(t)]
            for t in tip or idle:
                old = w.old.get(t.key)
                lost = bool(old) and any(EFFECTS.search(k) for k, _ in old.body)
                given = not lost and "no" in t.get("randomized")
                out.append(Finding(WIRKUNG, t.key, f"wirkung {base}",
                                   ("Nur ein Tooltip, keine Wirkung" if tip else "Keine Wirkung, auch kein Tooltip") + (", im Grundspiel hat sie eine" if lost else ", kann Absicht sein: Sie wird nur per Skript vergeben" if given else "")
                                   + ". Kein Modifikator, kein Effekt, und kein Skript außerhalb von common/traits fragt sie ab" + seen,
                                   ("has a tooltip but no effect" if tip else "has neither an effect nor a tooltip") + (", but it has an effect in the base game" if lost else "")
                                   + ". No modifier, no effect, and no script checks for it"))
    for t in w.traits.values():
        for block, name, xs in twice(t.body):
            out.append(Finding(DOPPELT, t.key, f"doppelt {t.base} {block} {name}", f"In {block} steht {name} mehrmals, mit verschiedenen Werten: {', '.join(xs)}", f"`{block}` contains `{name}` more than once with different values: {', '.join(xs)}"))
        old, want = replaced(w, t)
        if want:
            out.append(Finding(ERSETZT, t.key, f"ersetzt {t.key}", f"replace_traits nennt {', '.join(old)}, die Stufe davor heißt aber {want}. Beim Aufstieg bliebe sie stehen", f"`replace_traits` names {', '.join(f'`{x}`' for x in old)}, but the tier before is `{want}`", level=MAYBE))
    for t in w.traits.values():
        old = w.old.get(t.key)
        (said, now), (was_said, was) = weight(t, w.vars), weight(old, w.old_vars) if old else ("", None)
        if now is None or was is None or now == was:
            continue
        if min(now, was) <= 0 or max(now, was) / min(now, was) >= FAR:
            n, o = f"{now:g}", f"{was:g}"
            named = f" ({said} statt {was_said})" if said != n or was_said != o else ""
            out.append(Finding(GEWICHT, t.key, f"gewicht {said} {was_said} {n} {o}", f"Grundgewicht {n}, im Grundspiel {o}{named}", f"base weight is {n}, {o} in the base game" + (f" (`{said}` instead of `{was_said}`)" if named else "")))
    out += classfit.sure(w, w.every, w.given, w.known, w.copied)
    out += classfit.doubt(w, w.every, w.old, w.later)
    out += realmfit.home(w, w.old) + realmfit.jobs(w, w.old)
    out += levelup.sure(w.traits, w.lines, lambda t: weight(t, w.vars)[1], w.old, w.vars, w.old_vars)
    return out


# --------------------------------------------------------------------------
# Für die lokale KI
# --------------------------------------------------------------------------

# Kennbuchstabe -> (Art in der Tabelle, Frage, Titel im Bericht)
CHECKS = {
    "A": ("Text und Wirkung", "Widerspricht der Text (Name, Beschreibung, Tooltip) der Wirkung im Skript? Zum Beispiel anderer Rohstoff, anderes Vorzeichen, andere Zahl.", "text does not match the effect"),
    "B": ("Klasse", "Ist die Wirkung für die genannte Klasse nutzlos, weil Anführer dieser Klasse nie dort eingesetzt werden, wo sie wirkt?", "effect does not fit the leader class"),
    "C": ("Widerspruch", "Widersprechen sich zwei Angaben im Skript, sodass sie sich aufheben oder nie gelten?", "effects contradict each other"),
    "D": ("Hohe Stufe", "Nur bei Stufe 2 und höher: Ist die Stufe nicht besser als die davor?", "higher tier is not better"),
}
CONTEXT = """Es geht um Eigenschaften von Anführern. Klassen: Kommandant (commander: Flotten, Armeen, auch Planeten), Beamter (official: Planeten, Sektoren, Diplomatie), Forscher (scientist: Forschungsschiffe, Forschung, auch Planeten), legendär (legend).
Wo eine Wirkung gilt: modifier und fleet_modifier = dort, wo der Anführer eingesetzt ist; planet_modifier = als Gouverneur; sector_modifier = im ganzen Sektor; councilor_modifier = im Rat, das geht mit jeder Klasse; self_modifier = beim Anführer selbst; triggered_background_planet_modifier = auf seinem Heimatplaneten, sobald er im Reich ist, auch ohne Posten oder auf einem Schiff. Ein Vergleich vor und nach dem Ernennen beweist dort nichts.
Werte mit _mult sind Anteile: 0.05 heißt +5 %. Bei Kosten, Unterhalt (upkeep) und Zeit ist ein negativer Wert gut.
Steht unter dem Eintrag „Wirkt auch über ein Skript“, kommt ein Teil der Wirkung von dort: Dass sie im Eintrag selbst fehlt, ist dann kein Fehler.
Normal und kein Fehler: Höhere Stufen haben andere Werte und eigene Tooltips. „-10 %“ im Text und -0.1 im Skript sind dasselbe. Der Text nennt nicht jede Wirkung. „friendly territory“ und „friendly systems“ meinen dasselbe. Was in [ ] steht, ersetzt das Spiel."""
def classes(t: Trait) -> list[str]:
    return [CLASSES.get(x, x) for v in t.get("leader_class") for x in ([v] if isinstance(v, str) else [y for _, y in v if isinstance(y, str)])]


def tell(w: World, t: Trait) -> str:
    cut = lambda s, n: s if len(s) <= n else s[:n].rstrip() + " …"
    out = [f"Schlüssel: {t.key}" + (f" (Stufe {t.tier} von {t.base})" if t.base != t.key else ""), "Klassen: " + (", ".join(classes(t)) or "nicht genannt")]
    for what, keys in (("Name", [t.key, t.base]), ("Beschreibung", [t.key + "_desc", t.base + "_desc"]), *(("Tooltip", [k]) for k in tooltip_keys(t)[:3])):
        key = next((k for k in keys if w.text("english", k) is not None or w.text("german", k) is not None), "")
        for lang, word in (("english", "EN"), ("german", "DE")):
            if key and (text := said(w, lang, key)):
                out.append(f"{what} {word}: {cut(text, 350)}")
    out += ["Skript:", cut(short(t.body, NOISE), 1600)]
    names = {k.split("/")[1] for k in values(t)}
    named = [f"{n} = {text}" for n in sorted(names) if (text := next((x for k in (f"mod_{n}", f"MOD_{n.upper()}") if (x := said(w, "english", k))), "") or "")]
    return "\n".join(out + (["Bedeutung: " + "; ".join(named[:10])] if named else []))


def more(w: World, t: Trait) -> str:
    """Wo Events, Skripteffekte und Skriptwerte etwas von der Eigenschaft abhängig machen, höchstens zwei Stellen. Steht nicht in tell: Daran hängt, ob ein Ergebnis noch gilt."""
    out = []
    order = lambda p: (("common/script_values/", "common/scripted_effects/", "common/on_actions/", "events/").index(next(x for x in ACTS if p[0].startswith(x))), p)
    seen: set[str] = set()
    for rel, no in sorted(w.acted.get(t.key, []), key=order):
        if rel in seen or len(out) == 2:
            continue
        seen.add(rel)
        lines = [" ".join(x.split("#", 1)[0].split()) for x in w.lines[rel][max(0, no - 3):no + 9]]
        text = re.sub(r"\n(?=\}(?:\n|$))", " ", "\n".join(x for x in lines if x))      # schließende Klammern ans Ende der Zeile davor
        out.append(f"{rel}:{no}\n{text[:400]}")
    return "Wirkt auch über ein Skript, Ausschnitt:\n" + "\n".join(out) if out else ""


def excused(w: World, t: Trait, letter: str) -> bool:
    """Behauptungen, die sich nachrechnen lassen und nicht stimmen."""
    if letter != "D":
        return False
    before = next((x for x in w.traits.values() if x.base == t.base and x.tier == t.tier - 1), None)
    if t.base == t.key or before is None:
        return True                                          # keine höhere Stufe, oder nichts zum Vergleichen
    old, new = values(before), values(t)
    return any(abs(v) > abs(old.get(k, 0)) for k, v in new.items()) or any(k.startswith("on_gained") for k, _ in t.body)

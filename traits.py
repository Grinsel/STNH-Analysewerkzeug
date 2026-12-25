"""
Bereich „Anführereigenschaften“ der Großprüfung (sweep.py): auflisten, ohne KI prüfen, für die lokale KI aufbereiten.

  collect   alle Eigenschaften für Anführer aus common/traits der Mod, höhere Stufen bei ihrer ersten
  sure      was sich ohne KI sicher sagen lässt: Texte, Wirkung, Grundgewicht
  tell      eine Eigenschaft als Text für die KI

Höhere Stufen ohne eigenen Text sind kein Fehler: Das Spiel nimmt dort den Text der ersten Stufe.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import scanner

NAME, ENGLISH = "Anführereigenschaften", "Leader trait"
FOLDER = "common/traits/"
CLASSES = {"commander": "Kommandant", "official": "Beamter", "scientist": "Forscher", "legend": "legendär"}
TEXT, WIRKUNG, GEWICHT = "Text", "Keine Wirkung", "Grundgewicht"
FAR = 3.0                                        # so viel mehr oder weniger als im Grundspiel gilt als starke Abweichung
# Blöcke und Angaben, die im Spiel etwas bewirken. Wer nichts davon hat, zeigt höchstens Text an
EFFECTS = re.compile(r"modifier$|^on_gained_effect$|^(?:immortal_leaders|ftl_inhibitor|can_retreat|assembly_score|fleet_specialization_tag)$")
TOOLTIPS = ("custom_tooltip", "custom_tooltip_with_modifiers", "custom_subtitle")
# Für die Frage „Passt der Text zur Wirkung?“ unwichtig, kostet nur Platz in der Anfrage
NOISE = {"inline_script", "icon", "selectable_weight", "ai_weight", "trade_acceptance_weight", "opposites", "leader_potential_add", "sorting_priority", "allowed_archetypes"}
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
# Eine Abfrage kann die Wirkung sein: has_trait = x, oder x als Parameter eines Auslösers. Wer sie nur vergibt (add_trait, 4 = x), zählt nicht
ASKED = re.compile(r"\b(?:has_\w*trait\w*|[A-Z][A-Z0-9_]*)\s*=\s*\"?([A-Za-z_]\w*)")
MENTION = re.compile(r"#.*?\b([\w\-]+\.txt)\b")


@dataclass
class Trait:
    key: str
    file: str
    line: int
    end: int
    body: list = field(default_factory=list)     # [(Name, Wert oder Liste)]
    base: str = ""                               # erste Stufe
    tier: int = 1

    def get(self, name: str) -> list:
        return [v for k, v in self.body if k == name]


def parse(text: str) -> list[tuple[str, object, int, int]]:
    """Oberste Einträge einer Datei: (Name, Wert oder Liste, erste Zeile, letzte Zeile)."""
    toks, lines = scanner.tokenize(text)
    pos = 0

    def block() -> list:
        nonlocal pos
        out = []
        while pos < len(toks) and toks[pos] != "}":
            key = toks[pos]
            pos += 1
            if key == "{":                                   # Block ohne Namen
                out.append(("", block()))
                pos += 1
            elif pos < len(toks) and toks[pos] in ("=", "<", ">", "<=", ">=", "!=", "=="):
                op = toks[pos]
                pos += 1
                if pos >= len(toks):
                    break
                if toks[pos] == "{":
                    pos += 1
                    out.append((scanner.unquote(key), block()))
                    pos += 1
                else:
                    out.append((scanner.unquote(key), ("" if op == "=" else op + " ") + scanner.unquote(toks[pos])))
                    pos += 1
            else:
                out.append(("", scanner.unquote(key)))
        return out
    top = []
    while pos < len(toks):
        if toks[pos] in "{}":
            pos += 1
            continue
        start = pos
        one, before = [], pos
        key = toks[pos]
        pos += 1
        if pos < len(toks) and toks[pos] == "=":
            pos += 1
            if pos < len(toks) and toks[pos] == "{":
                pos += 1
                one = block()
                end = min(pos, len(toks) - 1)
                pos += 1
                top.append((scanner.unquote(key), one, lines[start], lines[end]))
            elif pos < len(toks):
                top.append((scanner.unquote(key), scanner.unquote(toks[pos]), lines[start], lines[pos]))
                pos += 1
        pos = max(pos, before + 1)
    return top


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


def variables(files: dict[str, list[str]]) -> dict[str, str]:
    """@name -> Wert, wie in common/scripted_variables festgelegt."""
    out = {}
    for rel, lines in files.items():
        if rel.startswith("common/scripted_variables/"):
            for line in lines:
                if m := re.match(r"\s*(@\w+)\s*=\s*([^\s#]+)", line):
                    out.setdefault(m.group(1), m.group(2))
    return out


def weight(t: Trait, known: dict[str, str]) -> tuple[str, float | None]:
    """(so steht es da, Zahl). None, wenn kein Grundgewicht dasteht oder es sich nicht ausrechnen lässt."""
    for v in t.get("selectable_weight"):
        said = v if isinstance(v, str) else next((x for k, x in v if k in ("weight", "base") and isinstance(x, str)), "")
        value = known.get(said, said)
        return said, float(value) if NUMBER.fullmatch(value) else None
    return "", None


@dataclass
class World:
    """Alles, was die Prüfungen nachschlagen."""
    traits: dict[str, Trait]
    texts: dict[str, dict]                       # Sprache -> Schlüssel -> LocEntry
    lines: dict[str, list[str]]                  # alle Skripte von Mod und Grundspiel, wie sie das Spiel lädt
    vars: dict[str, str]
    old: dict[str, Trait]                        # Eigenschaften des Grundspiels
    old_vars: dict[str, str]
    used: dict[str, str] = field(default_factory=dict)      # Eigenschaft -> Stelle, die sie außerhalb von common/traits nennt
    low: dict[str, set[str]] = field(default_factory=dict)

    def text(self, lang: str, key: str) -> str | None:
        e = self.texts.get(lang, {}).get(key)
        return e.text if e else None


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex."""
    mod = {rel: lines for rel, lines in ix.lines.items() if rel not in ix.vanilla}
    game = {}
    for sub in ("common/traits", "common/scripted_variables"):
        for p in sorted((Path(game_root) / sub).glob("*.txt")):
            game[p.relative_to(game_root).as_posix()] = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    w = World(collect(mod), index.entries, ix.lines, variables(ix.lines), collect(game), variables(game))
    names = {t.lower(): t for t in w.traits}
    for rel, lines in ix.lines.items():
        if rel.startswith((FOLDER, "common/name_lists/", "common/random_names/")) or not rel.endswith(".txt"):
            continue
        for no, line in enumerate(lines, 1):
            if "trait" in line.lower():
                for said in ASKED.findall(line.split("#", 1)[0]):
                    if (key := names.get(said.lower())) and key not in w.used:
                        w.used[key] = f"{rel}:{no}"
    return w


@dataclass
class Finding:
    kind: str
    key: str                                     # Eigenschaft
    cause: str                                   # gleiche Ursache = eine Zeile in der Tabelle
    note: str
    english: str = ""                            # für den Bericht
    sure: bool = True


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
    families: dict[str, list[Trait]] = {}
    for t in w.traits.values():
        families.setdefault(t.base, []).append(t)

    def check(t: Trait, key: str, what: str, must: bool):
        """Ein Text: fehlt er, ist er Englisch, zeigt er einen Schlüssel?"""
        a, b = en(key), de(key)
        if a is None and b is None:
            if must:
                out.append(Finding(TEXT, t.key, f"fehlt {key}", f"{what} fehlt, im Spiel steht der rohe Schlüssel {key}", f"`{key}` has no text, the game shows the raw key"))
            return
        if b is None:
            out.append(Finding(TEXT, t.key, f"deutsch fehlt {key}", f"{what} fehlt auf Deutsch: {key}", f"`{key}` has no German text"))
        elif a is not None and a == b and not scanner._is_trivial(key, "", a):
            out.append(Finding(TEXT, t.key, f"englisch {key}", f"{what} ist auf Deutsch noch Englisch: {key}", f"German text of `{key}` is still English"))
        for lang, text in (("Englisch", a), ("Deutsch", b)):
            if text and (text.strip().lower() == key.lower() or re.fullmatch(r"[a-z]+(?:_[a-z0-9]+){2,}", text.strip()) or scanner.AUTONAME.match(text.strip())):
                out.append(Finding(TEXT, t.key, f"roh {key}", f"{what} zeigt auf {lang} keinen echten Text: {key} = „{text[:60]}“", f"`{key}` shows \"{text[:60]}\" instead of a real text"))
                break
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
        old = w.old.get(t.key)
        (said, now), (was_said, was) = weight(t, w.vars), weight(old, w.old_vars) if old else ("", None)
        if now is None or was is None or now == was:
            continue
        if min(now, was) <= 0 or max(now, was) / min(now, was) >= FAR:
            n, o = f"{now:g}", f"{was:g}"
            named = f" ({said} statt {was_said})" if said != n or was_said != o else ""
            out.append(Finding(GEWICHT, t.key, f"gewicht {said} {was_said} {n} {o}", f"Grundgewicht {n}, im Grundspiel {o}{named}", f"base weight is {n}, {o} in the base game" + (f" (`{said}` instead of `{was_said}`)" if named else "")))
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
Wo eine Wirkung gilt: modifier und fleet_modifier = dort, wo der Anführer eingesetzt ist; planet_modifier = als Gouverneur; sector_modifier = im ganzen Sektor; councilor_modifier = im Rat, das geht mit jeder Klasse; self_modifier = beim Anführer selbst.
Werte mit _mult sind Anteile: 0.05 heißt +5 %. Bei Kosten, Unterhalt (upkeep) und Zeit ist ein negativer Wert gut.
Normal und kein Fehler: Höhere Stufen haben andere Werte und eigene Tooltips. „-10 %“ im Text und -0.1 im Skript sind dasselbe. Der Text nennt nicht jede Wirkung. „friendly territory“ und „friendly systems“ meinen dasselbe. Was in [ ] steht, ersetzt das Spiel."""
VALUE = re.compile(r"\$@(\w+)(?:\|[^$]*)?\$")
CODE = re.compile(r"§.|£[^£\s]*£?|\\n|\\t")


def said(w: World, lang: str, key: str, depth: int = 0) -> str:
    """Text, wie er im Spiel ungefähr dasteht: Verweise eingesetzt, Farben weg."""
    text = w.text(lang, key)
    if text is None:
        return ""
    if not w.low:
        w.low.update({x: {k.lower() for k in v} for x, v in w.texts.items()})
    text = VALUE.sub(lambda m: w.vars.get("@" + m.group(1), m.group(1)), text)      # $@x_amt|1$ zeigt den Wert der Skriptvariablen
    if depth < 4:
        text = scanner.VAR_REF.sub(lambda m: said(w, lang, m.group(1), depth + 1) if w.text(lang, m.group(1)) is not None else m.group(1), text)
    return " ".join(CODE.sub(" ", text).split())


def _short(body, depth: int = 0) -> str:
    """Block in einer Zeile, ohne was für die Fragen nichts hergibt."""
    if isinstance(body, str):
        return body
    out = []
    for k, v in body:
        if depth == 0 and k in NOISE:
            continue
        inner = _short(v, depth + 1)
        out.append(f"{k} = {{ {inner} }}" if k and isinstance(v, list) else f"{k} = {inner}" if k else inner if isinstance(v, str) else f"{{ {inner} }}")
    return ("\n" if depth == 0 else " ").join(out)


def classes(t: Trait) -> list[str]:
    return [CLASSES.get(x, x) for v in t.get("leader_class") for x in ([v] if isinstance(v, str) else [y for _, y in v if isinstance(y, str)])]


def values(t: Trait) -> dict[str, float]:
    """Alle Modifikatoren mit ihrer Zahl: „planet_modifier/x_mult“ -> 0.1"""
    out: dict[str, float] = {}

    def walk(body, where):
        for k, v in body:
            if isinstance(v, list):
                walk(v, where)
            elif NUMBER.fullmatch(v) and k not in ("mult", "weight", "factor"):
                out[f"{where}/{k}"] = out.get(f"{where}/{k}", 0) + float(v)
    for k, v in t.body:
        if k.endswith("modifier") and isinstance(v, list):
            walk(v, k)
    return out


def tell(w: World, t: Trait) -> str:
    cut = lambda s, n: s if len(s) <= n else s[:n].rstrip() + " …"
    out = [f"Schlüssel: {t.key}" + (f" (Stufe {t.tier} von {t.base})" if t.base != t.key else ""), "Klassen: " + (", ".join(classes(t)) or "nicht genannt")]
    for what, keys in (("Name", [t.key, t.base]), ("Beschreibung", [t.key + "_desc", t.base + "_desc"]), *(("Tooltip", [k]) for k in tooltip_keys(t)[:3])):
        key = next((k for k in keys if w.text("english", k) is not None or w.text("german", k) is not None), "")
        for lang, short in (("english", "EN"), ("german", "DE")):
            if key and (text := said(w, lang, key)):
                out.append(f"{what} {short}: {cut(text, 350)}")
    out += ["Skript:", cut(_short(t.body), 1600)]
    names = {k.split("/")[1] for k in values(t)}
    named = [f"{n} = {text}" for n in sorted(names) if (text := next((x for k in (f"mod_{n}", f"MOD_{n.upper()}") if (x := said(w, "english", k))), "") or "")]
    return "\n".join(out + (["Bedeutung: " + "; ".join(named[:10])] if named else []))


def excused(w: World, t: Trait, letter: str) -> bool:
    """Behauptungen, die sich nachrechnen lassen und nicht stimmen."""
    if letter != "D":
        return False
    before = next((x for x in w.traits.values() if x.base == t.base and x.tier == t.tier - 1), None)
    if t.base == t.key or before is None:
        return True                                          # keine höhere Stufe, oder nichts zum Vergleichen
    old, new = values(before), values(t)
    return any(abs(v) > abs(old.get(k, 0)) for k, v in new.items()) or any(k.startswith("on_gained") for k, _ in t.body)

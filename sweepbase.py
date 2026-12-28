"""
Was alle Bereiche der Großprüfung (sweep.py) brauchen: Skripte lesen, Texte nachschlagen, Texte ohne KI prüfen.

Ein Bereich ist ein Modul wie traits.py oder civics.py und wird nur in sweep.AREAS eingetragen. Er hat:
  NAME, ENGLISH      Name des Bereichs, und wie ein Eintrag im englischen Bericht heißt
  KINDS              Arten der Funde ohne KI, für den Filter
  CHECKS, CONTEXT    Fragen an die lokale KI: Kennbuchstabe -> (Art, Frage, Titel im Bericht), dazu was sie wissen muss
  build(ix, index, game_root) -> World
  sure(world) -> [Finding]                 was sich ohne KI finden lässt. Finding.level sagt, ob es sicher ist oder nur ein Verdacht
  tell(world, item)  ein Eintrag als Text für die KI. Ändert er sich, wird der Eintrag neu geprüft
  more(world, item)  freiwillig: was andere Dateien mit dem Eintrag machen, auch für die KI. Ändert es sich, kommt nur ein offener Verdacht noch einmal dran
  excused(world, item, Kennbuchstabe)      Behauptung der KI, die nachweislich nicht stimmt
Sind CHECKS leer, gibt es in diesem Bereich nichts für die lokale KI. SKIPPED sagt, was World.skipped hier zählt.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import scanner

TEXT = "Text"
SURE, MAYBE = "sicher", "Verdacht"
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


@dataclass
class Item:
    key: str
    file: str
    line: int
    end: int
    body: list = field(default_factory=list)     # [(Name, Wert oder Liste)]
    base: str = ""                               # Einträge mit derselben Basis bleiben zusammen, z. B. Stufen
    tier: int = 1

    def get(self, name: str) -> list:
        return [v for k, v in self.body if k == name]


@dataclass
class World:
    """Alles, was die Prüfungen nachschlagen."""
    items: dict[str, Item]
    texts: dict[str, dict]                       # Sprache -> Schlüssel -> LocEntry
    lines: dict[str, list[str]]                  # alle Skripte von Mod und Grundspiel, wie sie das Spiel lädt
    vars: dict[str, str]
    low: dict[str, set[str]] = field(default_factory=dict)
    skipped: int = 0                             # abgeschaltete Einträge, sie werden nicht geprüft
    shelf: object = None                         # cards.Shelf: dieselben Einträge im Grundspiel, für die Karten
    ghosts: dict[str, Item] = field(default_factory=dict)    # Einträge, zu denen es Funde gibt, die aber nicht in items stehen, zum Beispiel weil es sie gar nicht gibt

    def item(self, key: str) -> Item:
        return self.items.get(key) or self.ghosts[key]

    def text(self, lang: str, key: str) -> str | None:
        e = self.texts.get(lang, {}).get(key)
        return e.text if e else None


@dataclass
class Finding:
    kind: str
    key: str                                     # Eintrag
    cause: str                                   # gleiche Ursache = eine Zeile in der Tabelle
    note: str
    english: str = ""                            # für den Bericht
    place: str = ""                              # Datei:Zeile, wenn es nicht im Eintrag selbst steht
    level: str = SURE                            # MAYBE: ohne KI gefunden, kann aber anders gemeint sein
    # Nur für die Karte (cards.py), alles freiwillig
    ask: str = ""                                # eigene Frage an die lokale KI
    spots: list = field(default_factory=list)    # eigene Codestellen: (Datei:Zeile, Text, aus dem Grundspiel?)
    proof: str = ""                              # Art des Belegs, leer = steht im Code
    date: str = ""                               # Datum im Spiel, Pflicht bei einem Beleg aus einem Spielstand
    clear: bool = False                          # am Code eindeutig: überspringt die lokale KI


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


# Darin steht nur, was der Spieler zu sehen bekommt oder wie sich die KI-Reiche verhalten. Wer hier nach etwas fragt, bewirkt nichts
DISPLAY = {"desc", "title", "triggered_desc", "triggered_name", "conditional_tooltip", "tooltip", "text", "localization_key", "picture", "picture_event_data", "icon", "portrait", "room", "show_sound", "custom_gui",
           "ai_weight", "ai_chance", "ai_will_do", "ai_allow", "ai_priority", "random_weight", "ai_playable"}
BRACES = re.compile(r'"[^"]*"|([\w.:@|-]+)\s*(?:=|[<>]=?)\s*\{|([{}])')


def acting(lines: list[str], wanted: set[int]) -> set[int]:
    """Welche dieser Zeilen (ab 1) stehen an einer Stelle, an der wirklich etwas passiert? Wo nur eine Anzeige davon abhängt, zählt es nicht."""
    out, stack, hidden, last = set(), [], 0, max(wanted, default=0)
    for no, line in enumerate(lines[:last], 1):
        for m in BRACES.finditer(line.split("#", 1)[0]):
            if m[1] is not None or m[2] == "{":
                show = (m[1] or "").lower() in DISPLAY
                stack.append(show)
                hidden += show
                if show and no in wanted:                    # „desc = { trigger = { has_civic = x } … }“ in einer Zeile
                    wanted = wanted - {no}
            elif m[2] == "}" and stack:
                hidden -= stack.pop()
        if no in wanted and not hidden:
            out.add(no)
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


def check_text(w: World, item: Item, key: str, what: str, must: bool, kind: str = TEXT, place: str = "") -> list[Finding]:
    """Ein Text: fehlt er, ist er Englisch, zeigt er einen Schlüssel?"""
    a, b = w.text("english", key), w.text("german", key)
    if a is None and b is None:
        return [Finding(kind, item.key, f"fehlt {key}", f"{what} fehlt, im Spiel steht der rohe Schlüssel {key}", f"`{key}` has no text, the game shows the raw key", place)] if must else []
    out = []
    if b is None:
        out.append(Finding(kind, item.key, f"deutsch fehlt {key}", f"{what} fehlt auf Deutsch: {key}", f"`{key}` has no German text", place))
    elif a is not None and a == b and not scanner._is_trivial(key, "", a):
        out.append(Finding(kind, item.key, f"englisch {key}", f"{what} ist auf Deutsch noch Englisch: {key}", f"German text of `{key}` is still English", place))
    for lang, text in (("Englisch", a), ("Deutsch", b)):
        if text and (text.strip().lower() == key.lower() or re.fullmatch(r"[a-z]+(?:_[a-z0-9]+){2,}", text.strip()) or scanner.AUTONAME.match(text.strip())):
            out.append(Finding(kind, item.key, f"roh {key}", f"{what} zeigt auf {lang} keinen echten Text: {key} = „{text[:60]}“", f"`{key}` shows \"{text[:60]}\" instead of a real text", place))
            break
    return out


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


def short(body, noise=(), depth: int = 0) -> str:
    """Block in einer Zeile, ohne was für die Fragen nichts hergibt."""
    if isinstance(body, str):
        return body
    out = []
    for k, v in body:
        if depth == 0 and k in noise:
            continue
        inner = short(v, noise, depth + 1)
        out.append(f"{k} = {{ {inner} }}" if k and isinstance(v, list) else f"{k} = {inner}" if k else inner if isinstance(v, str) else f"{{ {inner} }}")
    return ("\n" if depth == 0 else " ").join(out)


def values(t) -> dict[str, float]:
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

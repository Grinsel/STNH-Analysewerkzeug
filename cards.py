"""
Karten: Wer prüft was, und wie es weitergegeben wird.

  Werkzeug    zählt, vergleicht und schlägt nach. Zu jedem Verdacht legt es eine Karte an (make): Regel, Codestellen aus Mod und Grundspiel, Beleg und genau eine Frage
  lokale KI   bekommt nur diese Karte (prompt) und antwortet ja, nein oder unklar. Ohne wörtliches Zitat daraus zählt die Antwort nicht (read). Sie sucht nichts selbst
  Claude      bekommt, was die lokale KI bestätigt oder offen lässt, dazu je Regel ein paar „nein“ als Stichprobe (sample). Was am Code eindeutig ist, geht gleich zu ihm (clear)
Erst ein Urteil von Claude, einem Menschen oder einem Test im Spiel gibt einen Verdacht frei. Das ändert sich hier nicht, siehe sweep.Group.ready.
Ein Beleg aus einem Spielstand gilt nur mit dem Datum im Spiel. Eine Anzeige im Tooltip ist kein Beleg dafür, dass etwas wirkt.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

import nature

CODE, SAVE, SHOWN = PROOFS = ("steht im Code", "im Spielstand nachgezählt", "nur in der Anzeige gesehen")
YES, NO, OPEN = ANSWERS = ("ja", "nein", "unklar")
FOUND = "vom Werkzeug gefunden"                  # der erste Stand jeder Karte
LOCAL = {x: f"lokale KI: {x}" for x in ANSWERS}
SAMPLE = 2                                       # so viele „nein“ je Regel gehen trotzdem zu Claude, damit übersehene Fehler auffallen
LINES, CHARS = 60, 1800                          # je Codestelle
LINE = re.compile(r"^\W*P\s?1\W*\|(.+)$", re.M)


class Refused(ValueError):
    """Dieser Beleg gilt nicht."""


@dataclass
class Spot:
    place: str                                   # Datei:Zeile, bei einem Spielstand das Datum im Spiel
    text: str
    game: bool = False                           # aus dem Grundspiel


@dataclass
class Card:
    rule: str
    key: str
    claim: str
    question: str
    spots: list[Spot] = field(default_factory=list)
    proof: str = CODE
    date: str = ""                               # Datum im Spiel, nur bei einem Beleg aus einem Spielstand
    clear: bool = False                          # am Code eindeutig: überspringt die lokale KI

    def dump(self) -> dict:
        return asdict(self)

    @property
    def shown(self) -> str:
        return self.proof + (f" ({self.date})" if self.date else "")


def load(d) -> Card | None:
    """Aus dem Zwischenstand. None, wenn dort keine ist oder sie nicht gilt."""
    try:
        c = Card(**{**d, "spots": [Spot(**s) for s in d["spots"]]})
        return check(c)
    except (TypeError, KeyError, ValueError, AttributeError):
        return None


def check(c: Card) -> Card:
    if c.proof not in PROOFS:
        raise Refused("Unbekannte Art von Beleg.")
    if c.proof == SAVE and not re.fullmatch(r"\d{3,5}\.\d{1,2}\.\d{1,2}(?: bis \d{3,5}\.\d{1,2}\.\d{1,2})?", c.date):
        raise Refused("Ein Beleg aus einem Spielstand gilt nur mit dem Datum im Spiel.")
    if not c.spots:
        raise Refused("Ohne Stelle gibt es nichts zu beurteilen.")
    return c


class Shelf:
    """Die Einträge des Grundspiels, nur gelesen. Jeder Ordner höchstens einmal."""

    def __init__(self, root: Path | None):
        self.root, self.folders = Path(root) if root else None, {}

    def spot(self, folder: str, key: str) -> Spot | None:
        if self.root is None or not folder.startswith("common/"):
            return None
        if folder not in self.folders:
            self.folders[folder] = {}
            for p in sorted((self.root / folder).glob("*.txt")):
                try:
                    lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
                except OSError:
                    continue
                for n, line in enumerate(lines, 1):
                    if m := re.match(r"([A-Za-z_]\w*)\s*=\s*\{", line):
                        self.folders[folder].setdefault(m[1], (f"{folder}/{p.name}", n, lines))
        got = self.folders[folder].get(key)
        return Spot(f"{got[0]}:{got[1]}", excerpt(got[2], got[1], _end(got[2], got[1])), True) if got else None


def _end(lines: list[str], start: int) -> int:
    """Letzte Zeile des Blocks, der in Zeile start beginnt."""
    deep = 0
    for n in range(start, min(len(lines), start + 400) + 1):
        code = lines[n - 1].split("#", 1)[0]
        deep += code.count("{") - code.count("}")
        if deep <= 0:
            return n
    return min(len(lines), start + LINES)


def excerpt(lines: list[str], a: int, b: int) -> str:
    """Zeilen a bis b, ohne leere und Kommentare, gekürzt."""
    out = [x.rstrip().replace("\t", "  ") for x in lines[max(0, a - 1):b] if x.split("#", 1)[0].strip()]
    text = "\n".join(out[:LINES])
    return text if len(out) <= LINES and len(text) <= CHARS else text[:CHARS].rpartition("\n")[0] + "\n…"


def make(world, f) -> Card:
    """f: sweepbase.Finding. Ohne eigene Codestellen: der Eintrag selbst, die genannte Stelle, falls sie woanders liegt, und derselbe Eintrag im Grundspiel."""
    spots, item = [Spot(*s) for s in f.spots], world.item(f.key)
    if not spots:
        rel, _, line = f.place.rpartition(":")
        if item.file in world.lines:
            spots.append(Spot(f"{item.file}:{item.line}", excerpt(world.lines[item.file], item.line, item.end)))
        if rel in world.lines and line.isdigit() and not (rel == item.file and item.line <= int(line) <= item.end):
            spots.append(Spot(f.place, excerpt(world.lines[rel], int(line) - 6, int(line) + 6)))
        if world.shelf and (there := world.shelf.spot(item.file.rpartition("/")[0], f.key)):
            spots.append(there)
    return check(Card(f.kind, f.key, f.note, f.ask or "Stimmt diese Behauptung, und ist es deshalb wahrscheinlich ein Fehler?", [s for s in spots if s.text.strip()], f.proof or CODE, f.date, f.clear))


def tell(c: Card) -> str:
    """Die ganze Karte als Text."""
    out = [f"Regel: {c.rule}", f"Eintrag: {c.key}", f"Verdacht: {c.claim}", f"Beleg: {c.shown}"]
    for s in c.spots:
        out += ["", f"{'Grundspiel' if s.game else 'Mod'}, {s.place}:" if c.proof != SAVE else f"{s.place}:", s.text]
    if c.proof != SAVE and not any(s.game for s in c.spots):
        out += ["", "Im Grundspiel wurde dazu nichts gefunden."]
    return "\n".join(out)


def prompt(mark: str, area: str, context: str, c: Card, language: str) -> str:
    """Eine Karte, eine Frage."""
    return f"""{mark}, Einzelfrage: {area}

Du bekommst genau einen Verdacht aus der Stellaris-Mod „Star Trek: New Horizons“ mit den passenden Stellen. Das Werkzeug hat ihn ohne KI gefunden, er kann falsch sein.
{context}

{tell(c)}

Frage: {c.question}

Regeln:
- Beantworte nur diese Frage und nur mit dem, was oben steht. Suche und rate nichts dazu.
- Belege jede Antwort mit einem wörtlichen Zitat aus den Stellen oben.
- Reicht das Gezeigte nicht, antworte „unklar“.
- {nature.RULE}

Antworte nur mit einer Zeile in dieser Form, ohne weiteren Text:
P1 | ja oder nein oder unklar | "wörtliches Zitat" | Grund in höchstens 25 Wörtern

Schreibe den Grund {language}.
"""


def read(c: Card, answer: str, quoted) -> dict:
    """{says, quote, why}. Leer, wenn die Antwort nicht zählt. quoted: sweep.quoted, dieselbe Prüfung wie bei allen Behauptungen der KI."""
    flat = lambda s: " ".join(re.sub(r"[\"„“”`]", "", s).split()).lower()
    text = flat("\n".join(s.text for s in c.spots))
    for m in LINE.finditer(answer):
        parts = [p.strip() for p in m[1].strip().strip("|").split("|")]
        says = parts[0].strip("*() .„“\"").lower()
        if says in ANSWERS and len(parts) >= 3 and quoted(flat(quote := parts[1].strip(" \"„“”`")), text):
            return {"says": says, "quote": quote[:200], "why": " ".join(" | ".join(parts[2:]).split())[:240]}
    return {}


def together(says: list[str]) -> str:
    """Mehrere Einträge derselben Ursache: Ein Ja genügt, ein fehlendes Ergebnis lässt alles offen."""
    return "" if not says or "" in says else YES if YES in says else OPEN if OPEN in says else NO


def sample(found: list, chosen: list) -> list:
    """Zeilen, zu denen die lokale KI „nein“ sagt und die trotzdem mitgehen: je Regel der markierten höchstens SAMPLE, schon beurteilte zählen mit."""
    out = []
    for kind in dict.fromkeys(g.kind for g in chosen):
        no = [g for g in found if g.kind == kind and g.own and g.local == NO]
        need = SAMPLE - sum(bool(g.says) or g in chosen for g in no)
        out += sorted((g for g in no if not g.says and g not in chosen), key=lambda g: g.cause)[:max(0, need)]
    return out

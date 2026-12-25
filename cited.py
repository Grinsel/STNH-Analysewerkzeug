"""
Stellen, die eine Analyse nennt, ohne KI nachlesen und der Gegenprüfung mitgeben.

Claude sieht beim Analysieren selbst in die Dateien, die lokale Gegenprüfung kennt sonst nur die Fundstellen und hielte Richtiges für unbelegt.

  places   Datei und Zeile, dazu die Namen, die daneben stehen sollen
  collect  Text dieser Stellen aus Mod oder Grundspiel, und was daran nicht stimmt
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

HEAD = "## Von der Analyse genannte Stellen (ohne KI nachgelesen, verlässlich, gelten als Beleg)"
AROUND = 3                                       # Zeilen davor und dahinter
MOST, LONG = 14, 24                              # Stellen, Zeilen je Stelle
FILE = r"((?:(?:mod|stellaris)/)?(?:[\w.\-]+/)*[\w.\-]+\.(?:txt|gui|gfx|yml|asset|csv))"
NUMBER = r"(\d{1,6})(?:\s*(?:-|–|—|bis|to)\s*(\d{1,6}))?"
AFTER = re.compile(FILE + r"[`*\"“”]*(?:\s*:\s*|[\s,(]*(?:in\s+)?(?:Zeilen?|Z\.|lines?|L\.?|rivi\w*)\s*)" + NUMBER, re.I)
BEFORE = re.compile(r"(?:Zeilen?|lines?|rivi\w*)\s*" + NUMBER + r"\s*(?:in|von|der Datei|of|,|\()*\s*[`*\"“„]*" + FILE, re.I)
NAME = re.compile(r"\b[A-Za-z]\w*(?:_\w+)+\b|\b[A-Za-z]\w*_\w*\.\d+\b")


@dataclass
class Place:
    file: str
    first: int
    last: int
    names: list[str] = field(default_factory=list)


def places(analysis: str) -> list[Place]:
    """In der Reihenfolge der Analyse, jede Stelle einmal."""
    out: list[Place] = []
    text = analysis.replace("\\", "/")
    found = [(m.start(), m[1], m[2], m[3], m) for m in AFTER.finditer(text)] + [(m.start(), m[3], m[1], m[2], m) for m in BEFORE.finditer(text) if not AFTER.match(text, m.start(3))]
    found.sort(key=lambda x: x[0])
    for n, (at, file, a, b, m) in enumerate(found):
        file = re.sub(r"^(?:mod|stellaris)/", "", file)
        first = int(a)
        last = int(b) if b and first <= int(b) else first
        if any(p.file == file and p.first <= first and last <= p.last for p in out) or not first:
            continue
        start, end = text.rfind("\n", 0, at) + 1, text.find("\n", m.end())
        end = end if end >= 0 else len(text)
        before = found[n - 1][4].end() if n and found[n - 1][4].end() > start else start
        if before > start or n + 1 < len(found) and found[n + 1][0] < end:
            start, end = before, at                          # mehrere Stellen in einer Zeile: Nur was davorsteht, gehört sicher dazu
        names = list(dict.fromkeys(NAME.findall(re.sub(FILE, " ", text[start:end]))))
        out.append(Place(file, first, last, names[:6]))
    return out[:MOST]


def _find(file: str, roots: list[tuple[str, Path]], known) -> tuple[str, str, Path] | None:
    """(Mod oder Grundspiel, Pfad, Datei). known: Pfade der Mod, für Angaben ohne Ordner."""
    for label, root in roots:
        try:
            p = (root / file).resolve()
            if p.is_file() and p.is_relative_to(Path(root).resolve()):
                return label, file, p
        except (OSError, ValueError):
            continue
    if "/" not in file:
        same = [k for k in known if k.rsplit("/", 1)[-1].lower() == file.lower()]
        if len(same) == 1:
            return roots[0][0], same[0], roots[0][1] / same[0]
    return None


def collect(analysis: str, mod: Path, game: Path | None, known=(), limit: int = 9000) -> tuple[str, list[str]]:
    """(Abschnitt für die Gegenprüfung, was es nicht gibt). known: Pfade der Skriptdateien der Mod."""
    roots = [("Mod", Path(mod))] + ([("Grundspiel", Path(game))] if game else [])
    parts, wrong, read, room = [], [], {}, limit
    for p in places(analysis):
        at = _find(p.file, roots, known)
        if not at:
            wrong.append(f"Die Datei {p.file} gibt es weder in der Mod noch im Grundspiel.")
            parts.append(f"- {p.file}:{p.first}: {wrong[-1]}")
            continue
        label, rel, path = at
        if path not in read:
            try:
                read[path] = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
            except OSError:
                continue
        lines = read[path]
        if p.first > len(lines):
            wrong.append(f"In {rel} gibt es Zeile {p.first} nicht, die Datei hat {len(lines)}.")
            parts.append(f"- {rel}:{p.first}: {wrong[-1]}")
            continue
        a, b = max(1, p.first - AROUND), min(len(lines), max(p.last, p.first) + AROUND, p.first + LONG)
        shown = [f"  {n:>5} | {lines[n - 1].strip()[:200] if rel.endswith('.yml') else lines[n - 1][:160].rstrip()}" for n in range(a, b + 1)]
        text = f"- {rel}, Zeile {p.first}{f' bis {p.last}' if p.last > p.first else ''} ({label}):\n" + "\n".join(shown)
        seen = "\n".join(lines[a - 1:b]).lower()
        if p.names and not any(n.lower() in seen for n in p.names):       # verrutscht oder verwechselt
            where = [f"{n} in Zeile {k}" for n in p.names if (k := next((i for i, x in enumerate(lines, 1) if n.lower() in x.lower()), 0))]
            text += f"\n  Dort steht etwas anderes: Daneben nennt die Analyse {', '.join(p.names[:3])}. " + (f"In dieser Datei steht {', '.join(where[:3])}." if where else "In dieser Datei kommt davon nichts vor.")
        if len(text) > room:
            parts.append(f"- {rel}:{p.first}: aus Platzgründen nicht gezeigt")
            continue
        room -= len(text)
        parts.append(text)
    return ("\n\n" + HEAD + "\n" + "\n".join(parts) + "\n") if parts else "", list(dict.fromkeys(wrong))

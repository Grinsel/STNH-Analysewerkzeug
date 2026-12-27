"""
Skriptdateien der Testmod lesen und schreiben, ohne etwas daran zu verändern, das niemand geändert hat. Ohne Oberfläche, siehe scriptedit.py.

  read      Text mit einfachen Zeilenenden, dazu, wie die Datei aussah: BOM, Zeilenenden, lesbar?
  encode    zurück in Bytes. BOM und Zeilenende jeder unveränderten Zeile bleiben, neue Zeilen bekommen das übliche der Datei
  brackets  Klammern zählen, mit Zeile, wo es nicht passt
  partner   Gegenstück einer Klammer
  diff      Unterschied zum Original, auch bei sehr langen Dateien schnell
  Drafts    Ungespeichertes übersteht einen Absturz
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

BOM = b"\xef\xbb\xbf"
OPEN, CLOSE = "{", "}"
QUOTED = re.compile(r'"[^"\n]*"')


@dataclass
class Doc:
    text: str = ""
    bom: bool = False
    eol: str = "\n"                              # das übliche der Datei
    ends: list[str] | None = None                # je Zeile, nur wenn sie sich unterscheiden
    fine: bool = True                            # fehlerfrei gelesen? Sonst nur ansehen
    sha: str = ""
    lines: list[str] = field(default_factory=list)


def sha(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()


def read(path: Path) -> Doc:
    """OSError, wenn es sie nicht gibt."""
    data = Path(path).read_bytes()
    body = data[len(BOM):] if data.startswith(BOM) else data
    try:
        raw, fine = body.decode("utf-8"), True
    except UnicodeDecodeError:
        raw, fine = body.decode("utf-8", "replace"), False
    crlf = raw.count("\r\n")
    single = raw.count("\n") - crlf
    text = raw.replace("\r\n", "\n")
    doc = Doc(text, data.startswith(BOM), "\r\n" if crlf > single else "\n", None, fine and "\0" not in raw, sha(data), text.split("\n"))
    if crlf and single:
        doc.ends = [("\r\n" if line.endswith("\r") else "\n") for line in raw.split("\n")]
    return doc


def encode(doc: Doc, text: str) -> bytes:
    if doc.ends is None:
        raw = text.replace("\n", doc.eol) if doc.eol != "\n" else text
    else:
        new = text.split("\n")
        ends = [doc.eol] * len(new)
        for a, b, n in _same(doc.lines, new):
            ends[b:b + n] = doc.ends[a:a + n]
        raw = "".join(line + (end if i < len(new) - 1 else "") for i, (line, end) in enumerate(zip(new, ends)))
    return (BOM if doc.bom else b"") + raw.encode("utf-8")


def _trim(a: list[str], b: list[str]) -> tuple[int, int]:
    """(gleich am Anfang, gleich am Ende)"""
    most, top = min(len(a), len(b)), 0
    while top < most and a[top] == b[top]:
        top += 1
    low = 0
    while low < most - top and a[-1 - low] == b[-1 - low]:
        low += 1
    return top, low


def _same(a: list[str], b: list[str]) -> list[tuple[int, int, int]]:
    """Unveränderte Stücke: (Zeile alt, Zeile neu, Anzahl)"""
    top, low = _trim(a, b)
    mid = difflib.SequenceMatcher(None, a[top:len(a) - low], b[top:len(b) - low], autojunk=True).get_matching_blocks()
    return [(0, 0, top)] + [(m.a + top, m.b + top, m.size) for m in mid if m.size] + ([(len(a) - low, len(b) - low, low)] if low else [])


def diff(old: list[str], new: list[str], around: int = 2) -> str:
    """Wie difflib.unified_diff, ohne die beiden Kopfzeilen. Verglichen wird nur zwischen der ersten und der letzten Änderung."""
    top, low = _trim(old, new)
    if top == len(old) == len(new):
        return ""
    skip, keep = max(0, top - around), max(0, low - around)
    out = list(difflib.unified_diff(old[skip:len(old) - keep], new[skip:len(new) - keep], lineterm="", n=around))[2:]
    shift = lambda m: f"{m[1]}{int(m[2]) + skip}"
    return "\n".join(re.sub(r"([-+])(\d+)", shift, line) if line.startswith("@@") else line for line in out)


def code(line: str) -> str:
    """Die Zeile gleich lang, Texte in Anführungszeichen und Kommentare durch Leerzeichen ersetzt."""
    line = QUOTED.sub(lambda m: " " * len(m[0]), line)
    at = line.find("#")
    return line if at < 0 else line[:at] + " " * (len(line) - at)


def brackets(text: str) -> list[tuple[int, str]]:
    """[(Zeile, was nicht passt)]. Leer, wenn alles aufgeht."""
    stack: list[int] = []
    out: list[tuple[int, str]] = []
    guess = 0                                    # erste Zeile, die ganz links einen neuen Block beginnt, obwohl noch einer offen ist
    for n, line in enumerate(text.split("\n"), 1):
        c = code(line)
        if stack and not guess and re.match(r"[\w@.:\-]+\s*=\s*\{", c):
            guess = n
        for x in c:
            if x == OPEN:
                stack.append(n)
            elif x == CLOSE:
                if stack:
                    stack.pop()
                else:
                    out.append((n, "Hier schließt eine Klammer, die nie geöffnet wurde."))
        if not stack:
            guess = 0
    if stack:
        out.append((guess or stack[-1], f"Vor dieser Zeile fehlt wohl eine schließende Klammer, geöffnet in Zeile {stack[0]}." if guess else "Diese Klammer wird nie geschlossen."))
    return out[:5]


def partner(lines: list[str], n: int, col: int, most: int = 20000) -> tuple[int, int] | None:
    """Gegenstück der Klammer in lines[n][col], als (Zeile, Spalte) ab 0."""
    c = code(lines[n])
    if col >= len(c) or c[col] not in OPEN + CLOSE:
        return None
    step, depth = (1 if c[col] == OPEN else -1), 0
    i = n
    while 0 <= i < len(lines) and abs(i - n) <= most:
        c = code(lines[i])
        spots = range(len(c)) if step > 0 else range(len(c) - 1, -1, -1)
        for k in spots:
            if i == n and (k < col if step > 0 else k > col):
                continue
            if c[k] in OPEN + CLOSE:
                depth += 1 if (c[k] == OPEN) == (step > 0) else -1
                if not depth:
                    return i, k
        i += step
    return None


def write(target: Path, data: bytes) -> None:
    """Erst vollständig schreiben, dann ersetzen: Ein Absturz mittendrin lässt den alten Stand stehen."""
    new = target.with_name(target.name + ".tmp")
    new.write_bytes(data)
    try:
        new.replace(target)
    except PermissionError:                      # gerade von einem anderen Programm geöffnet
        target.write_bytes(data)
        new.unlink(missing_ok=True)


def backup(target: Path, folder: Path, rel: str) -> Path | None:
    """Der Stand vor dem ersten Speichern dieser Sitzung."""
    if not target.is_file():
        return None
    base = folder / time.strftime("%Y-%m-%d_%H%M%S")
    copy = (base / rel).resolve()
    if not copy.is_relative_to(base.resolve()):
        raise ValueError(f"liegt nicht im Ordner: {rel}")
    copy.parent.mkdir(parents=True, exist_ok=True)
    copy.write_bytes(target.read_bytes())
    return copy


class Drafts:
    """Ungespeicherter Text je Datei, mit dem Stand, auf dem er aufbaut."""

    def __init__(self, folder: Path, root: Path, rel: str):
        self.file, self.rel = Path(folder) / f"{sha(f'{Path(root).name}/{rel}'.encode())[:16]}.json", rel

    def get(self) -> tuple[str, str] | None:
        """(Text, Prüfsumme der Datei, zu der er gehört)"""
        try:
            d = json.loads(self.file.read_text(encoding="utf-8"))
            return (d["text"], d["sha"]) if d["rel"] == self.rel and isinstance(d["text"], str) and isinstance(d["sha"], str) else None
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def keep(self, text: str, base: str) -> bool:
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            new = self.file.with_suffix(".tmp")
            new.write_text(json.dumps({"rel": self.rel, "sha": base, "text": text}, ensure_ascii=False), encoding="utf-8")
            new.replace(self.file)
            return True
        except OSError:
            return False

    def drop(self) -> None:
        try:
            self.file.unlink(missing_ok=True)
        except OSError:
            pass

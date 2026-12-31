"""
Was ist neu zwischen zwei Beta-Versionen? (nur lesen, funktioniert auch ohne git.exe)

Verglichen wird nicht zeilenweise, sondern nach Definitionen: Events nach ID, Skriptobjekte nach Name,
Texte nach Schlüssel. So sieht man „STH_borg.1007 geändert“ statt verschobener Zeilen.
"""
from __future__ import annotations

import difflib
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import newgame
import versions as vs

FOLDERS = ("common", "events", "interface", "localisation/english", "localisation/german", "localisation/replace", "map", "prescripted_countries")
TEXT_EXT = (".txt", ".gui", ".gfx", ".yml", ".asset")


@dataclass
class Change:
    kind: str        # Event, Skript, Text EN, Text DE, Karte, Datei
    name: str
    file: str
    state: str       # neu, geändert, entfernt
    old: str = ""
    new: str = ""
    hint: str = ""   # Bezug zu Fall oder Testmod
    text: str = ""   # Zusammenfassung statt Unterschied, bei Karten
    need: str = ""   # „Neues Spiel nötig“, siehe newgame.py
    why: str = ""
    reports: dict = field(default_factory=dict)  # Nummer im Berichte-Repo -> Titel. Steht auch in hint
    gap: dict = field(default_factory=dict)      # Sprache -> fehlende Schlüssel, nur bei neuen Objekten, siehe whatnext.gaps

    def diff(self) -> str:
        if self.text:
            return self.text
        if self.kind.startswith("Text"):
            return "\n".join(x for x in (f"- {self.old}" if self.old else "", f"+ {self.new}" if self.new else "") if x)
        return "\n".join(list(difflib.unified_diff(self.old.splitlines(), self.new.splitlines(), "alt", "neu",
                                                   lineterm="", n=3))[2:])


class Repo(vs.MiniGit):
    def commits(self, n: int = 12) -> list[tuple[str, str, str]]:
        """[(sha, Mod-Version, Datum)], neueste zuerst."""
        out, sha = [], self.head()
        for _ in range(n):
            try:
                c = self.commit(sha)
            except KeyError:
                break
            out.append((sha, c["subject"][:12], time.strftime("%Y-%m-%d %H:%M", time.localtime(c["time"]))))
            if not c["parents"]:
                break
            sha = c["parents"][0]
        return out

    def history(self, sha: str, n: int) -> list[tuple[str, str, float]]:
        """[(sha, Betreff, Zeit)] ab diesem Commit, immer dem ersten Vorgänger nach. Fehlt schon der erste, stimmt etwas nicht: KeyError."""
        out = []
        for _ in range(n):
            try:
                c = self.commit(sha)
            except KeyError:                                 # flach geholt, davor gibt es hier nichts
                if not out:
                    raise
                break
            out.append((sha, c["subject"], c["time"]))
            if not c["parents"]:
                break
            sha = c["parents"][0]
        return out

    def tree(self, sha: str) -> dict[str, tuple[bool, str]]:
        """name -> (ist_ordner, sha)"""
        _, data = self._read(bytes.fromhex(sha))
        out, i = {}, 0
        while i < len(data):
            sp = data.index(b" ", i)
            z = data.index(b"\0", sp)
            out[data[sp + 1:z].decode("utf-8", "replace")] = (data[i:sp] == b"40000", data[z + 1:z + 21].hex())
            i = z + 21
        return out

    def root(self, commit: str) -> str:
        _, body = self._read(bytes.fromhex(commit))
        return body.split(b"\n", 1)[0].split()[1].decode()

    def sub(self, root: str, path: str) -> str:
        for p in path.split("/"):
            t = self.tree(root)
            if p not in t or not t[p][0]:
                return ""
            root = t[p][1]
        return root

    def text(self, sha: str) -> str:
        return self._read(bytes.fromhex(sha))[1].decode("utf-8-sig", "replace").replace("\r\n", "\n") if sha else ""

    def changed_files(self, a: str, b: str) -> list[tuple[str, str, str]]:
        """[(pfad, blob_alt, blob_neu)] – '' wenn die Datei fehlt."""
        out: list[tuple[str, str, str]] = []

        def walk(prefix: str, x: str, y: str):
            if x == y:
                return
            tx, ty = self.tree(x) if x else {}, self.tree(y) if y else {}
            for name in sorted(set(tx) | set(ty)):
                (dx, sx), (dy, sy) = tx.get(name, (False, "")), ty.get(name, (False, ""))
                if sx == sy:
                    continue
                path = f"{prefix}/{name}"
                if dx or dy:
                    walk(path, sx if dx else "", sy if dy else "")
                else:
                    out.append((path, sx, sy))
        ra, rb = self.root(a), self.root(b)
        for f in FOLDERS:
            walk(f, self.sub(ra, f), self.sub(rb, f))
        return out


TOP = re.compile(r"^\s*([@\w.\-:]+)\s*=\s*(\{)?")
EVENT_ID = re.compile(r"^\s*id\s*=\s*\"?([\w.]+)\"?", re.M)
KEY = re.compile(r"^\s*(?:key|name)\s*=\s*\"?([\w.\-]+)\"?", re.M)
LOC = re.compile(r"^\s*([A-Za-z0-9_.\-']+):\d*\s*\"(.*)\"\s*(?:#.*)?$")


def _strip(line: str) -> str:
    return re.sub(r'"[^"\n]*"', '""', line).split("#", 1)[0]


def definitions(text: str) -> dict[str, str]:
    """Oberste Blöcke einer Skriptdatei: Name (bei Events die ID, bei Bauteilen der key) -> Text."""
    out: dict[str, str] = {}
    depth, name, buf = 0, "", []
    for line in text.splitlines():
        code = _strip(line)
        if depth == 0:
            m = TOP.match(code)
            if not m:
                continue
            name, buf = m.group(1), []
        buf.append(line.rstrip())
        depth = max(0, depth + code.count("{") - code.count("}"))
        if depth == 0 and buf:
            block = "\n".join(buf)
            if name.endswith("_event") or name == "event":
                e = EVENT_ID.search(block)
                name = e.group(1) if e else name
            elif name.endswith("_template") or name in ("guiTypes", "spriteTypes"):
                e = KEY.search(block)
                name = e.group(1) if e else name
            base, n = name, 2
            while name in out:
                name = f"{base} ({n})"
                n += 1
            out[name] = block
            buf = []
    return out


def _norm(block: str) -> str:
    return re.sub(r"\s+", " ", "\n".join(l.split("#", 1)[0] for l in block.splitlines())).strip()


def compare(repo: Repo, a: str, b: str, progress=None, start=lambda: set()) -> tuple[list[Change], list[str]]:
    """Zwei Versionen aus demselben Git-Verlauf."""
    import sides                                             # erst hier: sides braucht dieses Modul
    return between(sides.Commit(repo, a), sides.Commit(repo, b), progress, start)


def between(a, b, progress=None, start=lambda: set()) -> tuple[list[Change], list[str]]:
    """Änderungen von a (alt) nach b (neu), beide aus sides.py; dazu die Liste aller geänderten Dateien. start() -> Events, die nur beim Spielstart laufen."""
    out: list[Change] = []
    import sides
    files = sides.differing(a, b, progress or (lambda m: None))
    for n, (path, sa, sb) in enumerate(files, 1):
        if progress:
            progress(f"Vergleiche Versionen … {n}/{len(files)}")
        state = "neu" if not sa else "entfernt" if not sb else "geändert"
        if not path.lower().endswith(TEXT_EXT):
            out.append(Change("Datei", path.rsplit("/", 1)[-1], path, state))
            continue
        ta, tb = a.text(path, sa) if sa else "", b.text(path, sb) if sb else ""
        if path.startswith("map/setup_scenarios/"):          # ein einziger Block mit über tausend Systemen
            short, text = newgame.scenario(ta, tb)
            out.append(Change("Karte" if short else "Datei", path.rsplit("/", 1)[-1], path, state if short or state != "geändert" else "nur Kommentare/Leerzeichen", text=f"{short}\n\n{text}" if short else ""))
            continue
        if path.endswith(".yml"):
            kind = "Text DE" if "/german/" in path else "Text EN" if "/english/" in path else "Text"
            da = {m.group(1): m.group(2) for m in map(LOC.match, ta.splitlines()) if m}
            db = {m.group(1): m.group(2) for m in map(LOC.match, tb.splitlines()) if m}
            same = lambda x, y: x == y
        else:
            kind = "Event" if path.startswith("events/") else "Skript"
            da, db = definitions(ta), definitions(tb)
            same = lambda x, y: _norm(x) == _norm(y)
        before = len(out)
        for k in list(dict.fromkeys([*db, *da])):
            x, y = da.get(k, ""), db.get(k, "")
            if k in da and k in db and same(x, y):
                continue
            out.append(Change(kind, k, path, "neu" if k not in da else "entfernt" if k not in db else "geändert", x, y))
        if len(out) == before:
            out.append(Change("Datei", path.rsplit("/", 1)[-1], path, "nur Kommentare/Leerzeichen"))
    begins = start() if any(c.kind == "Event" for c in out) else set()
    for c in out:
        if c.state != "nur Kommentare/Leerzeichen":
            c.need, c.why = newgame.need(c.file, re.sub(r" \(\d+\)$", "", c.name), c.old, c.new, start=begins)
    return out, [f[0] for f in files]


def named(c: Change) -> None:
    """Berichte mit Nummer und Titel vorn in hint."""
    rest = [x for x in c.hint.split(" · ") if x and not x.startswith("Bericht #")]
    c.hint = " · ".join([f"Bericht #{no}: {title}".replace(" · ", " – ") if title else f"Bericht #{no}" for no, title in c.reports.items()] + rest)


def mark(changes: list[Change], files: list[str], cases: list[tuple], testfiles: list[str],
         testkeys: list[str]) -> None:
    """Bezug zu gemeldeten Fällen und zur Testmod eintragen. cases: (Titel, Namen) oder (Titel, Namen, Nummer im Berichte-Repo)"""
    for c in changes:
        base = re.sub(r" \(\d+\)$", "", c.name)
        mine = [(title, no[0] if no else 0) for title, names, *no in cases if base in names]
        c.reports = {no: title for title, no in mine if no}
        hints = [f"Fall: {title}" for title, no in mine if not no]
        if c.file in testfiles:
            hints.append("Testmod-Datei – Kopie ist veraltet")
        if c.kind.startswith("Text") and base in testkeys:
            hints.append("Textkorrektur in der Testmod")
        c.hint = " · ".join(dict.fromkeys(hints))
        named(c)


def report(changes: list[Change], old: str, new: str, limit: int = 40) -> str:
    """Kurzfassung als Text."""
    out = [f"Änderungen {old} → {new}", ""]
    hits = [c for c in changes if c.hint]
    out.append("Betrifft deine Fälle oder die Testmod:" if hits else
               "Keine Änderung betrifft direkt deine gespeicherten Fälle oder die Testmod.")
    out += [f"  {c.state}: {c.name} ({c.file}) – {c.hint}" for c in hits[:limit]]
    for level in (newgame.SURE, newgame.MAYBE):
        if got := [c for c in changes if c.need == level]:
            out += ["", f"{level}:"] + [f"  {c.state}: {c.name} ({c.file}) – {c.why}" for c in got[:limit]] + ([f"  … (+{len(got) - limit})"] if len(got) > limit else [])
    groups: dict[str, list[Change]] = {}
    for c in changes:
        groups.setdefault(c.file, []).append(c)
    out.append("")
    for f, cs in sorted(groups.items()):
        n = {s: sum(c.state == s for c in cs) for s in ("neu", "geändert", "entfernt")}
        out.append(f"{f}: " + (", ".join(f"{v} {s}" for s, v in n.items() if v) or cs[0].state))
        out.append("    " + ", ".join(c.name for c in cs[:8]) + (f" … (+{len(cs) - 8})" if len(cs) > 8 else ""))
    return "\n".join(out)

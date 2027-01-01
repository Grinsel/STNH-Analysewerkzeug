"""
error.log auswerten (nur lesen, ohne KI).

  parse      Log -> Gruppen gleicher Meldungen mit Anzahl, Datei und Zeile
  Stands     merkt sich je Mod-Version, welche Meldungen (oder Scan-Befunde) es gab: Was ist neu, was war schon da?
  read_logs  aktuelles Log und Sicherungen den Mod-Versionen zuordnen

Eine Gruppe sind alle Meldungen von derselben Stelle der Spiel-Engine (z. B. namelist.cpp:834).
Für „neu“ zählen Zeilennummern, Zahlen und Eigennamen nicht: Sie ändern sich mit jeder Version und jeder Partie.
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import versions as vs

HEAD = re.compile(r"^\[\d\d:\d\d:\d\d\]\[([^\]]+)\]:\s?(.*)$")
FOLDERS = "common|events|interface|gfx|localisation|map|prescripted_countries|sound|music|flags|fonts"
REF = re.compile(r"\b((?:" + FOLDERS + r")/[\w./\- ]*?\w\.[a-z]{2,5})\b\"?(?:,?\s+(?:near\s+)?line:?\s*(\d+)|:(\d+))?", re.I)
KEY = re.compile(r"\b[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+\b")


@dataclass
class Entry:
    """Eine Meldung; gleiche Meldungen sind schon zusammengefasst."""
    source: str                     # Stelle in der Engine, z. B. namelist.cpp:834
    text: str
    count: int = 1

    @property
    def refs(self) -> list[tuple[str, int]]:
        """Genannte Skriptstellen, ohne doppelte. Zeile 0 = nur die Datei ist genannt."""
        return list(dict.fromkeys((m.group(1), int(m.group(2) or m.group(3) or 0)) for m in REF.finditer(self.text.replace("\\", "/"))))

    @property
    def id(self) -> str:
        """Bleibt gleich, auch wenn sich Zeilen, Zahlen oder Namen von Reichen und Flotten ändern."""
        text = self.text.replace("\\", "/")
        files = sorted({f.lower() for f, _ in self.refs})
        words = re.findall(r"[^\s,;:()\[\]{}'\"`@]+", REF.sub(" ", text))
        # Großgeschriebenes ist meist ein Eigenname; Schlüssel (mit _ oder ganz in Großbuchstaben) zählen
        kept = [re.sub(r"\d+", "", w) for w in words
                if "_" in w or (w.isupper() and len(w) > 4) or not (w[:1].isupper() or w[:1].isdigit())]
        return " ".join([self.source.split(":")[0], *files, *kept]).lower().strip()


@dataclass
class Group:
    source: str
    entries: list[Entry] = field(default_factory=list)

    @property
    def count(self) -> int:
        return sum(e.count for e in self.entries)

    @property
    def label(self) -> str:
        """Gemeinsamer Anfang und gemeinsames Ende aller Meldungen, dazwischen „…“."""
        first, *rest = [e.text.split("\n")[0].split() for e in self.entries]
        if not rest:
            return " ".join(first)
        a = next((i for i in range(len(first)) if any(i >= len(r) or r[i] != first[i] for r in rest)), len(first))
        room = min(len(first), *(len(r) for r in rest)) - a
        b = next((i for i in range(max(room, 0)) if any(r[-1 - i] != first[-1 - i] for r in rest)), max(room, 0))
        parts = first[:a] + ["…"] + (first[-b:] if b else [])
        return " ".join(parts) if a + b >= 2 else " ".join(first)


def parse(text: str) -> list[Group]:
    """Meldungen zusammenfassen, Reihenfolge wie im Log. Zeilen ohne Zeitstempel gehören zur Meldung davor."""
    found: dict[tuple[str, str], Entry] = {}
    source, lines = "", []

    def close():
        msg = "\n".join(lines).strip()
        if source and msg:
            if (source, msg) in found:
                found[source, msg].count += 1
            else:
                found[source, msg] = Entry(source, msg)

    for line in text.splitlines():
        m = HEAD.match(line)
        if m:
            close()
            source, lines = m.group(1), [m.group(2)]
        elif source:
            lines.append(line.rstrip())
    close()
    groups: dict[str, Group] = {}
    for e in found.values():
        groups.setdefault(e.source, Group(e.source)).entries.append(e)
    return list(groups.values())


def read(path: Path) -> list[Group]:
    return parse(Path(path).read_text(encoding="utf-8-sig", errors="replace"))


# --------------------------------------------------------------------------
# Stand je Mod-Version
# --------------------------------------------------------------------------

class Stands:
    """Eine Datei je Art („log“, „scan“) und Mod-Version: Kennung -> Anzeigetext."""

    def __init__(self, folder: Path, foreign=lambda version: False):
        """foreign(Mod-Version): Stammt der Stand aus der anderen Fassung? Bis 1.33.0 konnte er im falschen Ordner landen."""
        self.folder, self.foreign = Path(folder), foreign

    def _file(self, kind: str, version: str) -> Path:
        return self.folder / f"{kind}_{re.sub(r'[^A-Za-z0-9.-]+', '_', version)}.json"

    def get(self, kind: str, version: str) -> dict:
        try:
            d = json.loads(self._file(kind, version).read_text(encoding="utf-8"))
            return d if isinstance(d.get("ids"), dict) else {}
        except (OSError, ValueError, AttributeError):
            return {}

    def put(self, kind: str, version: str, ids: dict[str, str], when: float, add: bool = False, tool: str = "",
            log: str = "") -> None:
        """add=True: zum bisherigen Stand dazu (jede Partie zeigt andere Fehler). Ein Scan ist immer vollständig."""
        if not version:
            return
        old = self.get(kind, version)
        d = {"version": version, "when": min(when, old.get("when", when)), "tool": tool,
             "logs": sorted({*old.get("logs", []), *([log] if log else [])}),
             "ids": {**old["ids"], **ids} if add and old else ids}
        self.folder.mkdir(parents=True, exist_ok=True)
        self._file(kind, version).write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding="utf-8")

    def before(self, kind: str, version: str, when: float, tool: str = "") -> dict:
        """Jüngster Stand einer älteren Mod-Version, sonst leer."""
        own = self.get(kind, version).get("when", when)
        olds = [d for f in self.folder.glob(f"{kind}_*.json") if (d := self._load(f)) and d["version"] != version
                and d.get("when", 0) < own and d.get("tool", "") == tool and not self.foreign(d["version"])]
        return max(olds, key=lambda d: d["when"], default={})

    @staticmethod
    def _load(f: Path) -> dict:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            return d if isinstance(d, dict) and d.get("version") and isinstance(d.get("ids"), dict) else {}
        except (OSError, ValueError):
            return {}


def error_logs(log_dir: Path) -> list[Path]:
    """Aktuelles error.log, dann die Sicherungen, neueste zuerst."""
    now = [log_dir / "error.log"] if (log_dir / "error.log").is_file() else []
    return now + sorted((log_dir / "backup").glob("error_*.log"), reverse=True)


class LogVersions:
    """Mod-Version, mit der ein Log entstanden ist: laut Git-Verlauf, sonst (nur beim aktuellen Log) die installierte."""

    def __init__(self, mod_root: Path, installed: str, played=lambda when: True, began: float = 0.0):
        """played(Zeitpunkt): War damals diese Fassung eingestellt? Ein Log der anderen gehört nicht in den Vergleich.
        began: Beginn der letzten Partie. Das Spiel liest die Mod beim Start. Wird sie währenddessen aktualisiert, spielt man trotzdem noch die alte."""
        self.mod, self.installed, self.played, self.began = Path(mod_root), installed, played, began
        self.log = vs.reflog(self.mod)
        self._names: dict[str, str] = {}

    def of(self, path: Path) -> str:
        when, sha = path.stat().st_mtime, ""
        if not self.played(when):
            return ""
        if self.began and when >= self.began and path.parent.name != "backup":
            when = self.began
        for ts, s in self.log:
            if ts <= when:
                sha = s
        if sha and sha not in self._names:
            self._names[sha] = vs.subject_of(self.mod, sha)
        return self._names.get(sha, "") or ("" if path.parent.name == "backup" else self.installed)


@dataclass
class Result:
    path: Path
    version: str
    groups: list[Group]
    base: str = ""                                          # Vergleichsversion, leer = keine
    old: set = field(default_factory=set)                   # Kennungen des Vergleichsstands
    gone: list[str] = field(default_factory=list)           # damals da, diesmal nicht

    def is_new(self, e: Entry) -> bool:
        return bool(self.base) and e.id not in self.old


def evaluate(path: Path, log_dir: Path, stands: Stands, lv: LogVersions) -> Result:
    """Log auswerten und mit der vorigen Mod-Version vergleichen. Sicherungen, die noch in keinem Stand stecken, kommen dazu."""
    for f in error_logs(log_dir):
        try:
            ver, when = lv.of(f), f.stat().st_mtime
            name = f"{f.name}@{int(when)}"
            if ver and name not in stands.get("log", ver).get("logs", []):
                stands.put("log", ver, {e.id: e.text[:300] for g in read(f) for e in g.entries}, when, add=True, log=name)
        except OSError:
            continue
    groups, version = read(path), lv.of(path)
    base = stands.before("log", version, path.stat().st_mtime) if version else {}
    now = {e.id for g in groups for e in g.entries}
    return Result(path, version, groups, base.get("version", ""), set(base.get("ids", {})),
                  [t for i, t in base.get("ids", {}).items() if i not in now])


def day(path: Path) -> str:
    return time.strftime("%d.%m.%Y %H:%M", time.localtime(path.stat().st_mtime))

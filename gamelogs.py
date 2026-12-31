"""
Spiel-Logs sichern, je Partie ein Ordner. Stellaris leert game.log und error.log bei jedem Start, darum kommt nach dem Spielen eine Kopie in den eigenen Ordner „spiellogs“.

  spiellogs/<Name des Spielstand-Ordners>/2026-12-30_21-14_game.log.gz     Beginn der Sitzung, gepackt
  spiellogs/verzeichnis.json      was schon gesichert ist, auch leere Logs, damit nichts doppelt kommt

  Read     ein Log: Beginn, Ende und ob darin überhaupt gespielt wurde
  Store    sichern, nachholen, alte Sicherungen einlesen, zuordnen, Platz
  Helper   hält das auch bei geschlossenem Werkzeug am Laufen, siehe logkeeper.py. Hier steht nur, wie es mit Windows startet

In den Ordnern des Spiels wird nur gelesen. Die Kopien bleiben auf diesem PC: Darin stehen Namen von Mitspielern.
"""
from __future__ import annotations

import contextlib
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

FOLDER, INDEX = "spiellogs", "verzeichnis.json"
OPTION, ALWAYS, LIMIT = "keep_logs", "keep_logs_always", "keep_logs_gb"      # Einstellungen
NONE = "Ohne Spielstand"
KINDS = ("game", "error")
PROFILES = ("script_profiling", "script_profiling_summary")      # nur da, wenn jemand im Spiel script_profiler benutzt hat (measure.HOW)
CLOCK = re.compile(rb"^\[(\d\d):(\d\d):(\d\d)\]", re.M)
PLAYED = re.compile(rb"^\[\d\d:\d\d:\d\d\]\[[^\]\n]*\]: \[(\d{4}\.\d{1,2}\.\d{1,2})\]", re.M)
NAME = re.compile(r"(\d{4})-(\d\d)-(\d\d)_(\d\d)-(\d\d)(?:_\d+)?_(game|error|script_profiling|script_profiling_summary)\.log\.gz")
OLD = re.compile(r"(game|error)_(\d{4})-(\d\d)-(\d\d)_(\d\d)-(\d\d)-(\d\d)\.log")      # so nennen sie logsicherung.ps1 und save_gamelog.ps1
SLACK = 600                                      # Sekunden: so viel später als das Log darf der letzte Spielstand noch geschrieben sein


@dataclass
class Read:
    """Was ein Log über seine Sitzung verrät. Die Uhrzeit darin hat keinen Tag, der kommt von der Datei."""
    start: float
    end: float
    played: bool                                 # steht darin wenigstens eine Zeile aus einer Partie?
    digest: str

    @classmethod
    def of(cls, data: bytes, end: float) -> "Read":
        clocks, days, last = [int(h) * 3600 + int(m) * 60 + int(s) for h, m, s in CLOCK.findall(data)], 0, None
        for c in clocks:
            if last is not None and c < last - 3600:         # über Mitternacht. Kleine Rücksprünge kommen vor, wenn mehrere Teile des Spiels zugleich schreiben
                days += 1
            last = c
        long = days * 86400 + clocks[-1] - clocks[0] if clocks else 0
        return cls(end - max(0, long), end, bool(PLAYED.search(data)), hashlib.sha256(data).hexdigest())


@dataclass
class Session:
    """Eine gesicherte Datei."""
    file: Path
    game: str                                    # Ordner der Partie
    kind: str
    start: float
    size: int
    mod: str = ""                                # Mod-Version, die dabei eingestellt war, wenn das Werkzeug lief
    also: list[str] = field(default_factory=list)      # in derselben Sitzung wurden auch diese Partien gespielt


def safe(name: str) -> str:
    """Name eines Spielstand-Ordners als eigener Ordnername."""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")[:100]
    return name if name and not re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", name) else NONE


def games(save_root: Path, start: float, end: float) -> list[str]:
    """In dieser Zeit gespielte Partien, die zuletzt gespeicherte zuerst."""
    found = {}
    try:
        for d in save_root.iterdir():
            if d.is_dir():
                times = [t for f in d.glob("*.sav") if start - 60 <= (t := f.stat().st_mtime) <= end + SLACK]
                if times:
                    found[d.name] = max(times)
    except OSError:
        pass
    return sorted(found, key=lambda n: -found[n])


class Store:
    def __init__(self, folder: Path):
        self.folder = Path(folder)

    # ---------- Verzeichnis ----------
    def _load(self) -> dict:
        try:
            d = json.loads((self.folder / INDEX).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        d = d if isinstance(d, dict) else {}
        return {k: d[k] if isinstance(d.get(k), dict) else {} for k in ("seen", "also", "mod")}

    def _write(self, d: dict) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        new = self.folder / (INDEX + ".tmp")
        new.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        new.replace(self.folder / INDEX)

    @contextlib.contextmanager
    def _alone(self):
        """Werkzeug und Helfer sichern nie zugleich. Ein liegengebliebenes Zeichen gilt nach zwei Minuten nicht mehr."""
        self.folder.mkdir(parents=True, exist_ok=True)
        mark = self.folder / "verzeichnis.sperre"
        for _ in range(100):
            try:
                os.close(os.open(mark, os.O_CREAT | os.O_EXCL))
                break
            except FileExistsError:
                with contextlib.suppress(OSError):
                    if time.time() - mark.stat().st_mtime > 120:
                        mark.unlink()
                time.sleep(0.1)
            except PermissionError:                          # Windows löscht es gerade
                time.sleep(0.1)
        else:
            raise OSError("spiellogs ist gesperrt")
        try:
            yield
        finally:
            with contextlib.suppress(OSError):
                mark.unlink()

    # ---------- Sichern ----------
    def put(self, src: Path, kind: str, save_root: Path, end: float | None = None, mod: str = "", until: float = 0.0) -> Path | None:
        """Eine Kopie anlegen. None: schon da, leer oder nicht lesbar. end: Ende der Sitzung, sonst die Zeit der Datei. until: bis dahin wurde gespielt, auch wenn dieses Log
        früher zuletzt beschrieben wurde."""
        try:
            end = end or src.stat().st_mtime
            data = src.read_bytes()
        except OSError:
            return None
        r, d = Read.of(data, end), self._load()
        if not data or r.digest in d["seen"]:
            return None
        if kind == "game" and not r.played:                  # nur ein Start, oder das Mitschreiben in der Mod war aus
            d["seen"][r.digest] = {"empty": True, "start": int(r.start), "end": int(r.end)}
            self._write(d)
            return None
        played = games(save_root, r.start, max(r.end, until))
        name = safe(played[0]) if played else NONE
        home = self.folder / name
        home.mkdir(parents=True, exist_ok=True)
        stamp, n = time.strftime("%Y-%m-%d_%H-%M", time.localtime(r.start)), 1
        out = home / f"{stamp}_{kind}.log.gz"
        while out.exists():                                  # zwei Sitzungen in derselben Minute
            n += 1
            out = home / f"{stamp}_{n}_{kind}.log.gz"
        new = out.with_suffix(".tmp")
        with gzip.open(new, "wb", 6) as f:
            f.write(data)
        new.replace(out)
        os.utime(out, (end, end))
        rel = out.relative_to(self.folder).as_posix()
        d["seen"][r.digest] = {"file": rel, "end": int(r.end)}
        if mod:
            d["mod"][rel] = mod
        if len(played) > 1:
            d["also"][rel] = [safe(p) for p in played[1:]]
        self._write(d)
        return out

    def keep(self, log_dir: Path, save_root: Path, mod: str = "") -> list[Path]:
        """game.log und error.log der letzten Sitzung. Nur aufrufen, wenn Stellaris nicht läuft."""
        logs = {kind: Path(log_dir) / f"{kind}.log" for kind in (*KINDS, *PROFILES)}
        until = max((f.stat().st_mtime for k, f in logs.items() if k in KINDS and f.is_file()), default=0.0)      # ins error.log schreibt das Spiel oft lange nichts mehr
        with self._alone():
            return [p for kind, f in logs.items() if (p := self.put(f, kind, Path(save_root), mod=mod, until=until))]

    def old(self, log_dir: Path) -> list[Path]:
        """Sicherungen der früheren Skripte, die noch nicht hier sind, nach dem Namen und der Zeit beurteilt."""
        folder, ends = Path(log_dir) / "backup", {int(x.get("end", 0)) for x in self._load()["seen"].values() if isinstance(x, dict)}
        return [f for f in sorted(folder.glob("*.log")) if (at := self._old_end(f)) and int(at) not in ends] if folder.is_dir() else []

    @staticmethod
    def _old_end(f: Path) -> float:
        m = OLD.fullmatch(f.name)
        try:
            return time.mktime((*map(int, m.groups()[1:]), 0, 0, -1)) if m else 0.0
        except (ValueError, OverflowError):
            return 0.0

    def take_old(self, files: list[Path], save_root: Path, say=lambda n: None) -> int:
        n = 0
        for i, f in enumerate(files, 1):
            say(i)
            with self._alone():
                n += self.put(f, OLD.fullmatch(f.name)[1], Path(save_root), self._old_end(f)) is not None
        return n

    # ---------- Ansehen ----------
    def sessions(self) -> list[Session]:
        """Neueste zuerst."""
        d, out = self._load(), []
        also, mods = d["also"], d["mod"]
        if self.folder.is_dir():
            for f in self.folder.glob("*/*.log.gz"):
                if m := NAME.fullmatch(f.name):
                    try:
                        rel = f.relative_to(self.folder).as_posix()
                        out.append(Session(f, f.parent.name, m[6], time.mktime((*map(int, m.groups()[:5]), 0, 0, 0, -1)), f.stat().st_size, str(mods.get(rel) or ""), [x for x in also.get(rel, []) if isinstance(x, str)]))
                    except (OSError, ValueError, OverflowError):
                        continue
        return sorted(out, key=lambda s: (-s.start, s.kind))

    def empties(self) -> list[float]:
        """Beginn der Sitzungen, von denen nur ein leeres Log blieb."""
        return sorted((x["start"] for x in self._load()["seen"].values() if isinstance(x, dict) and x.get("empty") and isinstance(x.get("start"), int)), reverse=True)

    def oldest(self, limit: float) -> list[Session]:
        """Was weg müsste, damit der Rest in limit Bytes passt. Die neueste Sitzung bleibt immer."""
        rows, used, out = self.sessions(), 0, []
        newest = rows[0].start if rows else 0
        for s in rows:
            used += s.size
            if used > limit and s.start != newest:
                out.append(s)
        return out

    def size(self) -> int:
        return sum(s.size for s in self.sessions())

    def move(self, sessions: list[Session], game: str) -> None:
        """Von Hand einer Partie zuordnen."""
        d, home = self._load(), self.folder / safe(game)
        home.mkdir(parents=True, exist_ok=True)
        for s in sessions:
            to = home / s.file.name
            if to.exists() or s.file.parent == home:
                continue
            old = s.file.relative_to(self.folder).as_posix()
            shutil.move(s.file, to)
            rel = to.relative_to(self.folder).as_posix()
            for x in d["seen"].values():
                if isinstance(x, dict) and x.get("file") == old:
                    x["file"] = rel
            for part in ("also", "mod"):
                if old in d[part]:
                    d[part][rel] = d[part].pop(old)
        self._write(d)


def data(f: Path) -> bytes:
    """Inhalt eines Logs, gepackt oder nicht."""
    if f.suffix != ".gz":
        return f.read_bytes()
    with gzip.open(f, "rb") as z:
        return z.read()


def read(f: Path) -> str:
    return data(f).decode("utf-8", "replace")


# --------------------------------------------------------------------------
# Auch bei geschlossenem Werkzeug: startet mit Windows
# --------------------------------------------------------------------------

RUN, VALUE = r"Software\Microsoft\Windows\CurrentVersion\Run", "ARGUS Spiel-Logs"
SCRIPTS = ("logsicherung.ps1", "save_gamelog.ps1")


def _reg():
    if sys.platform != "win32":
        return None
    import winreg
    return winreg


def autostart() -> bool:
    if not (w := _reg()):
        return False
    try:
        with w.OpenKey(w.HKEY_CURRENT_USER, RUN) as k:
            return bool(w.QueryValueEx(k, VALUE)[0])
    except OSError:
        return False


def set_autostart(command: list[str] | None) -> bool:
    """Nur der eine eigene Eintrag des angemeldeten Benutzers. None entfernt ihn."""
    import subprocess
    if not (w := _reg()):
        return False
    try:
        with w.OpenKey(w.HKEY_CURRENT_USER, RUN, 0, w.KEY_SET_VALUE) as k:
            if command:
                w.SetValueEx(k, VALUE, 0, w.REG_SZ, subprocess.list2cmdline(command))
            else:
                try:
                    w.DeleteValue(k, VALUE)
                except FileNotFoundError:
                    pass
        return True
    except OSError:
        return False


def old_starters(startup: Path | None = None) -> list[Path]:
    """Verknüpfungen und Skripte im Autostart-Ordner, die eines der beiden alten Skripte starten. Sie sicherten sonst doppelt."""
    at = startup or Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs/Startup"
    marks = [m for s in SCRIPTS for m in (s.encode(), s.encode("utf-16-le"))]
    out = []
    try:
        for f in at.iterdir():
            if f.is_file() and f.suffix.lower() in (".lnk", ".bat", ".cmd", ".vbs", ".ps1") and f.stat().st_size < 200_000:
                data = f.read_bytes()
                if f.name.lower() in SCRIPTS or any(m.lower() in data.lower() for m in marks):
                    out.append(f)
    except OSError:
        pass
    return out

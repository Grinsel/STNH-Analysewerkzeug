"""
Stellaris-Logs durchsuchen (nur lesen).

- error.log : Skript- und Lokalisierungsfehler mit Datei und Zeile (wird bei jedem Spielstart neu angelegt)
- game.log  : Ablauf (z. B. welches Event wann ausgelöst wurde)
- backup/game_*.log : Sicherungen der alten Skripte save_gamelog.ps1 und logsicherung.ps1
- spiellogs/         : eigene Sicherungen je Partie, gepackt (gamelogs.py)
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import gamelogs


@dataclass
class LogHit:
    file: str
    line: int
    text: str


OWN = Path(__file__).resolve().parent / gamelogs.FOLDER


def kept(kind: str = "", most: int = 5) -> list[Path]:
    """Die neuesten eigenen Sicherungen (gamelogs.py)."""
    return [s.file for s in gamelogs.Store(OWN).sessions() if not kind or s.kind == kind][:most]


def log_files(log_dir: Path, backups: int = 5) -> list[Path]:
    files = [log_dir / "error.log", log_dir / "game.log"]
    bdir = log_dir / "backup"
    if bdir.is_dir():
        files += sorted(bdir.glob("error_*.log"), reverse=True)[:backups]  # neueste zuerst
        files += sorted(bdir.glob("game_*.log"), reverse=True)[:backups]
    files += kept("error", backups) + kept("game", backups)
    return [f for f in files if f.is_file()]


def search_logs(log_dir: Path, needles: list[str], limit: int = 40) -> list[LogHit]:
    """Zeilen, die eine Event-ID, einen Schlüssel oder einen Dateipfad aus der Suche enthalten."""
    needles = [n for n in dict.fromkeys(needles) if n and len(n) >= 5]
    if not needles or not log_dir.is_dir():
        return []
    rx = re.compile("|".join(re.escape(n) for n in sorted(needles, key=len, reverse=True)), re.I)
    hits: list[LogHit] = []
    seen_text: set[str] = set()
    for f in log_files(log_dir):
        try:
            lines = gamelogs.read(f).splitlines()
        except OSError:
            continue
        for no, line in enumerate(lines, 1):
            if rx.search(line):
                core = re.sub(r"^\[[^\]]*\]", "", line).strip()   # Zeitstempel weg -> Dubletten erkennen
                if core in seen_text:
                    continue
                seen_text.add(core)
                rel = f.name if f.parent == log_dir else f"{f.parent.name}/{f.name}"
                hits.append(LogHit(rel, no, line.strip()[:400]))
                if len(hits) >= limit:
                    return hits
    return hits


def format_log_hits(hits: list[LogHit]) -> str:
    if not hits:
        return ""
    out = ["## Einträge aus den Spiel-Logs (error.log, game.log, Sicherungen)"]
    out += [f"- {h.file}:{h.line}: {h.text}" for h in hits]
    return "\n".join(out)


def game_log_excerpt(log_dir: Path, needles: list[str], context: int = 2, max_lines: int = 150) -> str:
    """Auszug aus game.log (und gesicherten game_*.log): Zeilen mit Event-ID/Schlüssel plus etwas Umfeld."""
    needles = [n for n in dict.fromkeys(needles) if n and len(n) >= 5]
    if not needles or not log_dir.is_dir():
        return ""
    rx = re.compile("|".join(re.escape(n) for n in sorted(needles, key=len, reverse=True)), re.I)
    files = [log_dir / "game.log"]
    bdir = log_dir / "backup"
    if bdir.is_dir():
        files += sorted(bdir.glob("game_*.log"), reverse=True)[:5]
    files += kept("game")
    out: list[str] = []
    for f in files:
        if not f.is_file():
            continue
        try:
            lines = gamelogs.read(f).splitlines()
        except OSError:
            continue
        idx = [i for i, l in enumerate(lines) if rx.search(l)]
        if not idx:
            continue
        ver = next((l.split("Game Version:", 1)[1].strip() for l in lines[:5] if "Game Version:" in l), "")
        out.append(f"===== {f.name}" + (f"  (Game Version: {ver})" if ver else "") + " =====")
        keep: list[int] = []
        for i in idx:
            keep += range(max(0, i - context), min(len(lines), i + context + 1))
        last = -1
        for i in sorted(set(keep)):
            if i != last + 1:
                out.append("…")
            out.append(lines[i][:400])
            last = i
            if len(out) >= max_lines:
                out.append("… (gekürzt)")
                return "\n".join(out) + "\n"
    return "\n".join(out) + "\n" if out else ""

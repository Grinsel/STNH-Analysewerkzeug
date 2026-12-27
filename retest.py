"""
Bitte nachtesten: Welche gemeldeten Fälle betreffen Dateien, die sich seit der Meldung geändert haben? (nur lesen)

Gelesen wird der Git-Verlauf der Beta, wie im Reiter Mod-Versionen. Ob ein Fehler wirklich behoben ist, entscheidet der Tester.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import modnews

OPEN = ("gemeldet", "bestätigt", "angenommen", "in Entwicklung behoben", "bitte nachtesten", "Tester sagt: behoben")      # auch das letzte: Ändert sich die Datei wieder, soll der Fall noch einmal auftauchen


@dataclass
class Hint:
    """Was sich zu einem Fall geändert hat."""
    since: str                  # Version der Meldung oder des letzten Nachtests
    now: str
    direct: list[str] = field(default_factory=list)     # Event, Objekt oder Text des Falls selbst: „Name (Datei)“
    files: list[str] = field(default_factory=list)      # sonst geänderte Dateien des Falls
    asked: bool = False                                 # Status „bitte nachtesten“: Die Entwickler haben darum gebeten


def find_commit(commits: list[tuple[str, str, str]], version: str) -> str:
    """Commit zu einem Mod-Hash; Hauptmenü und Commit-Beschreibung nennen ihn manchmal verschieden lang."""
    v = version.strip().lower()
    return next((sha for sha, name, _ in commits if len(v) >= 6 and name and
                 (name.lower().startswith(v) or v.startswith(name.lower()))), "")


def _parts(path: str, text: str) -> dict[str, str]:
    """Inhalt nach Namen (klein geschrieben): Events nach ID, Objekte nach Name, Texte nach Schlüssel."""
    if path.endswith(".yml"):
        found = {m.group(1): m.group(2) for m in map(modnews.LOC.match, text.splitlines()) if m}
    else:
        found = {k: modnews._norm(b) for k, b in modnews.definitions(text).items()}
    return {k.lower(): v for k, v in found.items()}


def _touched(names: dict[str, str], old: dict[str, str], new: dict[str, str]) -> list[str]:
    """Namen des Falls, deren Inhalt sich geändert hat. Zu einem Event gehören auch seine Texte (STH_x.1.title)."""
    out = [name for low, name in names.items() if old.get(low) != new.get(low)]
    for low, name in names.items():
        texts = sorted(k for k in old.keys() | new.keys() if k.startswith(low + ".") and old.get(k) != new.get(k)) if "." in low else []
        out += [name + k[len(low):] for k in texts]
    return list(dict.fromkeys(out))


def check(repo: modnews.Repo, cases: list, progress=None) -> tuple[dict[str, Hint], str, int]:
    """(Fall-ID -> Hinweis, aktuelle Version, Fälle ohne vergleichbare Version)."""
    commits = repo.commits(200)
    if not commits:
        return {}, "", 0
    head, now, _ = commits[0]
    out: dict[str, Hint] = {}
    skipped = 0
    changed: dict[str, dict[str, tuple[str, str]]] = {}         # Commit -> geänderte Dateien
    texts: dict[tuple[str, str], dict[str, str]] = {}           # (Pfad, Blob) -> Inhalt nach Namen

    def parts(path: str, blob: str) -> dict[str, str]:
        if (path, blob) not in texts:
            texts[path, blob] = _parts(path, repo.text(blob))
        return texts[path, blob]

    todo = [c for c in cases if c.status in OPEN]
    for n, c in enumerate(todo, 1):
        if progress:
            progress(f"Prüfe gemeldete Fälle … {n}/{len(todo)}")
        sha = find_commit(commits, c.since)
        if not sha:
            skipped += 1
            continue
        if sha == head:
            continue
        if sha not in changed:
            changed[sha] = {p: (a, b) for p, a, b in repo.changed_files(sha, head)}
        hint = Hint(c.since, now)
        # Textkorrekturen nennen nur Schlüssel: dort zählt nicht die Datei, sondern ob sich der Text geändert hat
        paths = [p for p in changed[sha] if p in c.files or (c.localisation and p.startswith("localisation/"))]
        for path in paths:
            old, new = changed[sha][path]
            touched = []
            if path.lower().endswith(modnews.TEXT_EXT):
                a, b = parts(path, old), parts(path, new)
                touched = _touched(c.names, a, b)
            if touched:
                hint.direct += [f"{name} ({path})" for name in touched]
            elif path in c.files:
                hint.files.append(path)
        if hint.direct or hint.files:
            out[c.id] = hint
    return out, now, skipped


def answer(hint: Hint, fixed: bool) -> str:
    """Antwort für den Beitrag im Forum (englisch, Discord-Markdown)."""
    result = "this is **fixed** for me." if fixed else "the bug is **still there**."
    lines = [f"Retested with version `{hint.now}` (last checked with `{hint.since}`): {result}"]
    names = hint.direct or hint.files
    if names and not fixed:
        lines.append("Changed since then: " + ", ".join(f"`{x}`" for x in names[:5]) + (f" and {len(names) - 5} more" if len(names) > 5 else ""))
    return "\n".join(lines)

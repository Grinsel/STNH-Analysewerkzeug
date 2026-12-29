"""
Alle KIs an einer Stelle: wie sie heißen, wo sie laufen, was sie können. Wer wissen will, ob eine KI selbst nachsieht oder Kontingent kostet, fragt hier und vergleicht keine Namen.
Eine neue KI kommt nur hier dazu. Gemini und andere mit Schlüssel stehen in cloud.PROVIDERS und erscheinen von selbst.

  LOCAL, CLAUDE   feste Kennungen
  table    alle, in der Reihenfolge, in der sie angeboten werden
  get      eine davon, None bei „copy“, „paste“ und Ähnlichem
  local    läuft auf diesem PC
  online   im Internet mit eigenem Schlüssel. Sie sieht mit den Werkzeugen aus localtools.py nach
  deep     eigenes Programm, das Mod und Spiel selbst durchsucht. Nur so eine KI schreibt als Prüfer eine berichtigte Fassung
  named    vom Namen des Prüfers (REVIEWERS) zur Kennung
  there    ist sie eingerichtet? Gefragt wird sie dafür nicht
  boss     wer gefragt wird, wenn die lokale KI nicht weiterkommt
"""
from __future__ import annotations

from dataclasses import dataclass

import cloud

LOCAL, CLAUDE = "ollama", "claude"
HERE, PROGRAM, KEY = "here", "program", "key"    # eigener PC, eigenes Programm mit Konto, Schlüssel


@dataclass(frozen=True)
class AI:
    id: str
    name: str                                    # so steht sie da, auf Deutsch
    company: str
    kind: str
    talk: int                                    # Zeichen eines Verlaufs, die in eine Anfrage passen (digest.py)
    many: int                                    # Entwürfe je Anfrage beim Vorsortieren (triage.py), kleine Modelle verlieren sonst den Überblick
    room: int                                    # Zeichen dafür


def table() -> dict[str, AI]:
    out = [AI(LOCAL, "lokal", "eigener PC", HERE, 45000, 8, 24000), AI(CLAUDE, "Claude", "Anthropic", PROGRAM, 120000, 20, 60000)]
    out += [AI(p.id, p.name, p.company, KEY, 120000, 20, 60000) for p in cloud.PROVIDERS.values()]
    return {a.id: a for a in out}


def get(engine: str) -> AI | None:
    return table().get(engine)


def _kind(engine: str) -> str:
    return a.kind if (a := get(engine)) else ""


def local(engine: str) -> bool:
    return _kind(engine) == HERE


def online(engine: str) -> bool:
    return _kind(engine) == KEY


def deep(engine: str) -> bool:
    return _kind(engine) == PROGRAM


def named(reviewer: str) -> str:
    """„lokal“, „automatisch“ und Unbekanntes sind die lokale KI."""
    return next((a.id for a in table().values() if a.name == reviewer), LOCAL)


def there(app, engine: str) -> bool:
    a = get(engine)
    return bool(a) and (cloud.ready(engine) if a.kind == KEY else app.program_there(engine) if a.kind == PROGRAM else bool(getattr(app, "_engines", ([], False))[0]))


def boss(app) -> str:
    return CLAUDE

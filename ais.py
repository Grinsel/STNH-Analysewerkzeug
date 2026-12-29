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
  used     benutzt der Tester sie überhaupt? (Einstellung „ai_use“)
  order    seine Reihenfolge: Hauptkraft, dann die Prüfer (Einstellung „ai_order“). Ohne eigene Wahl gilt die von immer: lokal, Claude, Gemini
  chain    davon die, die der Tester als Hauptkraft und Prüfer eingetragen hat
  pick     wer eine Aufgabe übernimmt, die ohne eigene Wahl bei einer bestimmten KI liegt
  boss     wer gefragt wird, wenn die lokale KI nicht weiterkommt
  say      ein Text, der Claude nennt, für eine andere KI. Übersetzt wird vorher, darum braucht es dafür keine eigenen Texte
"""
from __future__ import annotations

from dataclasses import dataclass

import cloud
import codexcli
from lang import tr

LOCAL, CLAUDE, CHATGPT = "ollama", "claude", codexcli.ID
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
    out = [AI(LOCAL, "lokal", "eigener PC", HERE, 45000, 8, 24000), AI(CLAUDE, "Claude", "Anthropic", PROGRAM, 120000, 20, 60000), AI(CHATGPT, "ChatGPT", "OpenAI", PROGRAM, 120000, 20, 60000)]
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


USE, ORDER = "ai_use", "ai_order"


def used(app, engine: str) -> bool:
    rows = app.cfg.get(USE)
    return engine in table() and (rows.get(engine) if isinstance(rows, dict) else True) is not False


def ranked(app) -> bool:
    """Hat der Tester selbst eine Reihenfolge festgelegt?"""
    return bool(app.cfg.get(ORDER))


def offered(app, engine: str) -> bool:
    """Soll sie von selbst dastehen? Lokale KI und Claude immer, die übrigen erst, wenn sie eingerichtet oder ausdrücklich gewählt sind."""
    return used(app, engine) and (engine in (LOCAL, CLAUDE) or engine in (app.cfg.get(ORDER) or ()) or there(app, engine))


def order(app) -> list[str]:
    own = app.cfg.get(ORDER) if isinstance(app.cfg.get(ORDER), list) else []
    return [e for e in dict.fromkeys([*(e for e in own if isinstance(e, str)), *table()]) if used(app, e)]


def chain(app) -> list[str]:
    """Hauptkraft und Prüfer, höchstens vier. Fällt ein Prüfer aus, kommt der nächste dran."""
    if not ranked(app):
        rows = order(app)
        return rows[:1] + [e for e in rows[1:] if e == boss(app, rows[0])]
    return [e for e in dict.fromkeys(app.cfg[ORDER]) if isinstance(e, str) and used(app, e)][:4] if isinstance(app.cfg[ORDER], list) else order(app)[:1]


def pick(app, usual: str) -> str:
    """Leer, wenn der Tester gar keine KI benutzt."""
    rows = order(app)
    return usual if usual in rows and not ranked(app) else rows[0] if rows else ""


def boss(app, but: str = "") -> str:
    """but: diese nicht, sie war schon dran. Leer, wenn es keine gibt."""
    rows = [e for e in order(app) if deep(e) and e != but]
    return next((e for e in rows if offered(app, e)), "")


def missing(engine: str) -> str:
    """Ein Satz, wenn diese KI gerade nicht da ist."""
    return "Es ist kein lokales Modell da. Läuft Ollama?" if local(engine) or not engine else "ChatGPT ist nicht bereit. Unter ⚙ Einstellungen, „KI“ hilft „Experte einrichten“." if engine == CHATGPT else say("Claude Code wurde nicht gefunden.", engine) if deep(engine) else f"Für {get(engine).name} ist kein Schlüssel hinterlegt. Eintragen unter ⚙ Einstellungen, „KI“."


def strong(app) -> str:
    """Die beste, die nicht auf diesem PC läuft: für schwierige Fälle beim Vorsortieren. Leer, wenn der Tester nur lokal arbeitet."""
    rows = [e for e in order(app) if not local(e)]
    return next((e for e in rows if there(app, e)), rows[0] if rows else "")


def say(text: str, engine: str) -> str:
    a = get(engine)
    return text if not a or engine == CLAUDE else tr(text).replace("Claude Code", a.name).replace("Claude", a.name)

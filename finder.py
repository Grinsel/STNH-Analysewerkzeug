"""
Die Suche oben im Fenster: findet Orte im Werkzeug und eigene Fälle. Ein Klick führt direkt hin.

  spots    alle Orte: Bereiche, Seiten, Fenster, Einstellungen und ein paar häufige Handgriffe, mit Wörtern, unter denen man sie sucht
  find     Zeilen für die Vorschlagsliste (suggestbox.Box): (Kennung, Name, wo es liegt, Zusatz)
  go       dorthin gehen. Fehlt etwas in dieser Stufe, sagt es das und wechselt nicht von selbst

Gesucht wird nur in dem, was schon geladen ist, nie auf der Platte oder im Internet.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import areas
import logwin
import role
import settings
import tabstrip
from lang import tr

MOST = 10
CASE = "case:"


NOT_YET = ("tasks", "log", "plan", "plays", "news", "sync", "log_")      # erst ab „Fortgeschritten“


@dataclass
class Spot:
    key: str
    name: str                                    # deutsch, wie es im Werkzeug heißt
    where: str
    go: Callable
    words: str = ""                              # andere Wörter dafür
    expert: bool = False
    hint: str = ""
    dev: bool = False

    def text(self) -> str:
        return " ".join((self.name, tr(self.name), self.words, tr(self.words), self.where, tr(self.where), self.hint, tr(self.hint))).lower()


# Wonach man sucht, wenn man den Namen nicht kennt
WORDS = {"start": "anfang übersicht karten", "bug": "beschreiben analysieren ursache ki claude", "rep": "bericht melden discord forum", "tasks": "offen übernehmen lösen zuständig", "cases": "fälle liste status abgleichen", "log": "error.log fehler", "loc": "texte übersetzung fehlt schlüssel",
         "audit": "event flag verweis", "midas": "großprüfung prüfung funde", "plan": "liste abhaken punkte", "plays": "leistung langsam spielstand jahr", "test": "ausprobieren korrektur", "text": "schreiben übersetzen",
         "news": "beta vergleichen änderung fassung", "vanilla": "grundspiel vergleichen fassung stellaris-fassungen"}


def spots(app) -> list[Spot]:
    out = []
    for a in areas.AREAS:
        for i in a.items:
            name = i.name or app.strip_german(app.areas.pages[i.key]).strip()
            hint = i.hint or tabstrip.HINTS.get(name.partition(" ")[2], "")
            out.append(Spot(i.key, name, a.name.partition(" ")[2], lambda i=i: app.go_to(i.key), WORDS.get(i.key, ""), i.expert, hint, i.dev))
    for key, name in settings.PAGES.items():
        out.append(Spot(f"set:{key}", f"⚙ {name}", "Einstellungen", lambda key=key: app.show_settings(key)))
    case, cases = "Fall", "Meldungen"
    out += [Spot("new", "＋ Neuer Fall", case, lambda: (app.go_to("bug"), app.new_case()), "anfangen melden"),
            Spot("idea", "💡 Neuer Vorschlag", cases, app.new_suggestion, "idee verbessern"),
            Spot("sync", "🔄 Abgleichen", cases, lambda: (app.go_to("cases"), app.cases_page.btn_sync.invoke()), "berichte repo github neu"),
            Spot("bench", "📊 Benchmarks", "Einstellungen", app.show_bench, "lokale ki vergleichen modell", True),
            Spot("guide", "❓ Anleitung", "", app.show_guide, "hilfe"),
            Spot("moved", "🧭 Was ist jetzt wo?", "", app.show_moved, "früher umzug reiter alt neu"),
            Spot("log_", "Protokoll", "", app.show_log, "meldungen verlauf"),
            Spot("trace", "Debug-Verlauf", "", lambda: logwin.trace(app), "fehler hintergrund ablauf"),
            Spot("trouble", "🛠 Problem melden", "", app.show_trouble, "fehler im werkzeug absturz")]
    return out


def hits(words: list[str], text: str) -> bool:
    return bool(words) and all(w in text for w in words)


def find(app, text: str) -> list[tuple] | str:
    words = text.lower().split()
    if not words:
        return []
    out = []
    for s in app.spots:
        name = f"{s.name} {tr(s.name)}".lower()
        if (not s.dev or role.of(app.cfg) == role.DEV) and hits(words, s.text()):
            out.append((not hits(words, name), s.expert and not app.expert, (s.key, tr(s.name), tr(s.where), tr("nur in „Experte“") if s.expert and not app.expert else "")))
    out.sort(key=lambda x: x[:2])
    rows = [r for *_, r in out][:MOST]
    for c in reversed(app.known_cases):                      # die neuesten zuerst
        if len(rows) >= MOST:
            break
        row = app.repo.of(c) or {}
        if hits(words, f"{c.title} {c.forum} {' '.join(c.names.values())} #{row.get('no', '')}".lower()):
            rows.append((CASE + c.id, c.title[:80], tr("Meldungen"), tr(c.status)))
    return rows or tr("Nichts gefunden. Die Suche kennt Orte im Werkzeug und deine Fälle.")


def go(app, key: str) -> None:
    app.var_find.set("")
    if key.startswith(CASE):
        c = next((c for c in app.known_cases if c.id == key[len(CASE):]), None)
        if c and not (app.locked and app.hindered()):
            app.open_case_file(c.file)
        return
    s = next((s for s in app.spots if s.key == key), None)
    if not s:
        return
    if s.expert and not app.expert:
        app.var_info.set(f"„{tr(s.name)}“ gibt es nur in „Experte“. Die Stufe stellst du oben rechts um.")
        return
    if app.mode == "anfaenger" and s.key in NOT_YET:
        app.var_info.set(app.LATER)
        return
    s.go()

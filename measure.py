"""
Messlauf: Ist eine Fassung der Mod langsamer als eine andere? Gleicher Spielstand, gleiche Einstellungen, zwei Fassungen, je zwei bis drei Läufe über ein Spieljahr, abwechselnd.
Gerechnet wird aus den gesicherten game.log (gamelogs.py). Das Werkzeug startet das Spiel nie selbst.

  Run       ein Lauf: Sekunden je Spielmonat, dazu die Zeit am 1. Januar und an den übrigen Monatsersten
  verdict   länger, kürzer oder kein Unterschied außerhalb der Schwankung
  Book      gemerkte Ergebnisse. So fällt auf, wenn eine neue Beta langsamer ist als die vorige
  plan      welche Fassung als Nächstes dran ist: abwechselnd, damit ein warmer Rechner nicht immer derselben hilft
  foreign   liegt im Spielordner ein fremder Beschleuniger? Nur nachsehen
"""
from __future__ import annotations

import json
import statistics
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import gamelogs
import playlog
import tempo

A, B = "A", "B"
WANT, LEAST = 3, 2                               # Läufe je Fassung: so viele sind gut, so viele nötig
YEAR = 300                                       # Tage: So viel muss ein Lauf wenigstens abdecken
SMALL = 0.05                                     # darunter ist ein Unterschied nie der Rede wert
FILE = "messlaeufe.json"
FOREIGN = ("version.dll", "winmm.dll", "dinput8.dll", "plugins")      # so hängen sich bekannte Beschleuniger ins Spiel. Von Haus aus liegt dort nichts davon
HOW = ("Mit Bordmitteln misst das Spiel auch selbst, welche Skripte wie lange brauchen: Öffne im Spiel die Konsole, gib script_profiler ein, lass ein Jahr laufen und gib es noch einmal ein. Danach sichert das Werkzeug die beiden Dateien mit der Partie.")
STEPS = ("Nimm für alle Läufe denselben Spielstand, am besten kurz vor einem Jahreswechsel.", "Stell im Launcher und hier im Werkzeug die Fassung ein, die oben steht, und lade den Spielstand.",
         "Stell die schnellste Geschwindigkeit ein und lass das Spiel ein ganzes Jahr laufen, ohne zu pausieren und ohne etwas anzuklicken.", "Beende das Spiel. Der Lauf erscheint hier von selbst, danach ist die andere Fassung dran.")


@dataclass
class Run:
    log: str                                     # Datei in spiellogs
    side: str                                    # A oder B
    start: int                                   # Spieltag
    days: int
    month: float                                 # Sekunden je Spielmonat, mittlerer Wert
    newyear: float = 0.0                         # Sekunden, die das Log am 1. Januar stand
    first: float = 0.0                           # dasselbe an den übrigen Monatsersten, im Mittel


def read(s: gamelogs.Session, side: str) -> Run | None:
    """None: kein brauchbarer Lauf, zum Beispiel zu kurz oder mit einem Sprung darin."""
    data = gamelogs.data(s.file)
    pieces, _ = playlog.scan(data, s.start, s.file.name)
    if len(pieces) != 1 or pieces[0].end - pieces[0].start < YEAR:
        return None
    p = pieces[0]
    rows = [m.sec for m in tempo.months(playlog.Story([p])) if not m.still]
    if len(rows) < 6:
        return None
    spikes = tempo.spikes(data)
    mid = lambda x: statistics.median(sec for _, sec, _ in x) if x else 0.0
    return Run(s.file.name, side, p.start, p.end - p.start, statistics.median(rows), mid(spikes["year"]), mid(spikes["month"]))


@dataclass
class Verdict:
    factor: float                                # B gegen A
    sure: bool                                   # größer als die Schwankung?
    noise: float                                 # Schwankung innerhalb einer Fassung, 0.04 = 4 Prozent


def verdict(runs: list[Run]) -> Verdict | None:
    a, b = [r.month for r in runs if r.side == A], [r.month for r in runs if r.side == B]
    if len(a) < LEAST or len(b) < LEAST:
        return None
    noise = max((max(x) - min(x)) / statistics.median(x) for x in (a, b))
    k = statistics.median(b) / statistics.median(a)
    apart = min(b) > max(a) or max(b) < min(a)               # kein Lauf der einen Seite liegt zwischen denen der anderen
    return Verdict(k, apart and abs(k - 1) > max(SMALL, noise / 2), noise)


def odd(runs: list[Run]) -> bool:
    """Beginnen die Läufe nicht am selben Spieltag? Dann war es nicht derselbe Spielstand."""
    return len({r.start for r in runs}) > 1 and max(r.start for r in runs) - min(r.start for r in runs) > 31


def plan(runs: list[Run]) -> str:
    """Wer als Nächstes dran ist. Leer: genug."""
    a, b = sum(r.side == A for r in runs), sum(r.side == B for r in runs)
    if a >= WANT and b >= WANT:
        return ""
    return A if a < b or a == b and (not runs or runs[-1].side == B) else B


class Book:
    def __init__(self, folder: Path):
        self.file, self.rows = Path(folder) / FILE, []
        try:
            got = json.loads(self.file.read_text(encoding="utf-8"))
            self.rows = [r for r in got if isinstance(r, dict) and isinstance(r.get("mod"), str) and isinstance(r.get("month"), (int, float)) and isinstance(r.get("save"), str)]
        except (OSError, ValueError):
            pass

    def keep(self, save: str, sides: dict[str, str], runs: list[Run]) -> None:
        """Je Spielstand und Fassung ein Ergebnis, das letzte gilt."""
        for side, mod in sides.items():
            vals = [r.month for r in runs if r.side == side]
            if vals and mod:
                self.rows = [r for r in self.rows if (r["save"], r["mod"]) != (save, mod)] + [{"save": save, "mod": mod, "month": round(statistics.median(vals), 2), "runs": len(vals), "date": time.strftime("%Y-%m-%d")}]
        self.file.parent.mkdir(parents=True, exist_ok=True)
        new = self.file.with_suffix(".tmp")
        new.write_text(json.dumps(self.rows, ensure_ascii=False, indent=1), encoding="utf-8")
        new.replace(self.file)

    def before(self, save: str, mod: str) -> dict | None:
        """Das jüngste Ergebnis einer anderen Fassung mit demselben Spielstand."""
        return next((r for r in reversed(self.rows) if r["save"] == save and r["mod"] != mod), None)


def foreign(game_root: Path) -> list[str]:
    """Namen von Dateien, die das laufende Spiel verändern könnten. Geladen oder gestartet wird davon nichts."""
    return [n for n in FOREIGN if n and (Path(game_root) / n).exists()] if str(game_root).strip() and Path(game_root).is_dir() else []


def dump(runs: list[Run]) -> list[dict]:
    return [asdict(r) for r in runs]


def load(rows) -> list[Run]:
    out = []
    for r in rows if isinstance(rows, list) else ():
        try:
            x = Run(**r)
        except TypeError:
            continue
        if x.side in (A, B) and all(isinstance(v, (int, float)) for v in (x.start, x.days, x.month, x.newyear, x.first)):
            out.append(x)
    return out

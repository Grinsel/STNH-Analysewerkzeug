"""
Wo wird das Spiel langsam? Gerechnet nur aus dem game.log: Vorn steht die echte Uhrzeit, dahinter das Spieldatum. Ohne KI, nur lesend.

  months    Sekunden je Spielmonat, nur aus dem, was am Ende gilt (playlog.py)
  levels    Stufen, auf denen die Werte liegen. Jede ist doppelt so lang wie die vorige, vermutlich sind es die Spielgeschwindigkeiten. Sie kommen aus den Daten, nichts ist fest eingebaut
  years     je Spieljahr der mittlere Wert, wie weit er über seiner Stufe liegt, und wie viel Stillstand herausgerechnet ist
  marks     Jahre, ab denen es deutlich länger dauert. Ein Hinweis, nie eine Ursache
  counts    Bevölkerung, Planeten und Zahl der Reiche je Jahr, aus den Testausgaben der Mod
  writers   welche Dateien der Mod schreiben am meisten ins Log?
  spikes    Zeit am 1. Januar und an den übrigen Monatsersten

Was sich daraus nicht ablesen lässt, steht in LIMITS und gehört zu jedem Ergebnis dazu.
"""
from __future__ import annotations

import re
import statistics
from collections import Counter
from dataclasses import dataclass, field

import playlog as pl
from lang import tr

LIMITS = "Aus dem Log ist nicht zu sehen, ob jemand die Geschwindigkeit geändert oder kurz pausiert hat. Darum zählt der mittlere Wert, und lange Stillstände sind herausgerechnet. Eine Ursache folgt daraus nie."
FEW, WIDE = 5, 60                                # Tage: So weit müssen zwei Zeilen wenigstens und dürfen sie höchstens auseinanderliegen
STILL = 5                                        # so vielmal länger als die Monate ringsum: Da stand das Spiel still
NEAR = 0.15                                      # so nah liegt ein Wert noch auf seiner Stufe
SLOWER = 1.5                                     # ab diesem Faktor ist ein Sprung der Rede wert
STAT = re.compile(rb"^\[\d\d:\d\d:\d\d\]\[[^\]\n]*\]: \[(\d{4})\.(\d{1,2})\.(\d{1,2})\][^\n]*? line: \d+\. ([^\n]*?) (-?[\d.]+) owned (pops|planets)\s*$", re.M)
WRITER = re.compile(rb"^\[\d\d:\d\d:\d\d\]\[[^\]\n]*\]: \[\d{4}\.\d{1,2}\.\d{1,2}\] Log (?:effect|trigger), file: (\S[^\n]*?) line: (\d+)\.", re.M)
FIRST = re.compile(rb"^\[(\d\d):(\d\d):(\d\d)\]\[[^\]\n]*\]: \[(\d{4})\.(\d{1,2})\.1\]", re.M)


@dataclass
class Month:
    day: int
    sec: float                                   # Sekunden für 30 Tage
    still: bool = False


@dataclass
class Year:
    year: int
    sec: float                                   # Sekunden je Spieljahr, mittlerer Monat mal zwölf
    n: int                                       # aus so vielen Monaten
    still: float = 0.0                           # herausgerechneter Stillstand in Sekunden
    level: float = 0.0                           # Sekunden je Jahr auf seiner Stufe, 0 = keine erkannt
    over: float = 0.0                            # so viel darüber, 0.4 = 40 Prozent


@dataclass
class Mark:
    year: int
    factor: float
    speed: bool                                  # sieht nach einer anderen Geschwindigkeit aus


@dataclass
class Tempo:
    months: list[Month] = field(default_factory=list)
    years: list[Year] = field(default_factory=list)
    levels: list[float] = field(default_factory=list)      # Sekunden je Monat, die kürzeste zuerst
    marks: list[Mark] = field(default_factory=list)


def months(g: pl.Story) -> list[Month]:
    out = []
    for p in g.valid:
        for (a, t), (b, u) in zip(p.months, p.months[1:]):
            if FEW <= b - a <= WIDE and u > t:
                out.append(Month(a, (u - t) * 30 / (b - a)))
    for n, m in enumerate(out):                              # Stillstand: viel länger als die Nachbarn
        near = [x.sec for x in out[max(0, n - 6):n + 7] if x is not m]
        m.still = len(near) >= 4 and m.sec > STILL * statistics.median(near)
    return out


def levels(rows: list[Month]) -> list[float]:
    """Die Stufen, auf denen Werte gehäuft liegen, jede doppelt so lang wie die vorige. Leer, wenn sich keine zeigt."""
    vals = sorted(m.sec for m in rows if not m.still)
    if len(vals) < 12:
        return []
    near = lambda c: sum(abs(v / c - 1) <= NEAR / 2 for v in vals)
    top = max(vals, key=near)                                # dichteste Stelle
    if near(top) < len(vals) * 0.2:
        return []
    found = [top * 2.0 ** k for k in range(-4, 5) if near(top * 2.0 ** k) >= max(4, len(vals) * 0.08)]
    return sorted(statistics.median([v for v in vals if abs(v / c - 1) <= NEAR / 2]) for c in found)


def measure(g: pl.Story) -> Tempo:
    t = Tempo(months(g))
    t.levels = levels(t.months)
    by: dict[int, list[Month]] = {}
    for m in t.months:
        by.setdefault(m.day // 360, []).append(m)
    for y, rows in sorted(by.items()):
        vals = [m.sec for m in rows if not m.still]
        if len(vals) < 3:                                    # aus ein, zwei Monaten kein Jahr machen
            continue
        mid = statistics.median(vals)
        step = max((c for c in t.levels if c <= mid * (1 + NEAR)), default=0.0)
        t.years.append(Year(y, mid * 12, len(vals), sum(m.sec for m in rows if m.still), step * 12, max(0.0, mid / step - 1) if step else 0.0))
    t.marks = marks(t.years)
    return t


def marks(years: list[Year]) -> list[Mark]:
    """Ab wann dauert es länger, und bleibt es dabei? Verglichen werden drei Jahre davor mit drei Jahren danach."""
    out: list[Mark] = []
    for n in range(3, len(years) - 2):
        a, b = statistics.median(y.sec for y in years[n - 3:n]), statistics.median(y.sec for y in years[n:n + 3])
        if b < a * SLOWER or years[n].sec < a * SLOWER or out and years[n].year - out[-1].year < 5:
            continue
        k = b / a
        flat = all(y.over <= NEAR for y in years[n - 3:n + 3] if y.level)      # beide Seiten liegen auf einer Stufe
        out.append(Mark(years[n].year, k, flat and any(abs(k / f - 1) <= NEAR for f in (2, 4, 8))))
    return out


def drift(years: list[Year]) -> tuple[int, float] | None:
    """(Jahr, Faktor am Ende), wenn es nach und nach langsamer wird: ab wann es dauerhaft mehr als SLOWER-mal so lange dauert wie in der schnellsten Zeit."""
    if len(years) < 8:
        return None
    runs = [statistics.median(y.sec for y in years[n:n + 5]) for n in range(len(years) - 4)]
    low, end = min(runs), runs[-1]
    if end < low * SLOWER or runs.index(low) == len(runs) - 1:
        return None
    n = next(n for n in range(len(years)) if all(y.sec >= low * SLOWER for y in years[n:n + 5]))
    return years[n].year, end / low


def said(m: Mark) -> str:
    much = tr("doppelt so lange") if abs(m.factor - 2) <= .2 else tr(f"{m.factor:.1f}-mal so lange").replace(".", ",", 1)
    return tr(f"Ab {m.year} dauert ein Jahr {much}.") + (" " + tr("Beide Werte liegen genau auf einer Stufe, vermutlich wurde nur die Geschwindigkeit geändert.") if m.speed else "")


def counts(data: bytes) -> dict[int, dict[str, float]]:
    """Jahr -> {„pops“, „planets“, „empires“}, je Jahr der erste Tag mit Zahlen."""
    out: dict[int, dict] = {}
    for m in STAT.finditer(data):
        y, d = int(m[1]), pl.day(int(m[1]), int(m[2]), int(m[3]))
        row = out.setdefault(y, {"day": d, "pops": 0.0, "planets": 0.0, "who": set()})
        if row["day"] == d:
            try:
                row[m[6].decode()] += float(m[5])
            except ValueError:
                continue
            row["who"].add(m[4])
    return {y: {"pops": r["pops"], "planets": r["planets"], "empires": float(len(r["who"]))} for y, r in out.items()}


def writers(data: bytes, most: int = 12) -> list[tuple[str, int, int]]:
    """[(Datei, Zeilen im Log, die Zeile der Datei, die am meisten schreibt)]"""
    files, at = Counter(), Counter()
    for m in WRITER.finditer(data):
        files[m[1]] += 1
        at[m[1], m[2]] += 1
    best: dict[bytes, tuple[int, bytes]] = {}
    for (f, no), n in at.items():
        best[f] = max(best.get(f, (0, b"0")), (n, no))
    return [(f.decode("utf-8", "replace"), n, int(best[f][1])) for f, n in files.most_common(most)]


def spikes(data: bytes) -> dict[str, list[tuple[int, int, int]]]:
    """„year“ und „month“ -> [(Spieltag, Sekunden, Zeilen)]: wie lange das Log an diesem einen Tag steht. Der 1. Januar getrennt von den übrigen Monatsersten."""
    out: dict[str, list] = {"year": [], "month": []}
    now, first, last, n = None, 0, 0, 0

    def close():
        if now:
            out["year" if now[1] == 1 else "month"].append((pl.day(*now, 1), (last - first) % 86400, n))
    for m in FIRST.finditer(data):
        h, mi, s, y, mo = (int(x) for x in m.groups())
        t = h * 3600 + mi * 60 + s
        if (y, mo) != now:
            close()
            now, first, n = (y, mo), t, 0
        last, n = t, n + 1
    close()
    return out


@dataclass
class Versus:
    """Zwei Partien über dieselben Spieljahre."""
    rows: list[tuple[int, float, float]]         # (Jahr, Sekunden links, rechts)
    factor: float                                # rechts gegen links, 1.4 = 40 Prozent länger
    late: float                                  # dasselbe für die letzten zehn gemeinsamen Jahre
    differ: list[str]                            # was sich außerdem unterscheidet


def versus(a: Tempo, b: Tempo, facts_a: dict[str, str] | None = None, facts_b: dict[str, str] | None = None) -> Versus:
    x, y = {r.year: r for r in a.years}, {r.year: r for r in b.years}
    rows = [(n, x[n].sec, y[n].sec) for n in sorted(x.keys() & y.keys())]
    fa, fb = facts_a or {}, facts_b or {}
    mid = lambda part: statistics.median(r / l for _, l, r in part) if part else 0.0
    return Versus(rows, mid(rows), mid(rows[-10:]), [k for k in fa if k in fb and fa[k] and fb[k] and fa[k] != fb[k]])


def english(title: str, t: Tempo, facts: dict[str, str]) -> str:
    """Kurz und ohne Namen von Spielern, zum Weitergeben."""
    if not t.years:
        return ""
    ys = t.years
    out = [f"**{title}**", ", ".join(f"{k}: {v}" for k, v in facts.items() if v), f"Years {ys[0].year}-{ys[-1].year}, median seconds per game year: " + ", ".join(f"{y.year}: {y.sec:.0f}" for y in ys[::max(1, len(ys) // 12)])]
    out += [f"- From {m.year} on, a year takes {m.factor:.1f}x as long" + (" (looks like a changed game speed)" if m.speed else "") for m in t.marks]
    if not t.marks and (d := drift(ys)):
        out.append(f"- Gets slower gradually, by {d[0]} a year takes over {SLOWER:g}x, at the end {d[1]:.1f}x as long as in the fastest years")
    if t.levels:
        out.append("Assumed game speeds (seconds per month): " + ", ".join(f"{x:.0f}" for x in t.levels))
    out.append("Calculated from game.log only. Pauses and speed changes cannot be seen there, long stops are left out. This shows where it got slower, not why.")
    return "\n".join(x for x in out if x)

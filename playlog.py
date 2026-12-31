"""
Eine Partie aus ihren game.log: Welche Jahre wurden wann gespielt, wo wurde ein älterer Spielstand geladen, und was gilt am Ende?

  scan      Zeitpunkte und Besonderheiten einer Datei
  Piece     ein Stück ohne Sprung: von Spieldatum bis Spieldatum, mit echter Uhrzeit
  story     alle Dateien einer Partie zusammen: Es gilt der zuletzt gespielte Ast, verworfene Jahre sind gekennzeichnet
  told      dasselbe in Worten

Jeder Rückschritt des Datums zählt, auch um einen Tag: Von allein geht es nie zurück. Geht es danach wieder an die alte Stelle vor, war es ein Abstecher in einen alten
Spielstand, und die Jahre davor gelten weiter. Ein Tag hat hier die Nummer Jahr * 360 + Monat * 30 + Tag, so rechnet auch das Spiel.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from pathlib import Path

import gamelogs
from lang import tr

LINE = re.compile(rb"^\[(\d\d):(\d\d):(\d\d)\](?:\[[^\]\n]*\]: \[(\d{4})\.(\d{1,2})\.(\d{1,2})\]([^\n]*Game id number is (\d+))?|[^\n]*?(Generating World!)|[^\n]*?Game Version: ([^\r\n]+))", re.M)
START, FIRST, BACK, NEW, OTHER, GAP = "start", "first", "back", "new", "other", "gap"
JUMP = 400                                       # Tage: So weit springt ein Log von allein nie vor, gemessen an langen Partien höchstens 280
NEAR = 370                                       # Tage: So nah an der alten Stelle geht es nach einem Abstecher weiter
SHORT = 60                                       # Tage: Ein neuer Ast, der kürzer ist, war vielleicht nur ein Blick


@dataclass
class Piece:
    start: int                                   # erstes und letztes Spieldatum
    end: int
    at: float                                    # echte Zeit dazu
    until: float
    why: str = START                             # warum hier ein neues Stück beginnt
    log: str = ""                                # Datei, aus der es stammt
    months: list = field(default_factory=list)   # [(Spieltag, Zeit)], je Monat die erste Zeile
    valid: bool = True
    trip: bool = False                           # Abstecher
    game: str = ""                               # „Game id number“, wenn sie im Log steht

    @property
    def key(self) -> str:
        """Woran eine Entscheidung des Menschen hängt."""
        return f"{self.log}:{int(self.at)}:{self.start}"


@dataclass
class Story:
    pieces: list[Piece] = field(default_factory=list)
    version: str = ""                            # Spielversion
    ask: str = ""                                # key des Stücks, bei dem nicht feststeht, welcher Ast gilt

    @property
    def valid(self) -> list[Piece]:
        return [p for p in self.pieces if p.valid]


def day(y: int, m: int, d: int) -> int:
    return y * 360 + (m - 1) * 30 + d - 1


def date(n: int) -> str:
    return f"{n // 360}.{n % 360 // 30 + 1}.{n % 30 + 1}"


def scan(data: bytes, start: float, log: str = "") -> tuple[list[Piece], str]:
    """(Stücke dieser Datei, Spielversion). start: Beginn der Sitzung, die Uhrzeit im Log hat keinen Tag."""
    out: list[Piece] = []
    now, version, fresh, game, last, days, first = None, "", False, "", None, 0, None
    for m in LINE.finditer(data):
        h, mi, s = int(m[1]), int(m[2]), int(m[3])
        clock = h * 3600 + mi * 60 + s
        if first is None:
            first = clock
        if last is not None and clock < last - 3600:         # Mitternacht
            days += 1
        last = clock
        if m[9]:
            fresh = True
            continue
        if m[10]:
            version = version or m[10].decode("utf-8", "replace").strip()
            continue
        d, at = day(int(m[4]), int(m[5]), int(m[6])), start + days * 86400 + clock - first
        other = bool(m[8]) and bool(game) and m[8].decode() != game
        why = NEW if fresh else OTHER if other else "" if now is None else BACK if d < now.end else GAP if d > now.end + JUMP else ""
        if now is None or why:
            now = Piece(d, d, at, at, why or START, log, [(d, at)])
            out.append(now)
        elif d // 30 != now.end // 30:
            now.months.append((d, at))
        if m[8]:
            game = now.game = m[8].decode()
        now.end, now.until, fresh = d, at, False
    return out, version


def cut(p: Piece, at: int) -> tuple[Piece | None, Piece | None]:
    """In zwei Teile vor und ab diesem Spieltag."""
    if at <= p.start:
        return None, p
    if at > p.end:
        return p, None
    a, b = [x for x in p.months if x[0] < at], [x for x in p.months if x[0] >= at]
    mid = b[0][1] if b else p.until
    return replace(p, end=at - 1, until=mid, months=a), replace(p, start=at, at=mid, months=b, why=p.why)


def story(files: list[tuple[Path, float]], chosen: dict[str, bool] | None = None, load=None) -> list[Story]:
    """files: (Datei, Beginn), in beliebiger Reihenfolge. Ergebnis: je Partie eine Story, denn in einer Sitzung kann ein neues Spiel begonnen haben.
    chosen: Stück -> True, wenn dieser Ast gelten soll, False, wenn es nur ein Abstecher war."""
    load = load or gamelogs.data
    games: list[Story] = []
    for f, start in sorted(files, key=lambda x: x[1]):
        pieces, version = scan(load(f), start, f.name)
        for n, p in enumerate(pieces):
            if not games or p.why in (NEW, OTHER) and games[-1].pieces:
                games.append(Story())
            if n == 0 and p.why == START and games[-1].pieces:      # weiter in der nächsten Datei
                before = games[-1].pieces[-1].end
                p.why = BACK if p.start < before else GAP if p.start > before + JUMP else FIRST
            games[-1].pieces.append(p)
            games[-1].version = version or games[-1].version
    for g in games:
        settle(g, chosen or {})
    return games


def settle(g: Story, chosen: dict[str, bool]) -> None:
    """Was gilt? Der zuletzt gespielte Ast, ohne die Abstecher."""
    raw, main, out = g.pieces, [], []
    n = 0
    while n < len(raw):
        p = raw[n]
        top = main[-1].end if main else None
        if top is None or p.start >= top:
            main.append(p)
            out.append(p)
            n += 1
            continue
        # zurück. Führt ein späteres Stück wieder an die alte Stelle, bevor hier weiter gespielt wurde?
        back = next((k for k in range(n + 1, len(raw)) if raw[k].start >= top - NEAR and raw[k].start > max(x.end for x in raw[n:k]) + SHORT), None)
        said = chosen.get(p.key)
        if said is False or said is None and back is not None:
            for q in raw[n:back or n + 1]:
                q.valid, q.trip = False, True
                out.append(q)
            n = back if back is not None else n + 1
            continue
        if said is None and n == len(raw) - 1 and p.end - p.start < SHORT and top - p.start > SHORT:
            g.ask = p.key                                    # zuletzt nur kurz in einem alten Stand: Gilt der, oder war es ein Blick?
        kept = []
        for q in main:                                       # ab hier verworfen
            a, b = cut(q, p.start)
            at = next(i for i, x in enumerate(out) if x is q)
            out[at:at + 1] = [x for x in (a, b) if x]
            if b:
                b.valid = False
            if a:
                kept.append(a)
        main = [*kept, p]
        out.append(p)
        n += 1
    g.pieces = out


def only_valid(data: bytes, start: float, log: str, g: Story) -> bytes:
    """Das Log ohne verworfene Jahre und Abstecher. Zeilen ohne Datum gehören zu der davor."""
    good = [p for p in g.valid if p.log == log]
    out, keep, last, days, first = [], True, None, 0, None
    for row in data.splitlines(keepends=True):
        m = LINE.match(row)
        if m:
            clock = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3])
            first = clock if first is None else first
            days += last is not None and clock < last - 3600
            last = clock
            if m[4]:
                d, at = day(int(m[4]), int(m[5]), int(m[6])), start + days * 86400 + clock - first
                keep = any(p.start <= d <= p.end and p.at - 1 <= at <= p.until + 1 for p in good)
        if keep:
            out.append(row)
    return b"".join(out)


def played(g: Story, at: float) -> int | None:
    """Welcher Spieltag war zu dieser echten Zeit? None: Da lief diese Partie nicht."""
    p = next((p for p in g.pieces if p.at <= at <= p.until), None)
    if not p:
        return None
    rows = [*p.months, (p.end, p.until)]
    for (a, t), (b, u) in zip(rows, rows[1:]):
        if t <= at <= u:
            return round(a + (b - a) * (at - t) / (u - t)) if u > t else a
    return p.end


def told(g: Story) -> str:
    """„2200 bis 2235, zurück auf 2228, weiter bis 2260“. Bei kurzen Partien mit Monat."""
    if not g.pieces:
        return ""
    fine = max(p.end for p in g.pieces) - min(p.start for p in g.pieces) < 5 * 360
    show = lambda n: date(n) if fine else str(n // 360)
    runs: list[Piece] = []
    for p in g.pieces:                                       # die Teile eines geteilten Stücks gehören hier wieder zusammen
        if runs and p.at <= runs[-1].until + 1 and p.log == runs[-1].log and p.start == runs[-1].end + 1 and p.trip == runs[-1].trip and runs[-1].valid:
            runs[-1] = replace(runs[-1], end=p.end, until=p.until)
        elif runs and p.why == FIRST:
            runs[-1] = replace(runs[-1], end=p.end, until=p.until, log=p.log)
        else:
            runs.append(p)
    out = [tr(f"{show(runs[0].start)} bis {show(runs[0].end)}")]
    for p in runs[1:]:
        if p.trip:
            out.append(tr(f"Abstecher nach {show(p.start)}"))
        elif runs[runs.index(p) - 1].trip:                   # wieder da, wo es vor dem Abstecher war
            out.append(tr(f"weiter bis {show(p.end)}"))
        elif p.why == GAP:
            out.append(tr(f"Lücke, dann {show(p.start)} bis {show(p.end)}"))
        elif p.why == BACK:
            out.append(tr(f"zurück auf {date(p.start) if show(p.start) == show(p.end) else show(p.start)}, weiter bis {show(p.end)}"))
        else:
            out.append(tr(f"weiter bis {show(p.end)}"))
    return ", ".join(out)

"""
Verlauf über mehrere Spielstände desselben Spiels: Wer geht bankrott, wem fehlt über Jahre etwas, wer verliert seine Schiffe? Nur lesen, ohne KI.

  read      ein Spielstand -> Point: je Reich Einnahmen, Ausgaben, Vorrat, country_defaulted, Mangel-Modifikatoren, Schiffe und Planeten
  in_line   ordnet die Punkte nach dem Datum im Spiel und lehnt ab, was nicht zum selben Spiel gehört
  signs     was je Reich auffällt, mit dem Zeitraum. Zwischen zwei Spielständen weiß das Werkzeug nichts: Es nennt nie ein genaueres Datum
  versus    eine Gruppe gegen alle übrigen Reiche zum gleichen Datum. Nur mit deutlichem Abstand ist es ein Fund, und immer stehen beide Zahlen da
  Bereich   Die Funde stehen danach als eigener Bereich in MIDAS (sweep.AREAS, „Verlauf im Spielstand“) und gehen als Karten mit Zahlen und Datum an Claude, siehe cards.py
Die Militärstärke ist kein Beleg für Verluste, sie schwankt mit dem Vorrat an Dilithium. Gezählt werden Schiffe. Das Fenster dazu ist timelinewin.py.
"""
from __future__ import annotations

import json
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import cards
import guard
import realmjobs
import savediff as sd
import sweepbase
from sweepbase import MAYBE, Finding, Item

BROKE, SHORT, MINUS, SHIPS = KINDS = ("Bankrott", "Mangel über Jahre", "Ausgaben über Einnahmen", "Viele Schiffe verloren")
FLAG = "country_defaulted"                       # je nach Fassung eine Flagge oder ein Modifikator, bleibt nach einem Bankrott 10 Jahre stehen
LACK = re.compile(r"_deficit$")
STAR = re.compile(r"\n\t(\d+)=\n\t\{\n\t\tcoordinate=\n\t\t\{\n\t\t\tx=(\S+)\n\t\t\ty=(\S+)")
EARLY = ("primitive", "pre_ftl", "awakened_marauders", "enclave", "caravaneer")      # nehmen am Spiel um Rohstoffe nicht teil
KEEPS = 10                                       # Jahre
FLEET, DROP = 10, .5                             # ab so vielen Schiffen zählt ein Verlust, und zwar ab der Hälfte
LEAST, APART, OTHERS = 2, .25, 3                 # so viele Reiche der Gruppe, so viel Abstand, so viele Reiche zum Vergleich


class Other(ValueError):
    """Dieser Spielstand gehört nicht dazu."""


@dataclass
class Realm:
    name: str
    kind: str = ""                               # Reichsart: gewöhnlich, Undine, Borg … oder der Typ des Reichs, zum Beispiel fallen_empire
    origin: str = ""
    flags: frozenset = frozenset()
    money: dict[str, tuple] = field(default_factory=dict)      # Rohstoff -> (Einnahmen, Ausgaben, mit Handel zusammen)
    stock: dict[str, float] = field(default_factory=dict)
    lacks: frozenset = frozenset()
    broke: bool = False
    ships: int = 0
    planets: int = 0


@dataclass
class Point:
    path: Path
    date: str
    stars: dict[str, tuple] = field(default_factory=dict)    # Stern -> Ort. Daran erkennt man dieselbe Partie: random_seed ändert sich mit jedem Laden
    version: str = ""
    realms: dict[str, Realm] = field(default_factory=dict)

    @property
    def when(self) -> tuple:
        return tuple(int(x) for x in self.date.split("."))


@dataclass(frozen=True)
class Sign:
    kind: str
    realm: str                                   # Nummer des Reichs
    since: str                                   # zwischen since und until ist es passiert, oder es dauert von … bis …
    until: str
    what: str = ""                               # Rohstoff, Modifikator oder Zahlen
    open: bool = False                           # schon im ersten Spielstand so: Der Anfang ist unbekannt


def _kind(country_type: str, authority: str) -> str:
    known = next((r.name for r in realmjobs.REALMS if r.authority and r.authority == authority), "")
    return known or (country_type if country_type not in ("", "default") else realmjobs.NORMAL.name)


def _stars(g: str, most: int = 400) -> dict[str, tuple]:
    out = {}
    for m in STAR.finditer(sd._top(g, "galactic_object")):
        out[m[1]] = m[2], m[3]
        if len(out) == most:
            break
    return out


def _fleets(g: str) -> dict[str, int]:
    """Flotte -> Zahl ihrer Schiffe. Stationen zählen nicht."""
    text, out = sd._top(g, "fleet"), {}
    at = [(m[1], m.end()) for m in re.finditer(r"\n\t(\d+)=\n\t\{", text)]
    for n, (i, a) in enumerate(at):
        block = text[a:at[n + 1][1] if n + 1 < len(at) else len(text)]
        ships = re.search(r"\n\t\tships=\s*\{([\d\s]*)\}", block)
        if ships and "\n\t\tstation=yes" not in block:
            out[i] = len(ships[1].split())
    return out


def read(path: Path) -> Point:
    """ValueError, wenn sich nichts lesen lässt."""
    try:
        with zipfile.ZipFile(path) as z:
            meta = guard.member(z, "meta", guard.SMALL).decode("utf-8", "replace")
            g = guard.member(z, "gamestate").decode("utf-8", "replace")
    except (OSError, KeyError, zipfile.BadZipFile):
        raise ValueError("Der Spielstand lässt sich nicht lesen.") from None
    one = lambda rx, text: m[1] if (m := re.search(rx, text, re.M)) else ""
    p = Point(Path(path), one(r'^date="(\d+\.\d+\.\d+)"', meta) or one(r'^date="(\d+\.\d+\.\d+)"', g[:4000]), _stars(g), one(r'^version="([^"]+)"', meta))
    if not p.date:
        raise ValueError("Der Spielstand nennt kein Datum.")
    fleets, text = _fleets(g), sd._top(g, "country")
    at = [(m[1], m.start()) for m in re.finditer(r"\n\t(\d+)=\n\t\{", text)]
    for n, (i, a) in enumerate(at):
        block = text[a:at[n + 1][1] if n + 1 < len(at) else len(text)]
        part = {k: block[x:y] for k, x, y in _parts(block)}
        planets = re.findall(r"\d+", part.get("owned_planets", "").partition("{")[2])
        budget = part.get("budget", "")
        if not planets or not budget:                        # Ungeheuer, Händler, leere Plätze
            continue
        if one(r'^\t\ttype="?(\w+)', part.get("type", "")).startswith(EARLY):
            continue
        gov, mods = sd._get(sd.parse(part.get("government", "")), "government"), part.get("timed_modifier", "")
        flags, mods = frozenset(re.findall(r"^\t\t\t([A-Za-z_]\w*)=", part.get("flags", ""), re.M)), set(re.findall(r'modifier="([^"]+)"', mods))
        stock = sd._get(sd.parse(part.get("modules", "")), "modules", "standard_economy_module", "resources")
        p.realms[i] = Realm(sd._shown_name(block[:6000], 2) or f"Reich {i}", _kind(one(r'^\t\ttype="?(\w+)', part.get("type", "")), str(sd._get(gov, "authority") or "")), str(sd._get(gov, "origin") or ""),
                            flags, sd._load_budget(sd._get(sd.parse(budget), "budget")),
                            {k: float(v) for k, v in sd._pairs(stock) if sd._num(v) is not None}, frozenset(m for m in mods if LACK.search(m)), FLAG in flags | mods,
                            sum(fleets.get(f, 0) for f in re.findall(r"\bfleet=(\d+)", part.get("fleets_manager", ""))), len(planets))
    if not p.realms:
        raise ValueError("In diesem Spielstand stehen keine Reiche.")
    return p


def _parts(block: str) -> list[tuple[str, int, int]]:
    marks = [(m[1], m.start()) for m in re.finditer(r"^\t\t([A-Za-z_]\w*)=", block, re.M)]
    return [(k, a, marks[n + 1][1] if n + 1 < len(marks) else len(block)) for n, (k, a) in enumerate(marks)]


def in_line(points: list[Point]) -> list[Point]:
    """Nach Datum im Spiel. Other, wenn einer aus einem anderen Spiel stammt."""
    points = sorted(points, key=lambda p: p.when)
    first = points[0]
    for p in points[1:]:
        both = first.stars.keys() & p.stars.keys()
        if 10 * sum(first.stars[i] == p.stars[i] for i in both) < 9 * max(1, len(both)):
            raise Other(f"Diese beiden gehören nicht zum selben Spiel: {first.date} und {p.date}.")
    seen: dict[str, Point] = {}
    for p in points:
        seen.setdefault(p.date, p)                           # derselbe Tag zweimal gespeichert: einer genügt
    return list(seen.values())


def net(r: Realm) -> dict[str, float]:
    return {k: i - o + t for k, (i, o, t) in r.money.items()}


def signs(points: list[Point]) -> list[Sign]:
    """points: geordnet, siehe in_line."""
    out = []
    for i in dict.fromkeys(i for p in points for i in p.realms):
        line = [(p, p.realms[i]) for p in points if i in p.realms]
        for (p, r), before in zip(line, [None, *line]):
            if r.broke and not (before and before[1].broke):
                out.append(Sign(BROKE, i, before[0].date if before else "", p.date, open=before is None))
            if before and before[1].ships >= FLEET and r.ships <= before[1].ships * DROP:
                out.append(Sign(SHIPS, i, before[0].date, p.date, f"{before[1].ships} → {r.ships}"))
        for kind, holds in ((SHORT, lambda r: r.lacks), (MINUS, lambda r: {k for k, v in net(r).items() if v < 0 and r.money[k][1] > 0})):
            running: dict[str, str] = {}
            last: dict[str, str] = {}
            for p, r in [*line, (None, None)]:
                now = holds(r) if r else set()
                for k in list(running):
                    if k not in now:
                        if running[k] != last[k]:            # mindestens zwei Spielstände hintereinander
                            out.append(Sign(kind, i, running[k], last[k], k))
                        del running[k]
                for k in now:
                    running.setdefault(k, p.date)
                    last[k] = p.date
    return out


def told(s: Sign) -> str:
    """Zeitraum in Worten, nie genauer als die Spielstände."""
    year = lambda d: d.split(".")[0]
    if s.kind in (BROKE, SHIPS):
        return f"vor {year(s.until)} oder früher" if s.open else f"zwischen {year(s.since)} und {year(s.until)}"
    return f"{year(s.since)} bis {year(s.until)}"


@dataclass(frozen=True)
class Gap:
    """Eine Gruppe, bei der etwas viel häufiger vorkommt als bei den übrigen."""
    kind: str
    group: str
    since: str
    until: str
    hit: tuple                                   # Nummern der betroffenen Reiche in der Gruppe
    size: int
    rest_hit: int
    rest: int
    what: str = ""                               # Rohstoff oder Modifikator, wenn es um einen geht

    @property
    def numbers(self) -> str:
        return f"{len(self.hit)} von {self.size} Reichen der Gruppe, {self.rest_hit} von {self.rest} der übrigen"


def members(points: list[Point], how: str) -> dict[str, set[str]]:
    """how: kind, origin oder flag:<Name>. Name der Gruppe -> Nummern der Reiche."""
    out: dict[str, set[str]] = {}
    for p in points:
        for i, r in p.realms.items():
            name = r.kind if how == "kind" else r.origin if how == "origin" else how[5:] if how[5:] in r.flags else ""
            if name:
                out.setdefault(name, set()).add(i)
    return out


def versus(points: list[Point], found: list[Sign], group: str, inside: set[str]) -> list[Gap]:
    """Je Art und Rohstoff: die Gruppe gegen alle übrigen Reiche, die es zum selben Datum gab, im selben Zeitraum."""
    out = []
    order = {p.date: n for n, p in enumerate(points)}
    for kind in KINDS:
        mine_ = [s for s in found if s.kind == kind and not s.open]
        for what in [""] if kind in (BROKE, SHIPS) else sorted({s.what for s in mine_}):
            some = [s for s in mine_ if not what or s.what == what]
            own = [s for s in some if s.realm in inside]
            if not own:
                continue
            since, until = min((s.since for s in own), key=order.get), max((s.until for s in own), key=order.get)
            there = points[order[until]].realms.keys()
            hit = {s.realm for s in some if order[s.since] < order[until] and order[s.until] > order[since]} & there      # im selben Zeitraum, auch wenn es sich nur überschneidet
            mine, rest = inside & there, there - inside
            a, b = hit & mine, hit & rest
            if mine and len(rest) >= OTHERS and len(a) >= LEAST and len(a) / len(mine) - len(b) / len(rest) >= APART:
                out.append(Gap(kind, group, since, until, tuple(sorted(a, key=int)), len(mine), len(b), len(rest), what))
    return out


def every(points: list[Point], found: list[Sign], flag: str = "") -> list[Gap]:
    """Alle Reichsarten und Herkünfte, dazu eine Flagge, wenn jemand eine nennt."""
    return [g for how in ("kind", "origin", *([f"flag:{flag}"] if flag else [])) for name, inside in sorted(members(points, how).items()) for g in versus(points, found, name, inside)]


def holes(points: list[Point]) -> list[str]:
    """Lücken, in denen ein ganzer Bankrott verschwinden kann."""
    return [f"{a.when[0]} bis {b.when[0]}" for a, b in zip(points, points[1:]) if b.when[0] - a.when[0] > KEEPS]


# --------------------------------------------------------------------------
# Bereich in MIDAS
# --------------------------------------------------------------------------

NAME, ENGLISH = "Verlauf im Spielstand", "Save game timeline"
CHECKS: dict = {}                                # die Ursache sucht Claude, nicht die lokale KI
CONTEXT = """Es geht um den Verlauf über mehrere Spielstände desselben Spiels. Die Zahlen sind im Spielstand nachgezählt. Zwischen zwei Spielständen ist nichts bekannt: „zwischen 2152 und 2162“ heißt nicht mehr als das.
country_defaulted bleibt nach einem Bankrott 10 Jahre stehen. Frage bei jedem: Welche Skripte der Mod erklären, dass gerade diese Gruppe betroffen ist und die übrigen Reiche nicht?"""
FILE: Path | None = None                         # letzter Lauf, setzt sweep.Window.load
ENGLISH_KINDS = {BROKE: "bankruptcy", SHORT: "shortage over years", MINUS: "expenses above income", SHIPS: "loss of at least half the ships"}


def table(points: list[Point], g: Gap) -> str:
    """Die Zahlen der betroffenen Reiche, höchstens zehn."""
    out = []
    ends = [p for p in points if g.since <= p.date <= g.until or p.date in (g.since, g.until)]
    for i in g.hit[:10]:
        for p in ends if len(ends) <= 3 else [ends[0], ends[-1]]:
            if not (r := p.realms.get(i)):
                continue
            worst = sorted((v, k) for k, v in net(r).items() if v < 0)[:4] if not g.what or g.what not in r.money else [(net(r)[g.what], g.what)]
            out.append(f"{p.date} {r.name}: Schiffe {r.ships}, Planeten {r.planets}" + (", bankrott" if r.broke else "") + (f", Mangel: {', '.join(sorted(r.lacks))}" if r.lacks else "")
                       + "".join(f", {k} {v:+.0f} im Monat (Vorrat {r.stock.get(k, 0):.0f})" for v, k in worst))
    return "\n".join(out)


def keep(points: list[Point], gaps: list[Gap], file: Path) -> None:
    """Nur Namen der Reiche, Zahlen und Daten im Spiel, keine Pfade."""
    rows = [{"kind": g.kind, "group": g.group, "what": g.what, "since": g.since, "until": g.until, "hit": len(g.hit), "size": g.size, "rest_hit": g.rest_hit, "rest": g.rest, "table": table(points, g)} for g in gaps]
    file.parent.mkdir(parents=True, exist_ok=True)
    new = file.with_suffix(".tmp")
    new.write_text(json.dumps({"rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    new.replace(file)


@dataclass
class World(sweepbase.World):
    rows: list = field(default_factory=list)


def build(ix=None, index=None, game_root=None) -> World:
    """Aus dem letzten Lauf. Die Mod braucht es dafür nicht."""
    try:
        rows = [r for r in json.loads(FILE.read_text(encoding="utf-8"))["rows"] if isinstance(r, dict) and r.get("kind") in KINDS and r.get("group")] if FILE else []
    except (OSError, ValueError, KeyError, TypeError):
        rows = []
    return World({r["group"]: Item(r["group"], "save game", 0, 0, [], r["group"]) for r in rows}, {}, {}, {}, rows=rows)


def sure(w: World) -> list[Finding]:
    out = []
    for r in w.rows:
        year = lambda d: str(d).split(".")[0]
        of = f" ({r['what']})" if r.get("what") else ""
        how = f"zwischen {year(r['since'])} und {year(r['until'])}" if r["kind"] in (BROKE, SHIPS) else f"{year(r['since'])} bis {year(r['until'])}"
        out.append(Finding(r["kind"], r["group"], f"{r['kind']} {r.get('what', '')} {r['group']} {r['since']}", f"{r['kind']}{of}, {how}: {r['hit']} von {r['size']} Reichen der Gruppe, {r['rest_hit']} von {r['rest']} der übrigen",
                           f"{ENGLISH_KINDS[r['kind']]}{of}, {'between' if r['kind'] in (BROKE, SHIPS) else 'from'} {year(r['since'])} {'and' if r['kind'] in (BROKE, SHIPS) else 'to'} {year(r['until'])}: {r['hit']} of {r['size']} empires in this group, {r['rest_hit']} of {r['rest']} others",
                           f"save game, {r['since']} to {r['until']}", MAYBE, spots=[(f"Spielstand {r['since']} bis {r['until']}", str(r.get("table", ""))[:cards.CHARS], False)], proof=cards.SAVE, date=f"{r['since']} bis {r['until']}", clear=True))
    return out


def said(w: World, lang: str, key: str) -> str:
    return key


def tell(w: World, t: Item) -> str:
    return f"Gruppe: {t.key}\n" + "\n".join(f"{r['kind']} {r.get('what', '')} {r['since']} bis {r['until']}: {r['hit']} von {r['size']}, übrige {r['rest_hit']} von {r['rest']}" for r in w.rows if r["group"] == t.key)


def excused(w, item, letter: str) -> bool:
    return False

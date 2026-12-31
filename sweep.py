"""
Großprüfung: einen ganzen Bereich der Mod durchsehen, erst ohne KI, dann in Häppchen mit der lokalen KI. Von selbst wird Claude nie gefragt,
nur auf Knopfdruck zu markierten Zeilen mit „Verdacht“.

  AREAS     die Bereiche. Ein neuer ist ein weiteres Modul, was es braucht, steht in sweepbase.py
  packs     Häppchen: Stufen derselben Eigenschaft bleiben zusammen
  read      Antwort der KI. Was sie nicht wörtlich belegen kann oder nachweislich nicht stimmt, zählt nicht
  second    Antwort von Claude auf die Gegenprüfung
  Karten    Was das Werkzeug ohne KI für verdächtig hält, geht einzeln an die lokale KI und dann an Claude, siehe cards.py
  State     Zwischenstand auf der Platte (grosspruefung/<Fassung>_<Bereich>.json), nach jedem Häppchen gespeichert
  Window    Tabelle, Filter, Start und Halt. Entwürfe entstehen nur aus dem, was markiert ist

„sicher“ heißt: steht so in den Dateien. „Verdacht“ heißt: Eine kleine KI hält es für möglich, oder das Werkzeug hat etwas ohne KI gefunden, das anders gemeint sein kann.
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
import time
import tkinter as tk
from dataclasses import dataclass, field
from pathlib import Path
from tkinter import messagebox, ttk

import brand
import buildings
import cases as cs
import civics
import bundles
import cards
import collect
import costmods
import heavy
import costs
import councilors
import councilstat
import jobnames
import flow
import followup
import lang
import nature
import origins
import places
import aibutton
import ais
import proof
import report as rp
import textrefs
import timeline
import timelinewin
import touchstones
import traditions
import traits
import vanilla
import vanillafix
import verdicts
import weapons
import winhelp
from lang import tr
from sweepbase import MAYBE, SURE
from tips import tip

AREAS = {"traits": traits, "civics": civics, "origins": origins, "councilors": councilors, "weapons": weapons, "traditions": traditions, "texts": textrefs, "buildings": buildings, "jobs": jobnames, "costs": costmods, "heavy": heavy, "saves": timeline, "update": vanillafix}
MARK = "GROSSPRÜFUNG"                            # daran erkennt das Debug-Protokoll die Anfrage, siehe gui.complete
AUTO = "sweep"                                   # Kennzeichen im gespeicherten Fall
SAYS = ("bestätigt", "widerlegt", "unklar")      # Urteil zu einem Verdacht
STAGES = (cards.FOUND, *cards.LOCAL.values(), *SAYS)         # Filter „Stand“: wo eine Karte gerade ist
PROVEN = {verdicts.CLAUDE: "AI", verdicts.OTHER: "AI", verdicts.HAND: "the tester", verdicts.TEST: "a test in the game", verdicts.DEV: "the developers"}
QUOTE, EXCUSED = "Zitat falsch", "nachweislich falsch"        # warum eine Behauptung der KI nicht zählt
CHECK = 5                                        # Zeilen je Anfrage an Claude: Es sieht zu jeder selbst in den Dateien nach
SIZE, MOST = 10, 13                              # Einträge je Häppchen; mehr nur, um Stufen nicht zu trennen
LINE = re.compile(r"^\W*P\s?(\d+)\W*\|(.+)$", re.M)
GONE = re.compile(r"\b(?:fehlt|fehlen|existiert nicht|gibt es nicht|nicht vorhanden|missing|does not exist|puuttuu)\b", re.I)
QUOTED = re.compile(r"[„\"“`']([^„\"“”`']{3,60})[“”\"`']")


def told(area, world, t) -> str:
    """Was die KI zu einem Eintrag liest: der Eintrag selbst und, wo es der Bereich kennt (more), was andere Dateien damit machen."""
    extra = area.more(world, t) if hasattr(area, "more") else ""
    return area.tell(world, t) + (f"\n{extra}" if extra else "")


def asks(area, world, t) -> bool:
    """Geht dieser Eintrag an die KI? Ein Bereich kann mit asks weglassen, wozu es nichts zu fragen gibt."""
    return not hasattr(area, "asks") or area.asks(world, t)


def packs(things: list) -> list[list]:
    out: list[list] = []
    families: dict[str, list] = {}
    for t in things:
        families.setdefault(t.base, []).append(t)
    for family in families.values():
        for i in range(0, len(family), MOST):
            part = family[i:i + MOST]
            if not out or (len(out[-1]) >= SIZE) or len(out[-1]) + len(part) > MOST:
                out.append([])
            out[-1] += part
    return out


def prompt(area, world, pack: list, language: str = "") -> str:
    """language: Sprache der Antwort, sonst die der Oberfläche."""
    asked = "\n".join(f"{k}: {question}" for k, (_, question, _) in area.CHECKS.items())
    items = "\n\n".join(f"## P{n}\n{told(area, world, t)}" for n, t in enumerate(pack, 1))
    return f"""{MARK}: {area.NAME}

Du prüfst Einträge aus der Stellaris-Mod „Star Trek: New Horizons“ gegen eine feste Checkliste. Die meisten sind in Ordnung.
{area.CONTEXT}

CHECKLISTE:
{asked}

Regeln:
- Melde nur, was du mit einem wörtlichen Zitat aus genau diesem Eintrag belegen kannst. Im Zweifel „ok“.
- Behaupte nie, dass etwas in der Mod fehlt. Du siehst nur diese Einträge.
- Das Zitat ist die Stelle, die nicht stimmt. Der Grund sagt, was stattdessen dort stehen müsste.
- Rechtschreibung, Stil und fehlende Übersetzungen sind hier nicht gefragt.
- {nature.RULE}

Antworte nur mit Zeilen in dieser Form, für jeden Eintrag mindestens eine, ohne weiteren Text:
P1 | ok
P2 | A | "wörtliches Zitat" | Grund in höchstens 25 Wörtern

Schreibe jeden Grund {lang.ANSWER_IN[language or lang.current]}.

Die Einträge ({len(pack)}):

{items}
"""


def known_name(world, text: str) -> bool:
    """Gibt es etwas mit diesem angezeigten Namen oder Schlüssel? Der Schlüssel heißt oft anders als der Text."""
    if not world.low.get("shown"):
        world.low["shown"] = {e.text.strip().lower() for v in world.texts.values() for e in v.values() if len(e.text) < 80} | {k.lower() for v in world.texts.values() for k in v}
    return text.strip().lower() in world.low["shown"]


def quoted(quote: str, text: str) -> bool:
    """Steht das Zitat dort? Mit „…“ gekürzt müssen alle Teile da sein, in dieser Reihenfolge und jedes mit mindestens 4 Zeichen."""
    if len(quote) >= 4 and quote in text:
        return True
    parts = [p for x in re.split(r"\.{3,}|…", quote) if (p := x.strip(" []()"))]
    at = 0
    for p in parts:
        if len(p) < 4 or (found := text.find(p, at)) < 0:
            return False
        at = found + len(p)
    return bool(parts)


def read(area, world, pack: list, answer: str, dropped: list | None = None, every: bool = False) -> dict[str, list[dict]]:
    """Schlüssel -> Verdachtsfälle. Wozu nichts Brauchbares dasteht, der Schlüssel fehlt. dropped: bekommt (Schlüssel, Grund) jeder Behauptung, die nicht zählt.
    every: auch mehrere derselben Art zu einem Eintrag."""
    dropped = [] if dropped is None else dropped
    out: dict[str, list[dict]] = {}
    flat = lambda s: " ".join(re.sub(r"[\"„“”`]", "", s).split()).lower()
    for m in LINE.finditer(answer):
        n, parts = int(m.group(1)), [p.strip() for p in m.group(2).strip().strip("|").split("|")]
        if not 1 <= n <= len(pack):
            continue
        t, letter = pack[n - 1], parts[0].strip("*() ").upper()[:1]
        if parts[0].strip("*() .").lower() == "ok":
            out.setdefault(t.key, [])
        elif letter in area.CHECKS and len(parts) >= 3:
            found = out.setdefault(t.key, [])                # beantwortet ist es, auch wenn die Behauptung gleich durchfällt
            quote, why = parts[1].strip(" \"„“”`"), " ".join(parts[2].split())[:240]
            if not quoted(flat(quote), flat(area.tell(world, t))):
                dropped.append((t.key, QUOTE))
                continue
            if area.excused(world, t, letter):
                dropped.append((t.key, EXCUSED))
                continue
            if GONE.search(why) and any(known_name(world, q) for q in QUOTED.findall(why)):
                dropped.append((t.key, EXCUSED))
                continue                                     # „X fehlt“, dabei gibt es X unter einem anderen Schlüssel
            if every or not any(f["check"] == letter for f in found):
                found.append({"check": letter, "quote": quote[:200], "why": why})
    return out


def second_prompt(area, world, pack: list) -> str:
    """pack: Zeilen der Tabelle. Claude darf in Mod und Grundspiel lesen."""
    items = []
    for n, g in enumerate(pack, 1):
        said = "\n".join(f"- {r['key']} ({r['place']}): {r['note']}" + (f" Zitat: {r['quote']}" if r.get("quote") else "") for r in g.rows[:6])
        if g.own:
            said += "".join(f"\nDie lokale KI sagt dazu „{x['says']}“: {x['why']} Zitat: {x['quote']}" for r in g.rows[:3] if (x := r.get("local") or {}).get("says"))
            said += "".join(f"\n\nKarte:\n{cards.tell(c)}" for r in g.rows[:3] if (c := cards.load(r.get("card"))))
        items.append(f"## P{n}\n{'Vom Werkzeug ohne KI gefunden' if g.own else 'Behauptung der lokalen KI'} ({g.kind}):\n{said}\n\nEintrag:\n" + "\n\n".join(told(area, world, world.item(r["key"])) for r in g.rows[:3]))
    return f"""{MARK}, Gegenprüfung: {area.NAME}

Es geht um Verdachtsfälle in der Stellaris-Mod „Star Trek: New Horizons“. Bei jedem steht, woher er kommt: von einer kleinen lokalen KI, viele ihrer Behauptungen sind falsch, oder vom Werkzeug selbst, das ohne KI nur an bestimmten Stellen nachsieht. Prüfe jeden streng nach.
Der Arbeitsordner ist die Mod, das Grundspiel liegt daneben. Sieh mit Grep und Read nach, statt zu raten: Die Wirkung kann in Events, Bausteinen (inline_scripts) oder anderen Dateien stehen.
Achte darauf, was belegt ist: „steht im Code“, „im Spielstand nachgezählt“ oder „nur in der Anzeige gesehen“. Eine Anzeige im Tooltip ist kein Beleg, dass etwas wirkt.
{area.CONTEXT}

Urteile:
BESTÄTIGT: Es ist wirklich ein Fehler, du kannst ihn mit Datei und Zeile belegen.
WIDERLEGT: Es stimmt nicht, oder es ist normal und so gewollt. {nature.RULE}
UNKLAR: Aus den Dateien nicht zu entscheiden.

Antworte am Ende nur mit einer Zeile je Punkt, in genau dieser Form:
P1 | BESTÄTIGT | Grund in höchstens 40 Wörtern, mit Datei und Zeile

Schreibe jeden Grund {lang.ANSWER_IN[lang.current]}.

Die Punkte ({len(pack)}):

""" + "\n\n".join(items)


def shown(engine: str) -> str:
    """So heißt sie bei ihren Urteilen."""
    return "lokale KI" if ais.local(engine) else ais.get(engine).name


def tell(text: str, engine: str) -> str:
    """Ein Satz über Claude, für die KI, die es wirklich war."""
    return tr(text).replace("Claude", tr("Die lokale KI")) if ais.local(engine) else ais.say(text, engine)


def second(pack: list, answer: str) -> list[tuple]:
    """[(Zeile, Urteil, Grund)]. Wozu nichts Brauchbares dasteht, das bleibt offen."""
    out = {}
    for m in LINE.finditer(answer):
        n, parts = int(m.group(1)), [p.strip() for p in m.group(2).strip().strip("|").split("|", 1)]
        said = next((s for s in SAYS if parts[0].strip("*() ").lower().startswith(s)), "")
        if 1 <= n <= len(pack) and said:
            out[n] = (pack[n - 1], said, " ".join(parts[1].split())[:500] if len(parts) > 1 else "")
    return list(out.values())


# --------------------------------------------------------------------------
# Zwischenstand
# --------------------------------------------------------------------------

SAVING = threading.Lock()


class State:
    def __init__(self, file: Path):
        self.file, self.sure, self.items, self.version, self.total, self.skipped = Path(file), [], {}, "", 0, 0
        self.asked = 0                                       # so viele Einträge gehen an die KI, 0 = alle
        self.begun = ""                                      # diese KI hat den Lauf begonnen, der noch nicht fertig ist
        try:
            d = json.loads(self.file.read_text(encoding="utf-8"))
            self.sure, self.items = [x for x in d["sure"] if isinstance(x, dict)], {k: v for k, v in d["items"].items() if isinstance(v, dict)}
            self.version, self.total = str(d.get("version", "")), int(d.get("total", 0))
            self.skipped, self.asked = int(d.get("skipped", 0)), int(d.get("asked", 0))
            self.begun = str(d.get("begun") or "")
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            self.sure, self.items = [], {}

    def save(self) -> None:
        with SAVING:                                         # zwei Läufe dicht hintereinander benutzen dieselbe Zwischendatei
            self.file.parent.mkdir(parents=True, exist_ok=True)
            new = self.file.with_suffix(".tmp")
            new.write_text(json.dumps({"version": self.version, "total": self.total, "skipped": self.skipped, "asked": self.asked, "begun": self.begun, "sure": self.sure, "items": self.items}, ensure_ascii=False, indent=1), encoding="utf-8")
            new.replace(self.file)

    def checked(self, area, world, version: str) -> None:
        """Ergebnis der Prüfung ohne KI. Was es nicht mehr gibt, fällt auch bei der KI weg. Urteile von Claude bleiben, solange der Eintrag derselbe ist."""
        same = lambda f: (f.get("kind"), f.get("key"), f.get("cause"), f.get("mark"))
        judged = {same(f): f["claude"] for f in self.sure if f.get("claude")}
        asked = {same(f): (f.get("card"), f["local"]) for f in self.sure if f.get("local")}
        found = area.sure(world)
        self.sure = [{"level": f.level, "kind": f.kind, "key": f.key, "cause": f.cause, "note": f.note, "english": f.english, "place": f.place or f"{world.item(f.key).file}:{world.item(f.key).line}",
                      "name": area.said(world, "german", world.item(f.key).base) or area.said(world, "english", world.item(f.key).base)} for f in found]
        for f, x in zip(self.sure, found):
            f["mark"] = self.mark(area, world, world.item(f["key"]))
            if f["level"] != MAYBE:
                continue
            if said := judged.get(same(f)):
                f["claude"] = said
            try:
                f["card"] = cards.make(world, x).dump()
            except cards.Refused:                            # ohne gültigen Beleg gibt es keine Karte, der Verdacht bleibt
                continue
            if (had := asked.get(same(f))) and self._same_card(had[0], f["card"]):
                f["local"] = had[1]
        self.items = {k: v for k, v in self.items.items() if k in world.items}
        for k, v in self.items.items():                      # eine neue Fassung verschiebt oft nur die Zeilen
            t = world.items[k]
            if (place := f"{t.file}:{t.line}") != v.get("place") and v.get("mark") == self.mark(area, world, t):
                v["place"] = place
        self.version, self.total, self.skipped = version, len(world.items), world.skipped
        self.asked = sum(asks(area, world, t) for t in world.items.values()) if hasattr(area, "asks") else 0
        self.save()

    @staticmethod
    def _same_card(a, b: dict) -> bool:
        """Dieselbe Frage zu denselben Stellen? Verschobene Zeilen zählen nicht."""
        bare = lambda c: (c.get("question"), c.get("proof"), c.get("date"), [(s.get("text"), s.get("game")) for s in c.get("spots", ())]) if isinstance(c, dict) else None
        return bare(a) == bare(b)

    def open_cards(self, model: str = "") -> list[dict]:
        """Karten für die lokale KI: noch kein Urteil und noch keine Antwort. Kam von diesem Modell schon nichts Brauchbares, fragt es nicht noch einmal."""
        return [f for f in self.sure if f.get("level") == MAYBE and not f.get("claude") and (c := cards.load(f.get("card"))) and not c.clear
                and not (x := f.get("local") or {}).get("says") and (not x or x.get("model") != model)]

    def answered(self, f: dict, got: dict, model: str) -> None:
        f["local"] = (got or {"says": ""}) | {"model": model}
        self.save()

    @staticmethod
    def mark(area, world, t) -> str:
        return hashlib.sha1(area.tell(world, t).encode()).hexdigest()[:16]

    def todo(self, area, world) -> list:
        """Noch nicht geprüft oder seitdem geändert. Ein Verdacht kommt auch dann noch einmal dran, wenn die KI jetzt mehr über den Eintrag erfährt."""
        def open_(t) -> bool:
            had = self.items.get(t.key, {})
            return had.get("mark") != self.mark(area, world, t) or bool(had.get("found")) and had.get("more", "") != self.extra(area, world, t)
        if not area.CHECKS:                                  # keine Fragen zu Einträgen. Karten kann es trotzdem geben
            return []
        return [t for t in sorted(world.items.values(), key=lambda t: (t.file, world.items[t.base].line, t.tier, t.line)) if asks(area, world, t) and open_(t)]

    @staticmethod
    def extra(area, world, t) -> str:
        """Kennung dessen, was andere Dateien beisteuern, leer ohne."""
        said = area.more(world, t) if hasattr(area, "more") else ""
        return hashlib.sha1(said.encode()).hexdigest()[:16] if said else ""

    def add(self, area, world, got: dict[str, list[dict]], model: str) -> None:
        for key, found in got.items():
            t = world.items[key]
            self.items[key] = {"mark": self.mark(area, world, t), "more": self.extra(area, world, t), "model": model, "base": t.base, "place": f"{t.file}:{t.line}", "found": found,
                               "name": area.said(world, "german", t.base) or area.said(world, "english", t.base)}
        self.save()

    def judged(self, got: list[tuple], engine: str = ais.CLAUDE) -> None:
        """Urteile von Claude oder einer anderen KI dort festhalten, wo der Verdacht steht. Wird der Eintrag neu geprüft, fallen sie mit ihm weg."""
        other = {} if engine == ais.CLAUDE else {"by": verdicts.OTHER}
        for g, said, why in got:
            for r in g.rows:
                r["claude"] = r["found"]["claude"] = {"says": said, "why": f"{shown(engine)}: {why}" if other else why} | other
        self.save()


@dataclass
class Group:
    """Eine Zeile der Tabelle: Funde mit derselben Ursache."""
    level: str
    kind: str
    cause: str
    rows: list[dict] = field(default_factory=list)          # key, name, note, place, english
    known: str = ""                                         # Fall, der genau das schon abdeckt
    book: dict | None = None                                # Urteil aus dem Buch (verdicts.py), auch von Entwicklern und aus Tests im Spiel

    @property
    def title(self) -> str:
        names = list(dict.fromkeys(r["name"] or r["key"] for r in self.rows))
        return names[0] + (f"  (+{len(names) - 1})" if len(names) > 1 else "")

    @property
    def ready(self) -> bool:
        """Darf daraus ohne Weiteres ein Bericht werden?"""
        return self.says == SAYS[0] or self.level == SURE and not self.refuted and not self.same_text

    @property
    def same_text(self) -> bool:
        """„Auf Deutsch noch Englisch“ steht sicher so da, ist aber oft richtig: gleiche Wörter, Eigennamen, Hilfseigenschaften. Darum entscheidet erst ein Urteil. Fehlende Texte bleiben sicher."""
        return self.cause.startswith("englisch ")

    @property
    def refuted(self) -> bool:
        return self.says == SAYS[1]

    def find(self, edition: str, area: str) -> verdicts.Find:
        first = self.rows[0]
        return verdicts.Find(edition, area, self.kind, self.cause, str(first.get("mark") or ""), verdicts.CERTAIN if self.level == SURE else verdicts.OWN if self.own else str(first.get("model") or ""), self.local if self.own else "")

    @property
    def own(self) -> bool:
        """Ohne KI gefunden, vom Werkzeug selbst."""
        return "quote" not in self.rows[0]

    @property
    def says(self) -> str:
        """Was gilt: bestätigt, widerlegt oder unklar. Leer, solange auch nur ein Teil der Zeile auf ein Urteil wartet."""
        return self.said.get("says", "")

    @property
    def said(self) -> dict:
        """Das Urteil mit Grund und Quelle. Das Buch kennt alle Quellen und bei Widerspruch die stärkste."""
        got = [r.get("claude") or {} for r in self.rows]
        return self.book or (got[0] if all(got) else {})

    @property
    def by(self) -> str:
        return self.said["by"] if self.said.get("by") in verdicts.SOURCES else verdicts.CLAUDE if self.said else ""

    @property
    def whose(self) -> str:
        """Von wem das Urteil stammt, so wie es in der Tabelle steht. Bei „andere KI“ nennt der Grund ihren Namen."""
        name = next((n for n in (*(a.name for a in ais.table().values()), shown(ais.LOCAL)) if self.said.get("why", "").startswith(n + ": ")), "") if self.by == verdicts.OTHER else ""
        return name or self.by

    @property
    def local(self) -> str:
        """Was die lokale KI zu dieser Karte sagt. Hat sie den Verdacht selbst gemeldet, ist es ein Ja."""
        return cards.YES if not self.own else "" if self.level == SURE else cards.together([(r.get("local") or {}).get("says", "") for r in self.rows])

    @property
    def stage(self) -> str:
        """Wo die Karte gerade ist, siehe STAGES."""
        return self.says or cards.LOCAL.get(self.local, cards.FOUND)

    @property
    def folded(self) -> bool:
        """Die lokale KI sagt „nein“, sonst noch niemand etwas: bleibt da, steht aber nur unter seinem eigenen Stand."""
        return self.level == MAYBE and self.own and self.local == cards.NO and not self.says

    @property
    def trail(self) -> str:
        """Der ganze Weg der Karte."""
        way = [cards.FOUND] * self.own + [cards.LOCAL.get(self.local, "")] * bool(self.local) + [f"{tr(self.says)} ({tr(self.whose)})"] * bool(self.says)
        return " → ".join(tr(x) for x in way)

    @property
    def standing(self) -> str:
        """Zelle „Urteil“. Sie ist nie leer."""
        if not self.says:
            return tr("noch nicht bestätigt" if self.same_text else SURE if self.level == SURE else self.stage)
        return f"{tr('kein Fehler' if self.level == SURE and self.refuted else self.says)} ({tr(self.whose)})"

    def ids(self) -> dict[str, str]:
        return {f"{AUTO} {self.level} {self.kind} {self.cause}".lower(): self.rows[0]["key"]}


def groups(area, state: State) -> list[Group]:
    out: dict[tuple, Group] = {}
    own: dict[tuple, dict] = {}                              # Verdacht ohne KI: Meldet ihn die lokale KI auch, bleibt es bei der einen Zeile
    for f in state.sure:
        level = f.get("level", SURE)                         # fehlt in Ständen bis 1.96.0
        row = {**f, "found": f}
        out.setdefault((level, f["kind"], f["cause"]), Group(level, f["kind"], f["cause"])).rows.append(row)
        if level == MAYBE:
            own[f["kind"], f["key"]] = row
    for key, item in list(state.items.items()):              # der Lauf schreibt nebenher weiter
        for f in item.get("found", []):
            if f.get("check") in area.CHECKS:
                kind, _, english = area.CHECKS[f["check"]]
                if row := own.get((kind, key)):
                    row["also"] = f"{f['why']} Zitat: {f['quote']}"
                    if item.get("mark") == row.get("mark"):
                        row["claude"] = row.get("claude") or f.get("claude")
                    continue
                out.setdefault((MAYBE, kind, item["base"]), Group(MAYBE, kind, item["base"])).rows.append(
                    {"key": key, "name": item.get("name", ""), "model": item.get("model", ""), "mark": item.get("mark", ""), "note": f["why"], "place": item.get("place", ""), "english": english, "quote": f["quote"], "claude": f.get("claude"), "found": f})
    return sorted(out.values(), key=lambda g: (g.level != SURE, g.kind, g.title.lower()))


# --------------------------------------------------------------------------
# Entwürfe
# --------------------------------------------------------------------------

def draft(area, g: Group, version: str, edition: str) -> dict:
    """Beschreibung deutsch, Bericht englisch. Ein Verdacht bleibt als solcher zu erkennen."""
    sure, first, many = g.level == SURE and not g.same_text, g.rows[0], len(g.rows) > 1
    shown = g.rows[:15]
    far = first.get("model") in {a.name for a in ais.table().values() if not ais.local(a.id)}      # hat eine KI im Internet den Verdacht gemeldet?
    desc = [f"{g.kind}: {g.title}", "", "Von der Großprüfung ohne KI gefunden, steht so in den Dateien." if sure else
            ("Verdacht aus der Großprüfung, ohne KI gefunden" if g.own else f"Verdacht von {first['model']} aus der Großprüfung" if far else "Verdacht der lokalen KI aus der Großprüfung") + (f", {'von Claude gegengeprüft' if g.by == verdicts.CLAUDE else 'Urteil: ' + g.by}: {g.says}. {g.said.get('why', '')}" if g.says else ", noch nicht bestätigt."), ""]
    desc += [f"- {r['key']} ({r['place']}): {r['note']}" + (f" Zitat: {r['quote']}" if r.get("quote") else "") + (f"\n  Die lokale KI meldet dasselbe: {r['also']}" if r.get("also") else "") for r in shown]
    desc += [f"- dazu {len(g.rows) - len(shown)} weitere"] if len(g.rows) > len(shown) else []
    source = "found by a script check" if sure else "suspicion raised by " + ("a script check" if g.own else f"an AI ({first['model']})" if far else "a small local AI") + (f", confirmed by {('an ' if g.own else 'a second ') * (g.by == verdicts.CLAUDE)}{PROVEN[g.by]}" if g.says == SAYS[0] else ", not confirmed yet")
    problem = [f"{area.ENGLISH}{'s' if many else ''}: {source}."]
    problem += [f"- `{r['key']}` ({r['place']}): {r['english']}" for r in shown] + ([f"- and {len(g.rows) - len(shown)} more"] if len(g.rows) > len(shown) else [])
    file, _, line = first["place"].rpartition(":")
    return {"when": time.strftime("%Y-%m-%d %H:%M"), "title": desc[0], "desc": "\n".join(desc).strip(), "status": "Entwurf", "auto": AUTO, "proof": proof.SURE if sure else proof.CLAUDE if g.says == SAYS[0] else "", "log_ids": g.ids(),
            "terms": ", ".join(dict.fromkeys(r["key"] for r in g.rows[:5])),
            "task": "Prüfe, ob das wirklich ein Fehler ist oder so gewollt sein kann. Vergleiche mit dem Grundspiel.",
            "bugreport": {"edition": edition, "vars": {"title": f"{area.ENGLISH} {first['key']}: {first['english'].split('. ')[0]}"[:90], "what_where": f"{file}, line {line}" if file else first["place"], "mod_version": version},
                          "txt": {"problem": "\n".join(problem)}}}


def create(area, chosen: list[Group], folder: Path, version: str, edition: str) -> list[str]:
    out = []
    folder.mkdir(exist_ok=True)
    for g in chosen:
        if not g.known and not g.refuted:
            cid = cs.new_id(folder)
            (folder / f"{cid}.json").write_text(json.dumps(draft(area, g, version, edition), ensure_ascii=False, indent=1), encoding="utf-8")
            out.append(cid)
    return out


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Window(tk.Toplevel):
    COLUMNS = (("level", "Sicherheit", 90, False), ("kind", "Art", 140, False), ("name", "Name", 270, True), ("n", "Anzahl", 65, False), ("note", "Bemerkung", 420, True), ("claude", "Urteil", 160, True), ("known", "Schon ein Fall?", 170, True))
    ALL = "alle"
    idle = False                                 # hatte die lokale KI beim letzten Start gar nichts zu tun?
    WAIT = 15                                    # Sekunden zwischen zwei Blicken, ob Stellaris noch läuft

    def __init__(self, app):
        super().__init__(app)
        self.app, self.found, self.world = app, [], None
        self.stop, self.empty = False, ""
        self.title("MIDAS – Großprüfung")
        brand.dress(self, "midas")
        s = app.scale
        places.remember(app, self, "sweep", (int(1280 * s), int(720 * s)))
        self.minsize(int(860 * s), int(460 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Sieht einen ganzen Bereich der Mod durch. „sicher“ steht so in den Dateien, dafür braucht es keine KI. „Verdacht“ kommt meist von der lokalen KI und kann falsch sein. "
                               "Claude prüft nur nach, was du markierst, und nur auf Knopfdruck.")).pack(fill="x")
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(8, 4))
        ttk.Label(row, text="Bereich:").pack(side="left")
        self.cmb_area = ttk.Combobox(row, state="readonly", width=24, values=[tr(a.NAME) for a in AREAS.values()])
        self.cmb_area.current(0)
        self.cmb_area.bind("<<ComboboxSelected>>", lambda e: self.load())
        self.cmb_area.pack(side="left", padx=(4, 10))
        self.btn_sure = ttk.Button(row, text="▶ Prüfen, ohne KI", style="Accent.TButton", command=self.run)
        self.btn_sure.pack(side="left")
        self.btn_ai = aibutton.Button(row, app, "ollama", other="Verdachtsfälle suchen", text="🖥 Mit der lokalen KI prüfen", command=self.run_ai)
        self.btn_ai.pack(side="left", padx=6)
        self.more_ai = aibutton.More(row, app, self.btn_ai, "Verdachtsfälle suchen", self.run_ai)
        self.more_ai.pack(side="left", padx=(0, 6))
        self.looker = ""                       # für diesen Lauf gewählt, die Einstellung bleibt
        app.shelf.add(self.btn_ai, self.more_ai)
        self.counting = False                                # zählt gerade, wie viele Anfragen es würden
        self.btn_stop = ttk.Button(row, text="⏹ Nach diesem Häppchen anhalten", style="Stop.TButton", command=self.halt, state="disabled")
        self.btn_stop.pack(side="left")
        self.badge = ttk.Label(row, text="", style="Badge.TLabel")
        self.badge.pack(side="right")
        self.var_state = tk.StringVar(self)
        app._wrapped(ttk.Label(f, textvariable=self.var_state)).pack(fill="x")
        hit = ttk.Frame(f)
        hit.pack(fill="x", pady=(4, 0))
        tip(ttk.Button(hit, text="Trefferquote …", style="Small.TButton", command=lambda: Rates(self)), "Wie oft stimmen die Funde? Je Modell und Art der Frage.").pack(side="right", anchor="n")
        self.btn_stones = tip(ttk.Button(hit, text="Prüfsteine …", style="Small.TButton", command=self.stones), "Finden die Regeln die bekannten Fehler wieder, und wie oft liegen sie daneben? Ohne KI.")
        self.btn_stones.pack(side="right", anchor="n", padx=(0, 6))
        self.btn_council = tip(ttk.Button(hit, text="Rat im Spielstand …", style="Small.TButton", command=self.council), "Wie viele Ratsmitglieder ab Stufe 4 haben keine Unterklasse? Nur lesen.")
        self.btn_saves = tip(ttk.Button(hit, text="Spielstände auswerten …", style="Small.TButton", command=self.saves), "Mehrere Spielstände desselben Spiels: Wer geht bankrott, wem fehlt etwas, wer verliert Schiffe? Nur lesen.")
        self.btn_update = tip(ttk.Button(hit, text="🪐 Fassungen vergleichen …", style="Small.TButton", command=lambda: vanilla.show(self.app)), "Zwei Fassungen des Grundspiels vergleichen. Danach stehen die Funde hier.")
        self.var_rate = tk.StringVar(self)
        self.rate = ttk.Frame(hit)
        self.rate.pack(side="left", fill="x", expand=True)
        self.only: str | None = None                         # nur, was auf ein Urteil wartet, und zwar von diesem Modell
        self.waits: dict[str, ttk.Button] = {}
        self.lbl_lost = app._wrapped(ttk.Label(self.rate, textvariable=self.var_rate))
        self.bar = ttk.Progressbar(f, maximum=1)
        self.bar.pack(fill="x", pady=(4, 6))
        find = ttk.Frame(f)
        find.pack(fill="x", pady=(0, 4))
        self.cmb_level = ttk.Combobox(find, state="readonly", width=12, values=[tr(x) for x in (self.ALL, SURE, MAYBE)])
        self.cmb_level.current(0)
        self.cmb_kind = ttk.Combobox(find, state="readonly", width=20)
        for text, box in (("Sicherheit:", self.cmb_level), ("Art:", self.cmb_kind)):
            ttk.Label(find, text=text).pack(side="left")
            box.pack(side="left", padx=(4, 10))
            box.bind("<<ComboboxSelected>>", lambda e: self.every())
        self.cmb_stage = ttk.Combobox(find, state="readonly", width=20, values=[tr(x) for x in (self.ALL, *STAGES)])
        self.cmb_stage.current(0)
        ttk.Label(find, text="Stand:").pack(side="left")
        self.cmb_stage.pack(side="left", padx=(4, 10))
        self.cmb_stage.bind("<<ComboboxSelected>>", lambda e: self.every())
        ttk.Label(find, text="Suche:").pack(side="left")
        self.var_search = tk.StringVar(self)
        ttk.Entry(find, textvariable=self.var_search, width=22).pack(side="left", padx=4)
        self.var_search.trace_add("write", lambda *_: self.every())
        self.btn_bundle = tip(ttk.Button(find, text="💡 Sammelfälle vorschlagen …", command=self.bundle, state="disabled"), "Welche Funde gehören zusammen? Ohne KI, angelegt wird erst auf deinen Klick.")
        self.btn_bundle.pack(side="right")
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right")      # zuerst: Im schmalen Fenster fehlt sonst der Platz dafür
        self.btn_make = ttk.Button(low, text="Entwürfe anlegen", command=self.make, state="disabled")
        self.btn_make.pack(side="left")
        self.btn_one = ttk.Button(low, text="Als ein Sammelfall …", command=self.collect, state="disabled")
        self.btn_one.pack(side="left", padx=(6, 0))
        self.btn_claude = aibutton.Button(low, app, "claude", text="☁ Von Claude gegenprüfen", command=self.run_claude, state="disabled")
        self.btn_claude.pack(side="left", padx=6)

        def follow():
            self.btn_claude.needs = self.checker()
            self.btn_claude.configure(text=self.btn_claude.own_text)
        self.btn_claude.follow = follow
        follow()
        self.more_claude = aibutton.More(low, app, self.btn_claude, "Gegenprüfen", self.run_claude)
        self.more_claude.pack(side="left", padx=(0, 6))
        app.shelf.add(self.btn_claude, self.more_claude)
        app.shelf.show(app.shelf.on)
        self.btn_judge = tip(ttk.Button(low, text="✎ Urteil eintragen …", command=lambda: Judge(self), state="disabled"), "Für Funde, die außerhalb von MIDAS geprüft wurden, und für sichere, die kein Fehler sind.")
        self.btn_judge.pack(side="left", padx=(0, 6))
        self.var_count = tk.StringVar(self)
        ttk.Label(low, textvariable=self.var_count, style="Muted.TLabel").pack(side="left", padx=10)
        for x in (row, find, low):                           # im schmalen Fenster brechen die Reihen um, sonst wären Knöpfe abgeschnitten
            flow.Wrap(x, s)
        self.txt = app._textbox(f, height=9)
        self.txt.master.pack(side="bottom", fill="x", pady=(8, 0))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.tree = app._tree(f, self.COLUMNS, name="midas", picks=("level", "kind", "note", "claude", "known"), count=True)
        self.tree.table.total = lambda: len(self.found)
        self.tree.table.extra = lambda m, row: row in self.rows and m.add_command(label=tr(app.COMPARE), command=lambda g=self.rows[row]: app.compare_at(g.title, [r["key"] for r in g.rows], [str(r["place"]).rpartition(":")[0] for r in g.rows]))
        self.tree.tag_configure("off", foreground=app.pal["muted"])
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show())
        self.raw = tk.Text(self)                             # was die KI gerade schreibt, bleibt unsichtbar
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: not self.app._busy and self.close())      # läuft etwas, bricht ein versehentliches Esc es nicht ab
        app.apply_theme()
        self.load()
        self._look()

    def close(self):
        """Läuft gerade die KI, hört sie nach dem Häppchen auf. Alles Fertige ist gespeichert."""
        self.stop = True
        self.destroy()

    # ---------- Bereich und Zwischenstand ----------
    @property
    def area(self):
        return list(AREAS.values())[self.cmb_area.current()]

    def load(self):
        name = list(AREAS)[self.cmb_area.current()]
        self.state_ = State(self.app.app_dir / "grosspruefung" / f"{self.app.edition}_{name}.json")
        self.area_id, self.edition = name, self.app.edition
        self.book = verdicts.Book(self.app.app_dir / "grosspruefung" / "urteile.json")
        self.world, self.only = None, None
        vanillafix.FILE = self.app.app_dir / "staende" / "fassungen.json"
        timeline.FILE = self.app.app_dir / "grosspruefung" / f"{self.app.edition}_verlauf.json"
        kinds = list(dict.fromkeys([*self.area.KINDS] + [c[0] for c in self.area.CHECKS.values()]))
        self.kinds = [self.ALL, *kinds]
        self.cmb_kind.configure(values=[tr(k) for k in self.kinds])
        self.cmb_kind.current(0)
        self.regroup()
        self.tell_state()
        self.btn_council.pack(side="right", anchor="n", padx=(0, 6), before=self.rate) if name == "traits" else self.btn_council.pack_forget()
        self.btn_saves.pack(side="right", anchor="n", padx=(0, 6), before=self.rate) if name == "saves" else self.btn_saves.pack_forget()
        self.btn_update.pack(side="right", anchor="n", padx=(0, 6), before=self.rate) if name == "update" else self.btn_update.pack_forget()

    def saves(self):
        old = next((w for w in self.winfo_children() if isinstance(w, timelinewin.Window)), None)
        old.lift() if old else timelinewin.Window(self)

    def saves_changed(self):
        """Neue Funde aus Spielständen oder aus dem Vergleich zweier Stellaris-Fassungen. Dafür muss niemand die Mod einlesen."""
        if self.area in (timeline, vanillafix) and not self.running:
            self.world = None
            self.state_.checked(self.area, self.area.build(), rp.mod_hash(self.app.version))
            self.regroup()
            self.tell_state()

    def stones(self):
        old = next((w for w in self.winfo_children() if isinstance(w, touchstones.Window)), None)
        old.lift() if old else touchstones.Window(self)

    def council(self):
        old = next((w for w in self.winfo_children() if isinstance(w, councilstat.Window)), None)
        old.lift() if old else councilstat.Window(self.app, self)

    def tell_state(self, extra: str = ""):
        st, version, self.extra = self.state_, rp.mod_hash(self.app.version), extra
        done = sum(1 for i in st.items.values())
        text = [f"{st.total} Einträge geprüft ohne KI, {done} davon auch mit einer KI." if self.area.CHECKS else f"{st.total} Einträge geprüft ohne KI. Mehr braucht es in diesem Bereich nicht."] if st.version else ["Noch nichts geprüft."]
        if st.version and not st.sure:
            text.append("Ohne KI wurde hier nichts gefunden.")
        if self.world is not None and not self.running and not extra and (n := len(packs(st.todo(self.area, self.world))) + len(st.open_cards(self.asker))):      # rechnet über alle Einträge, darum nicht mitten im Lauf
            pace = self.app.cfg.get("sweep_pace")
            secs = pace.get(self.asker, 0) if isinstance(pace, dict) else 0
            text.append(f"Mit {self.asker} wären es noch {n} Anfragen." if self.engine and not ais.local(self.engine) else "" if not self.engine else f"Mit der lokalen KI wären es noch {n} Häppchen, etwa {max(1, round(n * secs / 60))} Minuten." if secs else f"Mit der lokalen KI wären es noch {n} Häppchen. Wie lange das etwa dauert, steht nach dem ersten da.")
        if st.begun and not self.running:
            text.append(f"Der letzte Lauf ist nicht fertig. Begonnen hat er mit {ais.get(st.begun).name}." if ais.get(st.begun) and not ais.local(st.begun) else "Der letzte Lauf ist nicht fertig. Begonnen hat er mit der lokalen KI.")
        if st.version and st.skipped:
            text.append(tr(getattr(self.area, "SKIPPED", "Abgeschaltet und deshalb nicht geprüft: {}.")).replace("{}", str(st.skipped)))
        if st.version and version and st.version != version:
            text.append(f"Der Stand ist von Mod-Version {st.version}, jetzt gibt es {version}. Neu geprüft wird nur, was sich geändert hat.")
        self.var_state.set("\n".join([x for x in text if x] + ([extra] if extra else [])))
        self.bar.configure(maximum=max(1, st.asked or st.total), value=done)

    def _look(self):
        if self.winfo_exists():
            busy = self.app._busy
            self.btn_sure.configure(state="disabled" if busy else "normal")
            self.btn_ai.configure(state="disabled" if busy or not (self.area.CHECKS or self.state_.open_cards()) else "normal")
            self.cmb_area.configure(state="disabled" if busy else "readonly")
            self.btn_stop.configure(state="normal" if self.running and not self.stop else "disabled")
            self.after(300, self._look)

    @property
    def running(self) -> bool:
        return self.app._busy and self.app.ai_target is self.raw and self.app._apart

    def _build(self):
        """Mod einlesen, im Hintergrund. Ergebnis gilt, bis es eine neue Mod-Version gibt."""
        app, (mod, game) = self.app, self.paths
        app._ensure_index(mod, game)
        if self.world is None or self.world_of is not app.search:
            app.q.put(("info", "Großprüfung: Lese alle Einträge …"))
            self.world, self.world_of = self.area.build(app.deps_page.index(), app.index, game), app.search
            self.world.shelf = cards.Shelf(game)
            self.state_.checked(self.area, self.world, rp.mod_hash(app.version))
        return self.world

    def _ready(self) -> bool:
        if self.app._busy:
            return False
        self.paths = self.app._paths()
        if self.paths[1] is None:
            self.var_state.set("Dafür muss unter ⚙ Einstellungen der Stellaris-Ordner stimmen.")
            return False
        return True

    # ---------- Schritt 1: ohne KI ----------
    def run(self):
        if not self._ready():
            return
        app, self.world = self.app, None
        app.side_start("MIDAS liest gerade die Mod. Danach geht es wieder.", "Großprüfung: Lese alle Einträge …")
        mine = app._beside

        def work():
            try:
                self._build()
                app.q.put(("callback", lambda: self._done(mine)))
            except Exception as exc:  # noqa: BLE001
                app.q.put(("callback", lambda text=f"Prüfung fehlgeschlagen: {exc}": app._beside is mine and app._on_error(text)))
        threading.Thread(target=work, daemon=True).start()

    def _done(self, mine):
        sure = sum(f["level"] == SURE for f in self.state_.sure)
        if self.app._beside is mine:                         # sonst inzwischen abgebrochen, vielleicht läuft schon der nächste
            self.app.side_end()
            self.app._set_busy(False, f"Großprüfung ohne KI: {sure} sichere Funde und {len(self.state_.sure) - sure} mit Verdacht in {self.state_.total} Einträgen.")
        if self.winfo_exists():
            self.regroup()
            self.tell_state()

    # ---------- Schritt 2: lokale KI ----------
    def halt(self):
        self.stop = True
        self.tell_state("Hält nach dem laufenden Häppchen an …")

    def run_ai(self, engine: str = ""):
        """engine: für diesen Lauf ausgesucht. Leer: die übliche, oder die eines angehaltenen Laufs, wenn der Tester das möchte."""
        app = self.app
        if not self._ready():
            return
        self.looker = ""
        began = self.state_.begun
        if not engine and began and began != self.engine and ais.used(app, began) and app.engine_ready(began):
            name = lambda e: "der lokalen KI" if ais.local(e) else ais.get(e).name
            same = messagebox.askyesnocancel("Mit KI prüfen", f"Der angehaltene Lauf hat mit {tr(name(began))} begonnen. Damit weitermachen?\n\nNein macht mit {tr(name(self.engine))} weiter. Was schon geprüft ist, bleibt.", parent=self)
            if same is None:
                return
            engine = began if same else ""
        engine = self.looker = engine or self.engine
        here = ais.local(engine)
        if not app.engine_ready(engine):
            self.tell_state(ais.missing(engine))
            return
        area, model, self.empty = self.area, self.called(engine), ""
        if not here:                                         # erst zählen, dann fragen: Jedes Häppchen ist eine Anfrage
            if self.world is None:
                self._count(engine)
                return
            n = len(packs(self.state_.todo(area, self.world))) + len(self.state_.open_cards(model))
            if not n:
                self.tell_state("Für die KI ist hier nichts mehr zu tun.")
                return
            if not messagebox.askyesno("Mit KI prüfen", "\n\n".join(tr(x) for x in (costs.text(n, "", engine), "Es können etwas mehr werden, wenn eine Antwort nicht zu brauchen ist.", "Nach jeder Anfrage wird gespeichert. Du kannst jederzeit anhalten und später dort weitermachen.")), default="no", parent=self):
                return
        self.stop = False
        playing = lambda: winhelp.running("stellaris.exe")

        def say(text: str, short: str):
            app.q.put(("callback", lambda: (app.side_tell(short), self.winfo_exists() and self.tell_state(text))))

        def job(complete) -> str:
            winhelp.stay_awake()                             # gilt, solange dieser Hintergrund-Lauf besteht
            world = self._build()
            app.q.put(("callback", self._more))
            queue = [(p, False) for p in packs(self.state_.todo(area, world))] + [(f, True) for f in self.state_.open_cards(model)]      # erst die Einträge, dann je Karte eine Frage
            count, left, spent, failed, silent = len(queue), len(queue), 0.0, 0, 0
            self.idle = not queue
            while queue and not self.stop and not app._cancel:
                while here and playing() and not self.stop and not app._cancel:
                    say("Wartet, solange Stellaris läuft. Danach geht es von selbst weiter.", "MIDAS wartet auf das Ende von Stellaris")
                    for _ in range(self.WAIT * 5):
                        if self.stop or app._cancel:
                            break
                        time.sleep(.2)
                if self.stop or app._cancel:
                    break
                pack, again = queue.pop(0)
                rest = f", noch etwa {max(1, round(spent / (count - left) * left / 60))} Minuten" if count > left else ""
                say(f"Häppchen {min(count, count - left + 1)} von {count}{rest}. Gespeichert wird nach jedem.", f"MIDAS: {min(count, count - left + 1)} von {count}")
                t0, card = time.time(), cards.load(pack["card"]) if isinstance(pack, dict) else None
                try:
                    answer = complete(engine, cards.prompt(MARK, area.NAME, area.CONTEXT, card, lang.ANSWER_IN[lang.current]) if card else prompt(area, world, pack))
                    failed = 0
                except costs.UsedUp as exc:                  # was fertig ist, steht schon im Zwischenstand
                    self.empty, self.stop = str(exc), True
                    break
                except Exception:  # noqa: BLE001
                    failed += 1
                    if app._cancel or failed >= 2:           # beim zweiten Mal in Folge liegt es nicht am Häppchen
                        raise
                    continue
                if card:
                    self.state_.answered(pack, cards.read(card, answer, quoted), model)
                    spent, left = spent + time.time() - t0, left - 1
                    app.q.put(("callback", self._more))
                    continue
                got = read(area, world, pack, answer)
                self.state_.add(area, world, got, model)
                if missing := [t for t in pack if t.key not in got]:
                    if again:
                        silent += len(missing)
                    else:                                    # in kleineren Stücken noch einmal, ganz am Schluss
                        queue += [(missing[i:i + 4], True) for i in range(0, len(missing), 4)]
                if not again:
                    spent, left = spent + time.time() - t0, left - 1
                    app.q.put(("callback", lambda secs=round(spent / (count - left), 1): self._pace(model, secs)))
                app.q.put(("callback", self._more))
            return f"{silent}"
        self.state_.begun = engine
        self.state_.save()
        app._ai_case, app._extra_dirs, app._paid = "", [], set() if here else {engine}      # gefragt wurde gerade
        app.run_ai(engine, "", self.raw, self.badge, lambda silent: self._ai_done(silent, engine), job=job, apart=True, beside=("MIDAS benutzt gerade die lokale KI. Danach geht es wieder." if here else ais.say("MIDAS fragt gerade Claude. Danach geht es wieder.", engine), "MIDAS läuft. Du kannst nebenher an deinen Fällen weiterarbeiten."))

    @property
    def engine(self) -> str:
        """Wer nach Verdachtsfällen sucht: die lokale KI oder die Hauptkraft des Testers. Während eines Laufs die, die er dafür ausgesucht hat."""
        return self.looker if self.looker and self.running else ais.pick(self.app, ais.LOCAL)

    @property
    def asker(self) -> str:
        """Unter diesem Namen stehen ihre Funde und die Trefferquote."""
        return self.called(self.engine)

    def called(self, engine: str) -> str:
        return self.app.model() if ais.local(engine) or not engine else ais.get(engine).name

    def checker(self) -> str:
        """Wer die Verdachtsfälle nachprüft: eine zweite KI, die nicht auf diesem PC läuft. Gibt es nur eine, prüft sie selbst nach."""
        app = self.app
        if not ais.ranked(app) and ais.used(app, ais.CLAUDE):
            return ais.CLAUDE
        far = [e for e in ais.order(app) if not ais.local(e)]
        two = [e for e in far if e != self.engine]
        return next((e for e in two if ais.there(app, e)), "") or next((e for e in far if ais.there(app, e)), "") or (far[0] if far else "")

    def _count(self, engine: str):
        """Mod einlesen, damit die Zahl der Anfragen vor der Rückfrage feststeht."""
        if self.counting:
            return
        self.counting = True
        self.tell_state("Zähle zuerst, wie viele Anfragen es werden …")

        def work():
            try:
                self._build()
                why = ""
            except Exception as exc:  # noqa: BLE001
                why = str(exc)
            self.app.q.put(("callback", lambda: counted(why)))

        def counted(why: str):
            self.counting = False
            if self.winfo_exists():
                self.tell_state(why)
                if not why and not self.app._busy:
                    self.run_ai(engine)
        threading.Thread(target=work, daemon=True).start()

    # ---------- Schritt 3: Claude oder eine andere KI, nur auf Knopfdruck ----------
    def doubtful(self) -> list[Group]:
        """Markierte Zeilen mit Verdacht, zu denen es noch kein Urteil gibt. Dazu je Regel ein paar, zu denen die lokale KI „nein“ sagt."""
        mine = [g for g in self.chosen() if g.level == MAYBE and not g.says]
        return mine + cards.sample(self.found, mine)

    @staticmethod
    def requests(n: int) -> int:
        return -(-n // CHECK)

    def run_claude(self, engine: str = ""):
        """engine: für diesen Lauf ausgesucht, leer = die übliche"""
        app, area, rows = self.app, self.area, self.doubtful()
        if not rows or not self._ready():
            return
        engine = engine or self.checker()
        if not app.engine_ready(engine):
            self.tell_state(ais.missing(engine))
            return
        n, extra = self.requests(len(rows)), len(rows) - sum(g.level == MAYBE and not g.says for g in self.chosen())
        if ais.local(engine):
            if not messagebox.askyesno("Gegenprüfen", f"Zeilen zum Nachprüfen: {len(rows)}\nAnfragen an die lokale KI: {n}\n\nDas kostet nichts, aber sie irrt sich öfter als eine KI im Internet. Nach jeder Anfrage wird gespeichert.", default="no", parent=self):
                return
        elif not messagebox.askyesno(ais.say("Von Claude gegenprüfen", engine), ais.say(f"Markierte Zeilen mit Verdacht: {len(rows) - extra}\n" + (f"Dazu Stichproben, zu denen die lokale KI „nein“ sagt: {extra}\n" if extra else "") + f"Anfragen an Claude: {n}\n\nDas kostet Kontingent. Claude sieht dabei in den Dateien von Mod und Grundspiel nach. "
                                   "Nach jeder Anfrage wird gespeichert.", engine), default="no", parent=self):
            return
        self.stop, wanted = False, [self._id(g) for g in rows]
        self.empty = ""

        def job(complete) -> str:
            world = self._build()                            # kann nach einer neuen Mod-Version Einträge streichen
            left = [g for g in groups(area, self.state_) if self._id(g) in wanted and not g.says]
            parts = [left[i:i + CHECK] for i in range(0, len(left), CHECK)]
            for k, pack in enumerate(parts, 1):
                if self.stop or app._cancel:
                    break
                text = tell(f"Claude prüft: Anfrage {k} von {len(parts)}.", engine)
                app.q.put(("callback", lambda text=text, k=k: (app.side_tell(f"MIDAS: {k} von {len(parts)}"), self.winfo_exists() and self.tell_state(text))))
                try:
                    answer = complete(engine, second_prompt(area, world, pack), **({"look": lambda answer: True} if not ais.deep(engine) else {}))
                except costs.UsedUp as exc:                  # was fertig ist, steht schon im Zwischenstand
                    self.empty = str(exc)
                    break
                self.state_.judged(second(pack, answer), engine)
                app.q.put(("callback", self._more))
            return ""
        app._ai_case, app._extra_dirs, app._paid = "", [], set() if ais.local(engine) else {engine}      # gefragt wurde gerade
        app.run_ai(engine, "", self.raw, self.badge, lambda _: self._claude_done(wanted, engine), job=job, apart=True, reads=True,
                   beside=("MIDAS benutzt gerade die lokale KI. Danach geht es wieder." if ais.local(engine) else ais.say("MIDAS fragt gerade Claude. Danach geht es wieder.", engine), "MIDAS läuft. Du kannst nebenher an deinen Fällen weiterarbeiten."))

    def _claude_done(self, wanted: list[str], engine: str = ais.CLAUDE):
        if not self.winfo_exists():
            return
        self.badge.configure(text="")
        self.regroup()
        left = [i for i in wanted if i in self.rows and not self.rows[i].says]
        done = [g.says for i, g in self.rows.items() if i in wanted and g.says]
        self.tree.selection_set(left or [i for i in wanted if i in self.rows])
        text = f"Claude: {done.count(SAYS[0])} bestätigt, {done.count(SAYS[1])} widerlegt, {done.count(SAYS[2])} unklar."
        if left and engine == self.checker():
            said = tell(f"{text} Übrig sind {len(left)}, sie sind markiert. Ein Klick auf „☁ Von Claude gegenprüfen“ macht dort weiter.", engine)
        else:
            said = followup.join(tell(text, engine), f"Übrig sind {len(left)}, sie sind markiert." if left else "")
        self.tell_state("\n".join(x for x in (tr(self.empty), said) if x))
        self.show()

    def _pace(self, model: str, secs: float):
        """Dauer je Häppchen, für die Schätzung vor dem nächsten Start."""
        old = self.app.cfg.get("sweep_pace")
        self.app.set_option("sweep_pace", (old if isinstance(old, dict) else {}) | {model: secs})

    def _more(self):
        """Ein Häppchen ist fertig."""
        self.raw.winfo_exists() and self.raw.delete("1.0", "end")
        if self.winfo_exists():
            self.regroup()
            self.tell_state(self.extra)

    def _ai_done(self, silent: str, engine: str):
        if not self.winfo_exists():
            return
        left = self.world and len(self.state_.todo(self.area, self.world)) + len(self.state_.open_cards(self.called(engine)))
        if not left:
            self.state_.begun = ""
            self.state_.save()
        self.badge.configure(text="")
        self.regroup()
        n = sum(g.level != SURE and not g.says for g in self.found)
        if self.idle and not left:                           # sonst sähe es aus, als wäre nichts passiert
            said = lambda text: ais.say(text, self.checker()) if ais.local(engine) else ais.say(tr(text), self.checker()).replace(tr("Die lokale KI"), ais.get(engine).name)
            self.tell_state(said("Die lokale KI ist fertig. Für den einen Verdachtsfall: markieren und „☁ Von Claude gegenprüfen“ oder „✎ Urteil eintragen …“." if n == 1 else
                            f"Die lokale KI ist fertig. Für die {n} Verdachtsfälle: markieren und „☁ Von Claude gegenprüfen“ oder „✎ Urteil eintragen …“." if n else
                            "Die lokale KI ist fertig, und kein Verdachtsfall wartet auf ein Urteil."))
            return
        self.tell_state("\n".join(tr(x) for x in (self.empty,) if x) + ("\n" if self.empty else "") + tr(f"Angehalten. Übrig sind {left} Einträge, ein Klick macht dort weiter." if self.stop else
                         f"Fertig, aber zu {left} Einträgen kam keine brauchbare Antwort. Ein Klick fragt nur nach diesen." if left else "Fertig. Alle Einträge sind geprüft."))

    # ---------- Tabelle ----------
    def regroup(self):
        app = self.app
        self.found = groups(self.area, self.state_)
        for g in self.found:
            same = cs.earlier(g.ids(), [c for c in app.known_cases if not c.kind], "")
            g.known = f"{same[0][0].title[:60]} ({same[0][0].status or 'ohne Status'})" if same else ""
        self._remember()
        self.fill()

    def _remember(self):
        """Urteile ins Buch: was hier steht, und was sich aus den Fällen dazu ergibt."""
        app, new = self.app, False
        cases_ = [c for c in app.known_cases if not c.kind and c.auto]
        for g in self.found:
            f, ids = g.find(self.edition, self.area_id), set(g.ids())
            if g.level == SURE:                              # nur, was jemand von Hand eingetragen hat. Ändert sich der Eintrag, gilt es nicht mehr
                g.book = self.book.of(f) if f.mark else None
                continue
            if g.says:
                new |= self.book.add(f, g.by, g.says, g.said.get("why", ""), save=False)
            for c in cases_:
                if ids & set(c.names):
                    if c.status in verdicts.RIGHT + verdicts.WRONG:
                        new |= self.book.add(f, verdicts.DEV, verdicts.YES if c.status in verdicts.RIGHT else verdicts.NO, f"{c.title[:80]}: {c.status}", save=False)
                    elif c.proof == proof.SEEN:
                        new |= self.book.add(f, verdicts.TEST, verdicts.YES, c.title[:80], save=False)
            g.book = self.book.of(f)
        good = {i for g in self.found if g.ready for i in g.ids()}
        for c in cases_:                                     # nachträglich bestätigt, und zwar alles darin: Der Entwurf ist frei
            if c.held and (mine := {k for k in c.names if k.startswith(f"{AUTO} ")}) and mine <= good:
                app.prove_case(c, proof.CLAUDE)
        if new:
            self.book.save()
        self._rate()

    def rates(self) -> dict:
        return verdicts.rates(self.book, self.edition, self.area_id, [g.find(self.edition, self.area_id) for g in self.found if g.level != SURE])

    def _rate(self):
        got = {model: r for (model, kind), r in self.rates().items() if not kind}
        for w in self.rate.winfo_children():
            w.pack_forget() if w is self.lbl_lost else w.destroy()
        self.waits, text = {}, []
        for m in sorted(got, key=lambda m: (m == verdicts.OWN, m)):
            row = ttk.Frame(self.rate)
            row.pack(fill="x")
            if n := got[m].left:
                b = self.waits[m] = ttk.Button(row, style="Small.TButton", command=lambda m=m: self.every(None if self.only == m else m))
                b.told = "1 Verdachtsfall wartet auf ein Urteil" if n == 1 else f"{n} Verdachtsfälle warten auf ein Urteil"
                b.pack(side="right", padx=(8, 0))
            text.append(tr(got[m].text(m)))
            self.app._wrapped(ttk.Label(row, text=text[-1])).pack(side="left", fill="x", expand=True)
        if self.book.lost:
            text.append(tr("Die Datei mit den Urteilen (grosspruefung/urteile.json) ist nicht lesbar. Neue Urteile werden nicht dauerhaft gespeichert."))
            self.lbl_lost.pack(fill="x")
        self.var_rate.set(text[-1] if self.book.lost else "\n".join(text))
        if self.only not in self.waits:
            self.only = None
        self._show_waits()

    def _show_waits(self):
        for m, b in self.waits.items():
            b.configure(text="✕ Alle zeigen" if m == self.only else b.told)

    def every(self, only: str | None = None):
        """only: genau die Verdachtsfälle dieses Modells, die auf ein Urteil warten. Sonst gelten die gewöhnlichen Filter."""
        if only is not None and self.only != only:
            self.cmb_level.current(0)
            self.cmb_kind.current(0)
            self.cmb_stage.current(0)
            self.var_search.set("")                          # ruft every() ohne Angabe auf, darum erst danach merken
            self.tree.table.clear()
        self.only = only
        self._show_waits()
        self.fill()

    def judge(self, chosen: list[Group], by: str, says: str, why: str):
        """Von Hand eingetragen, oder vom Tester geändert."""
        for g in chosen:
            for r in g.rows if g.level != SURE else ():
                r["claude"] = r["found"]["claude"] = {"says": says, "why": why, "by": by}
            self.book.add(g.find(self.edition, self.area_id), by, says, why, save=False)
        self.state_.save()
        self.book.save()
        self.regroup()

    def visible(self, g: Group) -> bool:
        if self.only is not None and (g.level == SURE or g.says or g.find(self.edition, self.area_id).model != self.only):
            return False
        level, kind, stage = (self.ALL, SURE, MAYBE)[self.cmb_level.current()], self.kinds[max(0, self.cmb_kind.current())], (self.ALL, *STAGES)[self.cmb_stage.current()]
        if stage != self.ALL and (g.level == SURE or g.stage != stage) or stage == self.ALL and g.folded and self.only is None:
            return False
        text = " ".join([g.kind, g.cause, *(f"{r['key']} {r['name']} {r['note']} {r['place']}" for r in g.rows)]).lower()
        return level in (self.ALL, g.level) and kind in (self.ALL, g.kind) and all(w in text for w in self.var_search.get().lower().split())

    @staticmethod
    def _id(g: Group) -> str:
        return hashlib.sha1("|".join((g.level, g.kind, g.cause)).encode()).hexdigest()[:12]

    def fill(self):
        chosen, top = self.tree.selection(), self.tree.yview()[0]
        self.tree.delete(*self.tree.get_children())
        self.rows = {self._id(g): g for g in self.found if self.visible(g)}
        for i, g in self.rows.items():
            self.tree.insert("", "end", iid=i, tags=("off",) if g.known or g.refuted else (),
                             values=(tr(g.level), tr(g.kind), g.title, len(g.rows), tr(g.rows[0]["note"]), g.standing, g.known))
        self.tree.selection_set([i for i in chosen if i in self.rows])
        self.tree.yview_moveto(top)
        self.show()

    def chosen(self) -> list[Group]:
        return [self.rows[i] for i in self.tree.selection() if i in self.rows]

    def show(self):
        sel = self.chosen()
        new = [g for g in sel if not g.known and not g.refuted]
        self.btn_judge.configure(state="normal" if Judge.fitting(sel) and not self.app._busy else "disabled")
        self.btn_make.configure(state="normal" if new and not self.app.locked else "disabled")
        self.btn_one.configure(state="normal" if new and not self.app.locked else "disabled")
        self.btn_bundle.configure(state="normal" if self.found and not self.app.locked else "disabled")
        ask = self.doubtful()
        self.btn_claude.configure(text=f"☁ Von Claude gegenprüfen (Anfragen: {self.requests(len(ask))})" if ask else "☁ Von Claude gegenprüfen", state="normal" if ask and not self.app._busy else "disabled")
        count = {x: sum(g.level == x for g in self.found) for x in (SURE, MAYBE)}
        folded = sum(g.folded for g in self.found) if self.cmb_stage.current() == 0 and self.only is None else 0
        self.var_count.set(("1 Entwurf wird angelegt." if len(new) == 1 else f"{len(new)} Entwürfe werden angelegt, einer je Zeile.") if new else "Dafür gibt es schon einen Fall." if any(g.known for g in sel) else "Kein Fehler. Stimmt das nicht, zuerst das Urteil ändern." if any(g.level == SURE and g.refuted for g in sel) else "Widerlegt. Stimmt das nicht, zuerst das Urteil ändern." if sel else
                           f"{count[SURE]} sichere Zeilen, {count[MAYBE]} mit Verdacht. Zugeklappt, weil die lokale KI „nein“ sagt: {folded}." if folded else f"{count[SURE]} sichere Zeilen, {count[MAYBE]} mit Verdacht. Mehrere auswählen: Strg oder Umschalt + Klick.")
        g = sel[0] if len(sel) == 1 else None
        said = g and (g.said or next((r["claude"] for r in g.rows if r.get("claude")), None))
        self.app._set_text(self.txt, "" if g is None else (f"{tr(said.get('by') or 'Claude')}: {tr(said['says'])}. {said.get('why', '')}\n\n" if said else "") + "\n".join(f"{r['key']}  ({r['place']})\n   {tr(r['note'])}" + (f"\n   Zitat: {r['quote']}" if r.get("quote") else "") + (f"\n   {tr('Die lokale KI meldet dasselbe')}: {r['also']}" if r.get("also") else "") for r in g.rows[:40]) + self._card(g))

    @staticmethod
    def _card(g: Group) -> str:
        """Was die Karte dazu sagt: Weg, Beleg, Antwort der lokalen KI und Stellen."""
        card = cards.load(g.rows[0].get("card")) if g.level == MAYBE else None
        if g.level == SURE:
            return ""
        out = ["", f"{tr('Stand')}: {g.trail}"]
        if card:
            out.append(f"{tr('Beleg')}: {tr(card.proof)}" + (f" ({card.date})" if card.date else ""))
        out += [f"{tr(cards.LOCAL[x['says']])}. {x['why']} „{x['quote']}“" for r in g.rows[:3] if (x := r.get("local") or {}).get("says")]
        if card:
            out.append(f"{tr('Stellen')}: " + ", ".join((tr("Grundspiel") + " " if s.game else "") + s.place for s in card.spots))
        return "\n" + "\n".join(out)

    def collect(self):
        """Alle markierten Funde in einen Fall, neu oder an einen bestehenden."""
        new = [g for g in self.chosen() if not g.known and not g.refuted]
        if new and not self.app.locked:
            collect.Window(self, self.app, self.area, new, self._collected)

    def bundle(self):
        if not self.app.locked:
            old = next((w for w in self.winfo_children() if isinstance(w, bundles.Window)), None)
            if old:
                old.destroy()
            bundles.Window(self)

    def _collected(self, cid: str):
        if self.winfo_exists():
            self.regroup()
        self.app.cases_page.show_auto([cid])

    def make(self):
        app, new = self.app, [g for g in self.chosen() if not g.known and not g.refuted]
        if not new or app.locked:
            return
        ids = create(self.area, new, app.CASES, rp.mod_hash(app.version), app.edition)
        app.refresh_cases()
        self.regroup()
        app.cases_page.show_auto(ids)
        app.var_info.set("1 Entwurf angelegt. Er ist in „Meldungen“ markiert." if len(ids) == 1 else f"{len(ids)} Entwürfe angelegt. Sie sind in „Meldungen“ markiert.")


class Judge(tk.Toplevel):
    """Urteil zu den markierten Zeilen eintragen."""

    def __init__(self, win: Window):
        super().__init__(win)
        self.win, self.rows = win, self.fitting(win.chosen())
        sure = all(g.level == SURE for g in self.rows)
        app, s = win.app, win.app.scale
        self.title("Urteil eintragen")
        self.transient(win)
        self.resizable(False, False)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="Gilt für 1 markierte Zeile." if len(self.rows) == 1 else f"Gilt für {len(self.rows)} markierte Zeilen.").pack(anchor="w")
        old = next((g.said for g in self.rows if g.said), {}) or next((r["claude"] for g in self.rows for r in g.rows if r.get("claude")), {})
        self.var = tk.StringVar(self, old.get("says", ""))
        row = ttk.Frame(f)
        row.pack(anchor="w", pady=(8, 0))
        for x, text in ((SAYS[1], "kein Fehler"), (SAYS[0], "doch ein Fehler")) if sure else zip(SAYS, SAYS):
            ttk.Radiobutton(row, text=tr(text), value=x, variable=self.var, command=self.look).pack(side="left", padx=(0, 12))
        row = ttk.Frame(f)
        row.pack(anchor="w", pady=(8, 0))
        ttk.Label(row, text="Geprüft durch:").pack(side="left")
        self.cmb = ttk.Combobox(row, state="readonly", width=18, values=[tr(x) for x in verdicts.SOURCES])
        self.cmb.current(verdicts.SOURCES.index(old["by"]) if old.get("by") in verdicts.SOURCES else verdicts.SOURCES.index(verdicts.HAND if sure else verdicts.CLAUDE))
        self.cmb.pack(side="left", padx=6)
        ttk.Label(f, text="Warum? Ein Satz genügt.").pack(anchor="w", pady=(8, 2))
        self.why = tk.StringVar(self, old.get("why", ""))
        ent = ttk.Entry(f, textvariable=self.why, width=70)
        ent.pack(fill="x")
        self.why.trace_add("write", lambda *_: self.look())
        low = ttk.Frame(f)
        low.pack(fill="x", pady=(12, 0))
        self.btn = ttk.Button(low, text="Speichern", style="Accent.TButton", command=self.save)
        self.btn.pack(side="right")
        ttk.Button(low, text="Abbrechen", style="Stop.TButton", command=self.destroy).pack(side="right", padx=8)
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Return>", lambda e: self.save())
        app.apply_theme()
        self.geometry(f"+{win.winfo_rootx() + int(80 * s)}+{win.winfo_rooty() + int(120 * s)}")
        self.look()
        ent.focus_set()

    @staticmethod
    def fitting(chosen: list[Group]) -> list[Group]:
        """Verdachtsfälle, oder nur sichere: Bei denen heißt das Urteil „kein Fehler“. Ohne Kennung des Eintrags (Stand vor 1.165.0) ginge es beim nächsten Prüfen verloren."""
        return [g for g in chosen if g.level != SURE] or [g for g in chosen if g.rows[0].get("mark")]

    def look(self):
        self.btn.configure(state="normal" if self.var.get() and self.why.get().strip() else "disabled")

    def save(self):
        if self.var.get() and self.why.get().strip():
            self.win.judge(self.rows, verdicts.SOURCES[self.cmb.current()], self.var.get(), " ".join(self.why.get().split())[:500])
            self.destroy()


class Rates(tk.Toplevel):
    """Trefferquote je Modell und Art der Frage."""

    def __init__(self, win: Window):
        super().__init__(win)
        app, s = win.app, win.app.scale
        self.title("Trefferquote")
        places.remember(app, self, "rates", (int(860 * s), int(420 * s)))
        self.minsize(int(620 * s), int(280 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Die Quote sagt, wie viele Funde stimmen. Wie viele Fehler die KI übersieht, sagen nur die Benchmarks. Als geprüft zählt ein Urteil von Claude, ein Test im Spiel oder eine Antwort der Entwickler. "
                                       "Widersprechen sie sich, gelten die Entwickler vor dem Test und der Test vor Claude. Frühere Funde einer lokalen KI zählen nicht mit.", style="Muted.TLabel")).pack(fill="x", pady=(0, 8))
        ttk.Button(f, text="Schließen", command=self.destroy).pack(side="bottom", anchor="e", pady=(10, 0))
        self.tree = app._tree(f, [("model", "Modell", 190, False), ("kind", "Art", 190, True), ("yes", "bestätigt", 80, False), ("no", "widerlegt", 80, False), ("unclear", "unklar", 70, False), ("left", "ohne Urteil", 90, False), ("rate", "Quote", 70, False)], name="rates")
        got = win.rates() | verdicts.stages(win.book, win.edition, win.area_id)
        got = {k: r for k, r in got.items() if not r.old and not (verdicts.local(k[0]) and k[0] not in cards.LOCAL.values())}
        for (model, kind), r in sorted(got.items(), key=lambda x: (x[0][0] == verdicts.OWN, x[0][0], x[0][1] != "", x[0][1])):
            self.tree.insert("", "end", values=(tr(model) if model == verdicts.OWN or model in cards.LOCAL.values() else model or "?", tr(kind) if kind else tr("alle zusammen"), r.yes, r.no, r.unclear, r.left, r.percent or "–"))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()


def show(app) -> Window:
    win = getattr(app, "_sweep", None)
    if win and win.winfo_exists():
        if win.state() == "iconic":
            win.deiconify()
        win.lift()
        return win
    win = app._sweep = Window(app)
    return win

"""
Wie oft hat die lokale KI recht? Urteile zu den Funden der Großprüfung, dauerhaft in grosspruefung/urteile.json.

  Book   jedes Urteil mit Bereich, Art der Frage und Modell. Es bleibt, auch wenn der Eintrag neu geprüft wird oder verschwindet
  rates  bestätigt, widerlegt, unklar und ohne Urteil, je Modell und Art. Was das Werkzeug ohne KI fand, zählt eigens
Die Quote sagt, wie viele Funde stimmen. Wie viele Fehler die KI übersieht, sagen nur die Benchmarks.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

import ais

YES, NO, OPEN = "bestätigt", "widerlegt", "unklar"
DEV, TEST, HAND, CLAUDE, OTHER = SOURCES = ("Entwickler", "Test im Spiel", "Tester", "Claude", "andere KI")      # bei Widerspruch gilt, was weiter vorn steht
RIGHT = ("bestätigt", "angenommen", "in Entwicklung behoben", "teilweise behoben", "Tester sagt: behoben", "behoben")
WRONG = ("abgelehnt", "so gewollt")
OWN = "ohne KI"                                  # statt eines Modells
CERTAIN = "sicher"                               # auch das: Der Fund war sicher, jemand hat ihn trotzdem beurteilt. Er zählt in keiner Quote
ENOUGH = 20                                      # erst ab so vielen geprüften Funden steht Prozent da


@dataclass(frozen=True)
class Find:
    """Ein Fund: eine Zeile der Großprüfung in einem bestimmten Stand."""
    edition: str
    area: str
    kind: str
    cause: str
    mark: str = ""
    model: str = ""
    local: str = ""                              # Antwort der lokalen KI auf die Karte (cards.py), nur bei Funden des Werkzeugs


class Book:
    def __init__(self, file: Path):
        self.file, self.rows, self.lost = Path(file), [], False
        try:
            d = json.loads(self.file.read_text(encoding="utf-8"))
            self.rows = [r for r in d["urteile"] if isinstance(r, dict) and r.get("says") in (YES, NO, OPEN) and r.get("by") in SOURCES]
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError, TypeError):
            self.lost = True                                 # nie mit einem leeren Buch überschreiben, was sich gerade nicht lesen lässt

    def save(self) -> bool:
        if self.lost:
            return False
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            new = self.file.with_suffix(".tmp")
            new.write_text(json.dumps({"urteile": self.rows}, ensure_ascii=False, indent=1), encoding="utf-8")
            new.replace(self.file)
            return True
        except OSError:
            return False

    @staticmethod
    def _same(r: dict, f: Find) -> bool:
        return (r.get("edition"), r.get("area"), r.get("kind"), r.get("cause"), r.get("mark", "")) == (f.edition, f.area, f.kind, f.cause, f.mark)

    def add(self, f: Find, by: str, says: str, why: str = "", save: bool = True) -> bool:
        """Je Fund und Quelle gilt das letzte Urteil. Ergebnis: War es neu?"""
        old = next((r for r in self.rows if r["by"] == by and self._same(r, f)), None)
        if old and (old["says"], old.get("why", "")) == (says, why or old.get("why", "")):
            return False
        new = {"edition": f.edition, "area": f.area, "kind": f.kind, "cause": f.cause, "mark": f.mark, "model": f.model, **({"local": f.local} if f.local else {}), "by": by, "says": says, "why": why, "date": time.strftime("%Y-%m-%d")}
        self.rows = [r for r in self.rows if r is not old] + [new]
        if save:
            self.save()
        return True

    def of(self, f: Find) -> dict | None:
        """Was zu diesem Fund gilt."""
        return min((r for r in self.rows if self._same(r, f)), key=lambda r: SOURCES.index(r["by"]), default=None)

    def valid(self, edition: str, area: str) -> list[dict]:
        """Je Verdachtsfall ein Urteil, das der stärksten Quelle."""
        best: dict[tuple, dict] = {}
        for r in self.rows:
            if (r.get("edition"), r.get("area")) == (edition, area) and r.get("model") != CERTAIN:
                key = r.get("kind"), r.get("cause"), r.get("mark", "")
                if key not in best or SOURCES.index(r["by"]) < SOURCES.index(best[key]["by"]):
                    best[key] = r
        return list(best.values())


def local(model: str) -> bool:
    """Ein Modell auf dem eigenen PC. Seit Version 1.287 sucht nur noch Claude nach Verdachtsfällen, seitdem sagen seine alten Funde nichts mehr über MIDAS."""
    return model not in (OWN, CERTAIN) and model not in {a.name for a in ais.table().values()}


@dataclass
class Rate:
    yes: int = 0
    no: int = 0
    unclear: int = 0
    left: int = 0                                # wartet auf ein Urteil
    old: int = 0                                 # Urteile zu Funden einer lokalen KI, sie zählen in keiner Quote

    @property
    def judged(self) -> int:
        return self.yes + self.no

    @property
    def percent(self) -> str:
        return f"{100 * self.yes / self.judged:.0f} %" if self.judged >= ENOUGH else ""

    def text(self, model: str) -> str:
        if local(model):
            return f"Lokale KI, {model or '?'}: Nach Verdachtsfällen sucht sie nicht mehr. {self.old} frühere Urteile bleiben gespeichert, zählen aber nicht mit."
        who = "Ohne KI gefundene Verdachtsfälle" if model == OWN else model
        return (f"{who}: {self.yes} von {self.judged} geprüften Funden bestätigt" + (f" ({self.percent})" if self.percent else "") + f", {self.no} widerlegt"
                + (f", {self.unclear} unklar" if self.unclear else "") + ".")


def rates(book: Book, edition: str, area: str, now: list[Find]) -> dict[tuple[str, str], Rate]:
    """(Modell, Art) -> Zahlen. Art leer = alle zusammen. now: Funde, die gerade in der Liste stehen."""
    out: dict[tuple[str, str], Rate] = {}

    def count(model: str, kind: str, field: str):
        for key in ((model, ""), (model, kind)):
            r = out.setdefault(key, Rate())
            setattr(r, field, getattr(r, field) + 1)
    known = set()
    for r in book.valid(edition, area):
        known.add((r.get("kind"), r.get("cause"), r.get("mark", "")))
        model = str(r.get("model") or "")
        count(model, str(r.get("kind")), "old" if local(model) else {YES: "yes", NO: "no", OPEN: "unclear"}[r["says"]])
    for f in now:
        if (f.kind, f.cause, f.mark) not in known:
            count(f.model, f.kind, "left")
    return out


def stages(book: Book, edition: str, area: str) -> dict[tuple[str, str], Rate]:
    """Dasselbe je Stufe: Wie oft stimmt ein Verdacht des Werkzeugs, zu dem die lokale KI „ja“, „nein“ oder „unklar“ sagt? „bestätigt“ bei „nein“ heißt: Sie hat ihn übersehen."""
    out: dict[tuple[str, str], Rate] = {}
    for r in book.valid(edition, area):
        if r.get("model") == OWN and r.get("local"):
            for kind in ("", str(r.get("kind"))):
                x = out.setdefault((f"lokale KI: {r['local']}", kind), Rate())
                field = {YES: "yes", NO: "no", OPEN: "unclear"}[r["says"]]
                setattr(x, field, getattr(x, field) + 1)
    return out

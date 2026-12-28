"""
Nach einem großen Update des Grundspiels: Was ist in der Mod wahrscheinlich kaputt? Ohne KI, und immer nur ein Verdacht.

  broken    aus dem Vergleich zweier Fassungen (vanilla.sort_out) eine kurze Liste, das Schwerste zuerst:
            weggefallene Namen, die die Mod noch benutzt; eigene Fassungen, denen etwas Neues aus dem Grundspiel fehlt; Texte, die neu oder weggefallen sind
  Book      die Funde je Paar von Fassungen und Mod-Version (staende/fassungen.json). Nach einem Update der Mod zeigt sich, was erledigt ist und was blieb
  Bereich   Die Funde des letzten Vergleichs stehen als eigener Bereich in MIDAS und gehen als Karten weiter, siehe cards.py

Gespeichert werden Namen, Pfade und Ausschnitte der Mod. Aus dem Grundspiel stehen hier nur Namen, nie Code.
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import cards
import modnews
import sweepbase
import vanilla
from sweepbase import MAYBE, Finding, Item

GONE, LACKS, TEXTS = KINDS = ("Weggefallen, noch benutzt", "Neues fehlt in der Fassung der Mod", "Text fehlt")
KEY = re.compile(r"([A-Za-z_@][\w.@:\-]*)\s*(?:[<>!]=?|=)")
SOME = 5                                         # so viele Namen stehen in einem Satz
KEEP = 6                                         # so viele Vergleiche je Paar von Fassungen


@dataclass
class Row:
    kind: str
    change: modnews.Change
    why: str
    english: str
    spots: list = field(default_factory=list)    # (Datei:Zeile, Ausschnitt der Mod)

    @property
    def name(self) -> str:
        return vanilla.plain(self.change.name)

    @property
    def id(self) -> str:
        return f"{self.kind}|{self.name.lower()}|{self.change.file}"


def keys(block: str) -> set[str]:
    """Alles, was in diesem Block vor einem Gleichheitszeichen steht, ohne Kommentare und Texte."""
    return set(KEY.findall("\n".join(re.sub(r'"[^"\n]*"', '""', line.split("#", 1)[0]) for line in block.splitlines())))


def _few(names: list[str]) -> str:
    return ", ".join(names[:SOME]) + (f" (+{len(names) - SOME})" if len(names) > SOME else "")


def _defs(mod: Path, folders: set[str]) -> dict[tuple[str, str], tuple[str, int, str]]:
    """(Ordner, Name) -> (Datei, Zeile, Text) in der Mod."""
    out = {}
    for name, p in vanilla.files_of(mod).items():
        folder = name.rsplit("/", 1)[0]
        if folder in folders and not name.endswith(".yml"):
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            for d, block in modnews.definitions(text).items():
                out[folder, vanilla.plain(d)] = name, text[:max(0, text.find(block))].count("\n") + 1, block
    return out


def _loc(mod: Path) -> tuple[dict[str, set[str]], dict[str, str]]:
    """(Sprache -> Schlüssel der Mod, kleingeschriebener Pfad -> Pfad)"""
    own: dict[str, set[str]] = {}
    for p in (mod / "localisation").rglob("*.yml") if (mod / "localisation").is_dir() else ():
        lang = next((x for x in ("english", "german") if x in p.as_posix().lower().rsplit("/localisation/", 1)[-1]), "")
        own.setdefault(lang, set()).update(m[1] for m in map(modnews.LOC.match, p.read_text(encoding="utf-8-sig", errors="replace").splitlines()) if m)
    return own, {n.lower(): n for n in vanilla.files_of(mod)}


def broken(groups: dict[str, list[modnews.Change]], mod: Path) -> list[Row]:
    """groups: Ergebnis von vanilla.sort_out"""
    out: list[Row] = []
    for c in groups[vanilla.USED]:
        text = c.kind.startswith("Text")
        where = c.hint.removeprefix("Noch benutzt in ")
        spots = [(s, _around(mod, s)) for s in re.sub(r" \(\+\d+\)$", "", where).split(", ") if re.search(r":\d+$", s)]
        out.append(Row(TEXTS if text else GONE, c, f"Diesen Text gibt es im Grundspiel nicht mehr, die Mod benutzt ihn noch: {where}" if text else f"Das gibt es im Grundspiel nicht mehr, die Mod benutzt es noch: {where}",
                       f"`{vanilla.plain(c.name)}` was removed from the base game, but the mod still uses it", spots))
    over = groups[vanilla.OVER]
    defs = _defs(mod, {c.file.rsplit("/", 1)[0] for c in over if not c.kind.startswith(("Text", "Datei"))})
    own, files = _loc(mod)
    for c in over:
        name, folder = vanilla.plain(c.name), c.file.rsplit("/", 1)[0]
        whole = files.get(c.file.lower())                    # die Mod ersetzt die ganze Datei
        if c.kind.startswith("Text"):
            lang = c.file.split("/")[1]
            if c.state == "neu" and whole and name not in own.get(lang, set()):
                out.append(Row(TEXTS, c, "Der Text ist im Grundspiel neu. Die Mod ersetzt diese ganze Datei, und dort fehlt er: Im Spiel steht dann der rohe Schlüssel", f"`{name}` is new in the base game, but the mod replaces this whole file without it. The game shows the raw key", [(f"{whole}:1", "")]))
            continue
        if c.kind == "Datei":
            continue
        have = defs.get((folder, name))
        if c.state == "neu" and whole and have is None:
            out.append(Row(LACKS, c, "Das ist im Grundspiel neu. Die Mod ersetzt diese ganze Datei, und dort fehlt es", f"`{name}` is new in the base game, but the mod replaces this whole file without it", [(f"{whole}:1", "")]))
        elif c.state == "geändert" and have is not None and (new := sorted(keys(c.new) - keys(c.old) - keys(have[2]))):
            out.append(Row(LACKS, c, f"Das Grundspiel hat hier etwas hinzugefügt, das der Fassung der Mod fehlt: {_few(new)}", f"the base game added `{'`, `'.join(new[:SOME])}` here, the version of the mod does not have it", [(f"{have[0]}:{have[1]}", have[2][:cards.CHARS])]))
    return sorted(out, key=lambda r: (KINDS.index(r.kind), r.name.lower()))


def _around(mod: Path, spot: str) -> str:
    rel, _, line = spot.rpartition(":")
    try:
        lines = (mod / rel.strip()).read_text(encoding="utf-8-sig", errors="replace").splitlines()
    except OSError:
        return ""
    return cards.excerpt(lines, int(line) - 4, int(line) + 4)


def known(name: str, cases_: list):
    """Fall, der diesen Namen schon nennt, offene zuerst. Derselbe Name kann auch einen anderen Fehler haben."""
    import bundles
    low = name.lower()
    hit = [c for c in cases_ if not c.kind and (low in c.words or low in c.names)]
    return min(hit, key=lambda c: (c.status in bundles.CLOSED, c.archived), default=None)


# --------------------------------------------------------------------------
# Merken
# --------------------------------------------------------------------------

class Book:
    def __init__(self, file: Path):
        self.file = file
        try:
            d = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        pairs = d.get("pairs") if isinstance(d, dict) else None
        self.pairs = {str(k): [s for s in v if isinstance(s, dict) and isinstance(s.get("items"), list)] for k, v in pairs.items() if isinstance(v, list)} if isinstance(pairs, dict) else {}
        self.last = str(d.get("last") or "") if isinstance(d, dict) else ""

    def before(self, pair: str, version: str) -> dict | None:
        """Der letzte Vergleich derselben Fassungen mit einer anderen Mod-Version."""
        return next((s for s in reversed(self.pairs.get(pair, [])) if s.get("mod") != version), None)

    def keep(self, pair: str, version: str, rows: list[Row], old: str, new: str) -> None:
        items = [{"id": r.id, "kind": r.kind, "name": r.name, "file": r.change.file, "why": r.why, "english": r.english, "spots": [list(s) for s in r.spots]} for r in rows]
        self.pairs[pair] = [s for s in self.pairs.get(pair, []) if s.get("mod") != version][-(KEEP - 1):] + [{"mod": version, "date": time.strftime("%d.%m.%Y"), "old": old, "new": new, "items": items}]
        self.last = pair
        self.file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps({"last": self.last, "pairs": self.pairs}, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.file)


def since(before: dict | None, rows: list[Row]) -> tuple[list[dict], int, int]:
    """(erledigt, geblieben, neu dazu)"""
    if before is None:
        return [], 0, 0
    was, now = {i["id"]: i for i in before["items"] if isinstance(i, dict) and i.get("id")}, {r.id for r in rows}
    return [i for k, i in was.items() if k not in now], len(now & was.keys()), len(now - was.keys())


def book(app) -> Book:
    return Book(app.app_dir / "staende" / "fassungen.json")


# --------------------------------------------------------------------------
# Bereich in MIDAS
# --------------------------------------------------------------------------

NAME, ENGLISH = "Update des Grundspiels", "Base game update"
CHECKS: dict = {}
CONTEXT = """Es geht um ein Update des Grundspiels Stellaris. Die Mod überschreibt oder benutzt Teile davon. Das Werkzeug hat zwei Fassungen des Grundspiels verglichen und nennt, was in der Mod deshalb kaputt sein kann.
Oft ist es kein Fehler: Die Mod kann etwas absichtlich weglassen, selbst mitbringen oder nur in einem Kommentar oder als eigenen Namen nennen."""
ASK = {GONE: "Benutzt die gezeigte Stelle der Mod wirklich diesen weggefallenen Namen aus dem Grundspiel, und fehlt er der Mod dann?", LACKS: "Braucht die gezeigte Fassung der Mod das Neue aus dem Grundspiel, damit sie weiter funktioniert?", TEXTS: "Fehlt dem Spieler dadurch ein Text?"}
FILE: Path | None = None                         # setzt sweep.Window.load


@dataclass
class World(sweepbase.World):
    rows: list = field(default_factory=list)


def build(ix=None, index=None, game_root=None) -> World:
    """Aus dem letzten Vergleich. Die Mod braucht es dafür nicht."""
    b = Book(FILE) if FILE else None
    snap = b.pairs[b.last][-1] if b and b.pairs.get(b.last) else {"items": []}
    rows = [i for i in snap["items"] if isinstance(i, dict) and i.get("kind") in KINDS and i.get("name") and i.get("file")]
    return World({i["name"]: Item(i["name"], i["file"], 0, 0, [], i["name"]) for i in rows}, {}, {}, {}, rows=rows)


def sure(w: World) -> list[Finding]:
    out = []
    for i in w.rows:
        spots = [(str(s[0]), str(s[1]) or "(ganze Datei der Mod)", False) for s in i.get("spots") or [] if isinstance(s, list) and len(s) == 2]
        out.append(Finding(i["kind"], i["name"], f"{i['kind']} {i['name']} {i['file']}", str(i["why"]), str(i.get("english", "")), spots[0][0] if spots else i["file"], MAYBE, ask=ASK[i["kind"]], spots=spots or [(i["file"], i["why"], False)]))
    return out


def said(w: World, lang: str, key: str) -> str:
    return key


def tell(w: World, t: Item) -> str:
    return f"{t.key} ({t.file})\n" + "\n".join(f"{i['kind']}: {i['why']}" for i in w.rows if i["name"] == t.key)


def excused(w, item, letter: str) -> bool:
    return False

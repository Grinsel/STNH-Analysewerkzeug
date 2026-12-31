"""
„Meine Fassungen der Mod“: beliebig viele Ordner mit STNH, jeder mit Name und Art. Sie stehen in den Einstellungen unter „mods“. Hier wird nur gerechnet und gelesen.

  rows     alle Einträge. Gibt es sie noch nicht, aus den Einstellungen von früher
  absorb   was anderswo eingestellt wurde (mod_root, mod_beta, mod_public, dev_root, release_root, edition_of), steht danach auch in der Liste
  derive   umgekehrt: aus der Liste die Felder, die der Rest des Werkzeugs kennt. Bei mehreren einer Art gilt der gerade benutzte Ordner
  hidden   was nicht öffentlich ist. Auch ein Ordner, von dem noch niemand gesagt hat, was er ist
  search   Kopien von STNH unter einem Ordner, mit begrenzter Tiefe
"""
from __future__ import annotations

import os
from pathlib import Path

import locate
import whichmod
from whichmod import BETA, DEV, PUBLIC, RELEASE, UNKNOWN

SKIP = "-"                                       # „Nicht benutzen“
KINDS = {PUBLIC: "Veröffentlicht", BETA: "Beta", DEV: "Entwicklungsstand", RELEASE: "Zum Veröffentlichen", SKIP: "Nicht benutzen"}
ASK = "Bitte wählen"
MODS, OUT = "mods", "mods_out"                   # OUT: von Hand aus der Liste genommen, kommt nicht von selbst wieder
USED = (BETA, PUBLIC)                            # nur daraus entstehen Berichte
DEPTH, MOST = 5, 400                             # so tief sucht search, und so viele Kopien findet es höchstens
NEVER = {".git", "node_modules", "$recycle.bin", "system volume information", "windows", "appdata", "__pycache__", ".venv", "programdata"}


def _entry(path, kind: str, name: str = "") -> dict:
    return {"path": str(path), "name": name or ("Workshop" if locate.by_place(path) == PUBLIC else Path(path).name or str(path)), "kind": kind}


def rows(cfg: dict) -> list[dict]:
    """Eigene Kopie der Einträge. Kaputtes fällt weg."""
    if not isinstance(cfg.get(MODS), list):
        return absorb({**cfg, MODS: []})
    out, seen = [], set()
    for x in cfg[MODS]:
        if isinstance(x, dict) and isinstance(x.get("path"), str) and x["path"].strip() and (k := locate.key(x["path"])) not in seen:
            seen.add(k)
            out.append(_entry(x["path"], x.get("kind") if x.get("kind") in KINDS else UNKNOWN, str(x.get("name") or "").strip()))
    return out


def find(got: list[dict], path) -> dict | None:
    return next((x for x in got if locate.key(x["path"]) == locate.key(path)), None) if path else None


def put(got: list[dict], path, kind: str) -> dict:
    x = find(got, path)
    if not x:
        x = _entry(path, kind)
        got.append(x)
    x["kind"] = kind
    return x


def absorb(cfg: dict) -> list[dict]:
    """Der Entwicklungsstand zählt am meisten: Steht ein Ordner auch als Beta da, ist er trotzdem nicht öffentlich."""
    got, said = rows(cfg), cfg.get("edition_of") if isinstance(cfg.get("edition_of"), dict) else {}
    at = lambda k: str(cfg.get(k) or "").strip()
    for k, ed in said.items():
        if ed in USED and not find(got, k) and Path(k).is_dir():
            put(got, k, ed)
    for key, kind in (("mod_public", PUBLIC), ("mod_beta", BETA)):
        if at(key) and not find(got, at(key)):
            put(got, at(key), kind)
    if (p := at("mod_root")) and ((x := find(got, p)) is None or x["kind"] in USED):      # was benutzt wird, ist Beta oder öffentlich, sonst hätte es niemand einstellen können
        put(got, p, said.get(locate.key(p)) if said.get(locate.key(p)) in USED else x["kind"] if x else locate.by_place(p))
    for key, kind in (("release_root", RELEASE), ("dev_root", DEV)):
        if at(key):
            put(got, at(key), kind)
    return got


def derive(cfg: dict, got: list[dict]) -> dict:
    """Einstellungen, die zu dieser Liste passen. mod_root bleibt, wie er ist, darum kümmert sich gui.App.set_mods."""
    def one(kind: str, key: str) -> str:
        own = [x["path"] for x in got if x["kind"] == kind]
        for want in (cfg.get("mod_root") if kind in USED else "", cfg.get(key)):
            if hit := next((p for p in own if want and locate.key(p) == locate.key(want)), ""):
                return hit
        return own[0] if own else ""
    return {MODS: got, **{key: one(kind, key) for kind, key in whichmod.FOLDER.items()}, "edition_of": {locate.key(x["path"]): x["kind"] for x in got if x["kind"] in USED}}


def hidden(cfg: dict) -> list[tuple[str, str]]:
    """(Ordner, Art) von allem, was nicht öffentlich ist oder von dem man es nicht weiß."""
    return [(x["path"], x["kind"]) for x in rows(cfg) if x["kind"] not in USED]


def secret(cfg: dict) -> list[str]:
    """Entwicklungsstände, und was einer sein könnte."""
    return [p for p, kind in hidden(cfg) if kind in (DEV, UNKNOWN)]


def search(top: Path, found, stop=lambda: False, say=lambda n, at: None, depth: int = DEPTH) -> int:
    """Jede Kopie unter top geht an found. Verknüpfungen folgt es nicht, in eine gefundene Kopie geht es nicht hinein. Ergebnis: Zahl der angesehenen Ordner."""
    todo, seen, hits = [(Path(top), 0)], 0, 0
    while todo and hits < MOST and not stop():
        at, deep = todo.pop(0)
        seen += 1
        if seen % 50 == 0:
            say(seen, at)
        try:
            if locate.is_mod(at):
                hits += 1
                found(at)
                continue
            if deep < depth:
                with os.scandir(at) as it:
                    todo += sorted((Path(e.path), deep + 1) for e in it if e.name.lower() not in NEVER and not e.is_symlink() and not e.is_junction() and e.is_dir(follow_symlinks=False))
        except OSError:                                      # kein Zugriff, oder gerade verschwunden
            continue
    return seen

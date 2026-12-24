"""
Kommt ein Bauteil ohne Text im Spiel überhaupt vor? (ohne KI, nur lesen)

  Seen    sammelt aus Spielständen, welche Bauteile und Sektionen in Schiffen stecken, und merkt es sich über viele Partien
  doubts  Gründe im Skript, warum ein Bauteil wohl nicht vorkommt: gesperrt, oder die Technik dafür fehlt oder ist gesperrt
  verdict „ja“ mit Beleg, „vermutlich nicht“ mit Grund, sonst „unklar“

Nur „ja“ ist ein Beweis. Eine Partie enthält nur einen kleinen Teil aller Bauteile: Nicht gesehen heißt nicht unbenutzt.
"""
from __future__ import annotations

import json
import re
import time
import zipfile
from pathlib import Path

import savediff

YES, NO, OPEN = "ja, im Spielstand gesehen", "vermutlich nicht", "unklar"
PARTS = ("Schiffskomponente", "Schiffssektion")             # Kategorien des Scans, für die die Frage Sinn hat
USED = re.compile(rb'\b(?:template|required_component)="(\w+)"')
MODS = re.compile(r"^mods=\s*\{(.*?)^\}", re.S | re.M)
DATE = re.compile(r'^date="([^"]+)"', re.M)


def mod_names(mod_root: Path, mods_dir: Path) -> set[str]:
    """Namen, unter denen der Launcher diese Mod kennt. So heißt sie auch im Spielstand."""
    out = set()
    root = Path(mod_root)
    files = [root / "descriptor.mod"] + (sorted(Path(mods_dir).glob("*.mod")) if Path(mods_dir).is_dir() else [])
    for f in files:
        try:
            text = f.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        val = dict(re.findall(r'^\s*(name|path)\s*=\s*"([^"]+)"', text, re.M))
        path = val.get("path", "").replace("\\", "/").rstrip("/").lower()
        if val.get("name") and (f.parent == root or path == root.as_posix().lower() or path == f"mod/{root.name}".lower()):
            out.add(val["name"])
    return out


def belongs(mine: set[str], other: set[str], played):
    """Gehört ein Spielstand zu dieser Fassung? Entscheidet der Name der Mod im Spielstand. Heißen beide gleich oder steht keiner
    darin (ältere Spielversionen), zählt, welche Fassung damals im Werkzeug eingestellt war: played(Zeitpunkt)."""
    def check(names: set[str], when: float) -> bool:
        if names and not any("new horizons" in n.lower() for n in names):
            return False                                    # Partie ohne STNH
        if names & (mine - other):
            return True
        if names & (other - mine):
            return False
        return played(when)
    return check


class Seen:
    """Eine Datei je Fassung der Mod: gesehene Namen mit dem ersten Beleg und schon gelesene Spielstände."""

    def __init__(self, file: Path):
        self.file = Path(file)
        try:
            d = json.loads(self.file.read_text(encoding="utf-8"))
            self.names, self.read = dict(d["names"]), dict(d["read"])
        except (OSError, ValueError, KeyError, TypeError):
            self.names, self.read = {}, {}

    def update(self, saves: list[Path], belongs, limit: int = 12, progress=None) -> int:
        """Je Partie den neuesten Spielstand lesen, höchstens limit neue auf einmal. belongs(Mod-Namen, Zeit) -> gehört er zu dieser
        Fassung? Ergebnis: Zahl der neu gelesenen."""
        newest: dict[Path, tuple[float, Path]] = {}
        for p in saves:
            try:
                t = p.stat().st_mtime
            except OSError:
                continue
            if t > newest.get(p.parent, (0,))[0]:
                newest[p.parent] = (t, p)
        todo = [(t, p) for t, p in sorted(newest.values(), reverse=True) if self.read.get(str(p), {}).get("when") != t][:limit]
        for n, (t, p) in enumerate(todo, 1):
            if progress:
                progress(f"Suche Bauteile in Spielständen … {n}/{len(todo)}")
            mine = False
            try:
                with zipfile.ZipFile(p) as z:
                    meta = z.read("meta").decode("utf-8", "replace")
                    mods = MODS.search(meta)
                    mine = belongs(set(re.findall(r'"([^"]+)"', mods.group(1))) if mods else set(), t)
                    if mine:
                        date = DATE.search(meta)
                        proof = f"{p.parent.name}/{p.name}" + (f", Spieljahr {date.group(1).split('.')[0]}" if date else "")
                        for name in set(USED.findall(z.read("gamestate"))):
                            self.names.setdefault(name.decode().lower(), proof)
            except (OSError, KeyError, zipfile.BadZipFile):
                pass
            self.read[str(p)] = {"when": t, "mine": mine}
        if todo:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            self.file.write_text(json.dumps({"names": self.names, "read": self.read}, ensure_ascii=False), encoding="utf-8")
        return len(todo)

    @property
    def games(self) -> int:
        return len({str(Path(p).parent) for p, r in self.read.items() if r.get("mine")})


def _block(lines: list[str], no: int) -> list:
    """Inhalt der obersten Definition, in der Zeile no steht."""
    depth, start = 0, 0
    for i, line in enumerate(lines, 1):
        code = line.split("#", 1)[0]
        if depth == 0 and "{" in code:
            start = i
        depth = max(0, depth + code.count("{") - code.count("}"))
        if depth == 0 and i >= no:
            text = "\n".join(l.split("#", 1)[0] for l in lines[start - 1:i])
            return next((v for _, v in savediff._pairs(savediff.parse(text)) if isinstance(v, list)), []) if start <= no else []
    return []


def doubts(parts: list[tuple[str, str, int]], mod_root: Path, game_root: Path | None) -> dict[str, str]:
    """(Schlüssel, Datei, Zeile) -> Grund, warum das Bauteil wohl nicht vorkommt. Nur eindeutige Gründe.
    hidden = yes gehört nicht dazu: In Spielständen steckten zwei Drittel dieser Bauteile trotzdem in Schiffen."""
    files: dict[str, list[str]] = {}
    needs: dict[str, set[str]] = {}
    out: dict[str, str] = {}
    for key, rel, no in parts:
        if rel not in files:
            try:
                files[rel] = (Path(mod_root) / rel).read_text(encoding="utf-8-sig", errors="replace").splitlines()
            except OSError:
                files[rel] = []
        body = _block(files[rel], no)
        if savediff._get(body, "potential", "always") == "no" or savediff._get(body, "valid_for_country", "always") == "no":
            out[key] = "im Skript für alle Reiche gesperrt (always = no)"
        needs[key] = savediff._names(savediff._get(body, "prerequisites"))
    wanted = set().union(*needs.values()) if needs else set()
    techs = savediff.definitions("technology", wanted, mod_root, game_root) if wanted and game_root else {}
    for key, names in needs.items():
        for t in sorted(names):
            if key in out or not techs:
                continue
            if t not in techs:
                out[key] = f"braucht die Technologie {t}, die es nicht gibt"
            elif savediff._get(techs[t][0].tree(), "potential", "always") == "no":
                out[key] = f"braucht die Technologie {t}, die für alle Reiche gesperrt ist (always = no)"
    return out


def verdict(key: str, seen: Seen, why_not: dict[str, str]) -> tuple[str, str]:
    """(Antwort, Begründung). Gesehen schlägt jeden Zweifel."""
    if proof := seen.names.get(key.lower()):
        return YES, f"gesehen in {proof}"
    if key in why_not:
        return NO, why_not[key]
    return OPEN, f"in {seen.games} Partien nicht gesehen, das beweist nichts" if seen.games else "noch kein passender Spielstand gelesen"

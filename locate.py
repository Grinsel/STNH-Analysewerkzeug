"""
Stellaris, STNH (Beta und öffentliche Fassung) und die Dokumente selbst finden (nur lesen).

  documents   Ordner „Dokumente“, auch wenn OneDrive oder der Benutzer ihn verlegt hat
  game        Stellaris in allen Steam-Bibliotheken
  candidates  alle Ordner, in denen STNH liegt. Was davon was ist, sagt whichmod
  editions    STNH: die Beta (eigene Kopie) und die öffentliche Fassung. Nur, was feststeht
  edition     Welche der beiden ist das? Entschieden wird das nur am Ordner
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import whichmod


def _registry(path: str, name: str) -> str:
    if sys.platform != "win32":
        return ""
    import os
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as k:
            return os.path.expandvars(str(winreg.QueryValueEx(k, name)[0]))
    except OSError:
        return ""


def documents() -> list[Path]:
    """Mögliche Ordner „Paradox Interactive/Stellaris“, der wahrscheinlichste zuerst."""
    home = Path.home()
    reg = _registry(r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders", "Personal")
    bases = ([Path(reg)] if reg else []) + [home / "Documents", home / "OneDrive" / "Documents", home / "OneDrive" / "Dokumente",
                                            home / ".local" / "share"]
    return [d for b in dict.fromkeys(bases) if (d := b / "Paradox Interactive" / "Stellaris").is_dir()]


def libraries(steam: Path) -> list[Path]:
    """Alle Steam-Bibliotheken laut libraryfolders.vdf."""
    try:
        text = (steam / "steamapps" / "libraryfolders.vdf").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return [steam]
    return list(dict.fromkeys([steam] + [Path(p.replace("\\\\", "\\")) for p in re.findall(r'"path"\s+"([^"]+)"', text)]))


def is_game(d: Path) -> bool:
    return (d / "common" / "defines").is_dir() and (d / "localisation").is_dir() and (d / "launcher-settings.json").is_file()


STORES = ("Steam", "GOG", "Microsoft Store / Game Pass", "other")       # so heißt es im Formular der Berichte


def store(game_root: Path | None, stellaris_docs: Path | None = None) -> str:
    """Woher stammt Stellaris? Leer, wenn es nicht sicher ist. Zurück kommt nur der Name des Ladens, nie ein Pfad."""
    d = Path(game_root) if game_root else None
    if d and d.is_dir():
        if "/steamapps/common/" in d.as_posix().lower() + "/":
            return STORES[0]
        gog = any(True for _ in d.glob("goggame-*.info"))               # legt das Installationsprogramm von GOG in jeden Spielordner
        xbox = (d / "MicrosoftGame.config").is_file()                   # hat jedes Spiel aus dem Microsoft Store
        if gog != xbox:
            return STORES[1] if gog else STORES[2]
    for meta in sorted((stellaris_docs / "crashes").glob("*/meta.yml"), reverse=True)[:1] if stellaris_docs else []:      # der neueste Absturz
        try:
            with meta.open(encoding="utf-8", errors="replace") as f:
                m = re.search(r"^\s*Store:\s*[\"']?(\w+)", f.read(20_000), re.M | re.I)
        except OSError:
            continue
        if m and m.group(1).lower() == "steam":                         # wie andere Läden dort heißen, ist nicht bekannt
            return STORES[0]
    return ""


def steam_libraries() -> list[Path]:
    steam = _registry(r"Software\Valve\Steam", "SteamPath")
    roots = ([Path(steam)] if steam else []) + [Path(r"C:\Program Files (x86)\Steam"), Path.home() / ".steam" / "steam"]
    return list(dict.fromkeys(l for r in roots if r.is_dir() for l in libraries(r)))


def game() -> Path | None:
    for lib in steam_libraries():
        d = lib / "steamapps" / "common" / "Stellaris"
        if is_game(d):
            return d.resolve()
    return None


def is_mod(d: Path) -> bool:
    """STNH selbst, nicht eine der vielen kleinen Zusatzmods: Texte, Skripte und viele eigene Events."""
    return (d / "localisation").is_dir() and (d / "common").is_dir() and sum(1 for _ in (d / "events").glob("STH_*.txt")) >= 20


BETA, PUBLIC = "beta", "public"
WORKSHOP = Path("steamapps", "workshop", "content", "281990", "688086068")      # Stellaris, STNH: bei allen gleich


chosen: dict[str, str] = {}                      # Ordner -> Fassung, vom Tester festgelegt (Einstellung „edition_of“, gui.App.declare)


def key(path) -> str:
    return Path(path).as_posix().rstrip("/").lower()


def by_place(path) -> str:
    """Vorschlag: Im Workshop liegt die öffentliche Fassung, alles andere ist wahrscheinlich die Beta."""
    return PUBLIC if "/workshop/content/" in Path(path).as_posix().lower() + "/" else BETA


def edition(path) -> str:
    return chosen.get(key(path)) or by_place(path)


def choose(rows) -> None:
    """Aus den Einstellungen. Kaputtes fällt weg."""
    chosen.clear()
    chosen.update({str(k): v for k, v in rows.items() if v in (BETA, PUBLIC)} if isinstance(rows, dict) else {})


def candidates(stellaris_docs: list[Path]) -> list[Path]:
    """Alle Ordner, in denen STNH liegt: im Ordner „mod“, dort eingetragen oder im Workshop. Auf anderen Rechnern sucht es nicht."""
    found = []
    for docs in stellaris_docs:
        folder = docs / "mod"
        dirs = [d for d in folder.glob("*") if d.is_dir()]
        for f in folder.glob("*.mod"):
            try:
                m = re.search(r'^\s*path\s*=\s*"([^"]+)"', f.read_text(encoding="utf-8-sig", errors="replace"), re.M)
            except OSError:
                continue
            if m and not whichmod.far(d := Path(m.group(1)) if Path(m.group(1)).is_absolute() else docs / m.group(1)):
                dirs.append(d)
        found += [d for d in dict.fromkeys(dirs) if is_mod(d)]
    found += [d for lib in steam_libraries() if is_mod(d := lib / WORKSHOP)]
    return list({key(d): d for d in reversed(found)}.values())[::-1]


def active(stellaris_docs: list[Path]) -> list[Path]:
    """Die Ordner von STNH, die im Launcher gerade eingeschaltet sind. Er schreibt sie in dlc_load.json."""
    out = []
    for docs in stellaris_docs:
        try:
            rows = json.loads((docs / "dlc_load.json").read_text(encoding="utf-8-sig")).get("enabled_mods")
        except (OSError, ValueError, AttributeError):
            continue
        for name in rows if isinstance(rows, list) else ():
            if not isinstance(name, str) or not re.fullmatch(r"mod/[^/\\:]+\.mod", name):
                continue
            try:
                m = re.search(r'^\s*path\s*=\s*"([^"]+)"', (docs / name).read_text(encoding="utf-8-sig", errors="replace"), re.M)
            except OSError:
                continue
            if m and not whichmod.far(d := Path(m.group(1)) if Path(m.group(1)).is_absolute() else docs / m.group(1)) and is_mod(d):
                out.append(d)
    return out


def editions(stellaris_docs: list[Path]) -> dict[str, Path]:
    """Gefundene Fassungen von STNH: „beta“ und „public“. Was nicht sicher ist, fehlt hier, vor allem ein Entwicklungsstand. Bei mehreren gilt die mit Git-Verlauf, dann die mit dem kürzeren Pfad."""
    rows = whichmod.look(stellaris_docs)
    return {ed: min(own, key=lambda d: (not (d / ".git").is_dir(), len(d.as_posix()))) for ed in (BETA, PUBLIC) if (own := whichmod.sure(rows, ed))}


def mod(stellaris_docs: list[Path]) -> Path | None:
    """Ohne eigene Wahl gilt die Beta, sonst die öffentliche Fassung. Liegen zwei Kopien der Beta da, sagt der Mensch, welche."""
    rows = whichmod.look(stellaris_docs)
    beta, public = whichmod.sure(rows, BETA), whichmod.sure(rows, PUBLIC)
    return beta[0] if len(beta) == 1 else public[0] if public else None


def mods_dir(mod_root: Path) -> Path:
    """Ordner für eigene Mods. Neben der Workshop-Fassung hat nichts etwas zu suchen, dort räumt Steam auf."""
    if by_place(mod_root) == BETA:                          # es zählt, wo der Ordner liegt, nicht, was darin ist
        return Path(mod_root).parent
    docs = documents()
    return (docs[0] if docs else Path.home() / "Documents" / "Paradox Interactive" / "Stellaris") / "mod"


def edition_at(history: list, when: float, now: str) -> str:
    """Welche Fassung war zu diesem Zeitpunkt eingestellt? history: [[Zeitpunkt, Fassung], …], älteste zuerst."""
    past = [ed for ts, ed in history if ts <= when]
    return past[-1] if past else history[0][1] if history else now


def supported(mod_root: Path) -> str:
    """Spielversion, für die die Mod laut descriptor.mod gemacht ist, z. B. v4.6.1 oder v4.6.*"""
    try:
        text = (Path(mod_root) / "descriptor.mod").read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""
    m = re.search(r'^\s*supported_version\s*=\s*"([^"]+)"', text, re.M)
    return m.group(1) if m else ""


def fits(game_version: str, mod_for: str) -> bool:
    """Passen Spiel und Mod zusammen? Ohne Angabe: ja."""
    have, want = ([p for p in re.split(r"[.\s]", v.strip().lstrip("vV")) if p] for v in (game_version, mod_for))
    if not have or not want:
        return True
    want = want[:want.index("*")] if "*" in want else want
    return have[:len(want)] == want


def settings(cfg: dict) -> dict:
    """Nur die Pfade, die in cfg nicht stimmen und gefunden wurden."""
    out: dict[str, str] = {}
    docs = documents()
    if not (Path(cfg.get("mod_root") or "?") / "localisation").is_dir() and (m := mod(docs)):
        out["mod_root"] = str(m)
        if whichmod.judge(m).kind == PUBLIC != edition(m):    # die veröffentlichte Fassung im Ordner „mod“: Nach dem Ort allein gälte sie als Beta
            out["edition_of"] = (cfg.get("edition_of") or {}) | {key(m): PUBLIC}
    if not Path(cfg.get("game_root") or "?").is_dir() and (g := game()):
        out["game_root"] = str(g)
    if docs:
        for name, sub in (("log_dir", "logs"), ("save_root", "save games")):
            if not Path(cfg.get(name) or "?").is_dir() and (docs[0] / sub).is_dir():
                out[name] = str(docs[0] / sub)
    return out

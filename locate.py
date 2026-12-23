"""
Stellaris, die STNH-Beta und die Dokumente selbst finden (nur lesen).

  documents   Ordner „Dokumente“, auch wenn OneDrive oder der Benutzer ihn verlegt hat
  game        Stellaris in allen Steam-Bibliotheken
  mod         STNH: erst eigene Kopien (Beta), zuletzt die Workshop-Fassung
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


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


def game() -> Path | None:
    steam = _registry(r"Software\Valve\Steam", "SteamPath")
    roots = ([Path(steam)] if steam else []) + [Path(r"C:\Program Files (x86)\Steam"), Path.home() / ".steam" / "steam"]
    for lib in dict.fromkeys(l for r in roots if r.is_dir() for l in libraries(r)):
        d = lib / "steamapps" / "common" / "Stellaris"
        if is_game(d):
            return d.resolve()
    return None


def is_mod(d: Path) -> bool:
    """STNH selbst, nicht eine der vielen kleinen Zusatzmods: Texte, Skripte und viele eigene Events."""
    return (d / "localisation").is_dir() and (d / "common").is_dir() and sum(1 for _ in (d / "events").glob("STH_*.txt")) >= 20


def mod(stellaris_docs: list[Path]) -> Path | None:
    found = []
    for docs in stellaris_docs:
        folder = docs / "mod"
        dirs = [d for d in folder.glob("*") if d.is_dir()]
        for f in folder.glob("*.mod"):
            try:
                m = re.search(r'^\s*path\s*=\s*"([^"]+)"', f.read_text(encoding="utf-8-sig", errors="replace"), re.M)
            except OSError:
                continue
            if m:
                dirs.append(Path(m.group(1)) if Path(m.group(1)).is_absolute() else docs / m.group(1))
        found += [d for d in dict.fromkeys(dirs) if is_mod(d)]
    # Die Beta kommt über Git; die Workshop-Fassung ist die öffentliche und damit die falsche für Berichte
    return min(found, key=lambda d: ("workshop" in d.as_posix().lower(), not (d / ".git").is_dir(), len(d.as_posix())), default=None)


def settings(cfg: dict) -> dict[str, str]:
    """Nur die Pfade, die in cfg nicht stimmen und gefunden wurden."""
    out: dict[str, str] = {}
    docs = documents()
    if not (Path(cfg.get("mod_root") or "?") / "localisation").is_dir() and (m := mod(docs)):
        out["mod_root"] = str(m)
    if not Path(cfg.get("game_root") or "?").is_dir() and (g := game()):
        out["game_root"] = str(g)
    if docs:
        for key, sub in (("log_dir", "logs"), ("save_root", "save games")):
            if not Path(cfg.get(key) or "?").is_dir() and (docs[0] / sub).is_dir():
                out[key] = str(docs[0] / sub)
    return out

"""
Wer benutzt das Werkzeug: Spieler, Beta-Tester oder Entwickler? Unabhängig von Anfänger, Fortgeschritten und Experte.

  FOLDERS    zusätzliche Ordner der Entwickler. Das Werkzeug liest dort nur
  misfit     warum ein Ordner dafür nicht geht
  keep       merkt sich, woran der Entwicklungsstand zu erkennen ist: Pfad, Name des Ordners, Adresse und Name des Repos
  told       steht davon etwas in einem Text? signin.Account schickt ihn dann nicht ab, trouble nimmt es heraus

Der Entwicklungsstand ist nicht öffentlich. Darum ist er nie der Ordner der Mod: Daraus entstehen Analysen, Berichte und Testmods.
"""
from __future__ import annotations

import re
from pathlib import Path

import guard

PLAYER, TESTER, DEV = "player", "tester", "dev"
ROLES = {PLAYER: "Spieler", TESTER: "Beta-Tester", DEV: "Entwickler"}
WHAT = {PLAYER: "Du spielst und meldest, was dir auffällt.", TESTER: "Du prüfst die Beta, bevor sie erscheint.", DEV: "Du arbeitest an der Mod und vergleichst ihre Fassungen."}
FOLDERS = (("Entwicklungsstand (Repo oder Fork)", "dev_root", "common"), ("Ordner, aus dem ihr veröffentlicht", "release_root", "common"))
LEVEL, BEFORE = "dev_level", "role_before"          # Einstellungen: „Entwickler“ als eigene Stufe (Versuch), und welche Rolle davor galt
KEYS = tuple(k for _, k, _ in FOLDERS)
SECRET = "Im Text steht der Name oder die Adresse des Entwicklungsstands. Er ist nicht öffentlich, darum geht das nicht hinaus. Bitte nimm die Stelle heraus."
COMMON = {"stnh", "star-trek-new-horizons", "new-horizons", "newhorizons", "development", "workshop", "stellaris", "release", "github", "gitlab"}      # sagt nichts über das Repo und steht in vielen Berichten

_words: tuple[str, ...] = ()


def of(cfg: dict) -> str:
    """Wer noch nichts gewählt hat und die Beta benutzt, ist Beta-Tester."""
    return cfg["role"] if cfg.get("role") in ROLES else TESTER if cfg.get("mod_beta") else PLAYER


def folders(cfg: dict) -> dict[str, str]:
    """Eingetragene Ordner der Entwickler. Sie zählen auch, wenn jemand die Rolle gerade gewechselt hat: Geheim bleibt geheim."""
    return {k: p for k in KEYS if (p := str(cfg.get(k) or "").strip())}


def _inside(a: str, b: str) -> bool:
    a, b = Path(a).resolve(), Path(b).resolve()
    return a.is_relative_to(b) or b.is_relative_to(a)


def misfit(key: str, path: str, cfg: dict) -> str:
    """Warum dieser Ordner dort nicht geht, sonst leer. key: mod_root oder einer aus KEYS."""
    if not path.strip():
        return ""
    import modlist
    if key == "mod_root":
        if any(_inside(path, d) for d, kind in modlist.hidden(cfg) if kind == "dev"):
            return "Das ist der Entwicklungsstand. Er ist nicht öffentlich, aus ihm sollen keine Berichte entstehen. Vergleichen kannst du ihn unter „Mod-Versionen“."
        return "Bei diesem Ordner steht noch nicht fest, was er ist. Bitte wähle zuerst unter ⚙ Einstellungen, „Ordner“ seine Art." if any(_inside(path, d) for d, kind in modlist.hidden(cfg) if not kind) else ""
    if key == "dev_root" and any((m := str(cfg.get(k) or "").strip()) and _inside(path, m) for k in ("mod_root", "mod_beta", "mod_public")):
        return "Aus diesem Ordner entstehen schon deine Berichte. Der Entwicklungsstand braucht einen eigenen."
    return ""


def git_dir(folder: Path) -> Path | None:
    """Wo HEAD steht. Bei einem zweiten Arbeitsordner desselben Repos ist .git nur eine Datei mit einem Verweis. Sie kann aus einer fremden Mod stammen:
    Auf einen anderen Rechner führt der Verweis nie, schon das Nachsehen schickte Windows dort mit den eigenen Anmeldedaten hin."""
    at = folder / ".git"
    if not at.is_file():
        return at if at.is_dir() else None
    m = re.match(r"gitdir:\s*(.+)", at.read_text(encoding="utf-8", errors="replace")[:2000])
    return _local(folder / m[1].strip()) if m else None


def _local(path: Path) -> Path | None:
    return path.resolve() if guard.near(path) else None


def git_config(folder: Path) -> Path | None:
    """Einstellungen des Repos, dort liegen auch Zweige und Verlauf."""
    try:
        at = git_dir(folder)
        if at and (common := at / "commondir").is_file():
            at = _local(at / common.read_text(encoding="utf-8").strip()[:2000])
        if at is None:
            return None
    except OSError:
        return None
    return at / "config" if (at / "config").is_file() else None


def words(cfg: dict) -> tuple[str, ...]:
    """Woran der Entwicklungsstand zu erkennen ist, das Längste zuerst."""
    out = set()
    import modlist
    for path in modlist.secret(cfg):                         # jeder Entwicklungsstand, und jeder Ordner, von dem man es noch nicht weiß
        folder = Path(path)
        out |= {path, path.replace("\\", "/"), folder.name}
        try:
            text = f.read_text(encoding="utf-8", errors="replace") if (f := git_config(folder)) else ""
        except OSError:
            text = ""
        for url in re.findall(r"^\s*(?:push)?url\s*=\s*(\S+)", text, re.M | re.I):
            url = re.sub(r"(?<=//)[^/@\s]+@", "", url).removesuffix("/").removesuffix(".git")      # ohne Anmeldung davor
            if not (m := re.search(r"(?:://|@)([^/:]+)(?::\d+)?[:/](.+)$", url)):
                continue
            out |= {url, m[2], m[2].rsplit("/", 1)[-1]}
    return tuple(sorted((w for w in out if len(w) > 5 and w.lower().replace("_", "-") not in COMMON), key=len, reverse=True))


def keep(cfg: dict) -> None:
    global _words
    _words = words(cfg)


def known() -> tuple[str, ...]:
    return _words


def told(text: str) -> bool:
    low = text.lower()
    return any(re.search(rf"(?<![^\W_]){re.escape(w.lower())}(?![^\W_])", low) for w in _words)

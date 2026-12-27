"""
Grenzen an einer Stelle: Was darf ein gestartetes Programm, was darf aus fremden Dateien gelesen und was darf geöffnet werden?

  prepare       vor dem ersten Programmstart: Windows sucht Programme nicht mehr im gerade offenen Ordner
  system        voller Pfad eines Programms von Windows, nie nur der Name
  claude        Schalter für Claude Code: nur lesen, nur in den genannten Ordnern, ohne Einstellungen aus dem Mod-Ordner
  member        eine Datei aus einem Zip lesen, aber nur bis zu einer Grenze
  GIT           Schalter für git: Einstellungen aus einem fremden Verlauf starten nichts
  near, there   Pfad aus einer Falldatei oder der Antwort einer KI: Nur dieser PC und die Freigaben aus den eigenen Einstellungen, nie ein fremder Rechner
  is_text       Lässt sich die Datei gefahrlos mit ihrem Programm öffnen?

Welche Stellen des Werkzeugs etwas starten, laden oder löschen, steht mit Begründung in tests/test_guard.py. Eine neue macht den Test rot.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

READ = "Read,Grep,Glob"
NEVER = "Bash,PowerShell,Edit,Write,MultiEdit,NotebookEdit,Task,Agent,WebFetch,WebSearch"      # gilt immer, auch wenn die eigenen Einstellungen mehr erlauben
GIT = ("-c", "log.showSignature=false", "-c", "core.fsmonitor=false", "-c", "core.pager=cat")
TEXT = {".txt", ".yml", ".yaml", ".gui", ".gfx", ".asset", ".csv", ".md", ".mod", ".json", ".log", ".dds", ".png", ".tga", ".jpg"}
SMALL, LARGE = 32 << 20, 2 << 30                 # Bytes: Kopf eines Spielstands, der ganze Spielstand (sehr späte Partien haben einige Hundert MB)
_help: dict[str, str] = {}


def prepare() -> None:
    os.environ["NoDefaultCurrentDirectoryInExePath"] = "1"


def system(name: str) -> str:
    """name wie „tasklist.exe“. Außerhalb von Windows bleibt es beim Namen."""
    if sys.platform != "win32":
        return name
    base = Path(os.environ.get("SystemRoot") or r"C:\Windows") / "System32"
    return str(base / "WindowsPowerShell" / "v1.0" / name if name.lower() == "powershell.exe" else base / name)


def _told(cmd: list[str]) -> str:
    """Was diese Fassung von Claude Code kann, aus ihrer eigenen Hilfe. Kostet kein Kontingent, gefragt wird einmal."""
    key = cmd[-1]
    if key not in _help:
        try:
            _help[key] = subprocess.run([*cmd, "--help"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30, stdin=subprocess.DEVNULL,
                                        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0).stdout
        except (OSError, subprocess.SubprocessError):
            _help[key] = ""
    return _help[key]


def claude(cmd: list[str], reads: bool, told: str | None = None) -> list[str]:
    """Schalter für eine Anfrage. reads: Claude darf in den Ordnern nachsehen, sonst gar nichts."""
    told = _told(cmd) if told is None else told
    has = lambda flag: re.search(rf"(?<![\w-]){re.escape(flag)}(?![\w-])", told) is not None
    out = []
    if has("--restricted"):                                  # nur die genannten Ordner, keine Einstellungen und Startbefehle aus dem Mod-Ordner
        out.append("--restricted")
    elif has("--setting-sources"):
        out += ["--setting-sources", "user"]
    if has("--strict-mcp-config"):
        out.append("--strict-mcp-config")
    if has("--tools"):
        out += ["--tools", READ if reads else ""]
    if reads and not has("--restricted"):
        out += ["--allowedTools", READ]
    return out + ["--disallowedTools", NEVER if reads else f"{READ},{NEVER}"]


def folders(cmd: list[str], wanted: list[str]) -> list[str]:
    """Ordner für --add-dir. Läuft Claude über eine .cmd-Datei, liest cmd.exe mit: Ein & im Namen begänne dort einen neuen Befehl."""
    return [d for d in wanted if d and not (cmd[0].lower() == "cmd" and re.search(r'[&|<>^%"!]', d))]


def member(z: zipfile.ZipFile, name: str, most: int = LARGE) -> bytes:
    """KeyError wie bei ZipFile.read, wenn es sie nicht gibt oder sie zu groß ist. Das Verzeichnis nennt die Größe, mehr entpackt zipfile nicht."""
    if z.getinfo(name).file_size > most:
        raise KeyError(f"{name} ist größer als erwartet")
    return z.read(name)


_shares: set[str] = set()


def _share(path) -> str:
    """„\\\\rechner\\freigabe“ in Kleinbuchstaben, leer bei einem Pfad auf diesem PC."""
    parts = str(path).replace("/", "\\")
    if not parts.startswith("\\\\"):
        return ""
    names = [x for x in parts.split("\\") if x]
    if names[:1] == ["?"] and len(names) > 1 and re.fullmatch(r"[A-Za-z]:", names[1]):      # \\?\C:\… ist nur eine andere Schreibweise
        return ""
    names = names[2:] if [x.upper() for x in names[:2]] == ["?", "UNC"] else names
    return "\\\\" + "\\".join(names[:2]).lower()


def trust(*paths) -> None:
    """Freigaben, die man selbst eingestellt hat, zum Beispiel Spielstände auf einem eigenen Netzlaufwerk."""
    _shares.update(s for p in paths if p and (s := _share(p)))


def near(path) -> bool:
    """Darf das Werkzeug dort überhaupt nachsehen? Schon das Nachsehen meldet diesen PC bei einem fremden Rechner."""
    s = _share(path)
    return not s or s in _shares


def there(path) -> bool:
    """Wie Path.is_file, aber nur, wo near es erlaubt."""
    try:
        return near(path) and Path(path).is_file()
    except (OSError, ValueError):
        return False


def is_text(p: Path) -> bool:
    return p.suffix.lower() in TEXT

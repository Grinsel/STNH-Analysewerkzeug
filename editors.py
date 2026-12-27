"""
Womit werden die Dateien der Testmod bearbeitet? Gewählt wird unter ⚙ Einstellungen, nie durch einen Fall, eine Antwort oder etwas aus dem Netz.

  found     bekannte Editoren auf diesem PC, an ihren üblichen Plätzen
  usable    Darf dieses Programm gestartet werden? Nur eine vorhandene .exe auf diesem PC
  command   Aufruf als Liste. Text von anderen ist nie Teil davon, die Datei steht mit vollem Pfad da
  run       starten
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import guard

WINDOWS, OWN = "", "eingebaut"                   # Werte der Einstellung „editor“: Windows entscheidet, scriptedit.py, sonst der Pfad einer .exe
KNOWN = (("Notepad++", "notepad++.exe", (("ProgramFiles", "Notepad++"), ("ProgramFiles(x86)", "Notepad++"), ("LOCALAPPDATA", "Programs/Notepad++"))),
         ("Visual Studio Code", "Code.exe", (("LOCALAPPDATA", "Programs/Microsoft VS Code"), ("ProgramFiles", "Microsoft VS Code"))))


def found() -> dict[str, str]:
    """Name -> Pfad"""
    out = {}
    for name, exe, places in KNOWN:
        for variable, folder in places:
            if (base := os.environ.get(variable)) and (p := Path(base) / folder / exe).is_file():
                out.setdefault(name, str(p))
    return out


def usable(exe: str) -> bool:
    p = Path(exe)
    return bool(exe) and p.is_absolute() and p.suffix.lower() == ".exe" and guard.near(p) and guard.there(p)


def name(exe: str) -> str:
    return next((n for n, file, _ in KNOWN if Path(exe).name.lower() == file.lower()), Path(exe).stem)


def command(exe: str, file: Path, line: int = 0) -> list[str]:
    """Nur bekannte Editoren bekommen eine Zeile. Der volle Pfad beginnt nie mit einem Strich, kann also kein Schalter sein."""
    full, known = str(Path(file).absolute()), Path(exe).name.lower()
    if line > 0 and known == "notepad++.exe":
        return [exe, f"-n{int(line)}", full]
    if line > 0 and known == "code.exe":
        return [exe, "--goto", f"{full}:{int(line)}"]
    return [exe, full]


def run(exe: str, file: Path, line: int = 0) -> None:
    """OSError, wenn es nicht startet."""
    if not usable(exe):
        raise FileNotFoundError(exe)
    subprocess.Popen(command(exe, file, line), cwd=str(Path(exe).parent), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     **({"creationflags": subprocess.DETACHED_PROCESS} if sys.platform == "win32" else {}))

"""
Baut das Paket für PCs ohne Python: ein Ordner ARGUS mit dem Werkzeug, einem eigenen Python und ARGUS.bat, dazu die Prüfsumme.
Ganz oben unter den Dateien stehen _ARGUS_START.bat und eine kurze Lies-mich-Datei (FIRST), denn daneben liegen über hundert andere. Der Code bleibt trotzdem in diesem Ordner:
Er legt Fälle und Einstellungen neben sich ab, und ältere Pakete nehmen nur eine neue Version an, in der gui.py und ARGUS.bat dort liegen.

  python package.py <Zielordner> [--since <Version>] [vorhandenes Zip von python.org]

  --since: letzte veröffentlichte Version. Daneben entsteht text.md für die Seite „Releases“, mit den Änderungen seitdem aus versionen.json, auf Englisch.

  Python kommt von python.org, feste Adresse und feste Prüfsumme (PYTHON). Passt sie nicht, entsteht kein Paket.
  Das Werkzeug kommt aus dem Verlauf von Git: nur Dateien, die dort stehen, nie eigene Fälle oder Einstellungen dieses PCs.
  Zweimal derselbe Stand ergibt dieselben Dateien mit denselben Prüfsummen (paket.json im Paket).

Läuft auf GitHub und von Hand. Das Werkzeug selbst braucht diese Datei nicht. Wie eine neue Version ankommt, steht in newversion.py.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = "3.13.17"
URL = f"https://www.python.org/ftp/python/{PYTHON}/python-{PYTHON}-amd64.zip"      # Prüfsumme aus www.python.org/ftp/python/index-windows.json
SHA256 = "b26ca4b4ee51e157836049934d2b8eabd55939be296f3130254251b6df96ec2f"
TOP = "ARGUS"                                    # so heißt der Ordner im Zip
RUNTIME = f"python_{PYTHON}"                     # mit Nummer: Ein neues Python kommt daneben, denn das laufende lässt sich nicht ersetzen
LIST = "paket.json"
NOT_TOOL = ("convo/", "tests/", ".github/", ".gitignore", "package.py", "guidesite.py", "anleitung/seite/")
NOT_PYTHON = ("Doc/", "include/", "libs/", "Lib/ensurepip/", "Lib/site-packages/", "Lib/idlelib/", "Lib/venv/", "Lib/pydoc_data/", "Lib/turtledemo/", "Lib/test/", "Lib/tkinter/test/", "Scripts/", "__install__.json")
# Eine ._pth neben python.exe: Dieses Python nimmt nur seine eigenen Ordner, nichts aus Umgebung oder Registry
PATHS = "Lib\r\nDLLs\r\n"
START = (f"""@echo off
rem Startet A.R.G.U.S. mit dem mitgelieferten Python. Wer selbst Python hat, kann auch Starten.bat nehmen.
cd /d "%~dp0"
if exist "{RUNTIME}\\pythonw.exe" (start "" "{RUNTIME}\\pythonw.exe" "STNH Loc Scanner.pyw" & exit /b)
echo.
echo   Hier fehlt der Ordner {RUNTIME}.
echo   Liegt ARGUS noch in der Zip-Datei? Dann bitte zuerst alles entpacken:
echo   Rechtsklick auf die Zip-Datei, "Alle extrahieren".
echo.
pause
""").replace("\n", "\r\n")
README = """A.R.G.U.S.
==========

ENGLISH

  1. Unpack everything first: right-click the zip file, "Extract All".
  2. Double-click _ARGUS_START.bat
     You do not need Python or anything else. Windows may ask once whether
     you want to run it.

  Your cases are in the folder "faelle", their pictures and saves in
  "fallordner". Both appear with your first case. Settings are in
  "einstellungen.json". To move to another PC, copy the whole ARGUS folder.

  New version: Settings, "Maintenance", "Look for a new version".
  Your cases stay where they are.


DEUTSCH

  1. Zuerst alles entpacken: Rechtsklick auf die Zip-Datei, "Alle extrahieren".
  2. _ARGUS_START.bat doppelt anklicken
     Du brauchst kein Python und auch sonst nichts. Vielleicht fragt Windows
     einmal nach, ob du die Datei ausführen willst.

  Deine Fälle liegen im Ordner "faelle", ihre Bilder und Spielstände in
  "fallordner". Beide entstehen mit dem ersten Fall. Die Einstellungen stehen
  in "einstellungen.json". Für einen anderen PC den ganzen Ordner ARGUS kopieren.

  Neue Version: Einstellungen, "Wartung", "Nach neuer Version sehen".
  Deine Fälle bleiben, wo sie sind.
""".replace("\n", "\r\n")
# Der Unterstrich stellt sie im Explorer vor alle anderen Dateien. ARGUS.bat bleibt daneben: Verknüpfungen zeigen darauf, und ältere Pakete verlangen sie in jeder neuen Version
FIRST = {"_ARGUS_START.bat": START.encode("ascii"), "_README_LIESMICH.txt": README.encode("utf-8-sig"), "ARGUS.bat": START.encode("ascii")}


def tool(root: Path = ROOT) -> dict[str, bytes]:
    """Name -> Inhalt, wie im letzten Commit."""
    raw = subprocess.run(["git", "-c", "core.autocrlf=false", "archive", "--format=zip", "HEAD"], cwd=root, capture_output=True, check=True).stdout
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        return {n: z.read(n) for n in z.namelist() if not n.endswith("/") and not n.startswith(NOT_TOOL)}


def python(given: Path | None = None) -> dict[str, bytes]:
    if given:
        raw = given.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=60) as r:
            raw = r.read()
    if (got := hashlib.sha256(raw).hexdigest()) != SHA256:
        raise SystemExit(f"Falsche Prüfsumme für Python: {got}")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        out = {f"{RUNTIME}/{n}": z.read(n) for n in z.namelist() if not n.endswith("/") and not n.startswith(NOT_PYTHON) and "/__pycache__/" not in n}
    out[f"{RUNTIME}/python{''.join(PYTHON.split('.')[:2])}._pth"] = PATHS.encode()
    return out


def version(files: dict[str, bytes]) -> str:
    return re.search(r'^VERSION = "([\d.]+)"', files["gui.py"].decode("utf-8"), re.M)[1]


MOST = 40                                        # so viele Zeilen nennt der Text zur Veröffentlichung höchstens


def order(v: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def news(files: dict[str, bytes], since: str) -> str:
    """Text für „Releases“. Ohne eine frühere Veröffentlichung nur, was in dieser Version neu ist."""
    now = version(files)
    rows = [r for r in json.loads(files["versionen.json"]) if (order(since) < order(r["version"]) if since else r["version"] == now) and order(r["version"]) <= order(now)]
    lines = [" ".join(x.split()) for r in rows for x in r.get("en") or []]
    out = [f"**Download:** `ARGUS_{now}.zip`, unpack all of it, double-click `_ARGUS_START.bat`. No Python needed.", "", f"## What is new since {since}" if since else "## What is new in this version", "", *(f"- {x}" for x in lines[:MOST])]
    if len(lines) > MOST:
        out.append(f"- … and {len(lines) - MOST} more, see “What is new?” in the tool.")
    return "\n".join(out) + "\n"


def pack(files: dict[str, bytes], target: Path) -> Path:
    """Zip mit paket.json, daneben die Prüfsumme."""
    v = version(files)
    inside = {n: hashlib.sha256(b).hexdigest() for n, b in sorted(files.items())}
    files = files | {LIST: json.dumps({"version": v, "python": PYTHON, "files": inside}, indent=0).encode()}
    target.mkdir(parents=True, exist_ok=True)
    out = target / f"ARGUS_{v}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in sorted(files):
            z.writestr(zipfile.ZipInfo(f"{TOP}/{n}", (2026, 1, 1, 0, 0, 0)), files[n], zipfile.ZIP_DEFLATED, 9)
    out.with_name(out.name + ".sha256").write_text(f"{hashlib.sha256(out.read_bytes()).hexdigest()}  {out.name}\n", encoding="utf-8")
    return out


def main(args: list[str]) -> None:
    since = ""
    if "--since" in args:
        i = args.index("--since")
        since, args = args[i + 1].removeprefix("v"), args[:i] + args[i + 2:]
        if since and not re.fullmatch(r"\d+\.\d+\.\d+", since):
            raise SystemExit(f"Keine Version: {since}")
    files = tool()
    out = pack(files | python(Path(args[1]) if len(args) > 1 else None) | FIRST, Path(args[0]))
    (out.parent / "text.md").write_text(news(files, since) + f"\nSHA-256: `{hashlib.sha256(out.read_bytes()).hexdigest()}`\n", encoding="utf-8")
    print(out, f"{out.stat().st_size / 1_048_576:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1:])

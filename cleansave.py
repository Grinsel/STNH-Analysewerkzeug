"""
Spielstände ohne Spielernamen, für das Berichte-Repo (attach.py) und für das Paket (report.py). Dieselben Regeln wie tools/files.js im Berichte-Repo.

  several mehrere Dateien für die Zwischenablage: Spielstände als bereinigte Kopie und Bilder mit neutralem Namen in einem neuen eigenen Ordner, alles andere bleibt, wie es ist
  neutral picture_1.png und so weiter: Im Namen eines Bildes kann etwas Privates stehen
  renamed dieselben Namen auch im Text
  copy    bereinigte Kopie, wieder eine .sav. Das Original wird nur gelesen
  bare    steckt in einer .zip ein Spielstand mit Namen? Hineingesehen wird nur, geändert nichts
  text    der entpackte Spielstand ohne Namen, für Claude (casefiles.unpack)
  Unknown nicht genau so aufgebaut wie erwartet: dann gibt es keine Kopie, und das Original geht auch nicht mit
"""
from __future__ import annotations

import re
import shutil
import time
import zipfile
from pathlib import Path

import guard

HEAD, PIECE = 4_000_000, 1 << 20                 # die Namen stehen ganz vorn im Spielstand, sonst ist es keiner, den wir kennen
PAGE = "https://spock55000.github.io/stnh-reports/files.html"      # nimmt Namen aus Spielständen und Logs, im Browser
PLAYERS = re.compile(rb"(?:^|\n)player=\s*\{")
NAME = re.compile(rb'(\sname=)"((?:[^"\\]|\\.)*)"', re.S)
PICTURES = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")
NOBODY = re.compile(r"Player \d+")


class Unknown(ValueError):
    """Nicht genau so aufgebaut wie erwartet: lieber keine Kopie als eine mit Namen darin."""


def neutral(files) -> dict[Path, str]:
    """Jedes Bild -> der Name, unter dem es hinausgeht. Gezählt wird in dieser Reihenfolge."""
    pictures = [p for p in dict.fromkeys(files) if p.suffix.lower() in PICTURES]
    return {p: f"picture_{n}{p.suffix.lower()}" for n, p in enumerate(pictures, 1)}


def renamed(text: str, names: dict[Path, str]) -> str:
    """Nennt der Text ein Bild, steht dort danach der neue Name. Alle in einem Zug, sonst träfe es einen eben eingesetzten."""
    new = {p.name.lower(): n for p, n in reversed(names.items())}      # heißen zwei gleich, gilt das erste
    if not new or not text:
        return text
    one = "|".join(re.escape(x) for x in sorted(new, key=len, reverse=True))
    return re.sub(rf"(?<![\w.\-])(?:{one})(?![\w\-]|\.\w)", lambda m: new[m[0].lower()], text, flags=re.I)


def _list(text: bytes) -> tuple[int, int] | None:
    """Wo die Liste der Spieler steht. Es zählt nur die erste Stelle: Ein eigens gebauter Spielstand mit tausend Anfängen hielte sonst auf."""
    m = PLAYERS.search(text)
    end = text.find(b"\n}", m.end()) if m else -1
    return (m.start(), end + 2) if end >= 0 else None


def rename(text: bytes) -> tuple[list[str], bytes] | None:
    """(Namen, neuer Text). None, wenn die Liste der Spieler noch nicht vollständig da ist."""
    at = _list(text)
    if at is None:
        return None
    a, b = at
    names: list[str] = []

    def one(x) -> bytes:
        names.append(x[2].decode("utf-8", "replace"))
        return x[1] + f'"Player {len(names)}"'.encode()
    block = NAME.sub(one, text[a:b])
    if not names or len(names) != len(re.findall(rb"\scountry=", text[a:b])):
        raise Unknown("Die Liste der Spieler sieht anders aus als erwartet.")
    return names, text[:a] + block + text[b:]


def copy(src: Path, target: Path) -> list[str]:
    """Ergebnis: die Namen, die ersetzt wurden. target entsteht erst, wenn alles geklappt hat."""
    new = target.with_name(target.name + ".neu")
    try:
        with zipfile.ZipFile(src) as z:
            if sorted(i.filename for i in z.infolist()) != ["gamestate", "meta"] or any(i.flag_bits & 1 or i.file_size > guard.LARGE for i in z.infolist()):
                raise Unknown("In der Datei steckt etwas Unbekanntes.")
            with zipfile.ZipFile(new, "w", zipfile.ZIP_DEFLATED) as out:
                with z.open("gamestate") as a, out.open("gamestate", "w", force_zip64=False) as b:
                    head, got = b"", None
                    while got is None:
                        piece = a.read(PIECE)
                        head += piece
                        got = rename(head)
                        if got is None and (not piece or len(head) > HEAD):
                            raise Unknown("Die Liste der Spieler fehlt am Anfang.")
                    b.write(got[1])
                    shutil.copyfileobj(a, b, PIECE)
                out.writestr("meta", guard.member(z, "meta", guard.SMALL))
        new.replace(target)
        return got[0]
    except (OSError, zipfile.BadZipFile, zipfile.LargeZipFile, KeyError, RuntimeError, NotImplementedError, EOFError) as exc:
        raise Unknown(str(exc)) from None
    finally:
        new.unlink(missing_ok=True)


def several(files: list[Path], base: Path) -> tuple[list[Path], list[Path]]:
    """(was hinausdarf, in derselben Reihenfolge, und die Spielstände, die nicht mitgehen). Die Kopie eines Spielstands heißt wie ihre Vorlage, ein Bild neutral."""
    names = neutral(files)
    if not names and not any(p.suffix.lower() == ".sav" for p in files):
        return list(files), []
    name = f"{time.strftime('%Y-%m-%d_%H%M%S')}_nachtrag"
    folder, n = base / name, 1
    while folder.exists():                                   # nie in einen alten Ordner
        n += 1
        folder = base / f"{name}_{n}"
    folder.mkdir(parents=True)
    good, left = [], []
    for i, p in enumerate(files):
        if p in names:
            shutil.copy2(p, folder / names[p])
            good.append(folder / names[p])
            continue
        if p.suffix.lower() != ".sav":
            good.append(p)
            continue
        target = folder / p.name
        if target.exists():                                  # zwei Spielstände mit demselben Namen
            target = folder / str(i) / p.name
            target.parent.mkdir()
        try:
            copy(p, target)
            good.append(target)
        except Unknown:
            left.append(p)
    return good, left


def _head(fh) -> bytes:
    """Der Anfang, in dem die Liste der Spieler steht."""
    head = b""
    while len(head) <= HEAD and (piece := fh.read(PIECE)):
        head += piece
        if _list(head):
            break
    return head


def text(src, out) -> None:
    """Entpackten Spielstand weitergeben, mit „Player 1“ statt der Namen. Gibt es gar keine Liste, bleibt alles, wie es ist. Unknown, wenn sie anders aussieht als erwartet."""
    head = _head(src)
    got = rename(head)
    if got is None and re.search(rb"(?:^|\n)player=", head):
        raise Unknown("Die Liste der Spieler sieht anders aus als erwartet.")
    out.write(got[1] if got else head)
    shutil.copyfileobj(src, out, PIECE)


def bare(p: Path) -> bool:
    """Darf diese Datei hinaus? Nein, wenn ein Spielstand darin steckt, dessen Spieler noch ihre Namen haben, oder wenn sich das nicht sagen lässt."""
    try:
        with zipfile.ZipFile(p) as z:
            for i in z.infolist():
                low = i.filename.lower()
                if low.endswith((".sav", ".zip")):
                    with z.open(i) as f, zipfile.ZipFile(f) as inner:
                        if low.endswith(".zip") or not _nobody(inner):
                            return False
                elif low.rpartition("/")[2] == "gamestate" and not _nobody(z, i.filename):
                    return False
        return True
    except (OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError):
        return False


def _nobody(z: zipfile.ZipFile, name: str = "gamestate") -> bool:
    if name not in z.namelist():
        return False
    with z.open(name) as f:
        head = _head(f)
    try:
        got = rename(head)
    except Unknown:
        return False
    return got is not None and all(NOBODY.fullmatch(n) for n in got[0])

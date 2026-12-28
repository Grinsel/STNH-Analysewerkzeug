"""
Fallordner: Kopien der Bilder und Spielstände eines Falls, damit die KI sie lesen kann.

  fallordner/<Fall-ID>/           Bilder und Spielstände, kopiert, sobald sie zum Fall kommen
  fallordner/<Fall-ID>/inhalt.json   Name der Kopie -> Pfad der Vorlage

Derselbe Spielstand hängt oft an vielen Fällen. Gleiche Inhalte belegen den Platz nur einmal: Die Ordner teilen sich eine Datei (harter Link).
Jeder Fall behält seinen Eintrag, und der Inhalt verschwindet erst mit dem letzten. Mit der Vorlage wird nie geteilt, das Spiel überschreibt sie.

Ein Spielstand (.sav) ist ein gepacktes Archiv. unpack legt für die Dauer einer KI-Anfrage den gamestate daneben
(rund 150 MB), tidy räumt ihn wieder weg. Vorlagen werden nie verändert, in den Bugreport kommt aus diesem Ordner nichts.
"""
from __future__ import annotations

import filecmp
import json
import os
import shutil
import zipfile
from pathlib import Path

import cleansave
import guard

UNPACKED = "_gamestate.txt"
LIST = "inhalt.json"
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}


def same(a: Path, b: Path) -> bool:
    """Gleicher Inhalt? Entscheidend sind die Bytes, nicht Name oder Datum."""
    try:
        if not (guard.near(a) and guard.near(b)):
            return False
        return a.stat().st_size == b.stat().st_size and (os.path.samefile(a, b) or filecmp.cmp(a, b, shallow=False))
    except OSError:
        return False


def _share(keep: Path, target: Path) -> bool:
    """target zeigt danach auf dieselbe Datei wie keep. Klappt das nicht, bleibt alles, wie es ist."""
    new = target.with_name(target.name + ".neu")
    try:
        new.unlink(missing_ok=True)
        os.link(keep, new)
        new.replace(target)                                  # ersetzt nur den Eintrag in diesem Ordner
        return True
    except OSError:                                          # z. B. ein Laufwerk ohne harte Links
        new.unlink(missing_ok=True)
        return False


class CaseFiles:
    def __init__(self, base: Path):
        self.base = Path(base)

    def dir(self, case_id: str) -> Path:
        if not case_id or Path(case_id).name != case_id or case_id in (".", ".."):
            raise ValueError(f"keine Fall-ID: {case_id!r}")
        return self.base / case_id

    def _read(self, d: Path) -> dict[str, str]:
        try:
            got = json.loads((d / LIST).read_text(encoding="utf-8"))
            return {k: v for k, v in got.items() if Path(k).name == k}
        except (OSError, ValueError, AttributeError):
            return {}

    def copies(self, case_id: str) -> dict[str, Path]:
        """Vorlage -> Kopie, nur vorhandene Kopien."""
        d = self.dir(case_id)
        return {src: d / name for name, src in self._read(d).items() if (d / name).is_file()}

    def sync(self, case_id: str, wanted: list[Path], again: list[Path] = ()) -> list[str]:
        """Ordner auf den Stand des Falls bringen: Fehlendes kopieren, Kopien entfernter Anhänge löschen.
        Vorhandene Kopien bleiben (das Spiel überschreibt Autosaves), außer die Vorlage steht in again.
        Ergebnis: Namen, die sich nicht kopieren ließen."""
        d, want = self.dir(case_id), {str(p): Path(p) for p in wanted}
        if not want and not d.is_dir():
            return []
        have, failed = self._read(d), []
        for name, src in list(have.items()):
            if src not in want and str(d / name) not in want:
                (d / name).unlink(missing_ok=True)
                del have[name]
        by_src = {src: name for name, src in have.items()}
        for src, p in want.items():
            name = by_src.get(src, "")
            if name and (d / name).is_file() and src not in map(str, again):
                continue
            if not guard.there(p) or p.parent == d:            # die Vorlage gibt es nicht mehr, der Fall nutzt die Kopie
                continue
            if not name:
                name, n = p.name, 1
                while name.lower() in {x.lower() for x in (*have, LIST)}:       # gleicher Name aus einem anderen Ordner
                    n += 1
                    name = f"{p.stem}_{n}{p.suffix}"
            try:
                d.mkdir(parents=True, exist_ok=True)
                self._copy(p, d / name)
                have[name] = src
            except OSError:
                failed.append(p.name)
        if have:
            (d / LIST).write_text(json.dumps(have, ensure_ascii=False, indent=1), encoding="utf-8")
        elif d.is_dir():
            (d / LIST).unlink(missing_ok=True)
            if not any(d.iterdir()):
                d.rmdir()
        return failed

    def _copy(self, src: Path, target: Path) -> None:
        """Erst daneben, dann an die Stelle: Eine geteilte Datei darf nie überschrieben werden, sonst änderte sich auch der andere Fall."""
        new = target.with_name(target.name + ".kopie")
        try:
            shutil.copy2(src, new)
            twin = next((t for t in self.saves() if t != target and same(t, new)), None) if target.suffix.lower() == ".sav" else None
            if not twin or not _share(twin, target):
                new.replace(target)
        finally:
            new.unlink(missing_ok=True)

    def saves(self) -> list[Path]:
        """Kopien der Spielstände aller Fälle."""
        return sorted(self.base.glob("*/*.sav"))

    def cases_with(self, save: Path) -> list[str]:
        """Fälle, in denen derselbe Spielstand steckt, älteste zuerst."""
        return list(dict.fromkeys(p.parent.name for p in self.saves() if same(p, save)))

    def doubles(self) -> list[tuple[Path, Path]]:
        """(bleibt, Kopie mit gleichem Inhalt), nur was wirklich noch doppelt Platz belegt."""
        out, kept = [], {}
        for p in self.saves():
            try:
                st = p.stat()
            except OSError:
                continue
            group = kept.setdefault(st.st_size, [])
            if any(os.path.samefile(p, k) for k in group):
                continue
            if twin := next((k for k in group if same(k, p)), None):
                out.append((twin, p))
            else:
                group.append(p)
        return out

    def merge(self) -> tuple[int, int]:
        """Doppelte zusammenlegen. Ergebnis: (Anzahl, frei gewordene Bytes)."""
        n = free = 0
        for keep, p in self.doubles():
            size = p.stat().st_size
            if same(keep, p) and _share(keep, p):
                n, free = n + 1, free + size
        return n, free

    def has_saves(self, case_id: str) -> bool:
        return any(p.suffix.lower() == ".sav" for p in self.copies(case_id).values())

    def unpack(self, case_id: str) -> list[Path]:
        """gamestate jedes Spielstands entpackt danebenlegen. Unlesbare Spielstände werden übergangen."""
        out = []
        for p in self.copies(case_id).values():
            if p.suffix.lower() != ".sav":
                continue
            to = p.with_name(p.stem + UNPACKED)
            try:
                with zipfile.ZipFile(p) as z:
                    if z.getinfo("gamestate").file_size > guard.LARGE:
                        continue
                    with z.open("gamestate") as src, to.open("wb") as dst:
                        cleansave.text(src, dst)             # auch zu Claude ohne die Namen der Spieler
                out.append(to)
            except (OSError, KeyError, zipfile.BadZipFile, cleansave.Unknown):
                to.unlink(missing_ok=True)
        return out

    def tidy(self) -> None:
        """Entpacktes löschen, auch Reste nach einem Absturz."""
        for p in self.base.glob("*/*" + UNPACKED):
            try:
                p.unlink()
            except OSError:
                pass

    def note(self, case_id: str) -> str:
        """Hinweis für die KI, was im Ordner liegt."""
        files = sorted(p.name for p in self.copies(case_id).values())
        if not files:
            return ""
        d = self.dir(case_id)
        text = f"\n\n## FALLORDNER\nDiesen Ordner darfst du zusätzlich lesen: {d}\nInhalt: " + ", ".join(files)
        if pics := [n for n in files if Path(n).suffix.lower() in PICTURES]:
            text += (f"\nBilder des Testers: {', '.join(pics)}. Sieh dir alle mit dem Read-Werkzeug an, die du noch nicht kennst, bevor du "
                     "antwortest (Debug-Tooltips zeigen oft Event-ID und Scopes).")
        if states := sorted(p.name for p in d.glob("*" + UNPACKED)):
            text += (f"\nEntpackte Spielstände: {', '.join(states)}. Diese Dateien sind sehr groß (oft über 100 MB): mit Grep gezielt "
                     "suchen, mit Read nur Ausschnitte (offset und limit) lesen. Die .sav-Dateien selbst sind gepackt und nicht lesbar.")
        return text

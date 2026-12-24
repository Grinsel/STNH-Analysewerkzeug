"""
Fallordner: Kopien der Bilder und Spielstände eines Falls, damit die KI sie lesen kann.

  fallordner/<Fall-ID>/           Bilder und Spielstände, kopiert, sobald sie zum Fall kommen
  fallordner/<Fall-ID>/inhalt.json   Name der Kopie -> Pfad der Vorlage

Ein Spielstand (.sav) ist ein gepacktes Archiv. unpack legt für die Dauer einer KI-Anfrage den gamestate daneben
(rund 150 MB), tidy räumt ihn wieder weg. Vorlagen werden nie verändert, in den Bugreport kommt aus diesem Ordner nichts.
"""
from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

UNPACKED = "_gamestate.txt"
LIST = "inhalt.json"
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}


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
            if not p.is_file() or p.parent == d:            # die Vorlage gibt es nicht mehr, der Fall nutzt die Kopie
                continue
            if not name:
                name, n = p.name, 1
                while name.lower() in {x.lower() for x in (*have, LIST)}:       # gleicher Name aus einem anderen Ordner
                    n += 1
                    name = f"{p.stem}_{n}{p.suffix}"
            try:
                d.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, d / name)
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
                with zipfile.ZipFile(p) as z, z.open("gamestate") as src, to.open("wb") as dst:
                    shutil.copyfileobj(src, dst, 1 << 20)
                out.append(to)
            except (OSError, KeyError, zipfile.BadZipFile):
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

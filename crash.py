"""
Absturzbericht für das Werkzeug selbst. Es wird nichts versendet, alles bleibt im Ordner debug.

  debug/lauf_<Nummer>.txt   gibt es nur, solange das Werkzeug läuft. Bleibt sie liegen, wurde es nicht normal beendet.
                            Steht im Ereignisprotokoll von Windows ein Bluescreen, kommt das dazu (bluescreen.py).
                            Bei einem harten Absturz schreibt Python noch hinein, wo es gerade war.
  debug/absturz.log         gesammelte harte Abstürze
  debug/haenger.log         das Fenster hat länger als HANG Sekunden nicht reagiert, und an welcher Stelle
  debug/fehler.log          Programmfehler (schreibt journal.py)

build macht daraus einen Text zum Weitergeben, ohne Benutzernamen in den Pfaden.
"""
from __future__ import annotations

import faulthandler
import os
import platform
import re
import sys
import tempfile
import threading
import time
from pathlib import Path

import bluescreen
import brand
import cases as cs
import whycrash

HANG = 15.0
ENTRY = re.compile(r"(?m)^(?==== \d{4}-)")
now = lambda: time.strftime("%Y-%m-%d %H:%M:%S")


def _append(f: Path, text: str) -> None:
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        with f.open("a", encoding="utf-8") as fh:
            fh.write(text.rstrip() + "\n\n")
    except OSError:
        pass                                            # ein Bericht darf das Werkzeug nie stören


def _running(f: Path) -> bool:
    """Gehört die Datei zu einem Werkzeug, das noch läuft? Dann ist sie gesperrt."""
    try:
        if sys.platform == "win32":
            f.rename(f.with_suffix(".alt"))             # geht nicht, solange ein Programm sie offen hat
            f.with_suffix(".alt").rename(f)
        else:
            import fcntl
            with f.open() as fh:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False
    except OSError:
        return True


class Run:
    """Ein Lauf des Werkzeugs: merkt sich, ob es normal endet, und ob das Fenster noch reagiert."""

    def __init__(self, debug: Path, version: str, on_hang=None, hang: float = HANG):
        self.debug, self.version, self.on_hang, self.hang = Path(debug), version, on_hang, hang
        self.mark = self.debug / f"lauf_{os.getpid()}.txt"
        self._file = None
        self._beat = 0.0                                # 0 = noch kein Lebenszeichen, die Überwachung wartet
        self._end = threading.Event()
        self._main = threading.get_ident()

    def leftovers(self) -> int:
        """Reste früherer Läufe einsammeln. Ergebnis: so oft wurde das Werkzeug nicht normal beendet."""
        n = 0
        for f in sorted(self.debug.glob("lauf_*.txt")):
            if _running(f):
                continue
            try:
                text, began = f.read_text(encoding="utf-8", errors="replace").strip(), f.stat().st_mtime
                f.unlink()
            except OSError:
                continue
            _append(self.debug / "absturz.log", f"=== {now()}  bemerkt: nicht normal beendet\n{text}\n"
                    + ("" if "File \"" in text else f"({why})" if (why := bluescreen.since(began)) else
                       "(keine Fehlerstelle: von außen beendet, z. B. Task-Manager, Abmelden, Stromausfall)"))
            n += 1
        return n

    def start(self) -> None:
        try:
            self.debug.mkdir(parents=True, exist_ok=True)
            self._file = self.mark.open("w", encoding="utf-8")
            self._file.write(f"Version {self.version}, gestartet {now()}\n")
            self._file.flush()
            if sys.platform != "win32":
                import fcntl
                fcntl.flock(self._file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            faulthandler.enable(self._file, all_threads=True)
        except (OSError, ValueError):
            pass
        threading.Thread(target=self._watch, daemon=True).start()

    def beat(self) -> None:
        """Lebenszeichen des Fensters, mehrmals je Sekunde."""
        self._beat = time.monotonic()

    def stop(self) -> None:
        """Normales Ende."""
        self._end.set()
        if self._file:
            faulthandler.disable()
            self._file.close()
            self._file = None
            try:
                self.mark.unlink()
            except OSError:
                pass

    def _watch(self) -> None:
        step, since, last = min(1.0, self.hang / 4), 0.0, time.monotonic()
        while not self._end.wait(step):
            t = time.monotonic()
            if t - last > step + 3:                     # der ganze PC hat geschlafen, nicht das Werkzeug
                self._beat = self._beat and t
            last = t
            if not self._beat:
                continue
            if not since and t - self._beat > self.hang:
                since = self._beat
                _append(self.debug / "haenger.log", f"=== {now()}  Version {self.version}: Fenster reagiert seit {t - since:.0f} s nicht\n"
                        + self._stacks())
            elif since and self._beat > since:
                secs, since = self._beat - since, 0.0
                _append(self.debug / "haenger.log", f"    {now()}  reagiert wieder, nach {secs:.0f} s")
                if self.on_hang:
                    self.on_hang(secs)

    def _stacks(self) -> str:
        """Wo stehen gerade alle Threads?"""
        try:
            with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as fh:
                faulthandler.dump_traceback(fh, all_threads=True)
                fh.seek(0)
                return f"Fenster = Thread 0x{self._main:x}\n" + fh.read()
        except (OSError, ValueError):
            return "(Stelle nicht lesbar)"


LOGS = (("Harte Abstürze", "absturz.log"), ("Hänger", "haenger.log"), ("Programmfehler", "fehler.log"))
SECTION = "\n##### "


def old_logs(app_dir: Path) -> list[Path]:
    """Protokolldateien, die sich löschen lassen."""
    return [f for _, name in LOGS if (f := Path(app_dir) / "debug" / name).is_file()]


def refresh(shown: str, new: str) -> str:
    """Neuer Bericht, aber mit dem, was der Tester oben schon dazugeschrieben hat."""
    head, sep, _ = shown.partition(SECTION)
    return head + SECTION + new.partition(SECTION)[2] if sep else new


def last_entries(f: Path, count: int = 3, limit: int = 6000) -> str:
    """Die letzten Einträge einer Protokolldatei, neueste zuletzt. Lange Einträge behalten Anfang und Ende."""
    try:
        parts = [p.strip() for p in ENTRY.split(f.read_text(encoding="utf-8", errors="replace")) if p.strip()]
    except OSError:
        return ""
    cut = lambda s: s if len(s) <= limit else s[:limit // 3] + "\n… (gekürzt) …\n" + s[-2 * limit // 3:]
    return "\n\n".join(cut(p) for p in parts[-count:])


def clean(text: str, app_dir: Path) -> str:
    """Werkzeugordner und Benutzernamen aus den Pfaden nehmen."""
    for d in {str(app_dir), str(app_dir).replace("\\", "/"), str(app_dir).replace("\\", "\\\\")}:
        text = re.sub(re.escape(d), lambda m: "<Werkzeug>", text, flags=re.I)
    return cs.private(text)


def build(app_dir: Path, version: str, system: str, tk_version: str, history: str = "") -> str:
    debug = Path(app_dir) / "debug"
    out = [f"{brand.NAME} {version} – Absturzbericht vom {now()}",
           f"System: {system or 'unbekannt'} · Python {platform.python_version()} ({platform.architecture()[0]}) · Tk {tk_version}"]
    if why := whycrash.line([(title, last_entries(debug / name, 1)) for title, name in LOGS]):
        out.append("\n" + why)
    for title, name in LOGS:
        out.append(f"{SECTION}{title} (die letzten, neueste unten)\n{last_entries(debug / name) or 'keine'}")
    if history.strip():
        out.append(SECTION + "Verlauf dieses Laufs\n" + "\n".join(history.strip().splitlines()[-40:]))
    return clean("\n".join(out), Path(app_dir)) + "\n"

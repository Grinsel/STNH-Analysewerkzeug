"""
Absturzbericht für das Werkzeug selbst. Es wird nichts versendet, alles bleibt im Ordner debug.

  debug/lauf_<Nummer>.txt   gibt es nur, solange das Werkzeug läuft. Bleibt sie liegen, wurde es nicht normal beendet.
                            Steht im Ereignisprotokoll von Windows ein Bluescreen, kommt das dazu (bluescreen.py).
                            Bei einem harten Absturz schreibt Python noch hinein, wo es gerade war.
  debug/absturz.log         gesammelte harte Abstürze
  debug/haenger.log         das Fenster hat länger als HANG Sekunden nicht reagiert, an welcher Stelle, und was Windows über das Fenster weiß (winstate.py).
                            Ist nur ein Menü, eine Dateiauswahl oder eine Rückfrage offen oder wird das Fenster festgehalten, steht das im laufenden Protokoll und nicht hier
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
import winstate

HANG = 15.0
AGAIN = (60.0, 300.0, 600.0, 900.0, 1200.0)      # Sekunden, nach denen ein Hänger noch einmal festgehalten wird, danach nicht mehr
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
        self._main, self._thread = threading.get_ident(), threading.get_native_id()
        self.note = lambda kind, text: None             # laufendes Protokoll (activity.py)
        self.asking = lambda: None                      # offenes Fenster von Windows (activity.asking)
        self.recent = lambda: ""                        # die letzte Bedienung, ohne Titel und Texte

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
        told, due = False, 0                            # steht schon etwas in haenger.log? Der wievielte Blick ist dran?
        marks = (self.hang, *(x for x in AGAIN if x > self.hang))
        while not self._end.wait(step):
            t = time.monotonic()
            if t - last > step + 3:                     # der ganze PC hat geschlafen, nicht das Werkzeug
                self._beat = self._beat and t
            last = t
            if not self._beat:
                continue
            if since and self._beat > since:
                secs, since = self._beat - since, 0.0
                self.note("Fenster", f"reagiert wieder, nach {secs:.0f} s")
                if told:
                    _append(self.debug / "haenger.log", f"    {now()}  reagiert wieder, nach {secs:.0f} s")
                    if self.on_hang:
                        self.on_hang(secs)
                told, due = False, 0
            elif due < len(marks) and t - self._beat > marks[due]:
                first, due, since = due == 0, due + 1, self._beat
                told = self._hold(t - since, first, told)

    def _hold(self, secs: float, first: bool, told: bool) -> bool:
        """Einen Blick festhalten. Ergebnis: Ist es ein Hänger, der im Bericht stehen soll?"""
        state = winstate.look(self._thread)
        if state and state.held and not told:           # Windows wartet auf den Menschen
            self.note("Fenster", f"wartet seit {secs:.0f} s: {state.held}. Kein Fehler")
            return False
        ask = self.asking()
        if ask and not told and (state is None or state.windows > ask[1]):      # sie ist zu sehen und wartet auf eine Antwort
            self.note("Fenster", f"wartet seit {secs:.0f} s: {ask[0]} ist offen. Kein Fehler")
            return False
        slow = f"{ask[0]} ist nach {secs:.0f} s noch nicht zu sehen. Sie kommt von Windows, oft antwortet ein Laufwerk oder ein Ordner im Netz nicht." if ask else ""
        self.note("Fenster", f"reagiert seit {secs:.0f} s nicht. {state.text() if state else ''}")
        head = f"=== {now()}  Version {self.version}: Fenster reagiert seit {secs:.0f} s nicht" if first or not told else f"    {now()}  immer noch, seit {secs:.0f} s"
        recent = self.recent() if not told else ""
        _append(self.debug / "haenger.log", "\n".join(x for x in (head, slow, state.text() if state else "", self._stacks(not told), f"Letzte Bedienung:\n{recent}" if recent else "") if x))
        return True

    def _stacks(self, every: bool = True) -> str:
        """Wo stehen gerade alle Threads, oder nur der des Fensters?"""
        try:
            with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as fh:
                faulthandler.dump_traceback(fh, all_threads=True)
                fh.seek(0)
                text = fh.read()
                if not every:
                    text = next((x for x in re.split(r"\n\s*\n", text) if re.search(rf"0x0*{self._main:x}\b", x.split("\n")[0])), text)
                return f"Fenster = Thread 0x{self._main:x}\n" + text.rstrip()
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


def since(f: Path, began: str) -> list[tuple[str, str]]:
    """(Zeit, Eintrag) für alles ab began („2026-12-30 13:22:09“), älteste zuerst."""
    try:
        parts = [p.strip() for p in ENTRY.split(f.read_text(encoding="utf-8", errors="replace")) if p.strip()]
    except OSError:
        return []
    out = [(m[1], p) for p in parts if (m := re.match(r"=*\s*(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", p))]
    return [(when, p) for when, p in out if when >= began]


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

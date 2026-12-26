"""
Absturzberichte von Stellaris: finden, bereinigen und als eine .zip packen. Abstürze des Werkzeugs selbst stehen in crash.py.

Neben dem Ordner logs liegt crashes, darin je Absturz ein Ordner stellaris_JJJJMMTT_HHMMSS. Er wird nur gelesen, nie verändert.
Ältere Spielversionen legen die Dateien darin noch in einen Unterordner logs.

minidump.dmp bleibt immer draußen: Die Datei ist ein Abbild des Arbeitsspeichers, darin stehen Namen, und bereinigen lässt sie sich nicht.
Eingepackt wird nur, was als Text bekannt ist (TEXTS). Alles andere wird genannt, nicht eingepackt.

  listed   die Abstürze, der neueste zuerst
  pack     bereinigt und packt einen davon
  attach   hängt ihn an einen Fall, im Hintergrund. Ungefragt geschieht das nie
  Window   Auswahl für den Bugreport
"""
from __future__ import annotations

import os
import re
import threading
import time
import tkinter as tk
import zipfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from tkinter import ttk

import caseflow
import cases as cs
import places
from lang import num, tr

NAME = re.compile(r"stellaris_(\d{8})_(\d{6})", re.I)
ZIP = re.compile(NAME.pattern + r"\.zip", re.I)
TEXTS = (".txt", ".yml", ".log")
DUMPS = (".dmp", ".mdmp")
FIRST = ("exception.txt", "meta.yml", "settings.txt", "system.log")     # klein und wichtig, kommen zuerst in die .zip
BIGGEST = 64 << 20                                                      # Logs darüber werden gar nicht erst gelesen
OLD = 24 * 3600
PLAYER = re.compile(r'^(\s*name\s*=\s*)"([^"\r\n]*)"', re.M)            # settings.txt
AUDIO = re.compile(r"^[^\n]*\baudio device\b[^\n]*\n?", re.M | re.I)    # „Kopfhörer von Max“: Diese Namen vergibt man in Windows selbst


@dataclass(frozen=True)
class Crash:
    folder: Path
    at: float

    @property
    def when(self) -> str:
        return time.strftime("%d.%m.%Y, %H:%M", time.localtime(self.at))


def when(name: str) -> float:
    """Zeitpunkt aus dem Namen des Ordners oder der .zip, 0 = kein Absturzbericht."""
    m = NAME.match(name)
    try:
        return time.mktime(time.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")) if m else 0.0
    except (ValueError, OverflowError):
        return 0.0


def contents(folder: Path) -> list[Path]:
    """Alle Dateien eines Absturzordners, auch aus Unterordnern. Verknüpfungen zählen nicht, sie könnten überallhin zeigen."""
    out = []
    for d, dirs, names in os.walk(folder):
        dirs[:] = [x for x in dirs if not (Path(d) / x).is_symlink()]
        out += [p for n in names if not (p := Path(d) / n).is_symlink()]
    return sorted(out)


def listed(log_dir: Path) -> list[Crash]:
    """Abstürze, der neueste zuerst. Ordner, in denen nichts Brauchbares liegt, fehlen."""
    try:
        folders = [d for d in (Path(log_dir).parent / "crashes").iterdir() if NAME.fullmatch(d.name) and d.is_dir()]
    except OSError:
        return []
    found = [Crash(d, at) for d in folders if (at := when(d.name)) and any(p.suffix.lower() in TEXTS for p in contents(d))]
    return sorted(found, key=lambda c: c.at, reverse=True)


def attached(files) -> list[Path]:
    """Absturzberichte unter den Anhängen eines Falls."""
    return [p for p in map(Path, files) if ZIP.fullmatch(p.name)]


def doubts(at: float, saves=(), now: float | None = None) -> list[str]:
    """Gründe, warum der Bericht zu einem anderen Absturz gehören könnte. saves: Zeiten der angehängten Spielstände."""
    now = time.time() if now is None else now
    return ((["Dieser Absturz ist älter als der angehängte Spielstand."] if any(at < s for s in saves) else [])
            + (["Dieser Absturz ist älter als ein Tag."] if now - at > OLD else []))


def cleaned(name: str, raw: bytes, player: str = "") -> bytes:
    """Inhalt ohne Benutzernamen, Spielernamen und Audiogeräte."""
    text, encode = cs.decoded(raw)
    text = cs.private(text)
    if name.lower() == "settings.txt":
        text = PLAYER.sub(r'\1"<player>"', text)
    if name.lower() == "system.log":
        text = AUDIO.sub("", text)
    if len(player) > 3:                                     # kürzere sind zu oft ein gewöhnliches Wort
        text = re.sub(r"(?<!\w)" + re.escape(player) + r"(?!\w)", "<player>", text)
    return encode(text)


def player_of(folder: Path) -> str:
    """Spielername aus settings.txt. Er kann auch in den Logs stehen."""
    for p in contents(folder):
        if p.name.lower() == "settings.txt":
            try:
                found = list(PLAYER.finditer(cs.decoded(p.read_bytes())[0]))
                if found:                                   # in Blöcken gibt es auch andere name=, der Spielername steht am Zeilenanfang
                    return min(found, key=lambda m: m.group(1)[:1].isspace()).group(2).strip()
            except OSError:
                pass
    return ""


def pack(folder: Path, to: Path, limit: float) -> tuple[Path | None, list[str]]:
    """Bereinigt und packt nach to/<Name des Ordners>.zip. limit: Bytes, die Discord annimmt.
    Ergebnis: (die .zip oder None, wenn nichts Lesbares da war; was fehlt und warum)."""
    folder, player, parts, left, total = Path(folder), player_of(folder), [], [], 0
    size = {p: _size(p) for p in contents(folder)}
    for p in sorted(size, key=lambda p: (p.name.lower() not in FIRST, size[p])):
        name = p.relative_to(folder).as_posix()
        if p.suffix.lower() in DUMPS:
            continue                                        # fehlt immer, das sagt das Fenster schon
        if p.suffix.lower() not in TEXTS:
            left.append(f"{name} (unbekannte Art)")
            continue
        if size[p] > BIGGEST:
            left.append(f"{name} (zu groß)")
            continue
        try:
            data = cleaned(p.name, p.read_bytes(), player)
        except OSError:
            left.append(f"{name} (nicht lesbar)")
            continue
        need = len(zlib.compress(data, 6)) + 2 * len(name.encode()) + 200       # dazu Kopf und Verzeichnis der .zip
        if total + need > limit:
            left.append(f"{name} (zu groß)")
            continue
        total += need
        parts.append((name, data))
    if not parts:
        return None, left
    to.mkdir(parents=True, exist_ok=True)
    target, new = to / f"{folder.name}.zip", to / f"{folder.name}.zip.neu"
    try:
        with zipfile.ZipFile(new, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for name, data in parts:
                z.writestr(name, data)
        new.replace(target)
    finally:
        new.unlink(missing_ok=True)
    return target, left


# --------------------------------------------------------------------------
# An einen Fall hängen
# --------------------------------------------------------------------------

NO_DUMP = "minidump.dmp fehlt absichtlich: Darin steht der Arbeitsspeicher, auch mit Namen, und das lässt sich nicht bereinigen."


def store(app) -> Path:
    return app.app_dir / "bugreports" / "_anhang"


def limit(app) -> float:
    return float(app.cfg.get("discord_upload_mb", 50)) * 1_048_576


def attach(app, crash: Crash, cid: str) -> None:
    """Packen dauert bei großen Logs einige Sekunden. Der Fall kann inzwischen ein anderer sein."""
    to, most = store(app), limit(app)
    app.var_info.set("Absturzbericht wird bereinigt und gepackt …")

    def work():
        try:
            made, left = pack(crash.folder, to, most)
        except (OSError, zipfile.LargeZipFile) as exc:
            made, left = None, [str(exc)]
        app.q.put(("callback", lambda: put(app, cid, made, left)))
    threading.Thread(target=work, daemon=True).start()


def put(app, cid: str, made: Path | None, left: list[str]) -> None:
    if made is None:
        app.var_info.set("Der Absturzbericht ließ sich nicht packen." + (f" Es fehlt: {', '.join(left)}" if left else ""))
        return
    with caseflow.at(app, cid) as place:
        if place.gone:
            return
        app.report_page.add_crash(made)
    if not place.other:
        app.save_case()
    app.var_info.set("Absturzbericht angehängt." + (f" Weggelassen: {', '.join(left)}" if left else ""))


class Window(tk.Toplevel):
    """Welcher Absturz? Vorgewählt ist der neueste, angehängt wird erst nach dem Klick."""

    def __init__(self, app, found: list[Crash], saves: list[float]):
        super().__init__(app)
        self.app, self.found, self.saves, self.cid = app, found, saves, app.case_id()
        self.title("Stellaris-Absturz anhängen")
        s = app.scale
        places.remember(app, self, "game_crash", (int(640 * s), int(380 * s)))
        self.minsize(int(460 * s), int(300 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Welcher Absturz gehört zu diesem Fehler? Der neueste steht oben.")).pack(fill="x", pady=(0, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="💥 Anhängen", style="Accent.TButton", command=self.make)
        self.btn.pack(side="right")
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right", padx=8)
        note = app._wrapped(ttk.Label(f, style="Muted.TLabel", text=tr("Benutzername, Spielername und Audiogeräte werden entfernt.") + " " + tr(NO_DUMP)))
        note.pack(side="bottom", fill="x")
        self.lbl_doubt = app._wrapped(ttk.Label(f))
        self.lbl_doubt.pack(side="bottom", fill="x", pady=(6, 4))
        self.tree = app._tree(f, (("when", "Zeitpunkt", 170, False), ("files", "Dateien", 330, True), ("size", "Größe", 90, False)), wide=False)
        for i, c in enumerate(found):
            files = [p for p in contents(c.folder) if p.suffix.lower() not in DUMPS]
            size = sum(_size(p) for p in files)
            self.tree.insert("", "end", iid=str(i), values=(c.when, ", ".join(p.name for p in files), f"{num(size / 1_048_576)} MB"))
        self.tree.configure(selectmode="browse")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.tree.bind("<Double-1>", lambda e: self.tree.identify_row(e.y) and self.make())
        self.bind("<Escape>", lambda e: self.destroy())
        self.tree.selection_set("0")
        self.look()
        app.apply_theme()

    def chosen(self) -> Crash | None:
        return next((self.found[int(i)] for i in self.tree.selection()), None)

    def look(self):
        c = self.chosen()
        self.btn.configure(state="normal" if c else "disabled")
        told = doubts(c.at, self.saves) if c else []
        self.lbl_doubt.configure(text="⚠ " + " ".join(map(tr, told)) if told else "")

    def make(self):
        if c := self.chosen():
            attach(self.app, c, self.cid)
            self.destroy()


def _size(p: Path) -> int:
    try:
        return p.stat().st_size
    except OSError:
        return 0

"""
Ordner für die gesicherten Stellaris-Stände (vanilla.py): zeigen, öffnen, ändern.

  forbidden  Ordner, in denen das Werkzeug nichts ablegt: Mod, Spiel, Workshop und die Daten von Stellaris
  move       erst alles kopieren und jede Datei prüfen, dann gilt der neue Ordner, zuletzt kommen die alten in den Papierkorb
  Place      eine Zeile mit Ordner, Anzahl und Platz, dazu die Knöpfe. Sie steht im Fenster zum Vergleichen und in den Einstellungen
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys
import tempfile
import threading
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import locate
import modlist
import role
import vanilla
import winhelp
from lang import num, tr

SPARE = 50 * 1024 ** 2                           # so viel soll auf dem Laufwerk danach noch frei sein


def mb(size: int) -> str:
    return f"{num(size / 1_048_576)} MB"


def forbidden(new: Path, cfg: dict) -> str:
    """Warum dieser Ordner nicht geht, sonst leer. Verknüpfungen werden aufgelöst."""
    new = new.resolve()
    if any(p.lower() == "workshop" for p in new.parts):
        return "Das ist ein Ordner im Steam-Workshop. Steam räumt dort selbst auf."
    for keys, why in ((("mod_root", "mod_beta", "mod_public"), "Das ist ein Ordner in der Mod. Dort ändert das Werkzeug nichts."), (role.KEYS, "Das ist ein Ordner der Entwickler. Dort ändert das Werkzeug nichts."), (("game_root",), "Das ist ein Ordner im Spiel. Dort ändert das Werkzeug nichts."),
                      (("log_dir", "save_root"), "Das ist ein Ordner mit Daten von Stellaris. Dort ändert das Werkzeug nichts.")):
        for key in keys:
            if (path := str(cfg.get(key) or "").strip()) and new.is_relative_to(Path(path).resolve()):
                return why
    if any(new.is_relative_to(Path(x["path"]).resolve()) for x in modlist.rows(cfg)):
        return "Das ist ein Ordner in der Mod. Dort ändert das Werkzeug nichts."
    data = [d.parent for d in locate.documents()] + [Path(p).parent for key in ("log_dir", "save_root") if (p := str(cfg.get(key) or "").strip()) and Path(p).parent.name.lower() == "stellaris"]
    return "Das ist ein Ordner mit Daten von Stellaris. Dort ändert das Werkzeug nichts." if any(new.is_relative_to(d.resolve()) for d in data) else ""


def _sum(f: Path) -> str:
    h = hashlib.sha256()
    with f.open("rb") as fh:
        while part := fh.read(1 << 20):
            h.update(part)
    return h.hexdigest()


def copy(files: list[Path], to: Path, say=lambda text: None) -> list[Path]:
    """Kopien anlegen und prüfen. Geht etwas schief, verschwinden die neuen Kopien wieder und die Vorlagen bleiben."""
    need = sum(f.stat().st_size for f in files)
    if (free := shutil.disk_usage(to).free) < need + SPARE:
        raise OSError(tr(f"Dort ist zu wenig Platz: frei sind {mb(free)}, gebraucht werden {mb(need + SPARE)}."))
    made: list[Path] = []
    try:
        for i, f in enumerate(files, 1):
            say(f"Kopiere die gesicherten Stände … {i}/{len(files)}")
            want, target, n = _sum(f), to / f.name, 2
            while target.exists() and not (target.is_file() and _sum(target) == want):      # eine andere Datei gleichen Namens bleibt
                target, n = to / f"{f.stem}_{n}{f.suffix}", n + 1
            if target.exists():
                continue                                     # liegt schon da
            new = target.with_name(target.name + ".neu")
            made.append(new)
            shutil.copyfile(f, new)
            if _sum(new) != want:
                raise OSError(tr(f"Die Kopie von {f.name} stimmt nicht mit der Vorlage überein."))
            new.rename(target)                               # überschreibt unter Windows nie
            made[-1] = target
    except OSError:
        for f in made:
            f.unlink(missing_ok=True)
        raise
    return made


def writable(folder: Path) -> bool:
    try:
        with tempfile.TemporaryFile(dir=folder):
            return True
    except OSError:
        return False


class Place(ttk.Frame):
    def __init__(self, parent, app, changed=lambda: None):
        super().__init__(parent)
        self.app, self.changed = app, changed
        self.btn = ttk.Button(self, text="Ordner ändern …", style="Small.TButton", command=self.choose)
        self.btn.pack(side="right", anchor="n")
        self.btn_open = ttk.Button(self, text="📂 Ordner öffnen", style="Small.TButton", command=self.open)
        self.btn_open.pack(side="right", anchor="n", padx=6)
        self.lbl = app._wrapped(ttk.Label(self, style="Muted.TLabel"))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.told = ""
        self.refresh()

    def refresh(self, told: str = ""):
        """Im Hintergrund: Eine externe Festplatte muss vielleicht erst anlaufen."""
        self.told = told
        s = vanilla.stands(self.app)

        def work():
            lost, own = s.lost, s.all()
            size = sum(x.file.stat().st_size for x in own if x.file.is_file())
            self.app.q.put(("callback", lambda: self.winfo_exists() and self.show(s, lost, len(own), size)))
        threading.Thread(target=work, daemon=True).start()

    def show(self, s, lost: bool, n: int, size: int):
        text = vanilla.LOST if lost else "Noch kein Stand gesichert" if not n else f"1 Stand, {mb(size)}" if n == 1 else f"{n} Stände, {mb(size)}"
        self.lbl.configure(text=f"{s.folder}\n{tr(text)}" + (f"\n{tr(self.told)}" if self.told else ""), foreground=self.app.pal["warn"] if lost else "")
        self.btn_open.configure(state="normal" if s.folder.is_dir() else "disabled")

    def open(self):
        folder = vanilla.stands(self.app).folder
        if folder.is_dir() and sys.platform == "win32":
            os.startfile(folder)

    def choose(self):
        app, win, s = self.app, self.winfo_toplevel(), vanilla.stands(self.app)
        if app.working:
            messagebox.showinfo("Ordner ändern", "Gerade läuft noch etwas. Bitte danach noch einmal.", parent=win)
            return
        got = filedialog.askdirectory(parent=win, title="Ordner für gesicherte Stellaris-Stände", initialdir=str(s.folder) if s.folder.is_dir() else None, mustexist=True)
        if not got or Path(got).resolve() == s.folder.resolve():
            return
        new = Path(got)
        if why := forbidden(new, app.cfg) or ("" if writable(new) else "In diesen Ordner lässt sich nichts schreiben."):
            messagebox.showwarning("Ordner ändern", why, parent=win)
            return
        lost, own = s.lost, s.all()
        if lost and not messagebox.askyesno("Ordner ändern", f"Der bisherige Ordner ist gerade nicht da: {s.folder}\n\nTrotzdem wechseln? Was dort gesichert ist, bleibt dort und lässt sich später wieder auswählen.", parent=win, default="no"):
            return
        take = messagebox.askyesnocancel("Ordner ändern", f"Die vorhandenen Stände mitnehmen? Es sind {len(own)}, zusammen {mb(sum(x.file.stat().st_size for x in own))}.\n\n"
                                         "Ja: Sie werden kopiert und geprüft, die alten kommen danach in den Papierkorb.\nNein: Sie bleiben, wo sie sind.", parent=win) if own else False
        if take is None:
            return
        if take:
            self.move([x.file for x in own], new)
        else:
            self.use(new, "Der neue Ordner gilt.")

    def move(self, files: list[Path], new: Path):
        app = self.app
        app._set_busy(True, "Kopiere die gesicherten Stände …")
        self.btn.configure(state="disabled")

        def end(told: str, ok: bool):
            app._set_busy(False, told)
            if ok:
                rest = [] if winhelp.recycle(files) else [f for f in files if f.exists()]
                self.use(new, "Alles umgezogen und geprüft." if not rest else "Kopiert und geprüft. Die alten Dateien ließen sich nicht löschen, sie liegen noch im alten Ordner.")
            elif self.winfo_exists():
                self.btn.configure(state="normal")
                self.refresh(told)

        def work():
            try:
                copy(files, new, lambda text: app.q.put(("info", text)))
                told, ok = "", True
            except OSError as exc:
                told, ok = f"Der alte Ordner gilt weiter, nichts ist weg. {exc}", False
            app.q.put(("callback", lambda: end(told, ok)))
        threading.Thread(target=work, daemon=True).start()

    def use(self, new: Path, told: str):
        app = self.app
        app.set_option("stands_dir", "" if new.resolve() == (app.app_dir / vanilla.HOME).resolve() else str(new))
        app.var_info.set(told)
        app.news_page.remind()
        if self.winfo_exists():
            self.btn.configure(state="normal")
            self.refresh(told)
            self.changed()

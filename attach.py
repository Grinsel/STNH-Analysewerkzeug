"""
Bilder, Spielstände und andere Dateien zu einem Bericht im Berichte-Repo.

  clean_save  Kopie eines Spielstands ohne Spielernamen (cleansave.py), als .zip. Das Original bleibt unberührt
  gather      legt alles in einen eigenen Ordner, so wie GitHub es annimmt. minidump.dmp geht nie mit
  Cli         Bilder mit dem Programm GitHub CLI (gh) anhängen, wenn es da ist und das kann. Der Zugang steht dabei nur in der Umgebung dieses einen Aufrufs,
              nie in der Befehlszeile und nie in einem Protokoll
  Due         was an einem Fall noch anzuhängen ist. Steht im Fall unter „due“: no (Nummer des Berichts), names, folder, done
  Window      alle Berichte, bei denen noch Dateien fehlen
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from tkinter import ttk

import caseflow
import casereport
import cases as cs
import cleansave
import followup
import guard
import places
import pullcase
import report as rp
import signin
import vanished
from cleansave import PAGE, Unknown
from lang import tr

MOST, MOST_PICTURE = 25 << 20, 10 << 20          # mehr nimmt GitHub nicht an
PICTURES = (".png", ".jpg", ".jpeg", ".gif")     # .webp nimmt GitHub nicht
PLAIN = (".txt", ".log", ".csv", ".md", ".json")


def clean_save(src: Path, target: Path) -> list[str]:
    """target: eine .zip mit dem Spielstand darin, .sav selbst nimmt GitHub nicht an. Ergebnis: die Namen, die ersetzt wurden."""
    inner, new = target.with_name(target.name + ".sav.neu"), target.with_name(target.name + ".neu")
    try:
        names = cleansave.copy(src, inner)
        with zipfile.ZipFile(new, "w", zipfile.ZIP_STORED) as z:
            z.write(inner, src.name if src.suffix.lower() == ".sav" else src.name + ".sav")
        new.replace(target)
        return names
    except (OSError, zipfile.LargeZipFile) as exc:
        raise Unknown(str(exc)) from None
    finally:
        inner.unlink(missing_ok=True)
        new.unlink(missing_ok=True)


# --------------------------------------------------------------------------
# Ordner für GitHub
# --------------------------------------------------------------------------

@dataclass
class Kit:
    folder: Path
    pictures: list[Path] = field(default_factory=list)
    others: list[Path] = field(default_factory=list)
    page: list[str] = field(default_factory=list)            # zuerst über die Seite: Logs, und Spielstände, die sich hier nicht bereinigen ließen
    left: list[str] = field(default_factory=list)            # geht nicht mit, mit Grund

    @property
    def files(self) -> list[Path]:
        return self.pictures + self.others


def names(r: rp.Report) -> list[str]:
    """Was zu diesem Bericht gehört, ohne es anzufassen."""
    return [p.name for p in [*r.screenshots, *(p for p in r.saves if p not in r.save_links), *r.files, *r.logs] if p.suffix.lower() not in (".dmp", ".mdmp")] + list(r.excerpts)


def gather(r: rp.Report, base: Path, no: int, strict: bool = False, names: dict[Path, str] | None = None) -> Kit:
    """Neuer eigener Ordner. Die Vorlagen bleiben, wie sie sind. strict: Ein Spielstand, der sich nicht bereinigen lässt, kommt auch nicht in den Ordner. names: die Namen der Bilder, wie sie schon im Text stehen. Bilder bekommen neutrale Namen: Im Dateinamen kann etwas Privates stehen."""
    folder, n = base / f"repo_{no}", 1
    while folder.exists():
        n += 1
        folder = base / f"repo_{no}_{n}"
    folder.mkdir(parents=True)
    kit, names = Kit(folder), r.pictures if names is None else names

    def free(name: str) -> Path:
        p, k = folder / name, 1
        while p.exists():
            k += 1
            p = folder / f"{Path(name).stem}_{k}{Path(name).suffix}"
        return p

    def fits(p: Path, most: int, name: str) -> bool:
        if p.stat().st_size <= most:
            return True
        kit.left.append(f"{name} ({tr('zu groß für GitHub')}, {p.stat().st_size / 1_048_576:.0f} MB)")
        p.unlink()
        return False
    for src in [*r.screenshots, *(p for p in r.saves if p not in r.save_links), *r.files, *r.logs]:
        kind = src.suffix.lower()
        try:
            if not guard.there(src):
                kit.left.append(f"{src.name} ({tr('gibt es nicht mehr')})")
            elif kind in (".dmp", ".mdmp") or kind == ".zip" and _dump(src):
                kit.left.append(f"{src.name} ({tr('Abbild des Arbeitsspeichers, geht nie mit')})")
            elif kind == ".zip" and not cleansave.bare(src):
                kit.left.append(f"{src.name} ({tr('die Spielernamen ließen sich nicht herausnehmen')})")
            elif kind in PICTURES:
                p = folder / names[src]
                shutil.copy2(src, p)
                if fits(p, MOST_PICTURE, src.name):
                    kit.pictures.append(p)
            elif kind == ".sav":
                p = free(src.stem + ".zip")
                try:
                    clean_save(src, p)
                except Unknown:
                    if strict:
                        kit.left.append(f"{src.name} ({tr('die Spielernamen ließen sich nicht herausnehmen')})")
                        continue
                    p = free(src.name)
                    shutil.copy2(src, p)
                    kit.page.append(p.name)
                if fits(p, MOST, src.name):
                    kit.others.append(p)
            else:
                own = names.get(src, src.name)               # auch ein Bild, das GitHub nur verpackt nimmt
                p = free(src.name if kind in (*PLAIN, ".zip") else src.name + ".txt" if kind in (".yml", ".gui", ".gfx", ".asset") else own + ".zip")
                if p.suffix == ".zip" and kind != ".zip":
                    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
                        z.write(src, own)
                else:
                    shutil.copy2(src, p)
                    cs.clean_file(p)
                if src in r.logs:
                    kit.page.append(p.name)
                if fits(p, MOST, src.name):
                    kit.others.append(p)
        except OSError:
            kit.left.append(f"{src.name} ({tr('nicht lesbar')})")
    for name, text in r.excerpts.items():
        (folder / Path(name).name).write_text(cs.private(text), encoding="utf-8")
        kit.others.append(folder / Path(name).name)
        kit.page.append(Path(name).name)
    return kit


def _dump(p: Path) -> bool:
    """Steckt ein Abbild des Arbeitsspeichers darin? Was sich nicht öffnen lässt, geht sicherheitshalber auch nicht mit."""
    try:
        with zipfile.ZipFile(p) as z:
            return any(n.lower().endswith((".dmp", ".mdmp")) for n in z.namelist())
    except (OSError, zipfile.BadZipFile):
        return True


# --------------------------------------------------------------------------
# GitHub CLI
# --------------------------------------------------------------------------

class Cli:
    """gh, aber nur, wenn diese Fassung Bilder anhängen kann."""

    def __init__(self, exe: str = ""):
        self.exe = exe or self.find()
        self._can: bool | None = None

    @staticmethod
    def find() -> str:
        """Nur mit vollem Pfad aus PATH oder dem üblichen Ordner, nie aus dem Ordner, in dem das Werkzeug gerade steht."""
        name = "gh.exe" if sys.platform == "win32" else "gh"
        folders = [x for x in os.environ.get("PATH", "").split(os.pathsep) if os.path.isabs(x)] + [os.path.join(os.environ.get("ProgramFiles") or r"C:\Program Files", "GitHub CLI")]
        return next((p for x in folders if guard.near(p := os.path.join(x, name)) and os.path.isfile(p)), "")

    def _run(self, args: list[str], more: dict[str, str], wait: int) -> subprocess.CompletedProcess | None:
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("GH_", "GITHUB_"))} | {"GH_PROMPT_DISABLED": "1", "NO_COLOR": "1", "GH_NO_UPDATE_NOTIFIER": "1"} | more
        try:
            return subprocess.run([self.exe, *args], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=wait, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.SubprocessError):
            return None

    def can(self) -> bool:
        """Steht --attach in seiner eigenen Hilfe? Dafür geht nichts ins Netz."""
        if self._can is None:
            got = self._run(["issue", "comment", "--help"], {}, 20) if self.exe else None
            self._can = got is not None and "--attach" in got.stdout
        return self._can

    def send(self, no: int, pictures: list[Path], token: str) -> str:
        """Bilder als ein Kommentar. Ergebnis: leer, oder warum es nicht ging."""
        args = ["issue", "comment", str(int(no)), "--repo", signin.REPO]
        for p in pictures:
            args += ["--attach", str(p)]                     # die Namen sind von gather: picture_1.png
        got = self._run(args, {"GH_TOKEN": token}, 300)
        if got is None:
            return "Das Programm gh hat nicht geantwortet."
        said = next((x.strip() for x in got.stderr.splitlines() if x.strip()), "")
        return "" if got.returncode == 0 else cs.private(said.replace(token, "…"))[:200] or "gh meldet einen Fehler."


# --------------------------------------------------------------------------
# Was noch fehlt
# --------------------------------------------------------------------------

def clean(v) -> dict:
    """Aus einem gespeicherten Fall, leer = es fehlt nichts."""
    if not isinstance(v, dict) or not isinstance(v.get("no"), int) or not isinstance(v.get("names"), list):
        return {}
    return {"no": v["no"], "names": [str(x) for x in v["names"]], "folder": str(v.get("folder") or ""), "done": v.get("done") is True}


def due(no: int, left: list[str], folder: Path | None = None) -> dict:
    return {"no": no, "names": left, "folder": str(folder or ""), "done": False} if left else {}


def store(app, case: str, value: dict) -> bool:
    """In den richtigen Fall, auch wenn ein anderer offen ist."""
    if app.case_id(create=False) == case:
        with caseflow.at(app, case):
            app._due = value
        app.save_case()
        ok = True
    else:
        c = next((c for c in app.known_cases if c.id == case), None)
        ok = c is not None and cs.write_fields(c.file, due=value)
    app.refresh_cases()
    return ok


class Window(tk.Toplevel):
    """Bei welchen Berichten fehlen noch Dateien?"""

    def __init__(self, app, parent, account: signin.Account | None = None, cli: Cli | None = None):
        super().__init__(parent)
        self.app, self.busy, self.rows, self.account, self.cli = app, False, {}, account or signin.Account(), cli or Cli()
        self.title("Dateien nachreichen")
        s = app.scale
        places.remember(app, self, "attach", (int(860 * s), int(520 * s)))
        self.minsize(int(620 * s), int(380 * s))
        self.transient(parent)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Hier fehlen im Berichte-Repo noch Dateien. Ordner öffnen, Bericht öffnen und die Dateien im Browser in einen Kommentar ziehen. Danach „angehängt“ anklicken.")).pack(fill="x", pady=(0, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        bar = ttk.Frame(f)
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_folder = ttk.Button(bar, text="📂 Ordner öffnen", command=self.folder)
        self.btn_report = ttk.Button(bar, text="↗ Bericht öffnen", command=self.report)
        self.btn_done = ttk.Button(bar, text="✓ angehängt", command=self.done)
        self.btn_page = ttk.Button(bar, text="↗ Spielernamen herausnehmen", command=lambda: webbrowser.open(PAGE))
        self.btn_pictures = ttk.Button(bar, text="🖼 Bilder anhängen …", command=self.pictures)      # nur, wenn gh da ist und der Mensch dort schreiben darf
        for b in (self.btn_folder, self.btn_report, self.btn_done):
            b.pack(side="left", padx=(0, 6))
        self.tree = app._tree(f, (("no", "Repo-Nr.", 80, False), ("title", "Titel", 360, True), ("files", "Dateien", 300, True)), name="attach")
        self.tree.log_ids = True                             # Titel und Dateinamen gehören nicht ins Protokoll
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.fill()
        if self.rows and self.account.login:
            def look():
                if ready(self.account, self.cli):
                    app.q.put(("callback", lambda: self.winfo_exists() and self.btn_pictures.pack(side="left", padx=(0, 6))))
            threading.Thread(target=look, daemon=True).start()

    def fill(self):
        self.rows = {}
        for c in self.app.known_cases:
            if c.due:
                try:
                    if (x := clean(json.loads(c.file.read_text(encoding="utf-8")).get("due"))) and not x["done"]:
                        self.rows[c.id] = c, x
                except (OSError, ValueError, AttributeError):
                    continue
        keep = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        for i, (c, x) in self.rows.items():
            self.tree.insert("", "end", iid=i, values=(f"#{x['no']}", c.title, ", ".join(x["names"])))
        self.tree.selection_set([i for i in keep if i in self.rows] or list(self.rows)[:1])
        if not self.rows:
            self.lbl.configure(text="Es fehlt nichts mehr.")
        self.look()

    def chosen(self) -> list[str]:
        return [i for i in self.tree.selection() if i in self.rows]

    def look(self):
        n = len(self.chosen())
        lost = n == 1 and vanished.gone(self.app, self.rows[self.chosen()[0]][1]["no"])
        for b in (self.btn_folder, self.btn_report, self.btn_pictures):
            b.configure(state="normal" if n == 1 and not self.busy and not lost else "disabled")
        if lost:
            self.lbl.configure(text=vanished.WHY)
        self.btn_done.configure(state="normal" if n and not self.busy else "disabled")

    def folder(self):
        """Der Ordner entsteht erst jetzt: Spielstände sind groß."""
        i, = self.chosen()
        c, x = self.rows[i]
        app = self.app
        if x["folder"] and Path(x["folder"]).parent == app.app_dir / "bugreports" and Path(x["folder"]).is_dir():      # zuerst der Ort: Der Pfad stammt aus dem Fall
            app.report_page._open(Path(x["folder"]))
            return
        self.busy = True
        self.lbl.configure(text="Stelle die Dateien zusammen und nehme Spielernamen heraus …")
        self.look()

        def work():
            try:
                r = casereport.from_case(app, i, json.loads(c.file.read_text(encoding="utf-8")))[0]
                kit, why = gather(r, app.app_dir / "bugreports", x["no"]), ""
            except (OSError, ValueError, KeyError, TypeError) as exc:
                kit, why = None, str(exc)
            app.q.put(("callback", lambda: self.winfo_exists() and self.made(i, x, kit, why)))
        threading.Thread(target=work, daemon=True).start()

    def made(self, i: str, x: dict, kit: Kit | None, why: str):
        self.busy = False
        if kit is None:
            self.lbl.configure(text=f"Das ging nicht: {why}")
        else:
            store(self.app, i, x | {"folder": str(kit.folder)})
            self.fill()
            self.lbl.configure(text=told(kit))
            self.btn_page.pack(side="left") if kit.page else self.btn_page.pack_forget()
            self.app.report_page._open(kit.folder)
        self.look()

    def pictures(self):
        i, = self.chosen()
        c, x = self.rows[i]
        try:
            r = casereport.from_case(self.app, i, json.loads(c.file.read_text(encoding="utf-8")))[0]
        except (OSError, ValueError, KeyError, TypeError) as exc:
            self.lbl.configure(text=f"Das ging nicht: {exc}")
            return
        if not [p for p in r.screenshots if p.suffix.lower() in PICTURES]:
            self.lbl.configure(text="Zu diesem Fall gibt es keine Bilder, die GitHub annimmt.")
            return
        Pictures(self, i, x, r)

    def report(self):
        i, = self.chosen()
        webbrowser.open(f"{pullcase.REPO}/issues/{self.rows[i][1]['no']}")

    def done(self):
        for i in self.chosen():
            store(self.app, i, self.rows[i][1] | {"done": True})
        self.app.cases_page.fill()
        self.fill()


def ready(account: signin.Account, cli: Cli) -> bool:
    """Kann das Werkzeug Bilder selbst anhängen? Dafür braucht es gh in einer neuen Fassung und Schreibrechte im Repo. Läuft im Hintergrund."""
    try:
        return cli.can() and account.may_push()
    except signin.NotThere:
        return False


class Choice(ttk.Frame):
    """Bilder zum Anhaken, jedes lässt sich vorher ansehen."""

    def __init__(self, parent, app, shots: list[Path]):
        super().__init__(parent)
        self.vars: dict[Path, tk.BooleanVar] = {}
        app._wrapped(ttk.Label(self, text="Diese Bilder werden mit angehängt. Auf Bildern können Namen stehen, bitte ansehen.", foreground=app.pal["warn"])).pack(fill="x")
        for n, p in enumerate(shots[:12], 1):
            row = ttk.Frame(self)
            row.pack(fill="x")
            v = self.vars[p] = tk.BooleanVar(self, True)
            ttk.Checkbutton(row, text=f"Bild {n}", variable=v).pack(side="left")      # der Dateiname daneben, sonst stünde er bei jedem Klick im Protokoll
            ttk.Label(row, text=p.name[:80], style="Muted.TLabel").pack(side="left", padx=(6, 0))
            ttk.Button(row, text="👁 Ansehen", style="Small.TButton", command=lambda p=p: view(p)).pack(side="left", padx=8)

    def chosen(self) -> list[Path]:
        return [p for p, v in self.vars.items() if v.get()]


def view(p: Path) -> None:
    if sys.platform == "win32" and p.suffix.lower() in PICTURES and guard.there(p):
        os.startfile(str(p))


class Pictures(tk.Toplevel):
    """Bilder zu einem Bericht, der schon da ist."""

    def __init__(self, win: Window, case: str, x: dict, r: rp.Report):
        super().__init__(win)
        self.win, self.case, self.x, self.r, self.sending = win, case, x, r, False
        self.title("Bilder anhängen")
        self.transient(win)
        self.resizable(False, False)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.choice = Choice(f, win.app, [p for p in r.screenshots if p.suffix.lower() in PICTURES])
        self.choice.pack(fill="x")
        self.lbl = ttk.Label(f, wraplength=int(520 * win.app.scale), justify="left")
        self.lbl.pack(fill="x", pady=8)
        self.btn = ttk.Button(f, text=f"🌐 Öffentlich an Bericht Nr. {x['no']} anhängen", style="Accent.TButton", command=self.send)
        self.btn.pack(side="right")
        ttk.Button(f, text="Abbrechen", style="Stop.TButton", command=self.close).pack(side="right", padx=8)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        win.app.apply_theme()

    def close(self):
        if not self.sending:
            self.destroy()

    def send(self):
        app, shots, win = self.win.app, self.choice.chosen(), self.win
        if not shots or self.sending:
            return
        self.sending = True
        self.btn.configure(state="disabled")
        self.lbl.configure(text="Sende die Bilder …")

        def work():
            try:
                kit = gather(rp.Report(screenshots=shots), app.app_dir / "bugreports", self.x["no"], names=self.r.pictures)
                why = win.cli.send(self.x["no"], kit.pictures, win.account.key()) if kit.pictures else "Die Bilder sind zu groß für GitHub."
            except (OSError, signin.NotThere) as exc:
                why = str(exc)
            app.q.put(("callback", lambda: self.sent(shots, why)))
        threading.Thread(target=work, daemon=True).start()

    def sent(self, shots: list[Path], why: str):
        self.sending = False
        if not why:
            gone = {p.name for p in shots}
            left = [n for n in self.x["names"] if n not in gone]
            store(self.win.app, self.case, self.x | {"names": left, "done": not left})
        if not self.winfo_exists():
            return
        if why:
            self.btn.configure(state="normal")
            self.lbl.configure(text=followup.join("Das ging nicht, vielleicht ist trotzdem etwas angekommen. Bitte im Bericht nachsehen und sonst von Hand anhängen.", why))
            return
        self.win.fill()
        self.win.lbl.configure(text="Bilder angehängt.")
        self.destroy()


def told(kit: Kit) -> str:
    """Was beim Zusammenstellen aufgefallen ist."""
    return followup.join("Zieh die Dateien aus dem Ordner im Browser in einen Kommentar unter dem Bericht.", f"Bitte zuerst über die Seite schicken, sie nimmt Spielernamen heraus: {', '.join(kit.page)}." if kit.page else "",
                         f"Nicht dabei: {', '.join(kit.left)}." if kit.left else "")

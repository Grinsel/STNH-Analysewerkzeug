"""
Stellaris-Fassungen vergleichen: Was hat sich im Grundspiel geändert, und was heißt das für die Mod?

  Stands     gesicherte Stände, je Fassung ein gepacktes Zip mit den Textdateien. Der Spielordner wird nur gelesen
  stands     die eine Stelle, die sagt, wo sie liegen: neben dem Werkzeug in grundspiel/ oder in dem Ordner, den man wählt (standfolder.py)
  Between    zwei Stände oder ein Stand und das installierte Spiel, passend für modnews.compare: verglichen wird nach Definitionen, nicht nach Zeilen
  sort_out   drei Gruppen: was die Mod überschreibt, was sie noch benutzt und es nicht mehr gibt, und der Rest
  Window     sichern, vergleichen, ansehen. Ein Fall entsteht nur auf Klick. Ganz oben steht, was wahrscheinlich kaputt ist (vanillafix.py)

Die Dateien gehören Paradox. Sie bleiben auf diesem PC, der Ordner steht in .gitignore, und in einem Fall stehen nur Namen und Pfade, nie der Code.
"""
from __future__ import annotations

import dataclasses
import json
import re
import threading
import time
import tkinter as tk
import zipfile
import zlib
from pathlib import Path
from tkinter import messagebox, ttk

import bars
import caseflow
import cases as cs
import guard
import modnews
import panes
import places
import report as rp
import standfolder
import tables
import widetable
import winhelp
from lang import num, tr
from tips import tip

FOLDERS = ("common", "events", "interface", "localisation/english", "localisation/german")
META = "stand.json"
HOME = "grundspiel"                              # neben dem Werkzeug, solange nichts anderes gewählt ist
LOST = "Dieser Ordner ist gerade nicht da. Liegt er auf einer externen Festplatte, bitte anschließen."
INSTALLED = "installiert"
OVER, USED, REST = "Überschreibt die Mod", "Benutzt die Mod noch, im Grundspiel weggefallen", "Übrige Änderungen"
GROUPS = (OVER, USED, REST)
MANY = 3000                                      # so viele Zeilen je Gruppe, sonst wird die Liste zäh
NAME = re.compile(r"[A-Za-z_][\w.\-]*")


def build_of(game: Path) -> tuple[str, str]:
    """(Fassung wie v4.6.2, genaue Bezeichnung mit Nummer des Baus)"""
    try:
        d = json.loads((game / "launcher-settings.json").read_text(encoding="utf-8"))
        return str(d.get("rawVersion") or d.get("version") or ""), str(d.get("version") or d.get("rawVersion") or "")
    except (OSError, ValueError, AttributeError):
        return "", ""


def files_of(root: Path) -> dict[str, Path]:
    return {p.relative_to(root).as_posix(): p for f in FOLDERS if (root / f).is_dir() for p in sorted((root / f).rglob("*")) if p.suffix.lower() in modnews.TEXT_EXT and p.is_file()}


class Stand:
    """Ein gesicherter Stand."""

    def __init__(self, file: Path):
        self.file = file
        with zipfile.ZipFile(file) as z:
            meta = json.loads(guard.member(z, META, guard.SMALL))
            self.sums = {i.filename: i.CRC for i in z.infolist() if i.filename != META}
        if set(meta) != {"version", "build", "date", "files"} or meta["files"] != len(self.sums) or not all(n.startswith(FOLDERS) for n in self.sums):
            raise ValueError("kein eigener Stand")           # im gewählten Ordner können fremde Zip-Dateien liegen
        self.version, self.build, self.date = str(meta["version"]), str(meta["build"]), str(meta["date"])

    @property
    def label(self) -> str:
        return f"{self.version} ({self.date[8:10]}.{self.date[5:7]}.{self.date[:4]})"

    def text(self, name: str) -> str:
        with zipfile.ZipFile(self.file) as z:
            return guard.member(z, name, guard.SMALL * 4).decode("utf-8-sig", "replace").replace("\r\n", "\n")


class Game:
    """Das installierte Spiel, wie ein Stand."""

    def __init__(self, root: Path):
        self.paths = files_of(root)
        self.version, self.build = build_of(root)
        self.sums = {n: zlib.crc32(p.read_bytes()) for n, p in self.paths.items()}

    def text(self, name: str) -> str:
        return self.paths[name].read_bytes().decode("utf-8-sig", "replace").replace("\r\n", "\n")


class Stands:
    def __init__(self, folder: Path, chosen: bool = False):
        """chosen: selbst gewählt. Fehlt er dann, ist vielleicht nur die Festplatte nicht angeschlossen."""
        self.folder, self.chosen = folder, chosen

    @property
    def lost(self) -> bool:
        return self.chosen and not self.folder.is_dir()

    def all(self) -> list[Stand]:
        """Neueste zuerst. Was sich nicht lesen lässt, fehlt einfach."""
        out = []
        for f in self.folder.glob("*.zip") if self.folder.is_dir() else ():
            try:
                out.append(Stand(f))
            except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile):
                continue
        return sorted(out, key=lambda s: (s.date, s.file.name), reverse=True)

    def missing(self, game: Path | None) -> str:
        """Fassung des installierten Spiels, wenn es davon noch keinen Stand gibt. Leer auch, wenn sich das gerade nicht sagen lässt."""
        if self.lost:
            return ""
        version, build = build_of(game) if game else ("", "")
        return version if version and all(s.build != build for s in self.all()) else ""

    def save(self, game: Path, say=lambda text: None) -> Path:
        if self.lost:                                        # nie still einen neuen anlegen
            raise OSError(tr(LOST))
        version, build = build_of(game)
        files, date = files_of(game), time.strftime("%Y-%m-%d")
        if not version or not files:
            raise OSError("Im Stellaris-Ordner fehlen Textdateien oder launcher-settings.json.")
        self.folder.mkdir(parents=True, exist_ok=True)
        base = re.sub(r"[^\w.\-]+", "_", f"{version}_{date}")
        target, n = self.folder / f"{base}.zip", 2
        while target.exists():
            target, n = self.folder / f"{base}_{n}.zip", n + 1
        new = target.with_suffix(".neu")
        try:
            with zipfile.ZipFile(new, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
                z.writestr(META, json.dumps({"version": version, "build": build, "date": date, "files": len(files)}, ensure_ascii=False))
                for i, (name, p) in enumerate(files.items()):
                    if i % 200 == 0:
                        say(f"Sichere das Grundspiel … {i}/{len(files)}")
                    z.writestr(name, p.read_bytes())
            new.replace(target)                              # erst wenn alles drin ist
        finally:
            new.unlink(missing_ok=True)
        return target


def stands(app) -> Stands:
    chosen = str(app.cfg.get("stands_dir") or "").strip()
    return Stands(Path(chosen), True) if chosen else Stands(app.app_dir / HOME)


class Between:
    """So, wie modnews.compare einen Git-Verlauf erwartet."""

    def __init__(self, old, new):
        self.sides = {"a": old, "b": new}

    def changed_files(self, a: str, b: str) -> list[tuple[str, str, str]]:
        x, y = self.sides[a].sums, self.sides[b].sums
        return [(n, f"a|{n}" if n in x else "", f"b|{n}" if n in y else "") for n in sorted({*x, *y}) if x.get(n) != y.get(n)]

    def text(self, ref: str) -> str:
        side, _, name = ref.partition("|")
        return self.sides[side].text(name) if name else ""


def plain(name: str) -> str:
    """Ohne die Zählung doppelter Namen, siehe modnews.definitions."""
    return re.sub(r" \(\d+\)$", "", name)


def sort_out(changes: list[modnews.Change], mod: Path, say=lambda text: None) -> dict[str, list[modnews.Change]]:
    """Gruppe -> Änderungen. Der Bezug zur Mod steht in hint."""
    out: dict[str, list[modnews.Change]] = {g: [] for g in GROUPS}
    mine = files_of(mod)
    low = {n.lower() for n in mine}
    folders = {c.file.rsplit("/", 1)[0] for c in changes}
    # Definitionen der Mod in denselben Ordnern, Texte in allen Sprachdateien
    own: dict[str, set[str]] = {}
    say("Sehe nach, was die Mod überschreibt …")
    for n, p in mine.items():
        folder = n.rsplit("/", 1)[0]
        if n.endswith(".yml"):
            own.setdefault(n.split("/")[1], set()).update(m[1] for m in map(modnews.LOC.match, p.read_text(encoding="utf-8-sig", errors="replace").splitlines()) if m)
        elif folder in folders:
            own.setdefault(folder, set()).update(plain(d) for d in modnews.definitions(p.read_text(encoding="utf-8-sig", errors="replace")))
    for n in ("replace",):                                   # localisation/replace gilt für alle Sprachen darin
        if (mod / "localisation" / n).is_dir():
            for p in (mod / "localisation" / n).rglob("*.yml"):
                lang = next((x for x in ("english", "german") if x in p.as_posix().lower()), "")
                own.setdefault(lang, set()).update(m[1] for m in map(modnews.LOC.match, p.read_text(encoding="utf-8-sig", errors="replace").splitlines()) if m)
    moved = {plain(c.name) for c in changes if c.state == "neu"}
    gone: dict[str, list[modnews.Change]] = {}
    for c in changes:
        scope = c.file.split("/")[1] if c.file.startswith("localisation/") else c.file.rsplit("/", 1)[0]
        if c.file.lower() in low:
            c.hint = "Die Mod ersetzt diese ganze Datei"
        elif plain(c.name) in own.get(scope, ()):
            c.hint = "Die Mod hat eine eigene Fassung davon"
        else:
            if c.state == "entfernt" and c.kind != "Datei" and plain(c.name) not in moved:
                gone.setdefault(plain(c.name), []).append(c)
            else:
                out[REST].append(c)
            continue
        out[OVER].append(c)
    used: dict[str, list[str]] = {}
    if gone:
        say("Sehe nach, ob die Mod Weggefallenes noch benutzt …")
        for n, p in mine.items():
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            if hits := gone.keys() & set(NAME.findall(text)):
                for no, line in enumerate(text.splitlines(), 1):
                    for g in hits & set(NAME.findall(line.split("#", 1)[0])):
                        used.setdefault(g, []).append(f"{n}:{no}")
    for name, found in gone.items():
        for c in found:
            spots = used.get(name, [])
            c.hint = f"Noch benutzt in {', '.join(spots[:2])}" + (f" (+{len(spots) - 2})" if len(spots) > 2 else "") if spots else ""
            out[USED if spots else REST].append(c)
    return out


def draft(chosen: list[modnews.Change], old: str, new: str, version: str, edition: str) -> dict:
    """Entwurf aus Treffern, ohne den Code des Grundspiels."""
    first = chosen[0]
    title = f"Stellaris {old} → {new}: {plain(first.name)} {first.state}" + (f" (+{len(chosen) - 1})" if len(chosen) > 1 else "")
    lines = [f"- {plain(c.name)} ({c.file}): im Grundspiel {c.state}. {c.hint}".rstrip(". ") for c in chosen[:40]]
    return {"when": time.strftime("%Y-%m-%d %H:%M"), "title": title, "status": "Entwurf", "terms": ", ".join(dict.fromkeys(plain(c.name) for c in chosen[:5])),
            "desc": "\n".join([title, "", "Hinweis aus dem Vergleich zweier Stellaris-Fassungen, noch kein Fehler. Zu prüfen ist, ob die Mod nachziehen muss.", "", *lines] + ([f"- und {len(chosen) - 40} weitere"] if len(chosen) > 40 else [])),
            "bugreport": {"edition": edition, "vars": {"title": title, "mod_version": version, "game_version": new, "what_where": first.file}, "txt": {}}}


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Window(tk.Toplevel):
    COLUMNS = (("kind", "Art", 80), ("state", "Änderung", 110), ("file", "Datei", 300), ("hint", "Bezug zur Mod", 400), ("known", "Vielleicht schon in", 200))
    BROKEN, DONE = "Was ist wahrscheinlich kaputt?", "Erledigt seit dem letzten Vergleich"

    def __init__(self, app):
        super().__init__(app)
        self.app, self.rows, self.found, self.names = app, {}, {}, ("", "")
        self.title("Stellaris-Fassungen vergleichen")
        s = app.scale
        places.remember(app, self, "vanilla", (int(1180 * s), int(700 * s)))
        self.minsize(int(720 * s), int(460 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        row = ttk.Frame(f)
        row.pack(fill="x")
        self.btn_save = ttk.Button(row, text="📦 Stand sichern", command=self.save)
        self.btn_save.pack(side="right", anchor="n")
        self.lbl_now = app._wrapped(ttk.Label(row))
        self.lbl_now.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.place_ = standfolder.Place(f, app, self.fill_stands)
        self.place_.pack(fill="x", pady=(8, 0))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(8, 6))
        ttk.Label(row, text="Von:").pack(side="left")
        self.cmb_old = ttk.Combobox(row, state="readonly", width=26)
        self.cmb_old.pack(side="left", padx=(4, 4))
        self.btn_drop = ttk.Button(row, text="🗑", style="Stop.TButton", width=3, command=self.drop)
        self.btn_drop.pack(side="left", padx=(0, 10))
        ttk.Label(row, text="bis:").pack(side="left")
        self.cmb_new = ttk.Combobox(row, state="readonly", width=26)
        self.cmb_new.pack(side="left", padx=(4, 10))
        for c in (self.cmb_old, self.cmb_new):
            c.bind("<<ComboboxSelected>>", lambda e: self.look())
        self.btn = ttk.Button(row, text="▶ Vergleichen", style="Accent.TButton", command=self.run)
        self.btn.pack(side="left")
        self.var_known = tk.BooleanVar(self, False)
        ttk.Checkbutton(row, text="Bekanntes ausblenden", variable=self.var_known, command=self.fill).pack(side="left", padx=(12, 0))
        self.broken, self.done, self.total = [], [], ""
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn_case = ttk.Button(low, text="＋ Fall aus markierten Treffern", command=self.make, state="disabled")
        self.btn_case.pack(side="left")
        self.btn_midas = tip(ttk.Button(low, text="🔬 In MIDAS weiter prüfen", command=self.midas, state="disabled"), "Dort stehen die wahrscheinlich kaputten Stellen als Karten, für dich, die lokale KI oder Claude.")
        self.btn_midas.pack(side="left", padx=(6, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.lbl = app._wrapped(ttk.Label(low, style="Muted.TLabel"))
        self.lbl.pack(side="left", fill="x", expand=True, padx=8)
        pan = ttk.PanedWindow(f, orient="vertical")
        panes.Panes(pan, s)
        pan.pack(fill="both", expand=True)
        up, down = ttk.Frame(pan), ttk.Frame(pan)
        pan.add(up, weight=3)
        pan.add(down, weight=2)
        fr = app.look.frame(up)
        self.tree = ttk.Treeview(fr, columns=[c[0] for c in self.COLUMNS], show="tree headings", selectmode="extended")
        self.tree.heading("#0", text="Name")
        self.tree.column("#0", width=int(330 * s), stretch=True)
        for cid, text, w in self.COLUMNS:
            self.tree.heading(cid, text=text)
            self.tree.column(cid, width=int(w * s), stretch=cid == "hint")
        bars.upright(self.tree)
        fr.pack(fill="both", expand=True)
        tables.Table(self.tree, name="vanilla")
        widetable.Wide(self.tree, s)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show())
        ttk.Label(down, text="Unterschied (- alt, + neu)", style="Head.TLabel").pack(anchor="w", pady=(6, 0))
        self.txt = app._textbox(down, height=8)
        self.txt.master.pack(fill="both", expand=True)
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.fill_stands()

    @property
    def game(self) -> Path | None:
        return self.app._paths()[1]

    @property
    def stands(self) -> Stands:
        return stands(self.app)

    # ---------- Stände ----------
    def fill_stands(self):
        self.saved = self.stands.all()
        version = build_of(self.game)[0] if self.game else ""
        old, new = [s.label for s in self.saved], [f"{tr(INSTALLED)}: {version}"] * bool(version) + [s.label for s in self.saved]
        for c, values in ((self.cmb_old, old), (self.cmb_new, new)):
            c.configure(values=values)
            c.current(0) if values else c.set("")
        if self.stands.lost:
            text = f"⚠ {tr(LOST)}"
        elif missing := self.stands.missing(self.game):
            size = sum(p.stat().st_size for p in files_of(self.game).values()) / 1_048_576
            text = f"⚠ {missing} ist noch nicht gesichert. Nach dem nächsten Update ist dieser Stand weg. Gepackt braucht er etwa {num(size / 5, 0)} MB."
        else:
            text = f"{version} ist gesichert." if version else "Dafür muss unter ⚙ Einstellungen der Stellaris-Ordner stimmen."
        self.lbl_now.configure(text=text)
        self.look()

    def look(self):
        busy, i, j = self.app._busy, self.cmb_old.current(), self.cmb_new.current()
        self.btn_save.configure(state="normal" if self.game and not busy and not self.stands.lost else "disabled", style="Accent.TButton" if self.stands.missing(self.game) else "TButton")
        self.btn_drop.configure(state="normal" if i >= 0 and not busy else "disabled")
        self.btn.configure(state="normal" if i >= 0 and j >= 0 and not busy else "disabled")

    def _work(self, start: str, job, done):
        app = self.app
        if app._beside and app.hindered():
            self.lbl.configure(text=app.why_busy())
            return
        app._set_busy(True, start)
        self.look()

        def run():
            try:
                got = job(lambda text: app.q.put(("info", text)))
                app.q.put(("callback", lambda: (app._set_busy(False), self.winfo_exists() and done(got))))
            except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
                app.q.put(("callback", lambda exc=exc: (app._set_busy(False), self.winfo_exists() and (self.lbl.configure(text=f"Das ging nicht: {exc}"), self.look()))))
        threading.Thread(target=run, daemon=True).start()

    def save(self):
        if self.game and not self.app._busy:
            self._work("Sichere das Grundspiel …", lambda say: self.stands.save(self.game, say), self._saved)

    def _saved(self, file: Path):
        self.fill_stands()
        self.place_.refresh()
        self.app.news_page.remind()
        self.lbl.configure(text=f"Gesichert: {file.name}, {num(file.stat().st_size / 1_048_576)} MB. Die Datei bleibt auf diesem PC.")

    def drop(self):
        s = self.saved[self.cmb_old.current()]
        if messagebox.askyesno("Stand löschen", f"Den gesicherten Stand {s.label} in den Papierkorb legen?\n\nIst diese Fassung nicht mehr installiert, lässt er sich nicht neu anlegen.", icon="warning", default="no", parent=self):
            winhelp.recycle([s.file])
            self.fill_stands()
            self.place_.refresh()

    # ---------- Vergleich ----------
    def run(self):
        app, old, j = self.app, self.saved[self.cmb_old.current()], self.cmb_new.current()
        installed = len(self.cmb_new.cget("values")) > len(self.saved)
        game, mod = self.game, app._paths()[0]
        other = None if installed and j == 0 else self.saved[j - installed]
        if other is not None and other.file == old.file:
            self.lbl.configure(text="Bitte zwei verschiedene Stände wählen.")
            return

        def job(say):
            new = other or Game(game)
            changes, files = modnews.compare(Between(old, new), "a", "b", say)
            found = sort_out(changes, mod, say)
            say("Sehe nach, was davon kaputt sein kann …")
            rows, pair, book = vanillafix.broken(found, mod), f"{old.build or old.version} → {new.build or new.version}", vanillafix.book(app)
            before = book.before(pair, version)
            book.keep(pair, version, rows, old.version, new.version)
            return found, len(files), old.version, new.version, rows, before
        version = rp.mod_hash(app.version)
        self._work("Vergleiche die Fassungen …", job, self._compared)

    def _compared(self, got):
        self.found, files, old, new, self.broken, before = got
        self.names = old, new
        self.done, stay, fresh = vanillafix.since(before, self.broken)
        self.total = f"{old} → {new}: {files} Dateien geändert. Jeder Treffer ist ein Hinweis und kein Fehler."
        if before:
            self.total = " ".join((tr(self.total), tr(f"Seit Mod-Version {before.get('mod') or '?'} vom {before.get('date', '')}: {len(self.done)} erledigt, {stay} geblieben, {fresh} neu.")))
        self.fill()

    def fill(self):
        """Zeilen neu, ohne noch einmal zu vergleichen."""
        if not self.found:
            return
        self.tree.delete(*self.tree.get_children())
        self.rows, cases_ = {}, self.app.known_cases

        def group(gid: str, title: str, items: list, open_: bool):
            """items: (Name, Werte, Änderung oder None)"""
            named = [(*x, vanillafix.known(x[0], cases_)) for x in items[:MANY]]
            shown = [x for x in named if not (self.var_known.get() and x[3])]
            top = self.tree.insert("", "end", iid=gid, text=f"{tr(title)} ({len(items) - len(named) + len(shown)})", open=open_)
            for n, (name, values, c, case) in enumerate(shown):
                iid = f"{gid}|{n}"
                if c is not None:
                    self.rows[iid] = c
                self.tree.insert(top, "end", iid=iid, text=name, values=(*values, case.title[:80] if case else ""))
        group("broken", self.BROKEN, [(r.name, (tr(r.kind), tr(r.change.state), r.change.file, r.why), dataclasses.replace(r.change, hint=r.why)) for r in self.broken], True)
        if self.done:
            group("done", self.DONE, [(str(i.get("name")), (tr(str(i.get("kind"))), "✓", str(i.get("file")), str(i.get("why"))), None) for i in self.done], False)
        for g in GROUPS:
            group(g, g, [(plain(c.name), (tr(c.kind), tr(c.state), c.file, c.hint), c) for c in self.found[g]], False)
        self.lbl.configure(text=self.total)
        self.btn_midas.configure(state="normal" if self.broken else "disabled")
        self.show()
        self.look()

    def midas(self):
        import sweep
        win = sweep.show(self.app)
        if not self.app._busy:
            win.cmb_area.current(list(sweep.AREAS).index("update"))
            win.load()
            win.saves_changed()

    def chosen(self) -> list[modnews.Change]:
        return [self.rows[i] for i in self.tree.selection() if i in self.rows]

    def show(self):
        sel = self.chosen()
        self.btn_case.configure(state="normal" if sel and not self.app.locked else "disabled")
        self.app._set_text(self.txt, sel[0].diff()[:60000] if len(sel) == 1 else "")

    def make(self):
        app, sel = self.app, self.chosen()
        if not sel or app.locked:
            return
        try:
            app.CASES.mkdir(exist_ok=True)
            f = app.CASES / f"{cs.new_id(app.CASES)}.json"
            caseflow.write(f, draft(sel, *self.names, rp.mod_hash(app.version), app.edition))
        except OSError as exc:
            self.lbl.configure(text=f"Nicht gespeichert: {exc}")
            return
        app.refresh_cases()
        app.cases_page.fill()
        self.fill()                                          # „Vielleicht schon in“ nennt ihn jetzt
        self.lbl.configure(text="1 Entwurf angelegt. Er steht in „Meldungen“.")


def show(app) -> Window:
    win = getattr(app, "_vanilla", None)
    if win and win.winfo_exists():
        win.lift()
        return win
    win = app._vanilla = Window(app)
    return win


import vanillafix  # noqa: E402 – braucht selbst die Funktionen von hier

"""
Nach dem Spielen: Was hat die Partie hinterlassen? Neue Meldungen im error.log, der letzte Spielstand, neue Screenshots.

  Watch     sieht nur in der Liste der laufenden Programme nach, ob Stellaris da ist. Am Spiel selbst wird nichts angefasst
  collect   sammelt nach dem Ende, was seit dem Start dazugekommen ist
  Window    kurze Übersicht, ein Klick macht daraus einen Entwurf. Der offene Fall bleibt, wie er ist
"""
from __future__ import annotations

import os
import threading
import time
import tkinter as tk
from dataclasses import dataclass, field, replace
from pathlib import Path
from tkinter import ttk

import caseflow
import cases as cs
import errorhelp
import errorlog as el
import gamecrash
import gamelogs
import places
import report as rp
import refuse
import winhelp
from lang import tr

OPTION = "after_game"
EVERY = 15000                                   # Millisekunden zwischen zwei Blicken
SHOTS = (".png", ".jpg", ".jpeg", ".webp")
FEW = 5                                         # so viele Meldungen stehen im Entwurf wörtlich


@dataclass
class Left:
    """Was von der Partie übrig ist."""
    start: float
    end: float
    errors: list[el.Entry] = field(default_factory=list)       # noch nie gesehene Meldungen
    first: bool = False                                        # erstes ausgewertetes Log: Was neu ist, lässt sich noch nicht sagen
    log: Path | None = None
    version: str = ""
    save: Path | None = None
    info: rp.SaveInfo | None = None
    shots: list[Path] = field(default_factory=list)
    crash: gamecrash.Crash | None = None                       # der neueste seit dem Start

    @property
    def empty(self) -> bool:
        return not (self.errors or self.save or self.shots or self.crash)


def picture_folders(log_dir: Path) -> list[Path]:
    """Screenshots des Spiels (F11) und die von Windows (Win + Druck, Win + Shift + S)."""
    roots = [Path.home() / "Pictures"] + [Path(os.environ[k]) / name for k in ("OneDrive",) if os.environ.get(k) for name in ("Pictures", "Bilder")]
    return [log_dir.parent / "screenshots"] + [r / name for r in roots for name in ("Screenshots", "Bildschirmfotos")]


def new_shots(folders: list[Path], start: float, end: float) -> list[Path]:
    found = {}
    for d in folders:
        try:
            for f in d.iterdir():
                if f.suffix.lower() in SHOTS and start <= (at := f.stat().st_mtime) <= end:
                    found[f.resolve()] = at
        except OSError:
            continue
    return sorted(found, key=found.get)


def new_errors(log: Path, start: float, seen: set[str]) -> tuple[list[el.Entry], bool]:
    """(Meldungen, die es in keinem früheren Log gab; ist es das erste?). seen: Kennungen aus den gemerkten Ständen."""
    if not log.is_file() or log.stat().st_mtime < start:
        return [], False
    known = set(seen)
    for f in el.error_logs(log.parent)[1:11]:                  # Sicherungen, die noch in keinem Stand stecken
        try:
            if f.stat().st_mtime < start:
                known |= {e.id for g in el.read(f) for e in g.entries}
        except OSError:
            continue
    if not known:
        return [], True
    return [e for g in el.read(log) for e in g.entries if e.id not in known], False


def collect(start: float, end: float, log_dir: Path, save_root: Path, stands: el.Stands, versions: el.LogVersions, folders: list[Path] | None = None) -> Left:
    left = Left(start, end)
    log = log_dir / "error.log"
    seen = {i for f in stands.folder.glob("log_*.json") for i in stands._load(f).get("ids", {})}
    try:
        left.errors, left.first = new_errors(log, start, seen)
        if log.is_file() and log.stat().st_mtime >= start:
            left.log, left.version = log, versions.of(log)
            el.evaluate(log, log_dir, stands, versions)         # merkt sich die Meldungen: Beim nächsten Mal sind sie nicht mehr neu
    except OSError:
        pass
    left.errors.sort(key=lambda e: (not e.refs, -e.count))
    save = next(iter(rp.newest_saves(save_root, 1)), None)
    if save and save.stat().st_mtime >= start:
        left.save, left.info = save, rp.read_save(save)
    left.crash = next((c for c in gamecrash.listed(log_dir) if c.at >= start), None)
    left.shots = new_shots(picture_folders(log_dir) if folders is None else folders, start, end)
    return left


def keep_logs(app, late: bool = False, running=None) -> None:
    """Logs der letzten Partie sichern, im Hintergrund. late: beim eigenen Start nachholen, solange Stellaris sie noch nicht geleert hat."""
    if not app.cfg.get(gamelogs.OPTION, True) or not app.cfg.get("log_dir") or late and (running or (lambda: winhelp.running("stellaris.exe")))():
        return
    mod = "" if late else rp.mod_hash(app.version)           # später kann längst eine andere Fassung da sein
    log_dir, saves, store, limit = Path(app.cfg["log_dir"]), app.save_root, gamelogs.Store(app.app_dir / gamelogs.FOLDER), app.cfg.get(gamelogs.LIMIT)

    def work():
        try:
            got, size = store.keep(log_dir, saves, mod), store.size()
        except OSError as exc:
            app.q.put(("info", f"Die Spiel-Logs ließen sich nicht sichern: {exc}"))
            return
        if got:
            app.q.put(("info", "Spiel-Logs gesichert." if not limit or size <= limit * 1024 ** 3 else f"Spiel-Logs gesichert. Zusammen belegen sie mehr als {limit} GB, aufräumen geht unter ⚙ Einstellungen, „Spiel-Logs“."))
    threading.Thread(target=work, daemon=True).start()


class Watch:
    """Läuft das Spiel? Gefragt wird nur die Programmliste von Windows."""

    def __init__(self, app, running=None):
        self.app, self.running = app, running or (lambda: winhelp.running("stellaris.exe"))
        self.start = 0.0                        # seit wann es läuft, 0 = läuft nicht

    def run(self):
        try:
            self.look()
        finally:
            self.app.after(EVERY, self.run)

    def look(self):
        app = self.app
        if not (app.cfg.get(OPTION, True) or app.cfg.get(gamelogs.OPTION, True)):
            self.start = 0.0
            return
        on, now = self.running(), time.time()
        if on and not self.start:
            self.start = self.began(now)
            app.activity.note("Spiel", "Stellaris läuft")
        elif not on and self.start:
            start, self.start = self.start, 0.0
            app.activity.note("Spiel", "Stellaris ist beendet")
            app.after(4000, lambda: keep_logs(app))            # Log und Spielstand sind dann fertig geschrieben
            if app.cfg.get(OPTION, True):
                app.after(4000, lambda: self.gather(start, now))

    def began(self, now: float) -> float:
        """Lief das Spiel schon vor dem Werkzeug, verrät system.log den Beginn: Stellaris schreibt es beim Start."""
        try:
            at = (Path(self.app.cfg["log_dir"]) / "system.log").stat().st_mtime
        except (OSError, KeyError):
            return now - EVERY / 1000
        return at - 60 if now - 12 * 3600 < at < now else now - EVERY / 1000

    def gather(self, start: float, end: float):
        app = self.app
        log_dir, saves, stands = Path(app.cfg.get("log_dir", "")), app.save_root, app.stands
        mod, installed, played = Path(app.var_mod.get()), rp.mod_hash(app.version), app.played()

        def work():
            try:
                left = collect(start, end + 10, log_dir, saves, stands, el.LogVersions(mod, installed, played))
            except Exception as exc:  # noqa: BLE001 – nur eine Zugabe, darf nie stören
                app.q.put(("info", f"Übersicht nach dem Spielen nicht möglich: {exc}"))
                return
            app.q.put(("callback", lambda: show(app, left)))
        threading.Thread(target=work, daemon=True).start()


def show(app, left: Left):
    if left.empty:
        app.var_info.set("Nach dem Spielen: nichts Neues, kein Spielstand und keine Screenshots seit dem Start.")
    elif app.mode == "anfaenger":                              # dort gibt es keine Liste der Entwürfe
        app.var_info.set("Stellaris ist abgestürzt. Als Art des Fehlers „Absturz“ wählen, dann lässt sich der Absturzbericht anhängen." if left.crash else "Stellaris ist beendet.")
    else:
        Window(app, left)


# --------------------------------------------------------------------------
# Entwurf
# --------------------------------------------------------------------------

def draft(left: Left, errors: list[el.Entry], game: str, edition: str, version: str, system: str) -> dict:
    code = lambda t: "`" + t.replace("`", "'").replace("\n", " ")[:600] + "`"
    lines = [tr("Nach dem Spielen am") + time.strftime(" %d.%m.%Y, %H:%M", time.localtime(left.start)) + time.strftime("–%H:%M", time.localtime(left.end))]
    if errors:
        lines += ["", tr("Neu im error.log:")] + ["- " + code(e.text) + (f"\n  {tr('Bedeutung:')} {tr(told)}" if (told := errorhelp.explain(e.text)[0]) else "") for e in errors[:FEW]] + ([f"- … (+{len(errors) - FEW})"] if len(errors) > FEW else [])
    if left.crash:
        lines += ["", tr("Stellaris ist abgestürzt:") + " " + left.crash.when]
    title = f"error.log: {errors[0].text.splitlines()[0]}"[:90] if errors else ""
    refs = list(dict.fromkeys(f for e in errors for f, _ in e.refs))
    return {"when": time.strftime("%Y-%m-%d %H:%M"), "title": f"{tr('Stellaris ist abgestürzt:')} {left.crash.when}" if left.crash else title or lines[0], "desc": "\n".join(lines), "status": "Entwurf",
            "log_ids": {"log " + e.id: e.text.split("\n")[0][:80] for e in errors[:300]},
            "bugreport": {"edition": edition, "kind": "crash" if left.crash else "", "vars": {"title": title, "what_where": "error.log" + (f", {refs[0]}" if refs else "") if errors else "",
                                                       "mod_version": left.version or version, "game_version": game, "system": system}, "txt": {}}}


class Window(tk.Toplevel):
    """Übersicht. Alles ist angehakt, abwählen geht vor dem Anlegen."""

    def __init__(self, app, left: Left):
        super().__init__(app)
        self.app, self.left = app, left
        self.title("Nach dem Spielen")
        s = app.scale
        places.remember(app, self, "after_game", (int(820 * s), int(520 * s)))
        self.minsize(int(520 * s), int(340 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        minutes = max(1, round((left.end - left.start) / 60))
        ttk.Label(f, text=f"Stellaris ist beendet. Gespielt: {minutes // 60} h {minutes % 60} min.", style="Head.TLabel").pack(anchor="w")
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="→ Entwurf anlegen", style="Accent.TButton", command=self.make)
        self.btn.pack(side="right")
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right", padx=8)
        self.var_on = tk.BooleanVar(self, True)
        ttk.Checkbutton(low, text="Nach dem Spielen zeigen", variable=self.var_on, command=lambda: app.set_option(OPTION, bool(self.var_on.get()))).pack(side="left")

        self.var_crash = tk.BooleanVar(self, bool(left.crash))
        if left.crash:
            ttk.Checkbutton(f, variable=self.var_crash, text="💥 " + tr("Stellaris ist abgestürzt:") + f" {left.crash.when}. " + tr("Absturzbericht anhängen")).pack(anchor="w", pady=(8, 0))
        self.var_save, self.var_shots = tk.BooleanVar(self, bool(left.save)), []
        if left.save:
            i = left.info
            ttk.Checkbutton(f, variable=self.var_save, text=tr("Letzter Spielstand:") + " " + "  ·  ".join(x for x in (left.save.name, i and i.empire, i and i.date) if x)).pack(anchor="w", pady=(8, 0))
        if left.shots:
            ttk.Label(f, text="Neue Screenshots:").pack(anchor="w", pady=(8, 0))
            for p in left.shots[-6:]:
                v = tk.BooleanVar(self, True)
                self.var_shots.append((v, p))
                ttk.Checkbutton(f, variable=v, text=f"{p.name}  ·  {time.strftime('%H:%M', time.localtime(p.stat().st_mtime))}").pack(anchor="w", padx=(16, 0))
            if len(left.shots) > 6:
                ttk.Label(f, text=f"… und {len(left.shots) - 6} ältere", style="Muted.TLabel").pack(anchor="w", padx=(16, 0))
        n = len(left.errors)
        ttk.Label(f, text="error.log: erste Auswertung. Ab der nächsten Partie zeigt das Werkzeug, was neu ist." if left.first else
                  "error.log: keine neuen Meldungen." if not n else f"error.log: {n} neue Meldungen. Markierte kommen in den Entwurf (Strg + Klick für mehrere).").pack(anchor="w", pady=(8, 2))
        self.tree = None
        if n:
            self.lbl_told = app._wrapped(ttk.Label(f, text="Eine Zeile anklicken: Bekannte Meldungen werden hier erklärt."))
            self.lbl_told.pack(side="bottom", fill="x", pady=(6, 0))
            self.tree = app._tree(f, (("n", "Anzahl", 70, False), ("text", "Meldung", 470, True), ("worth", "Lohnt sich ein Entwurf?", 230, False)))
            told = [errorhelp.explain(e.text) for e in left.errors[:300]]
            for k, e in enumerate(left.errors[:300]):
                self.tree.insert("", "end", iid=str(k), values=(e.count, e.text.split("\n")[0], tr(told[k][1])))
            self.tree.selection_set([str(k) for k, (_, worth) in enumerate(told) if worth != errorhelp.NO][:FEW])      # was sich nicht lohnt, ist nicht vorgewählt
            self.tree.bind("<<TreeviewSelect>>", lambda e: self.explain())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()

    def explain(self):
        """Die zuletzt angeklickte Meldung in einfachen Worten."""
        at = self.tree.focus() or next(iter(self.tree.selection()), "")
        if not at:
            return
        told, worth = errorhelp.explain(self.left.errors[int(at)].text)
        self.lbl_told.configure(text=f"{tr(told)} {tr('Lohnt sich ein Entwurf?')} {tr(worth)[:1].upper()}{tr(worth)[1:]}." if told else
                                "Diese Meldung kennt das Werkzeug nicht. Sie steht so da, wie das Spiel sie geschrieben hat.")

    def make(self):
        """Entwurf anlegen, ohne den offenen Fall anzufassen."""
        app, left = self.app, self.left
        errors = [left.errors[int(i)] for i in self.tree.selection()] if self.tree else []
        files = [p for v, p in self.var_shots if v.get() and p.is_file()]
        save = left.save if self.var_save.get() and left.save and left.save.is_file() else None
        crash = left.crash if self.var_crash.get() else None
        if not (errors or files or save or crash):
            refuse.why(app, "Es ist nichts ausgewählt.")
            return
        app.CASES.mkdir(exist_ok=True)
        cid = cs.new_id(app.CASES)
        try:
            caseflow.write(app.CASES / f"{cid}.json", draft(replace(left, crash=crash), errors, rp.game_version(Path(app.var_game.get())), app.edition, rp.mod_hash(app.version), app.report_page.system_here()))
        except OSError as exc:
            app.var_info.set(f"Der Entwurf ließ sich nicht anlegen: {exc}")
            return
        app.activity.note("Fall", f"nach dem Spielen angelegt: {cid}")

        def work():
            try:
                failed = app.files.sync(cid, files + ([save] if save else []))
            except OSError as exc:
                failed = [str(exc)]
            app.q.put(("callback", lambda: attach(app, cid, files, save, failed, crash)))
        threading.Thread(target=work, daemon=True).start()
        self.destroy()


def attach(app, cid: str, pics: list[Path], save: Path | None, failed: list[str], crash: gamecrash.Crash | None = None):
    with caseflow.at(app, cid) as place:                       # er kann inzwischen offen oder gelöscht sein
        if place.gone:
            return
        for p in pics:
            app.set_image(p, auto_read=False)
            app.report_page.add_shot(p)
        if save:
            app.report_page.add_save(save)
    if not place.other:
        app.save_case()
    app.refresh_cases()
    app.cases_page.fill()
    app.var_info.set("Entwurf angelegt. Er steht oben in „Meldungen“." + (f" Nicht kopiert: {', '.join(failed)}" if failed else ""))
    if crash:
        gamecrash.attach(app, crash, cid)

"""
Welche Ordner mit STNH gibt es hier, und was sind sie? Das Fenster zeigt alle mit einem Vorschlag (whichmod.py), festgelegt wird es vom Menschen.

  show      über ⚙ Einstellungen, „Ordner“
  at_start  beim ersten Start, nur wenn etwas nicht eindeutig ist
"""
from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import locate
import places
import refuse
import role
import settings
import whichmod
from lang import tr

SKIP = "-"                                       # „Nicht benutzen“
CHOICES = {whichmod.PUBLIC: "Veröffentlichte Fassung", whichmod.BETA: "Beta", whichmod.RELEASE: "Zum Veröffentlichen", whichmod.DEV: "Entwicklungsstand", SKIP: "Nicht benutzen"}


def entered(cfg: dict) -> tuple:
    return tuple(p for k in whichmod.FOLDER.values() if settings.folder_ok(p := str(cfg.get(k) or ""), "common"))


def at_start(app, look=whichmod.look) -> None:
    """Sucht neben dem Fenster. Ist alles eindeutig, merkt man davon nichts."""
    def work():
        rows = look(locate.documents())
        if whichmod.unclear(rows):
            app.q.put(("callback", lambda: show(app, rows)))
    threading.Thread(target=work, daemon=True).start()


def show(app, rows: list[whichmod.Found] | None = None) -> "Window":
    win = getattr(app, "_folders_found", None)
    if win and win.winfo_exists():
        win.lift()
        return win
    win = app._folders_found = Window(app, rows)
    return win


class Window(tk.Toplevel):
    def __init__(self, app, rows: list[whichmod.Found] | None):
        super().__init__(app)
        self.app, self.rows, self.want, self.run = app, [], {}, 0
        self.title("Gefundene Ordner der Mod")
        s = app.scale
        places.remember(app, self, "folders", (int(900 * s), int(440 * s)))
        self.minsize(int(620 * s), int(380 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Diese Kopien von STNH liegen auf deinem PC. Bitte sieh nach, ob der Vorschlag stimmt. Aus der veröffentlichten Fassung und der Beta entstehen Berichte. Der Entwicklungsstand ist nicht öffentlich, er dient nur zum Vergleichen.")).pack(fill="x", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="✓ Übernehmen", style="Accent.TButton", command=self.save)
        self.btn.pack(side="left")
        self.btn_look = ttk.Button(low, text="↻ Neu suchen", command=self.look)
        self.btn_look.pack(side="left", padx=8)
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.lbl = app._wrapped(ttk.Label(f, style="Muted.TLabel"))
        self.lbl.pack(side="bottom", fill="x", pady=(8, 0))
        pick = ttk.Frame(f)
        pick.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Label(pick, text="Der markierte Ordner ist:").pack(side="left")
        self.cmb = ttk.Combobox(pick, state="readonly", width=26, values=[tr(x) for x in CHOICES.values()])
        self.cmb.log_name = "Der markierte Ordner ist"
        self.cmb.pack(side="left", padx=8)
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.choose())
        self.tree = app._tree(f, (("kind", "Das ist", 190, False), ("version", "Version", 100, False), ("when", "Letzter Stand", 140, False), ("root", "Ordner", 420, True)), name="folders")
        self.tree.log_ids = True                             # Pfade gehören nicht ins Protokoll
        self.tree.configure(selectmode="browse", height=5)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.picked())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.look() if rows is None else self.take(rows)

    # ---------- Suchen ----------
    def look(self):
        """Neu suchen. Git-Verläufe können groß sein, darum neben dem Fenster."""
        self.run += 1
        app, run, extra = self.app, self.run, entered(self.app.cfg)
        self.lbl.configure(text="Sehe nach …")
        self.btn.configure(state="disabled")
        self.btn_look.configure(state="disabled")

        def work():
            rows = whichmod.look(locate.documents(), extra, fresh=True)
            app.q.put(("callback", lambda: self.winfo_exists() and run == self.run and self.take(rows)))
        threading.Thread(target=work, daemon=True).start()

    def take(self, rows: list[whichmod.Found]):
        """Bei zwei Kopien derselben Fassung bekommt nur die eingestellte den Vorschlag, sonst keine: Welche gilt, sagt der Mensch."""
        self.rows, self.want = rows, {}
        cfg = self.app.cfg
        for f in rows:
            same = [x for x in rows if x.kind == f.kind and x.kind]
            used = next((x for x in same if locate.key(cfg.get(whichmod.FOLDER[f.kind]) or "?") == locate.key(x.root)), None) if f.kind else None
            self.want[str(f.root)] = f.kind if len(same) == 1 or f is used else SKIP if used else whichmod.UNKNOWN
        self.btn_look.configure(state="normal")
        self.fill()
        if rows:
            open_ = next((n for n, f in enumerate(rows) if not self.want[str(f.root)]), 0)
            self.tree.selection_set(str(open_))
        else:
            self.lbl.configure(text="Nichts gefunden. Den Ordner kannst du unter ⚙ Einstellungen, „Ordner“ selbst wählen.")

    def name(self, f: whichmod.Found) -> str:
        want = self.want[str(f.root)]
        return tr(CHOICES[want]) if want in CHOICES else "❓ " + tr(whichmod.NAMES[f.kind] if f.kind else "Bitte wählen")

    def fill(self):
        chosen = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        for n, f in enumerate(self.rows):
            self.tree.insert("", "end", iid=str(n), values=(self.name(f), f.version, whichmod.day(f.when), str(f.root)))
        if chosen and self.tree.exists(chosen[0]):
            self.tree.selection_set(chosen[0])
        self.btn.configure(state="normal" if self.rows else "disabled")

    def picked(self):
        if sel := self.tree.selection():
            f = self.rows[int(sel[0])]
            want = self.want[str(f.root)]
            self.cmb.set(tr(CHOICES[want]) if want in CHOICES else "")
            self.lbl.configure(text=(tr("Vorschlag") + f": {tr(whichmod.NAMES[f.kind])}. " if f.kind else "") + tr(f.why))

    def choose(self):
        if sel := self.tree.selection():
            self.want[str(self.rows[int(sel[0])].root)] = list(CHOICES)[self.cmb.current()]
            self.fill()

    # ---------- Übernehmen ----------
    def save(self):
        app = self.app
        got: dict[str, list[Path]] = {}
        for f in self.rows:
            got.setdefault(self.want[str(f.root)], []).append(f.root)
        for kind, name in CHOICES.items():
            if kind != SKIP and len(got.get(kind, ())) > 1:
                refuse.why(app, f"Zwei Ordner sind als „{tr(name)}“ eingetragen. Bitte stelle einen davon auf „Nicht benutzen“.")
                self.lbl.configure(text=f"Zwei Ordner sind als „{tr(name)}“ eingetragen. Bitte stelle einen davon auf „Nicht benutzen“.")
                return
        if app.take_folders({k: str(v[0]) for k, v in got.items() if k in whichmod.FOLDER}, [str(p) for p in got.get(SKIP, ())]):
            self.destroy()

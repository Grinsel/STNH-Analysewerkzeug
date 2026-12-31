"""
Fenster zum Verlauf über mehrere Spielstände (timeline.py): wählen, auswerten, Gruppen vergleichen. Nur lesen, ohne KI, jederzeit anzuhalten.
Es ist immer nur ein Spielstand im Speicher, sie sind groß. Solange Stellaris läuft, startet nichts.
"""
from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

import flow
import places
import timeline as tl
import winhelp
from lang import tr


class Window(tk.Toplevel):
    def __init__(self, win):
        """win: das Fenster von MIDAS. Funde stehen danach dort."""
        super().__init__(win)
        self.win, self.app, self.paths, self.points, self.found, self.gaps = win, win.app, [], [], [], []
        self.busy = self.stop = False
        app, s = win.app, win.app.scale
        self.title("Verlauf über Spielstände")
        places.remember(app, self, "timeline", (int(1080 * s), int(680 * s)))
        self.minsize(int(760 * s), int(460 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Mehrere Spielstände desselben Spiels wählen. Das Werkzeug vergleicht, was bei jedem Reich über die Jahre passiert. Es liest nur, ohne KI.")).pack(fill="x")
        bar = ttk.Frame(f)
        bar.pack(fill="x", pady=(8, 4))
        self.btn_pick = ttk.Button(bar, text="Spielstände wählen …", command=self.pick)
        self.btn_pick.pack(side="left")
        self.btn = ttk.Button(bar, text="▶ Auswerten", style="Accent.TButton", command=self.run, state="disabled")
        self.btn.pack(side="left", padx=6)
        self.btn_stop = ttk.Button(bar, text="⏹ Anhalten", style="Stop.TButton", command=self.halt, state="disabled")
        self.btn_stop.pack(side="left")
        ttk.Label(bar, text="Auch nach dieser Flagge vergleichen:").pack(side="left", padx=(14, 4))
        self.var_flag = tk.StringVar(self)
        self.ent = ttk.Entry(bar, textvariable=self.var_flag, width=26)
        self.ent.pack(side="left")
        self.ent.bind("<Return>", lambda e: self.compare())
        flow.Wrap(bar, s)
        self.lbl = app._wrapped(ttk.Label(f, style="Muted.TLabel"))
        self.lbl.pack(fill="x")
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.btn_own = ttk.Button(low, text="Markierte Reiche mit den übrigen vergleichen", command=self.own, state="disabled")
        self.btn_own.pack(side="left")
        self.txt = app._textbox(f, height=9)
        self.txt.master.pack(side="bottom", fill="x", pady=(8, 0))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.tree = app._tree(f, (("realm", "Reich", 230, True), ("group", "Reichsart", 150, False), ("origin", "Herkunft", 190, True), ("kind", "Was", 190, False), ("when", "Wann", 170, False), ("what", "Einzelheiten", 170, True)), name="timeline", picks=("group", "origin", "kind", "what"), count=True)
        self.tree.log_ids = True                             # Namen von Reichen gehören nicht ins Protokoll
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()

    def destroy(self):
        self.stop = True
        super().destroy()

    def look(self):
        self.btn.configure(state="normal" if len(self.paths) > 1 and not self.busy else "disabled")
        self.btn_pick.configure(state="disabled" if self.busy else "normal")
        self.btn_stop.configure(state="normal" if self.busy and not self.stop else "disabled")
        self.btn_own.configure(state="normal" if self.points and self.tree.selection() and not self.busy else "disabled")

    def pick(self):
        got = filedialog.askopenfilenames(parent=self, title="Spielstände wählen", initialdir=str(self.app.save_root), filetypes=[(tr("Spielstand"), "*.sav")])
        if got:
            self.choose([Path(p) for p in got])

    def choose(self, paths: list[Path]):
        self.paths = paths
        self.lbl.configure(text="Bitte mindestens zwei Spielstände desselben Spiels wählen." if len(paths) < 2 else f"{len(paths)} Spielstände gewählt.")
        self.look()

    def halt(self):
        self.stop = True
        self.lbl.configure(text="Hält nach diesem Spielstand an …")
        self.look()

    def run(self):
        if self.busy or len(self.paths) < 2:
            return
        if winhelp.running("stellaris.exe"):
            self.lbl.configure(text="Stellaris läuft gerade. Bitte zuerst beenden, Spielstände sind groß.")
            return
        self.busy, self.stop = True, False
        self.look()
        app, paths = self.app, list(self.paths)

        def say(text: str):
            app.q.put(("callback", lambda: self.winfo_exists() and self.lbl.configure(text=text)))

        def work():
            points, bad, why = [], 0, ""
            try:
                for n, p in enumerate(paths, 1):
                    if self.stop:
                        break
                    say(f"Lese Spielstand {n} von {len(paths)} …")
                    try:
                        points.append(tl.read(p))
                    except ValueError:
                        bad += 1
                if len(points) < 2:
                    why = "Angehalten." if self.stop else "Es ließen sich weniger als zwei Spielstände lesen."
                else:
                    points = tl.in_line(points)
            except tl.Other as exc:
                points, why = [], str(exc)
            except Exception as exc:  # noqa: BLE001
                points, why = [], f"Das ging nicht: {exc}"
            app.q.put(("callback", lambda: self.winfo_exists() and self.done(points, bad, why)))
        threading.Thread(target=work, daemon=True).start()

    def done(self, points: list, bad: int, why: str):
        halted, self.busy, self.stop = self.stop, False, False
        if why:
            self.lbl.configure(text=why)
            self.look()
            return
        self.points, self.found = points, tl.signs(points)
        self.fill()
        text = [f"{len(points)} Spielstände, {points[0].date} bis {points[-1].date}, {len(points[-1].realms)} Reiche."]
        text += ["Vorher angehalten, der Rest fehlt."] * halted + [f"Nicht lesbar: {bad}."] * bool(bad)
        if gaps := tl.holes(points):
            text.append(f"Mehr als 10 Jahre liegen zwischen: {', '.join(gaps)}. Dort kann ein Bankrott fehlen.")
        self.lbl.configure(text=" ".join(tr(x) for x in text))
        self.compare()

    def fill(self):
        last = lambda i: next(p.realms[i] for p in reversed(self.points) if i in p.realms)
        self.tree.delete(*self.tree.get_children())
        for n, s in enumerate(sorted(self.found, key=lambda s: (tl.KINDS.index(s.kind), s.until, int(s.realm)))):
            r = last(s.realm)
            self.tree.insert("", "end", iid=f"{n}|{s.realm}", values=(r.name, tr(r.kind), r.origin, tr(s.kind), tr(tl.told(s)), s.what))
        self.look()

    def compare(self, more: list | None = None):
        """Gruppen vergleichen und die Funde nach MIDAS geben."""
        if not self.points:
            return
        self.gaps = tl.every(self.points, self.found, self.var_flag.get().strip()) + (more or [])
        self.app._set_text(self.txt, "\n".join(f"{tr(g.group)}: {tr(g.kind)}{f' ({g.what})' if g.what else ''}, {tr(tl.told(tl.Sign(g.kind, '', g.since, g.until)))}: {tr(g.numbers)}" for g in self.gaps)
                           or tr("Keine Gruppe hebt sich deutlich von den übrigen Reichen ab."))
        try:
            tl.keep(self.points, self.gaps, tl.FILE)
        except OSError as exc:
            self.lbl.configure(text=f"Das ging nicht: {exc}")
            return
        self.win.saves_changed()

    def own(self):
        inside = {i.partition("|")[2] for i in self.tree.selection()}
        self.compare(tl.versus(self.points, self.found, "eigene Auswahl", inside))

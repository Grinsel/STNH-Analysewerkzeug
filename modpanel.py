"""
„Meine Fassungen der Mod“ in den Einstellungen, Bereich „Ordner“: aufnehmen, suchen, benennen, sagen, was es ist, und auswählen, woraus Berichte entstehen (modlist.py).

  Panel     die Tabelle mit ihren Knöpfen. Jede Änderung wirkt sofort
  Search    alle Kopien von STNH unter einem Ordner, mit Haken. Läuft neben dem Fenster und lässt sich abbrechen
  at_start  nach dem ersten Start: Was feststeht, kommt von selbst in die Liste. Ist etwas offen, geht der Bereich auf. Anfänger bekommen davon nichts zu sehen
  settle    für Anfänger: die Fassung nehmen, die im Launcher eingeschaltet ist, sonst Beta, sonst Workshop
"""
from __future__ import annotations

import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

import flow
import locate
import modlist
import places
import refuse
import tables
import whichmod
from lang import tr
from tips import CellTip, tip


def tail(path: str, most: int = 60) -> str:
    """Das Ende eines langen Pfads, daran sind die Ordner zu unterscheiden."""
    return path if len(path) <= most else "…" + path[-most:]


def new_ones(cfg: dict, found: list[whichmod.Found]) -> dict[str, str]:
    """Gefundene Ordner, die noch nicht in der Liste stehen und nicht von Hand herausgenommen sind. Unsicheres bekommt keine Art."""
    have, out = modlist.rows(cfg), cfg.get(modlist.OUT) if isinstance(cfg.get(modlist.OUT), list) else []
    return {str(f.root): f.kind if f.sure else whichmod.UNKNOWN for f in found if not modlist.find(have, f.root) and locate.key(f.root) not in out}


def settle(app, found: list[whichmod.Found], active: list[Path]) -> list[str]:
    """Ergebnis: Ordner, zu denen es eine Frage braucht, weil sonst keine Fassung übrig ist. Was nach dem Entwicklungsstand aussieht, ist nie dabei."""
    on = {locate.key(p) for p in active}
    used = [x["path"] for x in modlist.rows(app.cfg) if x["kind"] in modlist.USED and locate.is_mod(Path(x["path"]))]
    if used:
        now = app.cfg.get("mod_root") or ""
        if (want := next((p for p in used if locate.key(p) in on), "")) and locate.key(now or "?") not in on:
            app.set_folder("mod_root", want)
        return []
    open_ = [f for f in found if not f.sure and f.kind != whichmod.DEV and not whichmod.set_apart(f.root) in (whichmod.DEV, whichmod.RELEASE)]
    return [str(f.root) for f in sorted(open_, key=lambda f: (locate.key(f.root) not in on, -f.when))]


def at_start(app, look=whichmod.look) -> None:
    def work():
        docs = locate.documents()
        found, active = look(docs), locate.active(docs)
        app.q.put(("callback", lambda: done(found, active)))

    def done(found, active):
        if new := new_ones(app.cfg, found):
            app.set_mods(new)
        if app.mode == "anfaenger":
            app.beginner.unclear = settle(app, found, active)
            app.beginner.go(app.beginner.step)
            return
        if any(not x["kind"] for x in modlist.rows(app.cfg)):
            app.show_settings("folders")
    threading.Thread(target=work, daemon=True).start()


class Panel(ttk.Frame):
    COLUMNS = (("used", "", 34, False), ("name", "Name", 130, True), ("kind", "Was ist es?", 160, False), ("version", "Version", 85, False), ("when", "Stand vom", 105, False), ("root", "Ordner", 180, True))

    def __init__(self, parent, app, changed=lambda: None):
        super().__init__(parent)
        self.app, self.changed, self.facts, self.run = app, changed, {}, 0
        s = app.scale
        app._wrapped(ttk.Label(self, style="Muted.TLabel", text="Berichte entstehen nur aus Beta und Veröffentlicht. Alles andere, auch ein Ordner ohne Angabe, gilt als nicht öffentlich und dient nur zum Vergleichen.")).pack(fill="x", pady=(0, 4))
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 4))
        tip(ttk.Button(top, text="＋ Ordner …", style="Accent.TButton", command=self.add), "Nimmt einen Ordner mit STNH in die Liste auf, so oft du willst. Am Ordner ändert sich nichts.").pack(side="left")
        tip(ttk.Button(top, text="＋ Alle in einem Ordner suchen …", command=self.search), "Sucht unter einem Ordner nach allen Kopien von STNH. Du hakst an, was in die Liste soll.").pack(side="left", padx=6)
        self.var = tk.StringVar(self)
        ent = ttk.Entry(top, textvariable=self.var, width=18)
        ent.log_name = "Suche in den Fassungen"
        ent.pack(side="right")
        ttk.Label(top, text="Suche:").pack(side="right", padx=(0, 4))
        self.var.trace_add("write", lambda *_: self.fill())
        low = ttk.Frame(self)
        low.pack(side="bottom", fill="x", pady=(4, 0))
        self.btn_kind = tip(ttk.Menubutton(low, text="Was ist es?"), "Sagt für alle markierten Zeilen, was sie sind. Mehrere markierst du mit Strg oder Umschalt.")
        self.btn_kind.menu = tables.new_menu(self.btn_kind)
        self.btn_kind.menu.configure(postcommand=lambda: self.fill_kinds(self.btn_kind.menu))
        self.btn_kind.configure(menu=self.btn_kind.menu)
        self.btn_kind.pack(side="left")
        self.btn_use = tip(ttk.Button(low, text="✓ Hieraus berichten", command=self.use), "Fehlersuche und Berichte lesen danach aus diesem Ordner. Das geht nur mit Beta oder Veröffentlicht.")
        self.btn_use.pack(side="left", padx=6)
        self.btn_name = tip(ttk.Button(low, text="✎ Name …", command=self.name_it), "Gibt der Fassung einen eigenen Namen. Er steht nur bei dir.")
        self.btn_name.pack(side="left")
        self.btn_out = tip(ttk.Button(low, text="Aus der Liste nehmen", command=self.take_out), "Entfernt nur den Eintrag. Der Ordner auf der Platte bleibt, wie er ist.")
        self.btn_out.pack(side="right")
        flow.Wrap(top, s)
        flow.Wrap(low, s)
        self.lbl = app._wrapped(ttk.Label(self, style="Muted.TLabel"))
        self.lbl.pack(side="bottom", fill="x", pady=(4, 0))
        self.tree = app._tree(self, self.COLUMNS, name="mods", picks=("kind",))
        self.tree.log_ids = True                             # Pfade und Namen gehören nicht ins Protokoll
        self.tree.configure(height=4)
        CellTip(self.tree, "root", lambda k: next((x["path"] for x in self.rows if locate.key(x["path"]) == k), ""))
        frame = self.tree.master                             # eine breite Tabelle soll nicht das ganze Fenster breit machen, sie hat ihren Rollbalken
        frame.update_idletasks()
        frame.configure(width=int(690 * s), height=frame.winfo_reqheight() + int(18 * s))
        frame.pack_propagate(False)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.tree.bind("<ButtonRelease-1>", self._clicked, add="+")
        self.tree.bind("<Double-1>", lambda e: self.tree.identify_column(e.x) == "#2" and self.tree.identify_row(e.y) and self.name_it(), add="+")
        self.fill()
        self.after(50, lambda: self.winfo_exists() and self.find_new())

    # ---------- Zeilen ----------
    @property
    def rows(self) -> list[dict]:
        return modlist.rows(self.app.cfg)

    def kind_name(self, kind: str) -> str:
        return tr(modlist.KINDS[kind]) if kind else "❓ " + tr(modlist.ASK)

    def fill(self):
        t, want, now = self.tree, self.var.get().strip().lower(), locate.key(self.app.cfg.get("mod_root") or "?")
        chosen = set(t.selection())
        t.delete(*t.get_children())
        for x in sorted(self.rows, key=lambda x: -self.fact(x).when):
            k, f = locate.key(x["path"]), self.fact(x)
            cells = ("✓" if k == now else "", x["name"], self.kind_name(x["kind"]), f.version or "–", time.strftime("%d.%m.%Y", time.localtime(f.when)) if f.when else "–", tail(x["path"]))
            if not want or want in " ".join((*cells, x["path"])).lower():
                t.insert("", "end", iid=k, values=cells)
        t.selection_set([k for k in chosen if t.exists(k)])
        self.look()

    def fact(self, x: dict) -> whichmod.Found:
        return self.facts.get(locate.key(x["path"])) or whichmod.Found(Path(x["path"]), "", False, "")

    def chosen(self) -> list[dict]:
        got = self.rows
        return [x for k in self.tree.selection() if (x := modlist.find(got, k))]

    def look(self):
        sel = self.chosen()
        one = sel[0] if len(sel) == 1 else None
        for b, on in ((self.btn_kind, sel), (self.btn_out, sel), (self.btn_name, one), (self.btn_use, one and one["kind"] in modlist.USED)):
            b.configure(state="normal" if on else "disabled")
        f = one and self.fact(one)
        said = "" if not f else tr("Diesen Ordner gibt es nicht mehr.") if f.why == "-" else f"{tr('Vorschlag')}: {tr(modlist.KINDS[f.kind])}. {tr(f.why)}" if f.kind and not one["kind"] else tr(f.why) if not one["kind"] else ""
        if f and one["kind"] in modlist.USED and f.kind == whichmod.DEV:      # so eingetragen, sieht aber anders aus: Daraus entstünden Berichte
            said = f"⚠ {tr('Das sieht nach dem Entwicklungsstand aus. Stimmt die Angabe? Er ist nicht öffentlich, aus ihm sollen keine Berichte entstehen.')}"
        said = f"{one['path']}\n{said}".strip() if one else said      # in der schmalen Spalte ist er oft abgeschnitten
        self.lbl.configure(text=said if one else "Markiere eine Zeile, um sie zu ändern." if self.rows else "Noch keine Fassung eingetragen. „＋ Ordner …“ nimmt die erste auf.")

    # ---------- Nachsehen, neben dem Fenster ----------
    def find_new(self):
        """Version und Datum jeder Zeile, dazu, was an den üblichen Stellen neu ist. Ein Ordner nach dem anderen, das Fenster bleibt bedienbar."""
        self.run += 1
        app, run, paths = self.app, self.run, [x["path"] for x in self.rows]
        alive = lambda: run == self.run

        def work():
            batch, last = {}, time.monotonic()
            for p in paths:
                if not alive():
                    return
                there = not whichmod.far(p) and (Path(p) / "common").is_dir()
                batch[locate.key(p)] = whichmod.judge(Path(p)) if there else whichmod.Found(Path(p), "", False, "-" if not whichmod.far(p) else "")
                if time.monotonic() - last > .3:
                    app.q.put(("callback", lambda b=batch: self.winfo_exists() and alive() and self.learned(b)))
                    batch, last = {}, time.monotonic()
            found = whichmod.look(locate.documents())
            batch |= {locate.key(f.root): f for f in found}
            app.q.put(("callback", lambda: self.winfo_exists() and alive() and (self.learned(batch), self.take(new_ones(app.cfg, found)))))
        threading.Thread(target=work, daemon=True).start()

    def learned(self, facts: dict):
        self.facts |= facts
        self.fill()

    def take(self, kinds: dict[str, str]):
        if kinds and self.app.set_mods(kinds):
            self.done()

    def done(self):
        self.fill()
        self.changed()

    # ---------- Ändern ----------
    def add(self):
        if not (d := filedialog.askdirectory(parent=self, title="Ordner mit STNH wählen")):
            return
        p = Path(d)
        if not locate.is_mod(p):
            messagebox.showinfo("Meine Fassungen der Mod", "In diesem Ordner liegt STNH nicht. Gemeint ist der Ordner, in dem „common“, „events“ und „localisation“ liegen. Liegen darin mehrere Kopien, hilft „＋ Alle in einem Ordner suchen …“.", parent=self)
            return
        self.bring([p])

    def bring(self, paths: list[Path]):
        """Neue Ordner mit dem Vorschlag, wenn er feststeht. Sonst steht „Bitte wählen“ da."""
        found = {str(p): whichmod.judge(p) for p in paths if not modlist.find(self.rows, p)}
        self.facts |= {locate.key(p): f for p, f in found.items()}
        if found:
            self.take({p: f.kind if f.sure else whichmod.UNKNOWN for p, f in found.items()})
        self.var.set("")
        if hits := [k for p in paths if self.tree.exists(k := locate.key(p))]:
            self.tree.selection_set(hits)
            self.tree.see(hits[0])

    def search(self):
        if not (d := filedialog.askdirectory(parent=self, title="Wo soll gesucht werden?")):
            return
        if whichmod.far(d) and not messagebox.askyesno("Meine Fassungen der Mod", "Dieser Ordner liegt auf einem anderen Rechner oder Netzlaufwerk. Das Suchen kann dort lange dauern. Trotzdem suchen?", default="no", parent=self):
            return
        Search(self, Path(d))

    def fill_kinds(self, m: tk.Menu):
        m.delete(0, "end")
        for kind, name in modlist.KINDS.items():
            m.add_command(label=tr(name), command=lambda kind=kind: self.set_kind(kind))

    def _clicked(self, e):
        """Ein Klick auf „Was ist es?“ in der Zeile öffnet gleich die Auswahl."""
        if self.tree.identify_region(e.x, e.y) == "cell" and self.tree.identify_column(e.x) == "#3" and not e.state & 0x5 and self.chosen():
            m = tables.new_menu(self.tree)
            self.fill_kinds(m)
            m.tk_popup(e.x_root, e.y_root)

    def set_kind(self, kind: str):
        if sel := self.chosen():
            self.take({x["path"]: kind for x in sel})

    def use(self):
        if (sel := self.chosen()) and self.app.set_folder("mod_root", sel[0]["path"]):
            self.done()

    def name_it(self):
        sel = self.chosen()
        if len(sel) == 1 and (name := simpledialog.askstring("Meine Fassungen der Mod", "Name dieser Fassung:", initialvalue=sel[0]["name"], parent=self)) and self.app.set_mods({}, names={sel[0]["path"]: name}):
            self.done()

    def take_out(self):
        sel = self.chosen()
        now = locate.key(self.app.cfg.get("mod_root") or "?")
        if any(locate.key(x["path"]) == now for x in sel):
            refuse.why(self.app, "Aus diesem Ordner entstehen gerade deine Berichte. Wähle zuerst einen anderen mit „✓ Hieraus berichten“.")
            self.lbl.configure(text="Aus diesem Ordner entstehen gerade deine Berichte. Wähle zuerst einen anderen mit „✓ Hieraus berichten“.")
            return
        if sel and self.app.set_mods({}, out=[x["path"] for x in sel]):
            self.done()


class Search(tk.Toplevel):
    def __init__(self, panel: Panel, top: Path):
        super().__init__(panel)
        self.panel, self.app, self.stop, self.found = panel, panel.app, False, []
        app, s = panel.app, panel.app.scale
        self.title("Kopien von STNH suchen")
        self.transient(panel.winfo_toplevel())
        places.remember(app, self, "modsearch", (int(820 * s), int(480 * s)))
        self.minsize(int(520 * s), int(340 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.lbl = app._wrapped(ttk.Label(f, text="Suche läuft …"))
        self.lbl.pack(fill="x", pady=(0, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = tip(ttk.Button(low, text="In die Liste aufnehmen", style="Accent.TButton", command=self.save, state="disabled"), "Nimmt alle angehakten Ordner auf. An den Ordnern selbst ändert sich nichts.")
        self.btn.pack(side="left")
        self.btn_stop = tip(ttk.Button(low, text="⏹ Suche anhalten", command=self.halt), "Hält die Suche an. Was schon gefunden ist, bleibt stehen.")
        self.btn_stop.pack(side="left", padx=8)
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right")
        self.tree = app._tree(f, (("on", "☑", 40, False), ("root", "Ordner", 420, True), ("said", "In der Liste", 120, False)), name="modsearch", count=True)
        self.tree.log_ids = True
        self.tree.bind("<ButtonRelease-1>", self._clicked, add="+")
        self.tree.bind("<space>", lambda e: self.toggle(self.tree.selection()))
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        say = lambda text: app.q.put(("callback", lambda: self.winfo_exists() and self.lbl.configure(text=text)))

        def work():
            got: list[Path] = []
            n = modlist.search(top, lambda p: (got.append(p), app.q.put(("callback", lambda: self.winfo_exists() and self.hit(p)))), lambda: self.stop, lambda n, at: say(f"Suche läuft … {n} Ordner angesehen, {len(got)} Kopien gefunden."))
            say(f"Fertig: {len(got)} Kopien von STNH in {n} Ordnern." if got else f"Fertig. In {n} Ordnern liegt keine Kopie von STNH.")
            app.q.put(("callback", lambda: self.winfo_exists() and self.btn_stop.configure(state="disabled")))
        threading.Thread(target=work, daemon=True).start()

    def hit(self, p: Path):
        self.found.append(p)
        there = modlist.find(self.panel.rows, p)
        self.tree.insert("", "end", iid=str(len(self.found) - 1), values=("" if there else "☑", str(p), tr("schon da") if there else ""))
        self.count()

    def _clicked(self, e):
        if self.tree.identify_region(e.x, e.y) == "cell" and (row := self.tree.identify_row(e.y)) and (self.tree.identify_column(e.x) == "#1"):
            self.toggle((row,))

    def toggle(self, rows):
        for i in rows:
            if now := self.tree.set(i, "on"):
                self.tree.set(i, "on", "☐" if now == "☑" else "☑")
        self.count()

    def marked(self) -> list[Path]:
        return [self.found[int(i)] for i in self.tree.get_children() if self.tree.set(i, "on") == "☑"]

    def count(self):
        n = len(self.marked())
        self.btn.configure(text=f"{n} in die Liste aufnehmen" if n else "In die Liste aufnehmen", state="normal" if n else "disabled")

    def halt(self):
        self.stop = True

    def save(self):
        """Nachsehen, was jede Kopie ist, geht neben dem Fenster: Bei siebzig Ordnern dauert es."""
        paths, app, panel = self.marked(), self.app, self.panel
        self.stop = True
        self.btn.configure(state="disabled")
        self.lbl.configure(text="Sehe nach, was es ist …")

        def work():
            for p in paths:
                whichmod.judge(p)                            # merkt sich die Git-Verläufe, danach geht es schnell
            app.q.put(("callback", lambda: panel.winfo_exists() and (panel.bring(paths), self.winfo_exists() and self.destroy())))
        threading.Thread(target=work, daemon=True).start()

    def close(self):
        self.stop = True
        self.destroy()

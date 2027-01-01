"""Reiter „Events & Flags“: Prüfung der ganzen Mod, Ergebnis nach Art sortiert, ein Klick macht einen Fall daraus."""
from __future__ import annotations

import csv
import flow
import threading
import time
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

import audit
import bars
import logpage
import panes
import pictures
import report as rp
import refuse
import sweep
import tables
import widetable
from emptyhint import EmptyHint
from lang import tr

ALL = "alle"


class AuditPage:
    def __init__(self, app, page: ttk.Frame):
        self.app = app
        self.issues: list[audit.Issue] = []
        self.rows: dict[str, audit.Issue] = {}
        self.results: dict[str, list[audit.Issue]] = {}     # „audit“ und „bilder“, getrennt geprüft
        self._olds: dict[str, dict | None] = {}             # dazu je die Befunde der vorigen Mod-Version
        self._infos: dict[str, str] = {}
        self.kinds = (ALL, *audit.KINDS)
        top = ttk.Frame(page)
        top.pack(fill="x", pady=(0, 4))
        self.btn = ttk.Button(top, text="▶  Prüfen", style="Accent.TButton", command=self.run)
        self.btn.pack(side="left")
        self.btn_pics = ttk.Button(top, text="🖼 Bilder prüfen", command=self.run_pictures)
        self.btn_pics.pack(side="left", padx=(6, 0))
        ttk.Button(top, text="🔬 MIDAS – Großprüfung …", command=lambda: sweep.show(app)).pack(side="left", padx=(6, 0))
        self.cmb = ttk.Combobox(top, state="readonly", width=22)
        self.cmb.pack(side="left", padx=8)
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.fill())
        ttk.Label(top, text="Suche:").pack(side="left")
        self.var_search = tk.StringVar()
        ttk.Entry(top, textvariable=self.var_search, width=26).pack(side="left", padx=4)
        self.var_search.trace_add("write", lambda *_: self.fill())
        self.var_new, self.var_vanilla = tk.BooleanVar(value=False), tk.BooleanVar(value=False)
        self.chk_new = ttk.Checkbutton(top, text="Nur neue", variable=self.var_new, command=self.fill, state="disabled")
        self.chk_new.pack(side="left", padx=(6, 10))
        ttk.Checkbutton(top, text="auch Reste aus Vanilla", variable=self.var_vanilla, command=self.fill).pack(side="left")
        self.btn_case = ttk.Button(top, text="→ Fall anlegen", command=self.to_case)
        self.btn_case.pack(side="right")
        ttk.Button(top, text="CSV-Export", command=self.export).pack(side="right", padx=6)
        self.var_info = tk.StringVar(value="Prüft alle Events, Flags und Ziele der Mod, ohne KI. „bitte prüfen“ ist ein Hinweis, kein Beweis: "
                                           "Manches setzt oder startet das Spiel selbst, oder jemand startet es mit der Konsole.")
        app._wrapped(ttk.Label(page, textvariable=self.var_info, style="Muted.TLabel")).pack(fill="x", pady=(0, 6))
        pan = ttk.PanedWindow(page, orient="vertical")
        panes.Panes(pan, app.scale)
        pan.pack(fill="both", expand=True)
        fr = flow.Back(pan)
        pan.add(fr, weight=3)
        cols = (("level", "Sicherheit", 110), ("n", "Stellen", 70), ("ort", "Datei : Zeile", 420), ("note", "Bemerkung", 520))
        self.tree = ttk.Treeview(fr, columns=[c[0] for c in cols], show="tree headings", selectmode="browse")
        self.tree.heading("#0", text="Name")
        self.tree.column("#0", width=int(360 * app.scale), stretch=True)
        for cid, text, w in cols:
            self.tree.heading(cid, text=text)
            self.tree.column(cid, width=int(w * app.scale), stretch=cid == "note")
        bars.upright(self.tree)
        tables.Table(self.tree, name="audit")
        widetable.Wide(self.tree, app.scale)
        self.hint = EmptyHint(self.tree, self.var_new, self.fill)
        self.tree.tag_configure("group", font=("Segoe UI", 10, "bold"))
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show())
        self.txt = app._textbox(pan, height=10)
        pan.add(self.txt.master, weight=1)
        self.relabel(0)

    def _show_info(self):
        """Eine Zeile je Prüfung, einzeln übersetzt: Zusammen passte sonst die Vorlage der ersten auf beide."""
        if self._infos:
            self.var_info.set("\n".join(tr(self._infos[k]) for k in ("audit", "bilder") if k in self._infos))

    def relabel(self, chosen: int | None = None):
        self._show_info()
        i = self.cmb.current() if chosen is None else chosen
        self.cmb.configure(values=[tr(k) for k in self.kinds])
        self.cmb.current(max(i, 0))

    def forget(self):
        """Ergebnis gehört zu einem anderen Mod-Ordner."""
        self.issues = []
        for d in (self.results, self._olds, self._infos):
            d.clear()
        self.var_new.set(False)
        self.chk_new.configure(state="disabled")
        self.var_info.set("")
        self.fill()

    # ---------- Prüfen ----------
    def run(self):
        app, (mod, game) = self.app, self.app._paths()
        if app._beside and app.hindered():
            return
        app._set_busy(True, "Prüfe Events, Flags und Ziele …")

        def work():
            try:
                app._ensure_index(mod, game)
                say = lambda m: app.q.put(("info", m))
                res = audit.audit(app.deps_page.index(), game, say)
                app.q.put(("callback", lambda: self._done(res)))
            except Exception as exc:  # noqa: BLE001
                app.q.put(("error", f"Prüfung fehlgeschlagen: {exc}"))
        threading.Thread(target=work, daemon=True).start()

    def run_pictures(self):
        app, (mod, game) = self.app, self.app._paths()
        if app._beside and app.hindered():
            return
        app._set_busy(True, "Prüfe Bilder und Icons …")

        def work():
            try:
                app._ensure_index(mod, game)
                app.deps_page.index()                       # für die Codestelle unter der Liste
                res = pictures.check(mod, game, lambda m: app.q.put(("info", m)))
                app.q.put(("callback", lambda: self._done(res, "bilder")))
            except Exception as exc:  # noqa: BLE001
                app.q.put(("error", f"Prüfung fehlgeschlagen: {exc}"))
        threading.Thread(target=work, daemon=True).start()

    @staticmethod
    def _id(i: audit.Issue) -> str:
        return f"{i.kind}|{i.name.lower()}|{i.note if i.kind == audit.FLAG else ''}"

    def _done(self, res: list[audit.Issue], what: str = "audit"):
        app = self.app
        self.results[what] = res
        self.issues = self.results.get("audit", []) + self.results.get("bilder", [])
        ver, now = rp.mod_hash(app.version), time.time()
        base = app.stands.before(what, ver, now) if ver else {}
        app.stands.put(what, ver, {self._id(i): f"{i.kind}: {i.name}" for i in res}, now)
        self._olds[what] = base.get("ids") if base else None
        compared = any(old is not None for old in self._olds.values())
        self.chk_new.configure(state="normal" if compared else "disabled")
        self.var_new.set(bool(base) or (compared and self.var_new.get()))
        own = [i for i in res if not i.leftover]
        pics, sure = what == "bilder", sum(i.level == audit.SURE for i in own)
        text = f"Bilder: {sure} fehlen sicher, {len(own) - sure} bitte prüfen, dazu {len(res) - len(own)} Reste aus Vanilla." if pics else \
            f"{len(own)} Befunde in STNH, dazu {len(res) - len(own)} Reste aus Vanilla."
        if base:
            text += f" {sum(self._is_new(i) for i in own)} neu seit {base['version']}."
        self._infos[what] = text
        self._show_info()
        if pics:                                            # gleich zeigen, sonst stünden sie ganz unten
            self.cmb.current(self.kinds.index(audit.PICTURE))
        elif self.kinds[self.cmb.current()] == audit.PICTURE:
            self.cmb.current(0)
        self.fill()
        app._set_busy(False, f"Bilder geprüft: {sure} fehlen sicher, {len(own) - sure} bitte prüfen." if pics else f"Events und Flags geprüft: {len(own)} Befunde.")

    def _is_new(self, i: audit.Issue) -> bool:
        old = self._olds.get("bilder" if i.kind == audit.PICTURE else "audit")
        return old is not None and self._id(i) not in old

    # ---------- Anzeige ----------
    def visible(self, new: bool | None = None) -> list[audit.Issue]:
        """new: nur neue, Vorgabe laut Haken."""
        new = self.var_new.get() if new is None else new
        kind, words = self.kinds[self.cmb.current()], self.var_search.get().lower().split()
        return [i for i in self.issues if kind in (ALL, i.kind) and (self.var_vanilla.get() or not i.leftover)
                and (not new or self._is_new(i)) and all(w in f"{i.name} {i.file}".lower() for w in words)]

    def fill(self):
        self.tree.delete(*self.tree.get_children())
        self.rows.clear()
        self.app._set_text(self.txt, "")
        shown = self.visible()
        self.hint.update_for(len(shown), len(self.visible(False)))
        for kind in audit.KINDS:
            group = [i for i in shown if i.kind == kind]
            if not group:
                continue
            gid = self.tree.insert("", "end", text=f"{tr(kind)} ({len(group)})", open=len(shown) <= 60, tags=("group",))
            for i in group:
                iid = self.tree.insert(gid, "end", text=i.name, tags=("Log",) if i.level == audit.SURE else (),
                                       values=(tr(i.level), i.places, f"{i.file} : {i.line}", tr(i.note)))
                self.rows[iid] = i

    def _chosen(self) -> audit.Issue | None:
        sel = self.tree.selection()
        return self.rows.get(sel[0]) if sel else None

    def show(self):
        i, ix = self._chosen(), self.app.deps_page.ix
        if i and ix and i.file in ix.lines:
            self.app._set_text(self.txt, f"{i.file}\n{tr(i.note)}\n" + ix.text_at(i.file, i.line, 9))
        elif i:
            self.app._set_text(self.txt, f"{i.file} : {i.line}\n{tr(i.note)}")

    # ---------- Ausgabe ----------
    def export(self):
        shown = self.visible()
        p = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="stnh_events_flags.csv", filetypes=[("CSV", "*.csv")]) if shown else ""
        if not p:
            return
        with open(p, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["kind", "certainty", "name", "file", "line", "places", "note"])
            for i in shown:
                w.writerow([audit.ENGLISH[i.kind], "certain" if i.level == audit.SURE else "please check", i.name, i.file, i.line, i.places, i.note])
        self.app.var_info.set(f"{len(shown)} Zeilen exportiert: {p}")

    def to_case(self):
        app, i = self.app, self._chosen()
        if i and app.hindered():                             # sucht gleich die Skriptstellen
            return
        if not i:
            refuse.why(app, "Bitte zuerst einen Befund auswählen.")
            return
        app.new_case()                                      # eigener Fall, nichts wird überschrieben
        app._set_text(app.txt_desc, f"{i.kind}: `{i.name}` {i.note.rstrip('.')}. "
                      + ("Gefunden durch die Prüfung aller Bilder" if i.kind == audit.PICTURE else "Gefunden durch die Prüfung aller Events und Flags")
                      + f" ({i.level}).")
        page = app.report_page
        page.vars["title"].set(f"{audit.ENGLISH[i.kind]}: {i.name}"[:90])
        page.vars["what_where"].set(f"{i.file}, line {i.line}")
        if i.kind in (audit.MISSING, audit.DOUBLE, audit.UNUSED):
            page.vars["recent_event"].set(i.name)
        page.var_log.set(False)                             # kommt aus den Dateien, nicht aus einer Partie
        logpage.search_places(app, [(i.file, i.line)], [f"{i.kind} ({i.level}): {i.name} {i.note} ({i.file}:{i.line})."], "In der Prüfung genannt",
                              "in der Prüfung genannt")

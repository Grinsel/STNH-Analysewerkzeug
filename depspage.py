"""Unterreiter „Abhängigkeiten“ in der Fehlersuche: aufklappbarer Baum, darunter die Codestelle."""
from __future__ import annotations

import os
import sys
import threading
import webbrowser
from pathlib import Path
from tkinter import ttk, messagebox
import tkinter as tk

import deps
import tables
import widetable
from lang import tr

WIKI = "https://www.stnewhorizons.org/events.html?selectedEvent="
# Eventtypen, die das Wiki einliest (update/config.py im Repo Grinsel/stnh_wiki, Stand Dezember 2026)
WIKI_TYPES = {"country_event", "planet_event", "fleet_event", "ship_event", "pop_event", "observer_event", "situation_event"}
HELP = {
    "Ausgelöst von": "wer startet das Event",
    "Braucht": "aufklappen: wo gesetzt?",
    "Setzt": "aufklappen: wer fragt es ab?",
    "Löst aus": "Folge-Events und Effekte",
}


class DepsPage:
    def __init__(self, app, page: ttk.Frame):
        self.app = app
        self.ix: deps.Index | None = None
        self.rows: dict[str, deps.Row] = {}
        self.event = ""
        self._level1: list[deps.Row] = []
        top = ttk.Frame(page)
        top.pack(fill="x", pady=(4, 4))
        # rechts zuerst packen, sonst werden die Knöpfe bei schmalem Fenster verdrängt
        ttk.Button(top, text="CSV", width=5, command=self.export).pack(side="right")
        ttk.Button(top, text="🌐 Wiki", width=8, command=self.wiki).pack(side="right", padx=4)
        ttk.Label(top, text="Event:").pack(side="left")
        self.cmb = ttk.Combobox(top, width=22)
        self.cmb.pack(side="left", padx=4)
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.search())
        self.cmb.bind("<Return>", lambda e: self.search())
        self.btn = ttk.Button(top, text="Anzeigen", command=self.search)
        self.btn.pack(side="left")
        self.var_all = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="auch Nebensächliches", variable=self.var_all, command=self.fill).pack(side="left", padx=10)
        self.var_info = tk.StringVar(value="Nach „Im Mod suchen“ steht hier, wovon das Event abhängt. "
                                           "Oder oben eine Event-ID eintragen.")
        ttk.Label(page, textvariable=self.var_info, style="Muted.TLabel", wraplength=700, justify="left").pack(anchor="w")
        pan = ttk.PanedWindow(page, orient="vertical")
        pan.pack(fill="both", expand=True, pady=(4, 0))
        fr = ttk.Frame(pan)
        pan.add(fr, weight=3)
        cols = (("was", 0), ("wo", 115), ("note", 175), ("ort", 225))
        self.tree = ttk.Treeview(fr, columns=[c[0] for c in cols[1:]], show="tree headings", selectmode="browse")
        for cid, text in (("#0", "Abhängigkeit"), ("wo", "Ort im Event"), ("ort", "Datei : Zeile"), ("note", "Bemerkung")):
            self.tree.heading(cid, text=text)
        self.tree.column("#0", width=int(245 * app.scale), stretch=True)
        for cid, w in cols[1:]:
            self.tree.column(cid, width=int(w * app.scale), stretch=cid != "wo")
        tables.Table(self.tree, sort=False, name="deps")
        sb = ttk.Scrollbar(fr, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        widetable.Wide(self.tree, app.scale)
        self.tree.bind("<<TreeviewOpen>>", lambda e: self._open(self.tree.focus()))
        self.tree.bind("<<TreeviewSelect>>", lambda e: self._show_code())
        self.tree.tag_configure("group", font=("Segoe UI", 10, "bold"))
        self.txt = app._textbox(pan, height=9)
        pan.add(self.txt.master, weight=2)

    # ---------- Daten ----------
    def index(self) -> deps.Index:
        """Verzeichnis holen oder bauen (im Hintergrund-Thread, nach _ensure_index)."""
        s = self.app.search
        if self.ix is None or self.ix.s is not s:
            self.ix = None
            self.ix = deps.Index(s, s.game_root, lambda m: self.app.q.put(("info", m)))
        return self.ix

    def set_events(self, events: list[str], show: bool = True):
        """Nach der Suche: Events des Falls anbieten und das erste zeigen."""
        self.cmb.configure(values=events)
        self.cmb.set(events[0] if events else "")
        self.event, self._level1 = "", []
        self.tree.delete(*self.tree.get_children())
        self.app._set_text(self.txt, "")
        if events and show:
            self.show(events[0])
        elif not events:
            self.var_info.set("Nach „Im Mod suchen“ steht hier, wovon das Event abhängt. Oder oben eine Event-ID eintragen.")

    def search(self):
        eid = self.cmb.get().strip()
        if not eid or getattr(self.app, "_busy", False):
            return
        if self.ix and self.ix.s is self.app.search:
            self.show(eid)
            return
        app, (mod, game) = self.app, self.app._paths()
        app._set_busy(True, "Suche Abhängigkeiten …")

        def work():
            try:
                app._ensure_index(mod, game)
                self.index()
                app.q.put(("callback", lambda: (app._set_busy(False, "Verzeichnis der Abhängigkeiten ist fertig."), self.show(eid))))
            except Exception as exc:  # noqa: BLE001
                app.q.put(("error", f"Abhängigkeiten nicht lesbar: {exc}"))
        threading.Thread(target=work, daemon=True).start()

    # ---------- Anzeige ----------
    def show(self, eid: str):
        by_low = {k.lower(): k for k in self.ix.event_defs} if eid not in self.ix.event_defs else {}
        eid = by_low.get(eid.lower(), eid)
        if eid not in self.ix.event_defs:
            messagebox.showinfo("Abhängigkeiten", f"Event {eid} gibt es weder in der Mod noch in Vanilla.")
            return
        self.event = eid
        self.cmb.set(eid)
        self._level1 = self.ix.analyse(eid)
        self.fill()

    def _label(self, r: deps.Row) -> str:
        return (tr("NICHT") + " " if r.negated else "") + f"{tr(r.kind)}: {tr(r.name)}"

    def _insert(self, parent: str, r: deps.Row):
        n = self.ix.count(r)
        note = [tr(r.note)] if r.note else []
        if n is not None:
            note.insert(0, tr(f"Stellen: {n}") if n else "⚠ " + tr("keine Stelle gefunden"))
        if r.vanilla:
            note.append("Vanilla")
        iid = self.tree.insert(parent, "end", text=self._label(r), values=(
            tr(r.where), " · ".join(note), f"{r.rel} : {r.line}" if r.rel else ""))
        self.rows[iid] = r
        if r.key:
            self.tree.insert(iid, "end", text="…")      # Platzhalter: Inhalt kommt erst beim Aufklappen
        return iid

    def fill(self):
        self.tree.delete(*self.tree.get_children())
        self.rows.clear()
        if not self.event:
            return
        hidden = 0
        for g in deps.GROUPS:
            rows = [r for r in self._level1 if r.group == g]
            shown = [r for r in rows if self.var_all.get() or not self.ix.minor(r)]
            hidden += len(rows) - len(shown)
            gid = self.tree.insert("", "end", text=f"{tr(g)} ({len(shown)})", values=("", tr(HELP[g]), ""), open=True, tags=("group",))
            for r in shown:
                self._insert(gid, r)
        rel, no = self.ix.event_defs[self.event]
        self.var_info.set(f"{self.event} – {rel}, Zeile {no}. {hidden} nebensächliche ausgeblendet." if hidden
                          else f"{self.event} – {rel}, Zeile {no}")

    def _open(self, iid: str):
        r = self.rows.get(iid)
        kids = self.tree.get_children(iid)
        if not r or len(kids) != 1 or kids[0] in self.rows:
            return
        self.tree.delete(kids[0])
        out = self.ix.expand(r, self.ix.inside(self.event))
        group = ""
        for c in out:
            if c.group != group and len({x.group for x in out}) > 1 and c.group in deps.GROUPS:
                group = c.group
                self.tree.insert(iid, "end", text=tr(group) + ":", tags=("group",))
            self._insert(iid, c)
        if not out:
            self.tree.insert(iid, "end", text=tr("keine weiteren Abhängigkeiten"))

    def _show_code(self):
        sel = self.tree.selection()
        r = self.rows.get(sel[0]) if sel else None
        if r and r.rel:
            # zweite Zeile: volle Bemerkung, in der Spalte ist sie oft abgeschnitten
            self.app._set_text(self.txt, f"{r.rel}\n{tr(r.note)}\n" + self.ix.text_at(r.rel, r.line))
            self.txt.tag_add("hit", "9.0" if r.line > 6 else f"{r.line + 2}.0", "9.end" if r.line > 6 else f"{r.line + 2}.end")

    # ---------- Ausgabe ----------
    def save_case_csv(self, events: list[str], case: str) -> list[str]:
        """Zu jedem Fall gehört die vollständige Liste, abgelegt im Debug-Ordner des Falls."""
        done = []
        for eid in events[:3]:
            path = self.app.journal.case_dir(case) / f"abhaengigkeiten_{eid}.csv"
            try:
                done.append(f"{path.name} ({deps.write_csv(self.ix, eid, path)} Zeilen)")
            except OSError:                              # in Excel geöffnet -> alte Fassung bleibt
                done.append(f"{path.name} (gesperrt, nicht neu geschrieben)")
        return done

    def export(self):
        if not self.event:
            return
        folder = self.app.journal.case_dir(self.app.case_id())
        path = folder / f"abhaengigkeiten_{self.event}.csv"
        try:
            n = deps.write_csv(self.ix, self.event, path)
        except OSError as exc:
            messagebox.showerror("Abhängigkeiten", f"CSV nicht gespeichert (in Excel geöffnet?): {exc}")
            return
        self.app.var_info.set(f"Abhängigkeiten gespeichert: {path} ({n} Zeilen)")
        if sys.platform == "win32":
            os.startfile(str(folder))

    def wiki(self):
        if not self.event:
            return
        rel, no = self.ix.event_defs[self.event]
        start = self.ix.owner(rel, no)[1]
        kind = self.ix.lines[rel][start - 1].split("=")[0].strip()
        if kind not in WIKI_TYPES:
            messagebox.showinfo("STNH-Wiki", f"Das Wiki führt Events vom Typ {kind} nicht.")
            return
        webbrowser.open(WIKI + self.event)

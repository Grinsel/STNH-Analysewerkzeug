"""Reiter „Meldungen“: alle Fälle mit Status, Filter und Link zum Beitrag."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import cases as cs
from lang import tr

ALL, NONE = "alle", "ohne Status"
COLUMNS = (("status", "Status", 110), ("title", "Titel", 520), ("about", "Event / Schlüssel", 260), ("day", "Angelegt", 100),
           ("link", "Link", 60), ("where", "Ablage", 80))


class CasesPage:
    def __init__(self, app, page: ttk.Frame):
        self.app = app
        self.shown: dict[str, cs.Case] = {}
        self._sort, self._reverse = "day", True
        top = ttk.Frame(page)
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Status:").pack(side="left")
        self.filters = (ALL, *cs.STATUS, NONE)
        self.cmb = ttk.Combobox(top, state="readonly", width=14)
        self.cmb.pack(side="left", padx=(4, 12))
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.fill())
        ttk.Label(top, text="Suche:").pack(side="left")
        self.var_search = tk.StringVar()
        ttk.Entry(top, textvariable=self.var_search, width=28).pack(side="left", padx=4)
        self.var_search.trace_add("write", lambda *_: self.fill())
        self.var_archive = tk.BooleanVar(value=True)
        ttk.Checkbutton(top, text="auch Archiv", variable=self.var_archive, command=self.fill).pack(side="left", padx=10)
        ttk.Button(top, text="↗ Beitrag", command=self.open_link).pack(side="right")
        ttk.Button(top, text="Fall öffnen", style="Accent.TButton", command=self.open_case).pack(side="right", padx=6)
        self.cmb_set = ttk.Combobox(top, state="readonly", width=12)
        self.cmb_set.pack(side="right", padx=(4, 16))
        self.cmb_set.bind("<<ComboboxSelected>>", lambda e: self.set_status())
        ttk.Label(top, text="Markierte auf:").pack(side="right")
        self.var_info = tk.StringVar()
        ttk.Label(page, textvariable=self.var_info, style="Muted.TLabel").pack(anchor="w", pady=(0, 4))
        self.tree = app._tree(page, [(c, t, w, c in ("title", "about")) for c, t, w in COLUMNS])
        for c, _, _ in COLUMNS:
            self.tree.heading(c, command=lambda c=c: self.sort_by(c))
        self.tree.bind("<Double-1>", lambda e: self.tree.identify_row(e.y) and self.open_case())
        self.tree.bind("<Return>", lambda e: self.open_case())
        self.relabel(0)

    def relabel(self, chosen: int | None = None):
        """Auswahllisten in der Anzeigesprache."""
        i = self.cmb.current() if chosen is None else chosen
        self.cmb.configure(values=[tr(x) for x in self.filters])
        self.cmb.current(max(i, 0))
        self.cmb_set.configure(values=[tr(x) for x in cs.STATUS])
        self.cmb_set.set("")

    # ---------- Liste ----------
    @staticmethod
    def _about(c: cs.Case) -> str:
        names = list(c.names.values())
        return ", ".join(names[:3]) + (f" (+{len(names) - 3})" if len(names) > 3 else "")

    def fill(self):
        app = self.app
        known = app.known_cases
        self.shown.clear()
        self.tree.delete(*self.tree.get_children())
        rows = cs.select(known, self.filters[self.cmb.current()], self.var_search.get(), self.var_archive.get(), NONE, ALL)
        key = {"status": lambda c: cs.STATUS.index(c.status) if c.status in cs.STATUS else 9, "title": lambda c: c.title.lower(),
               "about": lambda c: self._about(c).lower(), "day": lambda c: c.id, "link": lambda c: not c.link,
               "where": lambda c: c.archived}[self._sort]
        for c in sorted(rows, key=key, reverse=self._reverse):
            mark = "   ◀ " + tr("aktuell") if c.id == app.case_id(create=False) else ""
            self.shown[c.id] = c
            self.tree.insert("", "end", iid=c.id, values=(tr(c.status) if c.status else "–", c.title + mark, self._about(c), c.day,
                                                          "✓" if c.link else "", tr("Archiv") if c.archived else ""))
        count = {s: sum(c.status == s for c in known) for s in cs.STATUS}
        self.var_info.set(f"{len(rows)} von {len(known)} Fällen · " + " · ".join(f"{s} ({n})" for s, n in count.items()))

    def sort_by(self, col: str):
        self._reverse = not self._reverse if col == self._sort else False
        self._sort = col
        self.fill()

    def _chosen(self) -> list[cs.Case]:
        out = [self.shown[i] for i in self.tree.selection() if i in self.shown]
        if not out:
            self.app.var_info.set("Bitte zuerst einen Fall auswählen.")
        return out

    # ---------- Aktionen ----------
    def open_case(self):
        if (sel := self._chosen()) and not self.app._busy:
            self.app.open_case_file(sel[0].file)

    def open_link(self):
        if sel := self._chosen():
            self.app.report_page.show_post(sel[0].link)

    def set_status(self):
        status, sel, app = cs.STATUS[self.cmb_set.current()], self._chosen(), self.app
        self.cmb_set.set("")
        keep = self.tree.selection()
        failed = 0
        for c in sel:
            if c.id == app.case_id(create=False):
                app.report_page.set_status(status)      # offener Fall: sonst überschriebe das nächste Speichern den Status
            else:
                failed += not cs.write_status(c.file, status)
        if sel:
            app.refresh_cases()
            self.fill()
            self.tree.selection_set([i for i in keep if i in self.shown])
            app.var_info.set(f"{len(sel) - failed} Fälle auf „{tr(status)}“ gestellt." + (f" {failed} nicht beschreibbar." if failed else ""))

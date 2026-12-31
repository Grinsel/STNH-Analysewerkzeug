"""Reiter „Log-Fehler“: error.log gruppiert, neue Fehler seit der letzten Mod-Version, ein Klick macht einen Fall daraus."""
from __future__ import annotations

import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

import bars
import bugsearch
import errorlog as el
import report as rp
import panes
import refuse
import tables
import widetable
from emptyhint import EmptyHint
from lang import tr
from tips import tip


def search_places(app, refs: list[tuple[str, int]], facts: list[str], head: str, label: str = "im error.log genannt"):
    """Codestellen zu einem neuen Fall holen und wie ein Suchergebnis anzeigen."""
    mod, game = app._paths()
    app.main.select(app.page_bug)
    app._set_busy(True, "Suche die Skriptstellen …")
    case = app.case_id()

    def work():
        try:
            app._ensure_index(mod, game)
            s, hits, parts = app.search, [], []
            s._load_files(lambda m: app.q.put(("info", m)))
            for f, line in refs[:6]:
                block = s.block_at(f, line, max_lines=40) if line and f in s.lines else ""
                hits.append(bugsearch.Hit("Skript", Path(f).name, label, f, line, 100))
                if block:
                    parts.append(f"\n## {head}: {f} (Zeile {line})\n```\n{block}\n```")
                else:
                    parts.append(f"\n## {head}: {f}" + (f" (Zeile {line})" if line else "")
                                 + "\n(Datei nicht in common/, events/ oder interface/ der Mod, vermutlich Vanilla)" * (f not in s.lines))
            app._dep_events = []
            ctx = bugsearch.build_context_text("", [], [], s, event_part="\n".join(parts), facts=facts)
            app.q.put(("for_case", (case, "bug_done", ([], hits, ctx, facts, None))))
        except Exception as exc:  # noqa: BLE001
            app.q.put(("error", f"Suche fehlgeschlagen: {exc}"))
    threading.Thread(target=work, daemon=True).start()


class LogPage:
    def __init__(self, app, page: ttk.Frame):
        self.app = app
        self.res: el.Result | None = None
        self.rows: dict[str, tuple[el.Group | None, list[el.Entry]]] = {}
        self._files: list[Path] = []
        top = ttk.Frame(page)
        top.pack(fill="x", pady=(0, 4))
        self.btn = ttk.Button(top, text="▶  Auswerten", style="Accent.TButton", command=self.run)
        self.btn.pack(side="left")
        self.cmb = ttk.Combobox(top, state="readonly", width=44)
        self.cmb.pack(side="left", padx=8)
        self.var_new, self.var_place = tk.BooleanVar(value=False), tk.BooleanVar(value=False)
        self.chk_new = ttk.Checkbutton(top, text="Nur neue", variable=self.var_new, command=self.fill)
        self.chk_new.pack(side="left", padx=(6, 10))
        ttk.Checkbutton(top, text="Nur mit Skriptstelle", variable=self.var_place, command=self.fill).pack(side="left")
        self.btn_case = ttk.Button(top, text="→ Fall anlegen", command=self.to_case)
        self.btn_case.pack(side="right")
        self.btn_play = tip(ttk.Button(top, text="🎮 Partien …", command=app.show_plays), "Deine gesicherten Partien: was wann gespielt wurde, und ab wann das Spiel langsamer wurde.")
        self.btn_play.pack(side="right", padx=6)
        self.var_info = tk.StringVar(value="Zeigt die Fehler, die Stellaris selbst ins error.log schreibt. Gleiche Meldungen stehen "
                                           "nur einmal da. Ein Fall entsteht erst, wenn du auf „→ Fall anlegen“ klickst.")
        app._wrapped(ttk.Label(page, textvariable=self.var_info, style="Muted.TLabel")).pack(fill="x", pady=(0, 6))
        pan = ttk.PanedWindow(page, orient="vertical")
        panes.Panes(pan, app.scale)
        pan.pack(fill="both", expand=True)
        fr = ttk.Frame(pan)
        pan.add(fr, weight=3)
        cols = (("n", "Anzahl", 70), ("new", "Neu", 70), ("ort", "Datei : Zeile", 380), ("case", "Fall", 110))
        self.tree = ttk.Treeview(fr, columns=[c[0] for c in cols], show="tree headings", selectmode="browse")
        self.tree.heading("#0", text="Meldung")
        self.tree.column("#0", width=int(760 * app.scale), stretch=True)
        for cid, text, w in cols:
            self.tree.heading(cid, text=text)
            self.tree.column(cid, width=int(w * app.scale), stretch=False)
        bars.upright(self.tree)
        tables.Table(self.tree, name="log")
        widetable.Wide(self.tree, app.scale)
        self.hint = EmptyHint(self.tree, self.var_new, self.fill)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show())
        self.txt = app._textbox(pan, height=9)
        pan.add(self.txt.master, weight=1)

    # ---------- Auswerten ----------
    def forget(self):
        """Ergebnis gehört zu einem anderen Mod-Ordner."""
        self.res = None
        self.var_info.set("")
        self.fill()

    def _log_dir(self) -> Path:
        return Path(self.app.cfg.get("log_dir", ""))

    def refresh(self):
        """Liste der Logs erneuern, die Auswahl bleibt."""
        cur = self.cmb.current()
        chosen = self._files[cur] if 0 <= cur < len(self._files) else None
        self._files = el.error_logs(self._log_dir())
        self.cmb.configure(values=[(f.name if f.parent.name == "backup" else "error.log (" + tr("aktuell") + ")") + f"  ·  {el.day(f)}"
                                   for f in self._files])
        if self._files:
            self.cmb.current(self._files.index(chosen) if chosen in self._files else 0)
        else:
            self.cmb.set("")

    def run(self):
        self.refresh()
        app, i = self.app, self.cmb.current()
        if i < 0:
            messagebox.showinfo("Log-Fehler", f"Kein error.log gefunden in\n{self._log_dir()}")
            return
        path, folder, mod = self._files[i], self._log_dir(), Path(app.var_mod.get())
        if app._beside and app.hindered():
            return
        app.check_mod_version()
        installed, played = rp.mod_hash(app.version), app.played()
        app._set_busy(True, "Werte error.log aus …")

        def work():
            try:
                res = el.evaluate(path, folder, app.stands, el.LogVersions(mod, installed, played))
                app.q.put(("callback", lambda: self._done(res)))
            except Exception as exc:  # noqa: BLE001
                app.q.put(("error", f"error.log nicht lesbar: {exc}"))
        threading.Thread(target=work, daemon=True).start()

    def _done(self, res: el.Result):
        self.res = res
        self.var_new.set(bool(res.base))
        self.fill()
        n = sum(g.count for g in res.groups)
        new = sum(res.is_new(e) for g in res.groups for e in g.entries)
        self.var_info.set(f"{n} Meldungen in {len(res.groups)} Gruppen, Mod-Version {res.version or 'unbekannt'}. " + (
            f"{new} neu gegenüber {res.base}, {len(res.gone)} von dort kamen diesmal nicht vor." if res.base else
            "Noch kein Vergleich möglich: Ab der nächsten Mod-Version zeigt das Werkzeug, was neu ist."))
        self.app._set_busy(False, f"error.log ausgewertet: {len(res.groups)} Gruppen" + (f", {new} neue Meldungen" if res.base else "") + ".")

    # ---------- Anzeige ----------
    def _place(self, e: el.Entry) -> str:
        return next((f"{f} : {n}" if n else f for f, n in e.refs), "")

    def _case_of(self, entries: list[el.Entry]) -> str:
        """Status des Falls, den es zu einer dieser Meldungen schon gibt."""
        keys = {"log " + e.id for e in entries}
        hit = next((c for c in self.app.known_cases if keys & c.names.keys()), None)
        return "" if hit is None else tr(hit.status or "ohne Status")

    def fill(self):
        self.tree.delete(*self.tree.get_children())
        self.rows.clear()
        self.app._set_text(self.txt, "")
        res = self.res
        if not res:
            self.hint.update_for(0, 0)
            return
        shown = []
        for g in res.groups:
            es = [e for e in g.entries if (not self.var_new.get() or res.is_new(e)) and (not self.var_place.get() or e.refs)]
            if es:
                shown.append((g, es))
        self.hint.update_for(len(shown), sum(not self.var_place.get() or bool(e.refs) for g in res.groups for e in g.entries))
        shown.sort(key=lambda x: (not any(res.is_new(e) for e in x[1]), not any(e.refs for e in x[1]), -sum(e.count for e in x[1])))
        for g, es in shown:
            new = sum(res.is_new(e) for e in es)
            places = list(dict.fromkeys(p for e in es if (p := self._place(e))))
            iid = self.tree.insert("", "end", text=el.Group(g.source, es).label, tags=("Log",) if new else (), values=(
                sum(e.count for e in es), new or "", places[0] + (f"  (+{len(places) - 1})" if len(places) > 1 else "") if places else "",
                self._case_of(es)))
            self.rows[iid] = (g, es)
            if len(es) > 1:
                for e in es[:300]:
                    sub = self.tree.insert(iid, "end", text=e.text.split("\n")[0], tags=("Log",) if res.is_new(e) else (),
                                           values=(e.count, "●" if res.is_new(e) else "", self._place(e), self._case_of([e])))
                    self.rows[sub] = (g, [e])
        if res.gone and not self.var_place.get():
            iid = self.tree.insert("", "end", text=tr(f"Nicht mehr aufgetreten seit {res.base}"), tags=(tables.LAST,), values=(len(res.gone), "", "", ""))
            for t in res.gone[:300]:
                self.tree.insert(iid, "end", text=t.split("\n")[0])

    def show(self):
        sel = self.tree.selection()
        g, es = self.rows.get(sel[0], (None, [])) if sel else (None, [])
        if not es:
            self.app._set_text(self.txt, tr("Diese Meldungen gab es mit der vorigen Mod-Version und in diesem Log nicht. Das heißt nicht "
                                           "sicher, dass sie behoben sind: Manche kommen nur in bestimmten Partien vor.") if sel else "")
            return
        self.app._set_text(self.txt, f"[{g.source}]\n\n" + "\n\n".join(f"{e.count} × {e.text}" for e in es[:30])
                           + (f"\n\n… (+{len(es) - 30})" if len(es) > 30 else ""))

    # ---------- Fall ----------
    def to_case(self):
        app, sel = self.app, self.tree.selection()
        g, es = self.rows.get(sel[0], (None, [])) if sel else (None, [])
        if es and app.hindered():                            # sucht gleich die Skriptstellen
            return
        if not es:
            refuse.why(app, "Bitte zuerst eine Meldung auswählen.")
            return
        res, n = self.res, sum(e.count for e in es)
        code = lambda t: "`" + t.replace("`", "'").replace("\n", " ")[:600] + "`"
        refs = list(dict.fromkeys(r for e in es for r in e.refs))
        head = f"Fehlermeldung im error.log ({n} ×):" if len(es) == 1 else f"{len(es)} gleichartige Fehlermeldungen im error.log ({n} ×):"
        app.new_case()                                      # eigener Fall, nichts wird überschrieben
        app._log_ids = {"log " + e.id: e.text.split("\n")[0][:80] for e in es[:300]}
        app._set_text(app.txt_desc, head + "\n" + "\n".join("- " + code(e.text) for e in es[:5])
                      + (f"\n- … (+{len(es) - 5})" if len(es) > 5 else ""))
        page = app.report_page
        page.vars["title"].set(f"error.log: {el.Group(g.source, es).label}"[:90])
        page.vars["what_where"].set("error.log" + (f", {refs[0][0]}" if refs else ""))
        if res.version:
            page.vars["mod_version"].set(res.version)
        page.use_log(res.path)
        facts = [f"error.log ({res.path.name}, Mod-Version {res.version or 'unbekannt'}) meldet {e.count} × [{e.source}]: {e.text[:400]}"
                 for e in es[:5]]
        if res.base:
            facts.append(f"Mit Mod-Version {res.base} kam diese Meldung " + (
                "nicht vor." if all(res.is_new(e) for e in es) else "auch schon vor." if not any(res.is_new(e) for e in es) else "teilweise schon vor."))
        search_places(app, refs, facts, "Im error.log genannt")

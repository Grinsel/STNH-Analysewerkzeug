"""
Sammelfälle vorschlagen: Welche Funde einer Großprüfung gehören zusammen? Feste Regeln, keine KI.

  maybe    Nennt schon ein anderer Fall denselben Eintrag? Dann ist der Fund nicht vorgewählt. Bekannt ist er damit nicht: Derselbe Name kann einen anderen Fehler haben
  propose  gleiche Art des Fehlers und gleiche Zuständigkeit ergeben einen Vorschlag. Bekanntes und Widerlegtes fehlt
  target   Gibt es schon einen Fall mit Funden derselben Art? Dann schlägt das Werkzeug vor, sie dort anzuhängen
  Window   Zeilen herausnehmen, zusammenlegen, Titel ändern. Angelegt wird nur, was markiert ist, und erst auf Klick (collect.put)
"""
from __future__ import annotations

import json
import tkinter as tk
from dataclasses import dataclass, field
from tkinter import ttk

import cases as cs
import collect
import followup
import places
import report as rp
from lang import tr

CLOSED = ("behoben", "abgelehnt", "so gewollt", "Bedienfehler")      # daran hängt niemand mehr etwas


@dataclass
class Bundle:
    kind: str
    resp: str                                    # Schlüssel der Zuständigkeit, zum Beispiel „loc“
    found: list                                  # sweep.Group
    inside: list = field(default_factory=list)   # was in den Fall kommt
    title: str = ""
    case: cs.Case | None = None                  # dort anhängen, None = neuer Fall
    own_title: bool = False
    maybe: dict = field(default_factory=dict)    # Stelle in found -> Fall, der den Eintrag schon nennt

    @property
    def ready(self) -> int:
        return sum(g.ready for g in self.found)


def resp_of(paths: list[str]) -> str:
    """Zuständigkeit ohne den Namen dahinter."""
    every = {k: k for k in ("loc", "3d", "2d/submods", "events/code")}
    return rp.guess_area(paths, every).partition(" (")[0]


def _paths(g) -> list[str]:
    return [r["place"].rpartition(":")[0] or r["place"] for r in g.rows]


def target(area, kind: str, resp: str, known: list[cs.Case], edition: str) -> cs.Case | None:
    """Der Fall mit den meisten Funden derselben Art, aus demselben Bereich und mit derselben Zuständigkeit."""
    best, most = None, 0
    for c in known:
        n = sum(f" {kind} ".lower() in f" {k} " for k in c.names if k.startswith("sweep "))
        if c.kind or c.archived or c.auto != "sweep" or c.status in CLOSED or c.edition not in ("", edition) or n < 2 or n <= most:
            continue
        try:
            rep = json.loads(c.file.read_text(encoding="utf-8")).get("bugreport", {})
            said, where = str(rep.get("txt", {}).get("problem", "")), str(rep.get("vars", {}).get("what_where", ""))
        except (OSError, ValueError, AttributeError):
            continue
        if said.startswith(area.ENGLISH) and resp_of(where.split(", ")) == resp:
            best, most = c, n
    return best


def name(area, b: Bundle, several: bool = False) -> str:
    """several: Es gibt dieselbe Art noch einmal mit anderer Zuständigkeit."""
    return collect.titles(area, b.inside or b.found)[0] + (f" ({b.resp})" if several and b.resp else "")


def maybe(g, known: list[cs.Case]) -> cs.Case | None:
    """Fall, in dem einer der Einträge namentlich vorkommt, offene zuerst."""
    keys = {r["key"].lower() for r in g.rows}
    hit = [c for c in known if not c.kind and (keys & c.words or keys & c.names.keys() or keys & {str(v).lower() for v in c.names.values()})]
    return min(hit, key=lambda c: (c.status in CLOSED, c.archived), default=None)


def seen(b: Bundle, known: list[cs.Case]) -> Bundle:
    """Merkt sich am Vorschlag, was vielleicht schon gemeldet ist."""
    b.maybe = {n: c for n, g in enumerate(b.found) if (c := maybe(g, known))}
    return b


def propose(area, found: list, known: list[cs.Case], edition: str) -> list[Bundle]:
    """Ein einzelner Fund ist kein Sammelfall, außer es gibt schon einen, zu dem er gehört."""
    groups: dict[tuple[str, str], list] = {}
    for g in found:
        if not g.known and not g.refuted:
            groups.setdefault((g.kind, resp_of(_paths(g))), []).append(g)
    out = []
    for (kind, resp), gs in groups.items():
        b = seen(Bundle(kind, resp, gs, case=target(area, kind, resp, known, edition)), known)
        b.inside = [g for n, g in enumerate(gs) if g.ready and n not in b.maybe]
        if b.case or len(gs) > 1:
            b.title = name(area, b, sum(k == kind for k, _ in groups) > 1)
            out.append(b)
    return sorted(out, key=lambda b: (-b.ready, -len(b.found), b.kind))


def merge(area, chosen: list[Bundle]) -> Bundle:
    first = chosen[0]
    out = Bundle(first.kind if len({b.kind for b in chosen}) == 1 else "", first.resp if len({b.resp for b in chosen}) == 1 else "", [g for b in chosen for g in b.found], [g for b in chosen for g in b.inside],
                 case=next((b.case for b in chosen if b.case), None))
    at = 0
    for b in chosen:
        out.maybe |= {at + n: c for n, c in b.maybe.items()}
        at += len(b.found)
    mine = next((b.title for b in chosen if b.own_title), "")
    out.title, out.own_title = mine or name(area, out), bool(mine)
    return out


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Window(tk.Toplevel):
    NEW = "neuer Fall"

    def __init__(self, parent):
        """parent: das Fenster von MIDAS"""
        super().__init__(parent)
        self.parent, self.app, self.area = parent, parent.app, parent.area
        app, s = parent.app, parent.app.scale
        self.list = propose(self.area, parent.found, app.known_cases, app.edition)
        self.title("Sammelfälle vorschlagen")
        places.remember(app, self, "bundles", (int(1000 * s), int(640 * s)))
        self.minsize(int(700 * s), int(480 * s))
        self.transient(parent)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Gleiche Art des Fehlers und gleiche Zuständigkeit, ohne KI zusammengestellt. Angelegt wird nur, was du markierst, und erst auf Klick.")).pack(fill="x", pady=(0, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="Markierte anlegen", style="Accent.TButton", command=self.go)
        self.btn.pack(side="right")
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right", padx=8)
        self.lbl = app._wrapped(ttk.Label(low, style="Muted.TLabel"))
        self.lbl.pack(side="left", fill="x", expand=True)
        edit = ttk.Frame(f)
        edit.pack(side="bottom", fill="x", pady=(6, 0))
        ttk.Label(edit, text="Titel").pack(side="left")
        self.var_title = tk.StringVar(self)
        self.ent = ttk.Entry(edit, textvariable=self.var_title)
        self.ent.bind("<KeyRelease>", lambda e: self.titled())
        self.cmb = ttk.Combobox(edit, state="readonly", width=34)
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.aimed())
        self.cmb.pack(side="right")
        self.ent.pack(side="left", fill="x", expand=True, padx=8)
        self.tree = app._tree(f, (("title", "Titel", 380, True), ("n", "Ursachen", 80, False), ("rows", "Einträge", 80, False), ("ready", "davon bestätigt", 120, False), ("inside", "Dabei", 70, False), ("resp", "Zuständig", 120, False), ("to", "Wohin", 200, True)), sort=False, name="bundles")
        self.tree.configure(height=6)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        bar = ttk.Frame(f)
        bar.pack(fill="x", pady=(6, 0))
        self.btn_join = ttk.Button(bar, text="Markierte zusammenlegen", command=self.join)
        self.btn_join.pack(side="left")
        told = ttk.Frame(f)
        told.loose = True                                    # nur, wenn es etwas zu sagen gibt
        self.told = told
        self.btn_there = ttk.Button(told, text="↗ Fall öffnen", style="Small.TButton", command=self.open_there)
        self.btn_there.pack(side="right")
        self.lbl_there = app._wrapped(ttk.Label(told, foreground=app.pal["warn"]))
        self.lbl_there.pack(side="left", fill="x", expand=True)
        self.under = bar
        ttk.Label(bar, text="Darunter: Ein Klick nimmt einen Fund heraus oder dazu. Unbestätigtes ist nicht vorgewählt.", style="Muted.TLabel").pack(side="left", padx=8)
        self.rows = app._tree(f, (("in", "Dabei", 60, False), ("name", "Name", 230, True), ("level", "Stand", 130, False), ("there", "Vielleicht schon in", 200, True), ("note", "Bemerkung", 320, True)), sort=False, name="bundle-rows")
        self.rows.configure(height=7, selectmode="browse")
        self.rows.bind("<ButtonRelease-1>", self.toggle)
        self.rows.bind("<space>", self.toggle)
        self.rows.bind("<<TreeviewSelect>>", lambda e: self.show_there())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.fill()
        if self.list:
            self.tree.selection_set("0")
        else:
            self.lbl.configure(text="Nichts zu bündeln: Es gibt keine zwei neuen Funde derselben Art.")

    def chosen(self) -> list[Bundle]:
        return [self.list[int(i)] for i in self.tree.selection()]

    def fill(self, mark: list[Bundle] = ()):
        keep = mark or self.chosen()
        self.tree.delete(*self.tree.get_children())
        for n, b in enumerate(self.list):
            self.tree.insert("", "end", iid=str(n), values=self._values(b))
        self.tree.selection_set([str(n) for n, b in enumerate(self.list) if any(b is x for x in keep)])
        self.look()

    def _values(self, b: Bundle) -> tuple:
        return b.title, len(b.found), sum(len(g.rows) for g in b.found), b.ready, len(b.inside), b.resp or "–", f"{tr('anhängen')}: {b.case.title[:60]}" if b.case else tr(self.NEW)

    def look(self, rows: bool = True):
        sel = self.chosen()
        one = sel[0] if len(sel) == 1 else None
        if rows:
            self.rows.delete(*self.rows.get_children())
        for n, g in enumerate(one.found if one and rows else ()):
            self.rows.insert("", "end", iid=str(n), values=("✓" if g in one.inside else "", g.title, tr(g.says or ("sicher" if g.ready else "noch nicht bestätigt")), one.maybe[n].title[:80] if n in one.maybe else "", tr(g.rows[0]["note"])))
        self.show_there()
        if self.var_title.get() != (one.title if one else ""):
            self.var_title.set(one.title if one else "")
        self.ent.configure(state="normal" if one and not one.case else "disabled")
        there = target(self.area, one.kind, one.resp, self.app.known_cases, self.app.edition) if one and one.kind else one.case if one else None
        self.aims = [None] + ([there] if there else [])
        self.cmb.configure(state="readonly" if there else "disabled", values=[tr(self.NEW)] + ([f"{tr('anhängen')}: {there.title[:60]}"] if there else []))
        self.cmb.set((f"{tr('anhängen')}: {one.case.title[:60]}" if one.case else tr(self.NEW)) if one else "")
        self.btn_join.configure(state="normal" if len(sel) > 1 else "disabled")
        self.btn.configure(state="normal" if any(b.inside for b in sel) and not self.app.locked else "disabled")
        if sel:
            n = sum(bool(b.inside) for b in sel)
            self.lbl.configure(text="Noch kein Fund dabei. Unbestätigte kannst du unten einzeln dazunehmen, der Fall trägt dann das Schild „Unbestätigt“." if not n else "1 Fall wird angelegt oder ergänzt." if n == 1 else f"{n} Fälle werden angelegt oder ergänzt.")

    def there(self) -> cs.Case | None:
        """Der Fall zur gewählten Zeile, sonst der erste, der etwas davon nennt."""
        b, row = self._one(), next(iter(self.rows.selection()), "")
        return None if not b else b.maybe.get(int(row)) if row else next(iter(b.maybe.values()), None)

    def show_there(self):
        b, c = self._one(), self.there()
        if b and b.maybe:
            n = len(b.maybe)
            self.lbl_there.configure(text=followup.join("1 Fund kommt vielleicht schon in einem anderen Fall vor und ist nicht vorgewählt." if n == 1 else f"{n} Funde kommen vielleicht schon in anderen Fällen vor und sind nicht vorgewählt.", f"Vielleicht schon in „{c.title[:80]}“ enthalten." if c else ""))
            self.btn_there.configure(state="normal" if c and not self.app.locked else "disabled")
            if not self.told.winfo_manager():
                self.told.pack(fill="x", pady=(6, 0), after=self.under)
        else:
            self.told.pack_forget()

    def open_there(self):
        if (c := self.there()) and not self.app.locked:
            self.app.open_case_file(c.file)
            self.app.lift()

    def _one(self) -> Bundle | None:
        sel = self.chosen()
        return sel[0] if len(sel) == 1 else None

    def titled(self):
        if (b := self._one()) and self.var_title.get() != b.title:
            b.title, b.own_title = self.var_title.get(), True
            self.tree.item(self.tree.selection()[0], values=self._values(b))

    def aimed(self):
        if b := self._one():
            b.case = self.aims[max(0, self.cmb.current())]
            self.fill([b])

    def toggle(self, e):
        b, row = self._one(), self.rows.identify_row(e.y) if e.keysym == "??" else next(iter(self.rows.selection()), "")
        if not b or not row or e.keysym == "??" and self.rows.identify_region(e.x, e.y) != "cell":
            return
        g = b.found[int(row)]
        b.inside = [x for x in b.found if (x in b.inside) != (x is g)]
        if not b.own_title:
            b.title = name(self.area, b, b.title.endswith(f"({b.resp})"))
        self.tree.item(self.tree.selection()[0], values=self._values(b))
        self.rows.set(row, "in", "✓" if g in b.inside else "")      # nur diese Zeile, die Auswahl bleibt
        self.look(rows=False)

    def join(self):
        sel = self.chosen()
        if len(sel) > 1:
            new = merge(self.area, sel)
            at = next(n for n, b in enumerate(self.list) if b is sel[0])
            self.list = [b for b in self.list if not any(b is x for x in sel)]
            self.list.insert(at, new)
            self.fill([new])

    def go(self):
        app, made, notes = self.app, [], []
        if app.locked or app.batch:
            self.lbl.configure(text="Das geht erst, wenn die laufende Arbeit fertig ist.")
            return
        failed = ""
        for b in [b for b in self.chosen() if b.inside]:
            try:
                cid, sent = collect.put(app, self.area, b.inside, b.title.strip(), b.case, b.resp)
            except (OSError, ValueError) as exc:
                failed = f"Nicht gespeichert: {exc}"
                break
            made.append(cid)
            notes += [cid] if sent else []
            self.list = [x for x in self.list if x is not b]
        app.refresh_cases()
        if made:
            self.parent.regroup()
            app.cases_page.show_auto(made)
        self.fill()
        self.lbl.configure(text=failed or ("1 Fall angelegt oder ergänzt. Er ist in „Meldungen“ markiert." if len(made) == 1 else f"{len(made)} Fälle angelegt oder ergänzt. Sie sind in „Meldungen“ markiert."))
        if len(notes) == 1:
            followup.show(app, notes[0], last=True)
        elif notes:                                          # nicht für jeden ein Fenster
            app.var_info.set(f"{len(notes)} Nachmeldungen liegen bereit. In „Meldungen“ stehen sie in der Spalte „Nachmeldung“.")

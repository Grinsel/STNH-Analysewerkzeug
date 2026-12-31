"""
„Noch aktuell?“ Ein Bericht wurde zu einer bestimmten Fassung der Mod geschrieben. Haben sich die Stellen, die er nennt, seitdem in deiner Fassung geändert?
Es ist ein Vergleich, keine Untersuchung, und keine KI ist beteiligt. Ob ein Fehler wirklich weg ist, zeigt nur das Spiel. Das Ergebnis bleibt auf diesem PC.

  told_in   die Fassung auf diesem PC, zu der gemeldet wurde
  Judge     vergleicht jedes Paar nur einmal, auch bei vielen Berichten
  Window    ein Bericht, mehrere oder alle offenen, mit Liste und Vorher/Nachher
"""
from __future__ import annotations

import re
import threading
import tkinter as tk
from dataclasses import dataclass, field
from tkinter import ttk

import flow
import followup
import modlist
import modnews
import online
import places
import planlists
import postlink
import reposync
import sides
import whatnext
from lang import tr
from tips import tip

SAME, CHANGED, NONE, AWAY = "unverändert", "geändert", "nicht vergleichbar", "Fassung fehlt"
NOT_FIXED = "Geändert heißt nicht behoben."
WORD = re.compile(rb"[A-Za-z_][\w.]*")
FAST = ("events/", "common/", "localisation/english/", "localisation/replace/")      # dort stehen die Namen, die ein Bericht nennt


@dataclass
class Result:
    no: int
    title: str
    version: str                                 # gemeldete Fassung
    area: str = ""
    state: str = ""
    names: set = field(default_factory=set)
    hits: list = field(default_factory=list)     # geänderte Stellen (modnews.Change)
    instead: str = ""                            # womit verglichen wurde, wenn die gemeldete Fassung nicht da ist
    secret: bool = False                         # eine Seite ist nicht öffentlich

    def cell(self) -> str:
        n = len({(c.kind, c.name) for c in self.hits})
        return tr("1 Stelle geändert" if n == 1 else f"{n} Stellen geändert") if self.state == CHANGED else tr(self.state)

    def said(self) -> str:
        """Der ganze Satz dazu."""
        n = len({(c.kind, c.name) for c in self.hits})
        out = {SAME: ["Die genannten Stellen sind unverändert. Der Fehler ist wahrscheinlich noch da.", "Ein Nachtest lohnt sich vermutlich noch nicht."],
               CHANGED: ["1 genannte Stelle hat sich geändert." if n == 1 else f"{n} genannte Stellen haben sich geändert.", NOT_FIXED],
               NONE: ["Der Bericht nennt keine Stelle, die sich vergleichen lässt."],
               AWAY: ["Die gemeldete Fassung liegt nicht auf diesem PC. Wähle oben eine andere, mit der verglichen werden soll."]}.get(self.state, [])
        if self.instead:
            out = [f"Achtung: Die gemeldete Fassung {self.version or '?'} liegt nicht auf diesem PC. Verglichen wurde mit {self.instead}.", *out]
        return followup.join(*out)


def told_in(version: str, sources: list[sides.Source], stands) -> tuple[sides.Source, sides.Stand] | None:
    """stands(Fassung) -> ihre Stände. Der Ordner selbst geht vor, dann der Git-Verlauf. Version ohne Ziffern und Buchstaben einer Prüfsumme: unbekannt."""
    m = re.search(r"\b[0-9a-f]{6,12}\b", (version or "").lower())
    if not m:
        return None
    want = m[0][:6]
    for s in sources:
        if s.fact and s.fact.version[:6] == want:
            return s, sides.Stand("", "", s.version())
    for s in sources:
        if s.key != sides.DEV and s.repo and (hit := next((x for x in stands(s) if x.sha and x.short[:6] == want), None)):
            return s, hit
    return None


def mentioned(side, names: set[str], say=lambda m: None) -> set[str]:
    """Welche dieser Namen gibt es auf dieser Seite überhaupt? Sonst hieße es „unverändert“, obwohl es die Stelle dort nie gab."""
    want, out = {n.encode() for n in names}, set()
    for path, blob in side.files(say).items():
        if want and path.startswith(FAST) and path.lower().endswith((".txt", ".yml")):
            hit = want & {w.lower() for w in WORD.findall(side.text(path, blob).encode("utf-8", "replace"))}
            out |= hit
            want -= hit
    return {n.decode() for n in out}


class Judge:
    def __init__(self, sources: list[sides.Source], mine: tuple[sides.Source, sides.Stand], instead: tuple[sides.Source, sides.Stand] | None = None, say=lambda m: None, stop=lambda: False):
        self.sources, self.mine, self.instead, self.say, self.stop = sources, mine, instead, say, stop
        self._stands, self._seen, self._all, self._sides = {}, {}, {}, {}

    def stands(self, s: sides.Source) -> list[sides.Stand]:
        if s.id not in self._stands:
            self._stands[s.id] = s.stands(others=True)
        return self._stands[s.id]

    def side(self, at: tuple[sides.Source, sides.Stand]):
        key = at[0].id, at[1].sha
        if key not in self._sides:
            self._sides[key] = at[0].side(at[1])
        return self._sides[key]

    def changes(self, a: tuple) -> dict[str, list[modnews.Change]]:
        """Name -> Änderungen zwischen a und der eigenen Fassung."""
        key = a[0].id, a[1].sha
        if key not in self._seen:
            by: dict[str, list[modnews.Change]] = {}
            every = self._all[key] = []
            if key != (self.mine[0].id, self.mine[1].sha):
                for c in modnews.between(self.side(a), self.side(self.mine), self.say)[0]:
                    if c.state != "nur Kommentare/Leerzeichen" and c.kind != "Datei":
                        by.setdefault(sides.base(c.name).lower(), []).append(c)
                        every.append(c)
            self._seen[key] = by
        return self._seen[key]

    def all_of(self, a: tuple) -> list[modnews.Change]:
        self.changes(a)
        return self._all[a[0].id, a[1].sha]

    def many(self, rows: list[dict], done=lambda r: None) -> list[Result]:
        out, wait = [], []
        for r in rows:
            if self.stop():
                break
            x = Result(r["number"], online.title(r), online.text(r.get("mod_version"), 30), ", ".join(online.text(t, 30) for t in r.get("tags") or () if isinstance(t, str) and t != "Bug"), names=reposync.names(r))
            out.append(x)
            if not x.names:
                x.state = NONE
                done(x)
                continue
            a = told_in(x.version, self.sources, self.stands)
            if not a and self.instead:
                a, x.instead = self.instead, sides.title(*self.instead)
            if not a:
                x.state = AWAY
                done(x)
                continue
            x.secret = sides.DEV in (a[0].key, self.mine[0].key)
            by = self.changes(a)
            x.hits = [c for n in sorted(x.names) for c in by.get(n, ())]
            if x.hits:
                x.state = CHANGED
                done(x)
            else:
                wait.append(x)
        if wait and not self.stop():
            there = mentioned(self.side(self.mine), set().union(*(x.names for x in wait)), self.say)
            for x in wait:
                x.state = SAME if x.names & there else NONE
                done(x)
        return out


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

BUTTON = "Noch aktuell? …"
ALL, ALL_OPEN = "Welche Berichte betrifft die neue Beta? …", "Welche Berichte betrifft die neue Fassung? …"
RANK = {CHANGED: 0, SAME: 1, NONE: 2, AWAY: 3}   # so stehen sie nach dem Prüfen untereinander
KEY = "uptodate"                                 # zuletzt gewählte Fassungen


def all_label(cfg: dict) -> str:
    """Versprochen wird nur, dass sich eine Stelle geändert hat, nicht, dass der Fehler weg ist."""
    return ALL if any(x["kind"] == modlist.BETA for x in modlist.rows(cfg)) else ALL_OPEN


class Window(tk.Toplevel):
    def __init__(self, app, parent=None, numbers: list[int] | None = None, get=reposync.fetch, newest: bool = False):
        """numbers: nur diese Berichte. None: alle offenen Fehlerberichte im Repo, auch ohne eigenen Fall dazu. newest: gleich gegen den Ordner prüfen, aus dem berichtet wird"""
        super().__init__(parent or app)
        self.app, self.numbers, self.get, self.newest = app, numbers, get, newest
        self.rows: list[dict] = []
        self.sources: list[sides.Source] = []
        self.results: dict[int, Result] = {}
        self.stop, self.busy, self.run_ = False, True, 0
        s = app.scale
        self.title("Noch aktuell?")
        places.remember(app, self, "uptodate", (int(980 * s), int(660 * s)))
        self.minsize(int(620 * s), int(480 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Kommt eine neue Fassung, siehst du hier, welche Berichte sie betrifft: Hat sich eine Stelle geändert, lohnt sich ein Nachtest. Verglichen wird mit der Fassung, zu der gemeldet wurde. Ohne KI, nur lesend, kein Status ändert sich.")).pack(fill="x", pady=(0, 6))
        pick = ttk.Frame(f)
        pick.pack(fill="x", pady=(0, 6))
        self.boxes = {}
        for key, text, hint in (("mine", "Meine Fassung:", "Mit dieser Fassung wird verglichen. Eintragen kannst du sie unter ⚙ Einstellungen, „Ordner“."), ("instead", "Fehlt die gemeldete, nimm:", "Liegt die gemeldete Fassung nicht auf deinem PC, wird diese genommen. Das steht dann beim Ergebnis dabei.")):
            ttk.Label(pick, text=text).pack(side="left", padx=(0, 4))
            box = self.boxes[key] = tip(ttk.Combobox(pick, state="readonly", width=30), hint)
            box.log_name, box.log_value = text, lambda b=box: f"Nr. {b.current() + 1}"
            box.pack(side="left", padx=(0, 10))
            box.bind("<<ComboboxSelected>>", lambda e: self.look())
        self.btn = tip(ttk.Button(pick, text="▶  Prüfen", style="Accent.TButton", command=self.run, state="disabled"), "Beginnt den Vergleich. Bei vielen Berichten dauert er etwas, das Werkzeug bleibt benutzbar.")
        self.btn.pack(side="left")
        flow.Wrap(pick, s)
        self.lbl_sum = app._wrapped(ttk.Label(f, style="Head.TLabel"))      # die Zusammenfassung steht über der Liste
        self.lbl_sum.pack(fill="x", pady=(0, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right")
        self.btn_plan = tip(ttk.Button(low, text="✅ In den Testplan", command=self.to_plan, state="disabled"), "Legt für die markierten Berichte je einen Punkt an, nur mit Nummer und Titel.")
        self.btn_plan.pack(side="left")
        self.btn_there = tip(ttk.Button(low, text="↗ Bericht ansehen", command=lambda: postlink.report(app, self.one().no), state="disabled"), "Öffnet den Bericht auf der Webseite.")
        self.btn_there.pack(side="left", padx=6)
        self.btn_near = tip(ttk.Button(low, text="↔ Genau ansehen …", command=self.near, state="disabled"), "Zeigt die Stellen dieses Berichts in einem großen Fenster, damals und jetzt nebeneinander.")
        self.btn_near.pack(side="left")
        self.lbl = app._wrapped(ttk.Label(low, text="Lade die Berichte …"))
        self.lbl.pack(side="left", fill="x", expand=True, padx=6)
        self.txt = app._textbox(f, height=11)
        self.txt.master.pack(side="bottom", fill="both", expand=True, pady=(8, 0))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.tree = app._tree(f, (("no", "Nr.", 65, False), ("title", "Titel", 380, True), ("area", "Bereich", 150, False), ("version", "Gemeldet zu", 110, False), ("state", "Ergebnis", 170, False)), name="uptodate", picks=("area", "version", "state"), count=True)
        self.tree.configure(height=6)
        self.tree.log_ids = True
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        whatnext.reports(app, self.tree, lambda row: _Hint({int(row): self.tree.set(row, "title")}), True)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        self.load()

    # ---------- Laden ----------
    def load(self):
        app = self.app

        def work():
            why, rows = "", []
            try:
                rows = self.get()[0]
            except online.NotThere as exc:
                why = str(exc)
            sources = sides.look(sides.found(app.cfg))
            app.q.put(("callback", lambda: self.winfo_exists() and self.loaded(rows, sources, why)))
        threading.Thread(target=work, daemon=True).start()

    def loaded(self, rows, sources, why: str):
        self.busy, self.sources = False, sources
        self.rows = [r for r in rows if r.get("kind") == "bug" and (r["number"] in self.numbers if self.numbers is not None else not r.get("closed"))]
        labels, last = [s.label() for s in sources], self.app.cfg.get(KEY) if isinstance(self.app.cfg.get(KEY), dict) else {}
        for key, box in self.boxes.items():
            box.configure(values=labels if key == "mine" else [tr("nichts, dann nicht vergleichen"), *labels])
        at = lambda k: next((n for n, s in enumerate(sources) if s.id == k), None)
        used = at(modlist.locate.key(self.app.cfg.get("mod_root") or "?"))      # die, aus der berichtet wird, nicht irgendein neuerer Arbeitsstand
        if sources:
            self.boxes["mine"].current(n if (n := at(last.get("mine"))) is not None else used or 0)
            shop = next((n for n, s in enumerate(sources) if s.key == sides.WORKSHOP), None)
            self.boxes["instead"].current(0 if last.get("instead") == "" else (n if (n := at(last.get("instead"))) is not None else shop if shop is not None else -1) + 1)
        for r in self.rows:
            self.tree.insert("", "end", iid=str(r["number"]), values=(f"#{r['number']}", online.title(r), ", ".join(online.text(t, 30) for t in r.get("tags") or () if isinstance(t, str) and t != "Bug"), online.text(r.get("mod_version"), 30) or "–", ""))
        self.lbl.configure(text=why or ("Es ist noch keine Fassung eingetragen. Das geht unter ⚙ Einstellungen, „Ordner“." if not sources else "Diese Berichte gibt es im Repo nicht oder noch nicht." if not self.rows else ""))
        self.look()
        if self.newest and used is not None:
            self.boxes["mine"].current(used)
        if self.rows and sources and (self.numbers is not None or self.newest):      # wer von einem Bericht kommt, will gleich das Ergebnis sehen
            self.run()

    def chosen(self, key: str) -> tuple[sides.Source, sides.Stand] | None:
        n = self.boxes[key].current() - (key == "instead")
        return (s := self.sources[n], sides.Stand("", "", s.version())) if 0 <= n < len(self.sources) else None

    # ---------- Prüfen ----------
    def run(self):
        app, mine, instead = self.app, self.chosen("mine"), self.chosen("instead")
        if self.busy or not mine or not self.rows:
            return
        app.set_option(KEY, {"mine": mine[0].id, "instead": instead[0].id if instead else ""})
        self.results.clear()
        self.lbl_sum.configure(text="")
        for i in self.tree.get_children():
            self.tree.set(i, "state", "…")
        self.busy, self.stop = True, False
        self.look()
        self.run_ += 1
        now, alive = self.run_, lambda: self.winfo_exists() and now == self.run_
        say = lambda m: app.q.put(("callback", lambda: alive() and self.lbl.configure(text=m)))

        def work():
            why = ""
            try:
                Judge(self.sources, mine, instead, say, lambda: self.stop).many(self.rows, lambda x: app.q.put(("callback", lambda: alive() and self.got(x))))
            except Exception as exc:  # noqa: BLE001
                why = "Der Vergleich ist fehlgeschlagen" + ("." if mine[0].key == sides.DEV else f": {exc}")      # die Meldung kann Namen aus dem Entwicklungsstand enthalten
            app.q.put(("callback", lambda: alive() and self.done(why)))
        threading.Thread(target=work, daemon=True).start()

    def got(self, x: Result):
        self.results[x.no] = x
        if self.tree.exists(str(x.no)):
            self.tree.set(str(x.no), "state", x.cell())

    def done(self, why: str):
        self.busy = False
        n = {s: sum(x.state == s for x in self.results.values()) for s in (SAME, CHANGED, NONE, AWAY)}
        self.lbl.configure(text=why)
        self.lbl_sum.configure(text="" if why else f"{len(self.results)} Berichte: {n[CHANGED]} geändert, {n[SAME]} unverändert, {n[NONE] + n[AWAY]} nicht vergleichbar.")
        order = sorted(self.results.values(), key=lambda x: (RANK.get(x.state, 9), -x.no))
        for at, x in enumerate(x for x in order if self.tree.exists(str(x.no))):
            self.tree.move(str(x.no), "", at)
        for i in self.tree.get_children():
            if self.tree.set(i, "state") == "…":
                self.tree.set(i, "state", "")
        if not self.tree.selection() and (rows := self.tree.get_children()):
            self.tree.selection_set(rows[0])
        self.look()

    # ---------- Ansehen ----------
    def marked(self) -> list[Result]:
        return [x for i in self.tree.selection() if (x := self.results.get(int(i)))]

    def one(self) -> Result | None:
        got = self.marked()
        return got[0] if len(got) == 1 else None

    def look(self):
        got, one = self.marked(), self.one()
        self.btn.configure(state="normal" if not self.busy and self.sources and self.rows else "disabled")
        self.btn_plan.configure(state="normal" if got and not self.busy else "disabled")
        for b in (self.btn_there, self.btn_near):
            b.configure(state="normal" if one else "disabled")
        text = "" if not one else "\n\n".join([f"#{one.no} {one.title}", one.said(), *(f"{c.name}  ({tr(c.state)})\n{c.file}\n{c.diff() or tr('(kein Textunterschied)')}" for c in one.hits[:20])])
        if text != self.txt.get("1.0", "end-1c"):
            self.app._set_text(self.txt, text)

    def near(self):
        if x := self.one():
            self.app.compare_at(x.title, x.names, no=x.no, version=x.version, parent=self, get=lambda: (self.rows, ""))

    def to_plan(self):
        """Nur Nummer und Titel. Aus dem Entwicklungsstand kommt nichts hinein, auch nicht, welche Stellen sich geändert haben (whatnext.WHY)."""
        got, app = self.marked(), self.app
        if not got:
            return
        app.show_testplan()
        plan = app._testplan.plan
        home = plan.make(planlists.OWN)
        have, first = {p["title"] for p in plan.points}, ""
        for x in got:
            title = f"#{x.no} {x.title}"
            if title not in have:
                p = plan.add(list=home["id"], title=title, head=tr("Berichte nachtesten"))
                first = first or p["id"]
        app._testplan.save() and app._testplan.fill(first)
        app._testplan.var_info.set("Steht jetzt im Testplan. Unverändertes zu testen lohnt sich vermutlich noch nicht." if any(x.state == SAME for x in got) else "Steht jetzt im Testplan.")

    def close(self):
        self.stop = True
        self.destroy()


class _Hint:
    """Damit Doppelklick und Rechtsklick wie in den anderen Tabellen gehen (whatnext.reports)."""

    def __init__(self, reports: dict[int, str]):
        self.reports = reports

"""
Eine Auswahl für Fassung und Stand zugleich: ein Knopf, der sagt, was gewählt ist, und darunter eine Liste mit Suche.

  Book    alle Fassungen mit ihren Ständen. Gelesen wird in einem einzigen Faden, das Ergebnis gilt für jede Auswahl im Fenster
  Drop    die aufgeklappte Liste, eine je Fenster
  Pick    der Knopf dazu. Er merkt sich den Stand selbst, nie dessen Nummer in der Liste
"""
from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import ttk

import role
import sides
import touch
from lang import tr
from tips import tip

NEWEST, BEFORE, FOLDER = "", "vorige", "folder"  # statt eines Commits: der oberste, der darunter, der Ordner mit eigenen Änderungen
FEW = 5                                          # so viele Stände je Ordner stehen gleich da
ICON = {sides.WORKSHOP: "🌐", sides.RELEASE: "📤", sides.BETA: "🧪", sides.DEV: "🔧"}
READING = "wird gelesen …"


def day(when: float, clock: bool = False) -> str:
    return time.strftime("%d.%m.%Y %H:%M" if clock else "%d.%m.%Y", time.localtime(when)) if when else ""


def key(at: tuple[sides.Source, sides.Stand]) -> tuple[str, str]:
    """So wird eine Seite gemerkt."""
    return at[0].id, at[1].sha or (FOLDER if at[0].repo else "")


class Book:
    def __init__(self, app, loaded, more=lambda source: None):
        """loaded(): die Fassungen sind da. more(Fassung): ihr Verlauf ist gelesen, oder es steht fest, ob in ihr etwas geändert wurde"""
        self.app, self._loaded, self._more, self._now = app, loaded, more, 0
        self.sources: list[sides.Source] = []
        self.stands: dict[str, list[sides.Stand]] = {}       # Commits, neueste zuerst, und am Schluss der Ordner selbst
        self.own: dict[str, bool | None] = {}                # Ordner -> anders als sein neuester Commit? None: nicht bekannt
        self.others: dict[str, list[sides.Stand]] = {}       # andere Zweige, erst auf Wunsch
        self.done = False                                    # schon einmal nachgesehen?

    def forget(self):
        self._now += 1
        self.sources, self.stands, self.own, self.others = [], {}, {}, {}

    def load(self):
        """Im Hintergrund: Ein Ordner kann auf einer Platte liegen, die erst anlaufen muss."""
        self._now += 1
        now, app, found = self._now, self.app, sides.found(self.app.cfg)

        def post(fn):
            app.q.put(("callback", lambda: now == self._now and fn()))

        def work():
            sources = sides.look(found)
            deep = [s for s in sources if s.repo]
            first = next((s for s in deep if s.key == sides.BETA), None)      # von ihr hängt ab, was voreingestellt ist
            rows = {s.id: s.stands() for s in sources if s is first or s not in deep}
            post(lambda: self._take(sources, rows))
            for s in deep:
                if s is not first:
                    post(lambda s=s, got=s.stands(): (self.stands.__setitem__(s.id, got), self._more(s)))
            for s in deep:
                post(lambda s=s, got=s.own_changes(): (self.own.__setitem__(s.id, got), self._more(s)))
        threading.Thread(target=work, daemon=True).start()

    def _take(self, sources, rows):
        here = {s.id for s in sources}
        self.sources, self.done = sources, True
        self.stands = {k: v for k, v in self.stands.items() if k in here} | rows      # was schon da war, gilt, bis es neu gelesen ist
        self._loaded()

    def by(self, ident: str) -> sides.Source | None:
        return next((s for s in self.sources if s.id == ident), None)

    def newest(self, source: sides.Source) -> sides.Stand | None:
        return next(iter(self.stands.get(source.id, ())), None)

    def beta(self) -> sides.Source | None:
        """Die neueste Beta mit mehr als einem Stand."""
        return next((s for s in self.sources if s.key == sides.BETA and len([x for x in self.stands.get(s.id, ()) if x.sha]) > 1), None)

    def resolve(self, source: sides.Source, sha: str) -> sides.Stand | None:
        """None: noch nicht gelesen."""
        rows = self.stands.get(source.id)
        if not rows:
            return None
        if sha == FOLDER:
            return rows[-1] if self.own.get(source.id) is not False else rows[0]
        if sha == BEFORE:
            return rows[min(1, max(0, len(rows) - 2))]
        return rows[0] if not sha else next((x for x in (*rows, *self.others.get(source.id, ())) if x.sha == sha), None) or source.repo and source.at(sha) or rows[0]

    def word(self, source: sides.Source, stand: sides.Stand) -> str:
        rows = self.stands.get(source.id, [])
        if not stand.sha:
            return ("mit eigenen Änderungen" if self.own.get(source.id) else "") if source.repo and len(rows) > 1 else "veröffentlicht" if source.key == sides.WORKSHOP else ""
        n = next((n for n, x in enumerate(rows) if x.sha == stand.sha), -1)
        return {0: "neueste", 1: "vorige"}.get(n, "")

    def visible(self, source: sides.Source) -> list[sides.Stand]:
        """Der Ordner selbst steht oben, wenn er eigene Änderungen hat. Ist das nicht bekannt, ganz unten. Sonst gar nicht, er ist dann der neueste Commit."""
        rows = self.stands.get(source.id, [])
        if len(rows) < 2:
            return rows
        own = self.own.get(source.id)
        return [rows[-1], *rows[:-1]] if own else rows if own is None else rows[:-1]

    def branches(self, source: sides.Source, then):
        """Die anderen Zweige, nur für Entwickler."""
        now = self._now

        def work():
            have = {x.sha for x in self.stands.get(source.id, ())}
            got = [x for x in source.stands(others=True) if x.sha not in have]
            self.app.q.put(("callback", lambda: now == self._now and (self.others.__setitem__(source.id, got), then())))
        threading.Thread(target=work, daemon=True).start()


class Pick(ttk.Button):
    def __init__(self, parent, drop: "Drop", name: str, hint: str, chosen=lambda: None):
        """name: so heißt sie im Protokoll, was gewählt ist, steht dort nie"""
        super().__init__(parent, command=lambda: drop.toggle(self), width=-36)      # wenigstens so breit, sonst wie der Text
        self.drop, self.book, self.chosen, self.log_name = drop, drop.book, chosen, name
        self.source: sides.Source | None = None
        self.at: sides.Stand | None = None
        self.wish = NEWEST
        tip(self, hint)
        self.show()

    @property
    def now(self) -> tuple[sides.Source, sides.Stand] | None:
        """None auch, solange der Verlauf noch gelesen wird: Verglichen wird nur, was dasteht."""
        return (self.source, self.at) if self.source and self.at else None

    @property
    def key(self) -> tuple[str, str]:
        return key(self.now) if self.now else (self.source.id, self.wish) if self.source else ("", "")

    def set(self, source: sides.Source | None, sha: str = NEWEST):
        self.source, self.wish = source, sha
        self.at = self.book.resolve(source, sha) if source else None
        self.show()

    def look_again(self):
        """Es wurde etwas nachgelesen. Was schon gewählt ist, bleibt."""
        if self.source and (not self.at or not self.at.sha):
            self.set(self.source, self.key[1] if self.at else self.wish)
        else:
            self.show()

    def show(self):
        s, at = self.source, self.at
        text = " · ".join(x for x in ((s.name or tr(sides.NAMES[s.key]))[:24], *((at.short if s.key != sides.DEV else "", day(at.when), tr(self.book.word(s, at))) if at else (tr(READING),))) if x) if s else tr("Bitte wählen")
        self.configure(text=f"{ICON[s.key] + ' ' if s else ''}{text}  ▾")


class Drop(ttk.Frame):
    """Liegt über dem Fenster. Zu geht sie mit einer Wahl, Esc oder einem Klick daneben."""

    def __init__(self, app, win, book: Book):
        super().__init__(win, padding=2, style="Grip.TFrame")
        self.app, self.win, self.book, self.of = app, win, book, None
        self._all: set[str] = set()                          # Ordner, bei denen auch die älteren zu sehen sind
        self.rows: dict[str, tuple] = {}                     # Zeile -> (was, Fassung, Stand)
        f = ttk.Frame(self, padding=8)
        f.pack(fill="both", expand=True)
        top = ttk.Frame(f)
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Suche:").pack(side="left")
        self.var = tk.StringVar(self)
        self.find = tip(ttk.Entry(top, textvariable=self.var), "Tippe einen Teil von Name, Version oder Datum.")
        self.find.log_name = "Fassung suchen"
        self.find.pack(side="left", fill="x", expand=True, padx=(4, 0))
        self.var.trace_add("write", lambda *_: self.of and self.fill())
        s = app.scale
        self.tree = app._tree(f, (("mark", "", 60, False), ("name", "Name", 260, True), ("day", "Datum", 160, False), ("word", "Stand", 190, False)), sort=False, wide=False, name="stand-pick", left=("day", "word"))
        self.tree.configure(show="", selectmode="browse", height=8)
        self.tree.column("mark", width=int(30 * s), minwidth=int(30 * s))
        self.tree.log_ids = True                             # Namen und Commits gehören nicht ins Protokoll
        self.swipe = touch.Swipe(self.tree, s, self.tapped)
        self.tree.bind("<Return>", lambda e: self.take(next(iter(self.tree.selection()), "")) or "break")
        self.find.bind("<Return>", lambda e: self._only() or "break")
        self.find.bind("<Down>", lambda e: self._down() or "break")
        for w in (self.tree, self.find):
            w.bind("<Escape>", lambda e: self.shut() or "break")
        win.bind("<ButtonPress-1>", self._beside, add="+")

    # ---------- Auf und zu ----------
    def toggle(self, pick: Pick):
        self.shut() if self.of is pick else self.show(pick)

    def show(self, pick: Pick):
        self.var.set("")
        self.of = pick
        self._all.clear()
        self.fill()
        self.follow()
        self.lift()
        self.find.focus_set()

    def shut(self):
        self.of = None
        self.place_forget()

    def follow(self):
        if not self.of:
            return
        s, win, b = self.app.scale, self.win, self.of
        x, y = b.winfo_rootx() - win.winfo_rootx(), b.winfo_rooty() - win.winfo_rooty() + b.winfo_height() + int(4 * s)
        wide = min(int(700 * s), win.winfo_width() - int(16 * s))
        self.place(x=max(int(8 * s), min(x, win.winfo_width() - wide - int(8 * s))), y=y, width=wide, height=min(int(460 * s), win.winfo_height() - y - int(8 * s)))

    def _beside(self, e):
        if self.of and isinstance(e.widget, tk.Misc) and e.widget.winfo_toplevel() is self.win and not str(e.widget).startswith(str(self)) and e.widget is not self.of:
            self.shut()

    # ---------- Zeilen ----------
    def fill(self):
        t, book, want = self.tree, self.book, self.var.get().lower().split()
        at = t.yview()[0]
        t.delete(*t.get_children())
        self.rows.clear()
        t.tag_configure("head", font=("Segoe UI", 10, "bold"), foreground=self.app.pal["accent"])
        t.tag_configure("more", foreground=self.app.pal["muted"])

        def add(what, source=None, stand=None, values=(), tags=()):
            row = f"r{len(self.rows)}"
            self.rows[row] = (what, source, stand)
            t.insert("", "end", iid=row, values=values, tags=tags)
        kinds = {}
        for s in book.sources:
            if len(book.stands.get(s.id, ())) == 1:
                kinds.setdefault(s.key, []).append(s)
        done = set()
        for s in book.sources:
            rows = book.visible(s)
            if len(book.stands.get(s.id, ())) == 1:          # nur ein Stand: gleiche Art unter einer Überschrift
                if s.key not in done:
                    done.add(s.key)
                    same = kinds[s.key]
                    self._group(add, s.name if len(same) == 1 else tr(sides.NAMES[s.key]), [(x, book.stands[x.id][0]) for x in same], want, len(same) > 1)
                continue
            hits = [(s, x) for x in rows]
            older = not want and s.id not in self._all and len(hits) > FEW + 1
            other = [(s, x) for x in book.others.get(s.id, ())]
            self._group(add, s.name, hits[:FEW] if older else hits + other, want, False, not rows)
            if older:
                add("older", s, None, ("", tr("Ältere zeigen …"), "", ""), ("more",))
            elif not want and s.repo and s.id not in book.others and role.of(self.app.cfg) == role.DEV:
                add("branches", s, None, ("", tr("Andere Zweige zeigen …"), "", ""), ("more",))
        if not self.rows:
            add("none", values=("", tr("Nichts gefunden" if want else "Noch keine Fassung eingetragen"), "", ""), tags=("more",))
        now = self.of and self.of.now
        if row := next((i for i, (what, s, x) in self.rows.items() if what == "stand" and now and key((s, x)) == key(now)), None):
            t.set(row, "mark", "✓")
            t.selection_set(row)
            t.focus(row)
        t.yview_moveto(at)

    def _group(self, add, head: str, rows, want: list[str], named: bool, reading: bool = False):
        out = []
        for s, x in rows:
            what = f"{s.name} · {x.what or x.short}".strip(" ·") if named else x.what or x.short or s.name
            if s.repo and not x.sha:
                what = tr("Ordner, wie er jetzt ist")
            cells = ("", what, day(x.when or s.when, True), tr(self.book.word(s, x)))
            if all(w in f"{s.name} {tr(sides.NAMES[s.key])} {' '.join(cells)}".lower() for w in want):
                out.append((s, x, cells))
        if out or reading and not want:
            add("head", values=("", head, tr(READING) if reading else "", ""), tags=("head",))
        for s, x, cells in out:
            add("stand", s, x, cells)

    # ---------- Bedienen ----------
    def tapped(self, x: int, y: int):
        self.take(self.tree.identify_row(y))

    def _down(self):
        self.tree.focus_set()
        if not self.tree.selection() and (row := next((i for i, r in self.rows.items() if r[0] == "stand"), None)):
            self.tree.selection_set(row)
            self.tree.focus(row)

    def _only(self):
        hits = [i for i, r in self.rows.items() if r[0] == "stand"]
        if len(hits) == 1:
            self.take(hits[0])

    def take(self, row: str):
        what, source, stand = self.rows.get(row, ("", None, None))
        if what == "older":
            self._all.add(source.id)
            self.fill()
        elif what == "branches":
            self.tree.set(row, "name", tr(READING))
            self._all.add(source.id)
            self.book.branches(source, lambda: self.of and self.fill())
        elif what == "stand" and (pick := self.of):
            self.shut()
            pick.source, pick.at, pick.wish = source, stand, key((source, stand))[1]
            pick.show()
            pick.chosen()

"""
Tabellen sortieren und mit der Tastatur anspringen, für alle Listen des Werkzeugs gleich.

  Klick auf eine Überschrift   aufsteigend (▲), noch einmal absteigend (▼), dann wieder die Ausgangsordnung
  Umschalt + Klick             nimmt eine weitere Spalte dazu (▲1 ▼2): erst nach der einen, bei Gleichem nach der anderen
  Buchstaben tippen            springt zum ersten Eintrag, der so beginnt; mehrere schnell getippte zählen zusammen („th_“), derselbe noch einmal geht weiter
  Rechtsklick auf Überschrift  Menü zu dieser Spalte, siehe Table.head_menu
  ▾ an einer Überschrift       filtert nach den Werten dieser Spalte, siehe tablefilter.py. Strg + Umschalt + L zeigt alles auch ohne Maus
  Strg + A                     markiert alle sichtbaren Zeilen, wo man mehrere markieren kann

Zahlen, Größen und Daten sortieren nach ihrem Wert, Leeres steht immer am Ende. In Listen mit Gruppen wird innerhalb der Gruppe sortiert.
"""
from __future__ import annotations

import re
import time
import tkinter as tk
import unicodedata
import weakref
from tkinter import ttk

import lang
import tablefilter
import tips
from lang import tr

LAST = "last"                                               # Zeilen mit dieser Marke bleiben am Ende
MOST = 3                                                    # Spalten, nach denen zugleich sortiert wird
PAUSE = 1.0                                                 # Sekunden, bis neu getippt statt weitergetippt wird
DATE = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})(?:\s+(\d{1,2}):(\d\d))?")
NUMBER = re.compile(r"([+-]?\d+(?:[.,]\d+)?)\s*(KB|MB|GB|%)?")
UNIT = {"KB": 1024, "MB": 1024 ** 2, "GB": 1024 ** 3}
SIGNS = "☑✓●⚠✗☐"                                          # Zellen, in denen nur ein Zeichen steht: angekreuzt zuerst
NOTHING = ("", "–")
_all: "weakref.WeakSet[Table]" = weakref.WeakSet()


def plain(s: str) -> str:
    """Klein, ohne Akzente (ä = a) und ohne Symbole davor."""
    s = "".join(c for c in unicodedata.normalize("NFKD", s.casefold()) if not unicodedata.combining(c))
    return re.sub(r"^[^\w]+", "", s)


def value(text: str) -> tuple:
    """Sortierschlüssel für das, was in der Zelle steht."""
    text = str(text).strip()
    if m := DATE.fullmatch(text):
        d, mo, y, h, mi = (int(x or 0) for x in m.groups())
        return 0, (((y * 100 + mo) * 100 + d) * 100 + h) * 100 + mi
    if m := NUMBER.fullmatch(text):
        return 0, float(m.group(1).replace(",", ".")) * UNIT.get(m.group(2), 1)
    if text and text[0] in SIGNS and not plain(text):
        return 1, ((-1, SIGNS.index(text[0]), ""),)
    return 1, tuple((0, int(p), "") if p.isdecimal() else (1, 0, p) for p in re.split(r"(\d+)", plain(text)) if p)      # „Zeile 9“ vor „Zeile 10“


def turn(col: str, now: tuple[str, bool] | None, home: tuple[str, bool] | None = None) -> tuple[str, bool] | None:
    """Nächste Ordnung nach einem Klick: (Spalte, absteigend). home: Ausgangsordnung, None = wie die Liste gefüllt wurde."""
    if now is None or now[0] != col:
        return col, False
    if now == home:
        return col, not now[1]
    return home if now[1] else (col, True)


def turn_more(keys: list[tuple[str, bool]], col: str, home: tuple[str, bool] | None = None) -> list[tuple[str, bool]]:
    """Umschalt + Klick: Die Spalte kommt dazu, dreht sich beim zweiten Mal um und fällt beim dritten wieder weg."""
    out = list(keys)
    n = next((i for i, (c, _) in enumerate(out) if c == col), None)
    if n is None:
        return (out + [(col, False)])[:MOST] if len(out) < MOST else out[:-1] + [(col, False)]
    if out[n][1] and len(out) > 1:
        del out[n]
    else:
        out[n] = (col, not out[n][1])
    return out


def new_menu(parent) -> tk.Menu:
    p = parent._root().pal
    return tk.Menu(parent, tearoff=False, bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"], disabledforeground=p["muted"], selectcolor=p["fg"], relief="flat")


class Table:
    HINT = "Klick sortiert: ▲, ▼, dann wieder wie am Anfang. Umschalt + Klick nimmt eine weitere Spalte dazu, zum Beispiel erst nach „Analyse“ und darin nach „Status“. Trennlinie ziehen ändert die Breite, Doppelklick darauf passt sie an. Rechtsklick zeigt mehr. ▾ filtert."

    def __init__(self, tree: ttk.Treeview, sort: bool = True, name: str = ""):
        """sort=False: nur Springen, z. B. bei den Abhängigkeiten, deren Reihenfolge die Verschachtelung zeigt. name: darunter merkt sich das Werkzeug Breiten und mehr."""
        tree.name = name or "-".join(tree["columns"])
        self.tree, self.keys, self.own = tree, [], None      # keys: (Spalte, absteigend), die wichtigste zuerst. own: eigene Sortierung der Seite, bekommt (Spalte, dazunehmen?)
        self.home: tuple[str, bool] | None = None            # Ausgangsordnung einer Seite, None = wie die Liste gefüllt wurde
        self.has_names = "tree" in str(tree.cget("show"))
        self.cols = (["#0"] if self.has_names else []) + list(tree["columns"])
        self.main = "#0" if self.has_names else next((c for c in tree["columns"] if tree.tk.getboolean(tree.column(c, "stretch"))), self.cols[0])      # dort sucht das Springen
        self._order: dict[str, int] = {}
        self._job, self._buffer, self._at = None, "", 0.0
        # Filtern (tablefilter.py): Spalten, die es anbieten. Eine Seite mit eigener Sortierung setzt dazu every, parts und refill
        self.picks: tuple[str, ...] = ()
        self.filters: dict[str, set[str]] = {}               # Spalte -> gewählte Werte, „“ = leer
        self.out: list[str] = []                             # Zeilen, die ein Filter gerade ausblendet
        self.every = lambda col: self.rows()                 # was ohne Spaltenfilter in der Liste stünde
        self.parts = lambda row, col: [t] if (t := self.text(row, col).strip()) not in NOTHING else []
        self.order: dict[str, tuple] = {}                    # Spalte -> Werte in ihrer eigenen Reihenfolge
        self.names = lambda col, v: v                        # Wert -> Anzeige
        self.refill = self.apply
        self.bar = self.open_pick = None
        tag = f"Table{id(self)}"                             # vor allem anderen: Mit Umschalt markiert Tk nur Zeilen, der Befehl der Überschrift kommt nie an
        tree.bindtags((tag, *tree.bindtags()))
        tree.bind_class(tag, "<ButtonPress-3>", self._right)
        for c in self.cols:                                  # Überschrift und Inhalt stehen untereinander
            tree.heading(c, anchor=str(tree.column(c, "anchor")))
        if sort:
            for c in self.cols:
                tree.heading(c, command=lambda c=c: self.click(c))
            self._insert, tree.insert = tree.insert, self.insert
            self._delete, tree.delete = tree.delete, self.delete
            tree.bind_class(tag, "<Shift-ButtonPress-1>", self._more)
            tree.bind_class(tag, "<ButtonPress-1>", self._arrow)
            for seq in ("<Control-Shift-L>", "<Control-Shift-l>"):
                tree.bind(seq, self._keys_menu)
            tips.HeadTip(tree, tag, self.HINT)
        tree.bind("<Key>", self.key, add="+")
        for seq in ("<Control-a>", "<Control-A>"):
            tree.bind(seq, lambda e: self.mark_all())
        tree.table = self
        _all.add(self)

    # ---------- Sortieren ----------
    @property
    def now(self) -> tuple[str, bool] | None:
        """Die wichtigste Ordnung."""
        return self.keys[0] if self.keys else None

    def step(self, col: str, more: bool = False):
        """Ordnung nach einem Klick, ohne die Zeilen anzufassen."""
        self.keys = turn_more(self.keys, col, self.home) if more and self.keys else [x for x in [turn(col, self.now if len(self.keys) < 2 or self.now[0] != col else None, self.home)] if x]
        self.arrow()

    def insert(self, parent, index, iid=None, **kw):
        """Merkt sich die Ausgangsordnung und sortiert nach dem Füllen von selbst wieder."""
        if not parent and not self.out and not self.tree.get_children():
            self._order.clear()
        row = self._insert(parent, index, iid, **kw)
        self._order[row] = len(self._order)
        if (self.now or self.filters) and not self.own and not self._job:
            self._job = self.tree.after_idle(self.apply)
        return row

    def delete(self, *rows):
        """Wird die Liste geleert, gehen auch die ausgeblendeten Zeilen, sonst gäbe es ihre Namen beim Füllen doppelt."""
        self._delete(*rows)
        if self.out and not self.tree.get_children():
            self._delete(*self.out)
            self.out = []

    def rows(self) -> list[str]:
        """Alle Zeilen der obersten Ebene, auch ausgeblendete, in der Ausgangsordnung."""
        return sorted([*self.tree.get_children(), *self.out], key=lambda i: self._order.get(i, 0))

    # ---------- Filtern ----------
    def offer(self, *cols: str):
        """Diese Spalten bekommen ein ▾."""
        self.picks = cols
        self.bar = tablefilter.Bar(self)
        self.arrow()

    def title(self, col: str) -> str:
        return next((t for w, c, t in reversed(lang._heads) if w is self.tree and str(c) == col), "")

    def label(self, col: str, v: str) -> str:
        return str(self.names(col, v)) if v else tr(tablefilter.EMPTY)

    def passes(self, row, but: str = "") -> bool:
        return tablefilter.fits(lambda col: self.parts(row, col), self.filters, but)

    def sorted_values(self, col: str, values) -> list[str]:
        own = self.order.get(col, ())
        return sorted(values, key=lambda v: (v == "", own.index(v) if v in own else len(own), value(self.label(col, v))))

    def counts(self, col: str) -> dict[str, int]:
        """Wert -> wie viele Zeilen ihn haben. Was die anderen Spalten schon ausblenden, zählt nicht mit. Gewählte bleiben immer dabei."""
        n = {v: 0 for v in self.filters.get(col, ())}
        for row in self.every(col):
            if self.passes(row, but=col):
                for v in dict.fromkeys(self.parts(row, col) or [""]):
                    n[v] = n.get(v, 0) + 1
        return {v: n[v] for v in self.sorted_values(col, n)}

    def pick(self, col: str, want: set[str] | None):
        """Diese Werte zeigen. None = alle."""
        if want is None:
            self.filters.pop(col, None)
        else:
            self.filters[col] = set(want)
        self.refresh()

    def clear(self):
        self.filters.clear()
        self.refresh()

    def refresh(self):
        self.refill()
        self.arrow()
        self.told()

    def told(self):
        """Zeile über der Liste nachführen."""
        if self.bar:
            self.bar.show(len(self.tree.get_children()))

    def open_filter(self, col: str) -> "tablefilter.Pick":
        if self.open_pick and self.open_pick.winfo_exists():
            self.open_pick.destroy()
        return tablefilter.Pick(self, col)

    def on_arrow(self, x: int, y: int) -> str:
        """Spalte, deren ▾ hier liegt, sonst leer."""
        if not self.picks or self.tree.identify_region(x, y) != "heading" or (col := self.column_at(x)) not in self.picks:
            return ""
        reach = round(24 * self.tree._root().scale)
        return col if any(self.tree.identify_region(x + d, y) != "heading" or self.column_at(x + d) != col for d in range(1, reach, 2)) else ""

    def _arrow(self, e):
        if not (col := self.on_arrow(e.x, e.y)):
            return None
        self.tree.after_idle(lambda: self.open_filter(col))
        return "break"

    def _keys_menu(self, _e):
        """Ohne Maus: alle Spalten mit ihrem Menü."""
        tree, m = self.tree, self.menu()
        if m.index("end") is not None:
            try:
                m.tk_popup(tree.winfo_rootx() + 20, tree.winfo_rooty() + 30)
            finally:
                m.grab_release()
        return "break"

    def menu(self) -> tk.Menu:
        m = new_menu(self.tree)
        for c in self.cols:
            sub = self.head_menu(c)
            if sub.index("end") is not None:
                m.add_cascade(label=tr(self.title(c)) or c, menu=sub)
        return m

    def column_at(self, x: int) -> str:
        n = int(self.tree.identify_column(x)[1:] or 0)
        return "#0" if n == 0 else str(self.tree.column(f"#{n}", "id"))

    def _more(self, e):
        """Umschalt + Klick auf eine Überschrift. Auf den Zeilen erweitert er weiter die Auswahl."""
        if self.tree.identify_region(e.x, e.y) != "heading":
            return None
        self.click(self.column_at(e.x), more=True)
        return "break"

    # ---------- Menü einer Überschrift ----------
    def _right(self, e):
        if self.tree.identify_region(e.x, e.y) not in ("heading", "separator"):
            return None                                      # die Zeilen gehören der Seite
        m = self.head_menu(self.column_at(e.x))
        if m.index("end") is not None:
            try:
                m.tk_popup(e.x_root, e.y_root)
            finally:
                m.grab_release()
        return "break"

    def head_menu(self, col: str) -> tk.Menu:
        m, wide = new_menu(self.tree), getattr(self.tree, "wide", None)
        if col in self.picks:
            m.add_command(label=tr("▾ Filtern …"), command=lambda: self.open_filter(col))
            m.add_command(label=tr("Filter löschen"), command=lambda: self.pick(col, None), state="normal" if col in self.filters else "disabled")
            m.add_separator()
        if wide:
            m.add_command(label=tr("Breite anpassen"), command=lambda: wide.fit(col))
            m.add_command(label=tr("Alle Breiten anpassen"), command=wide.fit)
            m.add_command(label=tr("Breiten zurücksetzen"), command=wide.reset, state="normal" if wide.own else "disabled")
        return m

    def click(self, col: str, more: bool = False):
        self.tree.focus_set()                               # danach darf gleich getippt werden
        if self.own:
            self.own(col, more)
            return
        self.step(col, more)
        self.apply()

    def show(self, now: tuple[str, bool] | None):
        """Für Seiten mit eigener Sortierung: Pfeil setzen."""
        self.keys = [now] if now else []
        self.arrow()

    def arrow(self):
        for c in self.cols:
            de = next((t for w, col, t in reversed(lang._heads) if w is self.tree and str(col) == c), "")
            at = next((n for n, (col, _) in enumerate(self.keys) if col == c), None)
            mark = "" if at is None else (" ▼" if self.keys[at][1] else " ▲") + (str(at + 1) if len(self.keys) > 1 else "")
            self.tree.tk.call(self.tree._w, "heading", c, "-text", tr(de) + mark)       # an lang vorbei, der Pfeil gehört nicht zum Text
            if c in self.picks and (look := getattr(self.tree._root(), "look", None)):
                self.tree.tk.call(self.tree._w, "heading", c, "-image", look.arrows[c in self.filters])

    def text(self, row: str, col: str) -> str:
        return str(self.tree.item(row, "text") if col == "#0" else self.tree.set(row, col))

    def apply(self):
        self._job = None
        if self.out or self.filters and not self.own:
            self._sift()
        tree, top = self.tree, self.tree.get_children()
        inside = [i for i in top if tree.get_children(i)]
        pure = all(not any(str(v).strip() for v in tree.item(i, "values") or ()) for i in inside)      # reine Gruppenzeilen behalten ihre Reihenfolge
        if not (inside and pure):
            self._sort("", top)
        for i in inside:
            self._sort(i, tree.get_children(i))
        if sel := tree.selection():
            tree.see(sel[0])
        self.told()

    def _sift(self):
        """Zeilen ausblenden, die nicht zu den Filtern passen. Eine ausgeblendete ist auch nicht mehr markiert."""
        rows = self.rows()
        stay = [i for i in rows if self.passes(i)]
        gone = set(rows) - set(stay)
        if lost := [i for i in self.tree.selection() if i in gone]:
            self.tree.selection_remove(lost)
        self.out = [i for i in rows if i in gone]
        self.tree.set_children("", *stay)

    def _sort(self, parent: str, rows):
        rows = sorted(rows, key=lambda i: self._order.get(i, 0))
        for col, down in reversed(self.keys):               # erst nach der unwichtigsten: Gleiches behält beim nächsten Durchgang seine Reihenfolge
            cells = {i: self.text(i, col) for i in rows}
            stay = [i for i in rows if self.tree.tag_has(LAST, i)]
            full = [i for i in rows if cells[i].strip() not in NOTHING and i not in stay]
            empty = [i for i in rows if cells[i].strip() in NOTHING and i not in stay]
            rows = sorted(full, key=lambda i: value(cells[i]), reverse=down) + empty + stay
        if list(self.tree.get_children(parent)) != rows:
            self.tree.set_children(parent, *rows)

    # ---------- Alles markieren ----------
    def mark_all(self):
        """Alle sichtbaren Zeilen: Was in einer zugeklappten Gruppe steckt, bleibt unberührt."""
        tree = self.tree
        if str(tree.cget("selectmode")) != "extended":
            return None
        rows, todo = [], list(tree.get_children())
        while todo:
            rows.append(row := todo.pop(0))
            if tree.item(row, "open"):
                todo[:0] = tree.get_children(row)
        tree.selection_set(rows)
        return "break"

    # ---------- Springen ----------
    def key(self, e):
        c = e.char
        if not c or not c.isprintable() or e.state & 0x4 and not e.state & 0x20000 or (c == " " and not self._buffer):
            return None
        now = time.monotonic()
        self._buffer = c if now - self._at > PAUSE else self._buffer + c
        self._at = now
        self.jump(self._buffer)
        return "break"

    def jump(self, typed: str) -> bool:
        tree = self.tree
        rows, todo = [], list(tree.get_children())
        while todo:
            rows.append(todo.pop(0))
            todo[:0] = tree.get_children(rows[-1])
        for col in dict.fromkeys([self.now[0] if self.now else self.main, self.main]):       # steht dort nichts Passendes (z. B. ein Datum), die Hauptspalte
            names = [plain(self.text(r, col)) for r in rows]
            want = plain(typed) or typed
            hits = [r for r, n in zip(rows, names) if n.startswith(want)]
            if not hits and len(set(want)) == 1:            # derselbe Buchstabe mehrmals: weiter zum nächsten
                hits = [r for r, n in zip(rows, names) if n.startswith(want[0])]
                sel = tree.selection()
                if sel and sel[0] in hits:
                    hits = hits[(hits.index(sel[0]) + 1) % len(hits):]
            if hits:
                above = hits[0]
                while above := tree.parent(above):
                    tree.item(above, open=True)
                tree.selection_set(hits[0])
                tree.focus(hits[0])
                tree.see(hits[0])
                return True
        return False


def mark_from_anywhere(win: tk.Toplevel, tree: ttk.Treeview):
    """Strg + A gilt im ganzen Fenster dieser einen Tabelle, ohne vorher hineinzuklicken. In Textfeldern markiert es weiter den Text."""
    def pressed(e):
        if isinstance(e.widget, (tk.Text, tk.Entry)) and str(e.widget.cget("state")) != "readonly":      # ttk.Entry ist auch ein tk.Entry
            return None
        return tree.table.mark_all()
    for seq in ("<Control-a>", "<Control-A>"):
        win.bind(seq, pressed)
    tree.focus_set()
    return pressed


def relabel() -> None:
    """Nach einem Sprachwechsel stehen die Überschriften ohne Pfeil da."""
    for t in list(_all):
        try:
            if t.filters and not t.own:                      # gefiltert wurde nach Wörtern in der alten Sprache
                t.filters.clear()
                t.apply()
            t.arrow()
            t.told()
        except tk.TclError:                                  # Fenster ist schon zu
            _all.discard(t)

"""
Tabellen sortieren und mit der Tastatur anspringen, für alle Listen des Werkzeugs gleich.

  Klick auf eine Überschrift   aufsteigend (▲), noch einmal absteigend (▼), dann wieder die Ausgangsordnung
  Buchstaben tippen            springt zum ersten Eintrag, der so beginnt; mehrere schnell getippte zählen zusammen („th_“), derselbe noch einmal geht weiter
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
from lang import tr

LAST = "last"                                               # Zeilen mit dieser Marke bleiben am Ende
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


class Table:
    def __init__(self, tree: ttk.Treeview, sort: bool = True):
        """sort=False: nur Springen, z. B. bei den Abhängigkeiten, deren Reihenfolge die Verschachtelung zeigt."""
        self.tree, self.now, self.own = tree, None, None     # own: eigene Sortierung der Seite, bekommt die Spalte
        self.has_names = "tree" in str(tree.cget("show"))
        self.cols = (["#0"] if self.has_names else []) + list(tree["columns"])
        self.main = "#0" if self.has_names else next((c for c in tree["columns"] if tree.tk.getboolean(tree.column(c, "stretch"))), self.cols[0])      # dort sucht das Springen
        self._order: dict[str, int] = {}
        self._job, self._buffer, self._at = None, "", 0.0
        if sort:
            for c in self.cols:
                tree.heading(c, command=lambda c=c: self.click(c))
            self._insert, tree.insert = tree.insert, self.insert
        tree.bind("<Key>", self.key, add="+")
        for seq in ("<Control-a>", "<Control-A>"):
            tree.bind(seq, lambda e: self.mark_all())
        tree.table = self
        _all.add(self)

    # ---------- Sortieren ----------
    def insert(self, parent, index, iid=None, **kw):
        """Merkt sich die Ausgangsordnung und sortiert nach dem Füllen von selbst wieder."""
        if not parent and not self.tree.get_children():
            self._order.clear()
        row = self._insert(parent, index, iid, **kw)
        self._order[row] = len(self._order)
        if self.now and not self.own and not self._job:
            self._job = self.tree.after_idle(self.apply)
        return row

    def click(self, col: str):
        self.tree.focus_set()                               # danach darf gleich getippt werden
        if self.own:
            self.own(col)
            return
        self.now = turn(col, self.now)
        self.arrow()
        self.apply()

    def show(self, now: tuple[str, bool] | None):
        """Für Seiten mit eigener Sortierung: Pfeil setzen."""
        self.now = now
        self.arrow()

    def arrow(self):
        for c in self.cols:
            de = next((t for w, col, t in reversed(lang._heads) if w is self.tree and str(col) == c), "")
            mark = (" ▼" if self.now[1] else " ▲") if self.now and self.now[0] == c else ""
            self.tree.tk.call(self.tree._w, "heading", c, "-text", tr(de) + mark)       # an lang vorbei, der Pfeil gehört nicht zum Text

    def text(self, row: str, col: str) -> str:
        return str(self.tree.item(row, "text") if col == "#0" else self.tree.set(row, col))

    def apply(self):
        self._job = None
        tree, top = self.tree, self.tree.get_children()
        inside = [i for i in top if tree.get_children(i)]
        pure = all(not any(str(v).strip() for v in tree.item(i, "values") or ()) for i in inside)      # reine Gruppenzeilen behalten ihre Reihenfolge
        if not (inside and pure):
            self._sort("", top)
        for i in inside:
            self._sort(i, tree.get_children(i))
        if sel := tree.selection():
            tree.see(sel[0])

    def _sort(self, parent: str, rows):
        rows = sorted(rows, key=lambda i: self._order.get(i, 0))
        if self.now:
            col, down = self.now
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
            t.arrow()
        except tk.TclError:                                  # Fenster ist schon zu
            _all.discard(t)

"""
Linke Spalte der Fehlersuche: Beschreibung und Bilder, oder Suche und Treffer, mit einer Trennlinie zum Ziehen. show() wählt, welche Teile zu sehen sind.

Jeder Teil hat eine Mindesthöhe, abgeschnitten wird nichts. Reicht der Platz nicht, werden erst die Hinweistexte und dann die
Bildvorschau eingeklappt. Reicht es immer noch nicht, bekommt die Spalte einen Rollbalken.

  share    Platz auf die Teile verteilen
  Column   die Spalte. follow() stellt sie nach, wenn sich Größe oder Inhalt geändert haben
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import flow


def share(space: int, least: list[int], wish: list[int], to: int = -1) -> list[int]:
    """Jeder Teil bekommt sein Mindestes, dann der Reihe nach, was er sich wünscht. Der Rest geht an den letzten, oder an den Teil to."""
    out, rest = list(least), space - sum(least)
    for i, w in enumerate(wish):
        more = min(max(0, w - out[i]), max(0, rest))
        out[i], rest = out[i] + more, rest - more
    out[to] += max(0, rest)
    return out


def lines(t: tk.Text) -> int:
    """Zeilen, wie sie zu sehen sind, also mit Umbruch."""
    try:
        return int(t.tk.call(t._w, "count", "-displaylines", "1.0", "end-1c") or 0) + 1
    except (tk.TclError, ValueError):
        return 1


class Column(flow.Back):
    PARTS = 4

    def __init__(self, parent, scale: float, stored: list | None, changed=lambda heights: None):
        """stored: von Hand gezogene Höhe je Teil, 0 = von selbst. changed meldet neue."""
        super().__init__(parent)
        self.grip, self.changed = max(5, int(6 * scale)), changed
        ok = isinstance(stored, list) and len(stored) == self.PARTS and all(isinstance(x, int) and 0 <= x < 5000 for x in stored)
        self.drawn = list(stored) if ok else [0] * self.PARTS
        self.shown, self.greedy = tuple(range(self.PARTS)), ()      # greedy: Teile, die den übrigen Platz bekommen, sonst der letzte
        self.canvas = tk.Canvas(self, highlightthickness=0, borderwidth=0, yscrollincrement=int(20 * scale))
        self.bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.parts = [flow.Back(self.canvas) for _ in range(self.PARTS)]
        self.grips = [ttk.Frame(self.canvas, style="Grip.TFrame", cursor="sb_v_double_arrow") for _ in range(self.PARTS - 1)]
        # Gleich eine feste Breite, _place setzt später die richtige. Sonst bestimmt der Inhalt sie, solange die Spalte nie zu sehen war, und umbrechende
        # Hinweise schieben sie ohne Ende hin und her
        self._items = [self.canvas.create_window(0, 0, anchor="nw", window=w, width=int(500 * scale)) for w in self.parts + self.grips]
        for i, g in enumerate(self.grips):
            g.bind("<ButtonPress-1>", lambda e, i=i: self._grab(e, i))
            g.bind("<B1-Motion>", self._drag)
            g.bind("<ButtonRelease-1>", self._drop)
            g.bind("<Double-1>", lambda e, i=i: self._reset(i))
        self.labels: list[ttk.Label] = []                    # brechen an der Spaltenbreite um
        self.grow: list[tuple[tk.Text, int, int]] = []       # Textfelder, die mit dem Text wachsen: (Feld, wenigstens, höchstens Zeilen)
        self.wish = lambda least: list(least)                # so hoch wären die Teile gern
        self.spare = lambda room: None                       # klappt ein und aus. room(Höhe) = passt das noch dazu?
        self.heights = [0] * self.PARTS
        self._busy = False
        self._last, self._pull, self._focus = None, None, None
        self._soon = None
        self.canvas.bind("<Configure>", lambda e: self.later())
        top = self.winfo_toplevel()
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            top.bind(seq, self._wheel, add="+")

    def show(self, parts: tuple[int, ...]):
        """Nur diese Teile, sie liegen direkt untereinander."""
        self.shown, self._last = parts, None
        for i in range(self.PARTS):
            self.canvas.itemconfigure(self._items[i], state="normal" if i in parts else "hidden")
            if i < len(self.grips):
                self.canvas.itemconfigure(self._items[self.PARTS + i], state="normal" if i in parts and i + 1 in parts else "hidden")
        self.canvas.yview_moveto(0)
        self.later()

    # ---------- Anordnen ----------
    def later(self):
        """Mehrere Meldungen hintereinander zählen als eine."""
        if self._soon is None:
            self._soon = self.after_idle(self._now)

    def _now(self):
        self._soon = None
        self.follow()

    def follow(self):
        """Billig genug, um mehrmals je Sekunde gefragt zu werden: Gearbeitet wird nur, wenn sich etwas geändert hat."""
        if self._busy or not self.canvas.winfo_viewable():
            return
        self._busy = True                                    # update_idletasks ruft sonst mitten im Rechnen noch einmal hierher
        try:
            self._follow()
        finally:
            self._busy = False
        self._show_focus()

    def _follow(self):
        w = self.canvas.winfo_width()
        if w < 50 or self.canvas.winfo_height() < 50:
            return
        for lb in self.labels:
            if getattr(lb, "_wrap_at", 0) != w:
                lb._wrap_at = w
                lb.configure(wraplength=max(200, w - 6))
        for t, low, high in self.grow:
            n = min(high, max(low, lines(t)))
            if int(t.cget("height")) != n:
                t.configure(height=n)
        for _ in range(4):                                   # Einklappen ändert die Höhen, danach noch einmal hinsehen
            w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
            least = [p.winfo_reqheight() for p in self.parts]
            state = (w, h, tuple(least), tuple(self.drawn), self.shown)
            if state == self._last:
                break
            self._last = state
            need = sum(least[i] for i in self.shown) + self.grip * (len(self.shown) - 1)
            self.spare(lambda more: need + more <= h)
            self._place(w, h, least)
            self.parts[0].update_idletasks()

    def _place(self, w: int, h: int, least: list[int]):
        seen, wish = self.shown, self.wish(least)
        inner = h - self.grip * (len(seen) - 1)
        to = next((k for k, i in enumerate(seen) if i in self.greedy and not self.drawn[i]), -1)
        got = share(inner, [least[i] for i in seen], [self.drawn[i] or wish[i] if i != seen[-1] else wish[i] for i in seen], to)
        self.heights = [0] * self.PARTS
        y = 0
        for i, part in zip(seen, got):
            self.heights[i] = part
            self.canvas.coords(self._items[i], 0, y)
            self.canvas.itemconfigure(self._items[i], width=w, height=part)
            y += part
            if i != seen[-1]:
                self.canvas.coords(self._items[self.PARTS + i], 0, y)
                self.canvas.itemconfigure(self._items[self.PARTS + i], width=w, height=self.grip)
                y += self.grip
        self.canvas.configure(scrollregion=(0, 0, w, y))
        if y > h and not self.bar.winfo_manager():
            self.bar.pack(side="right", fill="y", before=self.canvas)
        elif y <= h and self.bar.winfo_manager():
            self.bar.pack_forget()
            self.canvas.yview_moveto(0)

    # ---------- Trennlinien ----------
    def _grab(self, e, i: int):
        self._pull = (i, e.y_root, self.heights[i], False)

    def _drag(self, e):
        if self._pull:
            i, start, height, _ = self._pull
            if abs(e.y_root - start) > 2 or self._pull[3]:
                self._pull = (i, start, height, True)
                self.drawn[i] = max(self.parts[i].winfo_reqheight(), height + e.y_root - start)
                self.follow()

    def _drop(self, e):
        if self._pull and self._pull[3]:
            i = self._pull[0]
            self.drawn[i] = self.heights[i]                  # nicht mehr, als wirklich zu sehen ist
            self.changed(list(self.drawn))
        self._pull = None

    def _reset(self, i: int):
        """Doppelklick: wieder von selbst."""
        self._pull = None
        self.drawn = [0] * self.PARTS
        self.follow()
        self.changed(list(self.drawn))

    # ---------- Rollen ----------
    def scrolls(self) -> bool:
        return bool(self.bar.winfo_manager())

    def _inside(self, w) -> bool:
        return str(w).startswith(str(self.canvas) + ".")

    def _wheel(self, e):
        if not self.scrolls() or not self._inside(e.widget):
            return
        if isinstance(e.widget, (tk.Text, ttk.Treeview)) and tuple(e.widget.yview()) != (0.0, 1.0):
            return                                           # das Feld rollt selbst
        up = e.num == 4 or getattr(e, "delta", 0) > 0
        self.canvas.yview_scroll(-3 if up else 3, "units")

    def _show_focus(self):
        """Mit Tab erreicht, aber außer Sicht: hinrollen."""
        try:
            w = self.focus_get()
        except KeyError:                                     # offene Auswahlliste
            return
        if w is self._focus:
            return
        self._focus = w
        if w is None or not self.scrolls() or not self._inside(w):
            return
        self.canvas.update_idletasks()
        high, see = self.canvas.winfo_height(), self.canvas.winfo_rooty()
        top = w.winfo_rooty() - see
        low = top + w.winfo_height()
        if isinstance(w, ttk.Treeview) and low > 0 and top < high:
            return                                           # beim Doppelklick darf die Zeile nicht wegrutschen
        if top < 0 or low > high:
            total = max(1, sum(self.heights) + self.grip * (len(self.shown) - 1))
            now = self.canvas.canvasy(0)
            self.canvas.yview_moveto((now + (top if top < 0 or low - top > high else low - high)) / total)

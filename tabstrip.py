"""
Die Reiter oben im Hauptfenster als eigene Leiste. ttk.Notebook kann einzelne Reiter nicht verschieden breit machen, darum zeigt es hier nur noch die Seiten und führt Buch.

  widths  wie breit ist jeder, und wer zeigt nur sein Symbol?
  Strip   die Leiste, zweimal: oben die Bereiche, darunter die Einträge des offenen (areas.py). Am rechten Rand eines Reiters zieht man ihn breiter oder schmaler, ein Doppelklick dort stellt ihn zurück

Passen nicht alle nebeneinander, zeigen die hinteren zuerst nur noch ihr Symbol, der Name steht dann beim Mauszeiger. Der aktive zeigt immer seinen ganzen Namen. Reicht auch das nicht,
verschiebt das Mausrad die Reihe. Kein Reiter wird unerreichbar.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import faces
import flow
import lang
from lang import tr
from tips import tip

KEY = "tab_widths"                               # Einstellung: Name des Reiters -> Breite bei Vergrößerung 1
EDGE = 6                                         # so nah am Rand greift das Ziehen, bei Vergrößerung 1
MOST = 3                                         # höchstens so viel breiter als der Name


def widths(full: list[int], small: list[int], own: list[int], active: int, room: int, gap: int = 0) -> list[int]:
    """full: Breite mit Name. small: nur das Symbol. own: selbst gezogen, 0 = nicht. Ergebnis: Breiten. Schmaler als full heißt: nur das Symbol."""
    out = [max(w or f, f if n == active else s) for n, (f, s, w) in enumerate(zip(full, small, own))]
    room -= gap * (len(out) - 1)
    for n in reversed(range(len(out))):                      # zuerst, was selbst breiter gezogen wurde, dann die Namen, jeweils von hinten
        if sum(out) > room and out[n] > full[n]:
            out[n] = max(full[n], out[n] - (sum(out) - room))
    for n in reversed(range(len(out))):
        if sum(out) > room and n != active:
            out[n] = min(out[n], small[n])
    return out


HINTS = {
    "Start": "Was möchtest du tun? Und was wartet auf dich?",
    "Fehlersuche": "Beschreibe einen Fehler und such die Stelle dazu in der Mod. Eine KI kann dabei helfen.",
    "Lokalisierung": "Findet fehlende, doppelte und fehlerhafte Texte der Mod.",
    "Log-Fehler": "Zeigt, was das Spiel ins error.log geschrieben hat, sortiert nach Art und Menge.",
    "Events & Flags": "Prüft Events, Flaggen und Verweise der ganzen Mod auf verdächtige Stellen.",
    "Texte & Vorschau": "Zeigt und bearbeitet Texte so, wie sie im Spiel aussehen.",
    "Testmod": "Deine kleine Mod zum Ausprobieren von Korrekturen. Die echte Mod bleibt unberührt.",
    "Bugreport": "Macht aus dem Fall einen fertigen Bericht zum Melden.",
    "Meldungen": "Alle deine Fälle mit Status, und der Abgleich mit dem Berichte-Repo.",
    "Mod-Versionen": "Zeigt, was sich zwischen zwei Fassungen der Mod geändert hat.",
}


class Strip(flow.Calm, ttk.Frame):
    def __init__(self, app, book, names: dict | None = None, style: str = "Strip.TLabel"):
        """book: ein Notebook, oder was sich so gibt (areas.py). names: Seite -> fester Name für die Einstellung"""
        super().__init__(app, height=1)
        self.app, self.book, self.look = app, book, style
        self.names = {str(p): n for p, n in (names or {p: p for p in book.tabs()}).items()}
        self.labels: dict[str, ttk.Label] = {}
        self.at, self._drag, self._seen = 0, None, None      # at: so weit ist die Reihe nach links geschoben
        for page in book.tabs():
            lbl = self.labels[page] = tip(ttk.Label(self, style=style, anchor="center", takefocus=0), "")
            for ev, fn in (("<ButtonPress-1>", self._press), ("<B1-Motion>", self._move), ("<ButtonRelease-1>", self._release), ("<Double-Button-1>", self._back), ("<Motion>", self._over), ("<Leave>", self._out),
                           ("<MouseWheel>", self._wheel), ("<Left>", lambda e, p: self._step(-1)), ("<Right>", lambda e, p: self._step(1))):
                lbl.bind(ev, lambda e, fn=fn, p=page: fn(e, p), add="+")
        self.bind("<MouseWheel>", lambda e: self._wheel(e, ""))
        self.bind("<Configure>", lambda e: self.later())
        self.bind("<Map>", lambda e: self.later())
        book.bind("<<NotebookTabChanged>>", lambda e: self.show_active(), add="+")

    # ---------- Maße ----------
    def shown(self) -> list[str]:
        return [p for p in self.book.tabs() if str(self.book.tab(p, "state")) != "hidden"]

    def name(self, page: str) -> str:
        """Wie er im Notebook steht, übersetzt: „🔎 Fehlersuche“"""
        return str(self.book.tab(page, "text")).strip()

    def _german(self, page: str) -> str:
        """Name ohne Zeichen davor, wie er im Quelltext steht."""
        if hasattr(self.book, "german"):
            return self.book.german(page).strip().partition(" ")[2]
        return next((t for nb, child, t in reversed(lang._tabs) if nb is self.book and str(child) == page), "").strip().partition(" ")[2]

    def _measure(self, pages: list[str]) -> tuple[list[int], list[int]]:
        style = ttk.Style(self)
        font = style.lookup(self.look, "font") or "TkDefaultFont"
        pad = [int(float(str(x))) for x in self.tk.splitlist(style.lookup(self.look, "padding") or "0")] or [0]
        room = 2 * pad[0] + round(8 * self.app.scale)        # Rand der Fläche dazu
        return [faces.wide(self, font, self.name(p)) + room for p in pages], [faces.wide(self, font, self.name(p).split(" ")[0]) + room for p in pages]

    def own(self, page: str) -> int:
        kept = self.app.cfg.get(KEY)
        v = kept.get(self.names.get(page, "")) if isinstance(kept, dict) else 0
        return round(v * self.app.scale) if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v < 2000 else 0

    # ---------- Zeichnen ----------
    def layout(self) -> None:
        self._job = None
        try:
            room = self.winfo_width()
            pages, now = self.shown(), self.book.select()
        except tk.TclError:                                  # Fenster ist schon zu
            return
        if room <= 1 or not pages:
            return
        full, small = self._measure(pages)
        own = [min(self.own(p), f * MOST) for p, f in zip(pages, full)]
        gap = round(2 * self.app.scale)
        wide = widths(full, small, own, pages.index(now) if now in pages else -1, room, gap)
        total = sum(wide) + gap * (len(wide) - 1)
        self.at = max(0, min(self.at, total - room))
        high = max(l.winfo_reqheight() for l in self.labels.values())
        starts = [-self.at + sum(wide[:n]) + gap * n for n in range(len(wide))]
        for page, lbl in self.labels.items():
            if page not in pages:
                lbl.place_forget()
                continue
            n = pages.index(page)
            name, cut = self.name(page), wide[n] < full[n]
            text = name.split(" ")[0] if cut else name
            if str(lbl.cget("text")) != text:
                lbl.tk.call(lbl._w, "configure", "-text", text)      # schon übersetzt
            plain, hint = name.partition(" ")[2], tr((self.book.hint(page) if hasattr(self.book, "hint") else "") or HINTS.get(self._german(page), ""))
            lbl._tip.text = "\n".join(x for x in (plain if cut else "", hint) if x)
            lbl.state(["selected" if page == now else "!selected"])
            lbl.configure(takefocus=int(page == now))
            lbl.place(x=starts[n], y=0, width=wide[n], height=high)
        self._seen = pages, wide, gap
        if self.winfo_pixels(self.cget("height")) != high:
            self.configure(height=high)

    def show_active(self) -> None:
        """Nach einem Wechsel: Der aktive ist ganz zu sehen."""
        self.layout()
        if not self._seen:
            return
        pages, wide, gap = self._seen
        now = self.book.select()
        if now in pages:
            n = pages.index(now)
            left, right = sum(wide[:n]) + gap * n, sum(wide[:n + 1]) + gap * n
            at = min(max(self.at, right - self.winfo_width()), left)
            if at != self.at:
                self.at = at
                self.layout()

    # ---------- Maus und Tastatur ----------
    def _edge(self, e) -> bool:
        return e.widget.winfo_width() - e.x <= round(EDGE * self.app.scale)

    def _over(self, e, page: str):
        lbl = self.labels[page]
        lbl.state(["active"])
        want = "sb_h_double_arrow" if self._edge(e) else ""
        if str(lbl.cget("cursor")) != want:
            lbl.configure(cursor=want)

    def _out(self, e, page: str):
        self.labels[page].state(["!active"])

    def _press(self, e, page: str):
        if self._edge(e):
            self._drag = page, e.x_root, e.widget.winfo_width()
        else:
            self._drag = None
            self._carry = (page, e.x_root) if hasattr(self.book, "move") else None
            self.app.pace.pressed()
            self.book.select(page)
            self.labels[page].focus_set()

    def _sort(self, e):
        """Einen Bereich mit der Maus an eine andere Stelle ziehen."""
        page, start = self._carry
        if abs(e.x_root - start) < 12 * self.app.scale or not self._seen:
            return
        pages, wide, gap = self._seen
        x, left = e.x_root - self.winfo_rootx() + self.at, 0
        to = len(pages)
        for n, w in enumerate(wide):
            if x < left + w / 2:
                to = n
                break
            left += w + gap
        at = pages.index(page)
        if to not in (at, at + 1):
            self.book.move(page, pages[to] if to < len(pages) else "")
            self.layout()

    def _move(self, e, page: str):
        if not self._drag:
            if getattr(self, "_carry", None):
                self._sort(e)
            return
        page, start, wide = self._drag
        self._keep(page, max(round(20 * self.app.scale), wide + e.x_root - start), save=False)
        self.layout()

    def _release(self, e, page: str):
        self._carry = None
        if self._drag:
            self._drag = None
            self.app.save_cfg()

    def _back(self, e, page: str):
        if self._edge(e):
            self._keep(page, 0)
            self.layout()

    def _keep(self, page: str, wide: int, save: bool = True):
        kept = dict(self.app.cfg[KEY]) if isinstance(self.app.cfg.get(KEY), dict) else {}
        kept.pop(self.names[page], None)
        if wide:
            kept[self.names[page]] = round(wide / self.app.scale)
        self.app.cfg[KEY] = kept
        if save:
            self.app.save_cfg()

    def _wheel(self, e, page: str):
        self.at += round((-1 if e.delta > 0 else 1) * 60 * self.app.scale)
        self.layout()
        return "break"

    def _step(self, by: int):
        """Pfeiltasten wie bei gewöhnlichen Reitern."""
        pages, now = self.shown(), self.book.select()
        if now in pages:
            to = pages[(pages.index(now) + by) % len(pages)]
            self.book.select(to)
            self.labels[to].focus_set()
        return "break"

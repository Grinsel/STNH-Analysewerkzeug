"""Suche mit Strg + F in jedem Textfeld: Treffer markieren, Eingabe springt weiter, Umschalt + Eingabe zurück, Esc schließt."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import activity

LIMIT = 5000                            # so viele Treffer werden höchstens markiert


class Bar(ttk.Frame):
    """Kleine Leiste oben rechts über dem Textfeld. Der Text selbst ändert sich nicht."""

    def __init__(self, app, t: tk.Text):
        super().__init__(t.master, padding=6, relief="solid", borderwidth=1)
        self.app, self.t, self.hits, self.pos = app, t, [], -1
        self.start = t.index("insert")
        ttk.Label(self, text="Suchen:").pack(side="left")
        self.var = tk.StringVar(self)
        self.entry = ttk.Entry(self, textvariable=self.var, width=24)
        self.entry.pack(side="left", padx=4)
        self.lbl = ttk.Label(self, style="Muted.TLabel", width=14)
        self.lbl.pack(side="left")
        for text, step in (("▲", -1), ("▼", 1)):
            ttk.Button(self, text=text, width=3, command=lambda s=step: self.go(s)).pack(side="left", padx=1)
        ttk.Button(self, text="✕", width=3, command=self.close).pack(side="left", padx=(4, 0))
        self.var.trace_add("write", lambda *_: self.search())
        for seq, fn in (("<Return>", lambda: self.go(1)), ("<Shift-Return>", lambda: self.go(-1)), ("<Escape>", self.close), ("<Control-f>", self.again)):
            self.entry.bind(seq, lambda e, fn=fn: (fn(), "break")[1])
        t.bind("<Destroy>", lambda e: setattr(t, "_find", None), add="+")
        p = app.pal
        t.tag_configure("find", background=p["hit"], foreground=p["fg"])
        t.tag_configure("find_now", background=p["accent"], foreground=p["bg"])
        self.place(in_=t, relx=1, x=-4, y=4, anchor="ne")
        self.lift()
        self.again()

    def again(self):
        """Markiertes Wort übernehmen und das Suchfeld bereitmachen."""
        try:
            marked = self.t.get("sel.first", "sel.last")
        except tk.TclError:
            marked = ""
        if marked.strip() and "\n" not in marked and len(marked) <= 80:
            self.start = self.t.index("sel.first")
            self.var.set(marked)
        self.entry.focus_set()
        self.entry.selection_range(0, "end")

    def find(self):
        """Alle Treffer neu suchen, der Text kann sich inzwischen geändert haben."""
        want, t = self.var.get(), self.t
        t.tag_remove("find", "1.0", "end")
        t.tag_remove("find_now", "1.0", "end")
        self.hits = list(t.tk.splitlist(t.tk.call(t._w, "search", "-all", "-nocase", "--", want, "1.0", "end")))[:LIMIT] if want else []
        n = len(want)
        if self.hits:
            t.tk.call(t._w, "tag", "add", "find", *[x for i in self.hits for x in (i, f"{i}+{n}c")])
        t.tag_raise("find")
        t.tag_raise("find_now")

    def search(self):
        """Beim Tippen: erster Treffer ab der Schreibmarke."""
        self.find()
        self.pos = next((n for n, i in enumerate(self.hits) if self.t.compare(i, ">=", self.start)), 0) if self.hits else -1
        self.show()

    def go(self, step: int):
        old = self.hits[self.pos] if 0 <= self.pos < len(self.hits) else None
        self.find()
        if self.hits:
            at = self.hits.index(old) if old in self.hits else -1 if step > 0 else 0
            self.pos = (at + step) % len(self.hits)
        self.show()

    def show(self):
        if self.hits:
            at = self.hits[self.pos]
            self.t.tag_add("find_now", at, f"{at}+{len(self.var.get())}c")
            self.t.see(at)
            self.t.update_idletasks()
            box = self.t.bbox(at)
            hidden = box and box[1] < self.winfo_reqheight() + 8 and box[0] + box[2] > self.t.winfo_width() - self.winfo_reqwidth() - 12
            self.place(rely=1 if hidden else 0, y=-4 if hidden else 4, anchor="se" if hidden else "ne")      # nie über dem Treffer
        self.lbl.configure(text=f"{self.pos + 1} von {len(self.hits)}" if self.hits else "kein Treffer" if self.var.get() else "",
                           foreground=self.app.pal["bad" if self.var.get() and not self.hits else "muted"])

    def close(self):
        t = self.t
        if self.hits:
            t.mark_set("insert", self.hits[self.pos])
        t._find = None
        self.destroy()
        t.tag_remove("find", "1.0", "end")
        t.tag_remove("find_now", "1.0", "end")
        t.focus_set()


def _target(app, w) -> tk.Text | None:
    """Das gerade benutzte Textfeld, sonst das größte sichtbare im selben Fenster."""
    if isinstance(w, tk.Text):
        return w
    top = w.winfo_toplevel()
    seen = [t for t in app.texts if t.winfo_exists() and t.winfo_toplevel() is top and t.winfo_viewable() and t is not getattr(app, "txt_log", None)]
    return max(seen, key=lambda t: t.winfo_width() * t.winfo_height(), default=None)


def open_bar(app, w) -> Bar | None:
    t = _target(app, w)
    if t is None:
        return None
    activity.note("Taste", f"Strg + F im Feld „{activity._name(t)}“  [{activity._where(t)}]")
    bar = getattr(t, "_find", None)
    if bar and bar.winfo_exists():
        bar.again()
    else:
        bar = t._find = Bar(app, t)
    return bar


def install(app) -> None:
    def key(e):
        try:
            open_bar(app, e.widget)
        except (tk.TclError, AttributeError):               # e.widget ist bei Aufklapplisten nur ein Name
            pass
        return "break"
    for seq in ("<Control-f>", "<Control-F>"):
        app.bind_class("Text", seq, key)                    # sonst rückte Tk nur die Schreibmarke weiter
        app.bind_all(seq, key)

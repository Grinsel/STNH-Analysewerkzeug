"""
Falschen Text melden: für alle Sprachen, die eine KI übersetzt hat.

Man sucht den Text oder tippt ihn ab und schreibt, wie es heißen muss. Das Werkzeug zeigt den fertigen Bericht zum Kopieren und öffnet auf Klick die Issues des
Werkzeugs. Verschickt wird nichts von selbst. Im Bericht stehen nur die Sprache, die Version des Werkzeugs, die Texte und was der Tester geschrieben hat.
"""
from __future__ import annotations

import tkinter as tk
import webbrowser
from tkinter import ttk

import lang
import places
import trouble
from lang import tr

SHOWN = 200                                      # Zeilen in der Liste


def table() -> list[tuple[str, str]]:
    """(Text in der gewählten Sprache, deutscher Text)"""
    return sorted(((lang.word(de) or de, de) for de in lang._table), key=lambda t: t[0].lower())


def hits(rows: list[tuple[str, str]], said: str) -> list[tuple[str, str]]:
    """Alle Wörter müssen vorkommen. Was genauso anfängt, steht oben."""
    said = " ".join(said.lower().split())
    words = said.split()
    got = [r for r in rows if all(w in r[0].lower() for w in words)]
    return sorted(got, key=lambda r: not r[0].lower().startswith(said)) if said else got


def report(code: str, version: str, shown: str, german: str, better: str) -> str:
    """Englisch, wie alle Berichte."""
    quote = lambda s: "\n".join("> " + x for x in s.strip().splitlines())
    name = lang.LANGUAGES[code][0]
    out = [f"### Wrong translation: {name} ({code})", "", f"Tool version: {version}", "", "Shown:", quote(shown), "", "Should be:", quote(better)]
    if german:
        out += ["", "German original:", quote(german), "", "English:", quote(lang._table.get(german, {}).get("en", ""))]
    return trouble.scrub("\n".join(out))


class Window(tk.Toplevel):
    def __init__(self, app, version: str):
        super().__init__(app)
        self.app, self.version, self.rows, self.shown, self.german = app, version, table(), [], ""
        self.title("Falschen Text melden")
        s = app.scale
        places.remember(app, self, "wrongtext", (int(720 * s), int(640 * s)))
        self.minsize(int(520 * s), int(520 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn_web = ttk.Button(low, text="🌐 Auf GitHub öffnen", style="Accent.TButton", command=self.browser, state="disabled")
        self.btn_web.pack(side="right")
        self.btn_copy = ttk.Button(low, text="📋 Kopieren", command=self.copy, state="disabled")
        self.btn_copy.pack(side="right", padx=6)
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.lbl = app._wrapped(ttk.Label(low, style="Muted.TLabel"))
        self.lbl.pack(side="left", fill="x", expand=True)
        ttk.Label(f, text="1. Welcher Text ist falsch? Suchen oder abtippen:").pack(anchor="w")
        self.var = tk.StringVar(self)
        self.ent = ttk.Entry(f, textvariable=self.var)
        self.ent.pack(fill="x", pady=(2, 4))
        fr = ttk.Frame(f)
        fr.pack(fill="both", expand=True)
        self.list = tk.Listbox(fr, height=6, activestyle="none", exportselection=False, relief="flat", highlightthickness=0)
        bar = ttk.Scrollbar(fr, command=self.list.yview)
        bar.pack(side="right", fill="y")
        self.list.configure(yscrollcommand=bar.set)
        self.list.pack(side="left", fill="both", expand=True)
        p = app.pal
        self.list.configure(bg=p["field"], fg=p["fg"], selectbackground=p["sel"], selectforeground=p["selfg"])
        self.list.bind("<<ListboxSelect>>", lambda e: self.pick())
        ttk.Label(f, text="2. Wie muss es heißen?").pack(anchor="w", pady=(10, 0))
        self.better = app._textbox(f, height=3, mono=False)
        self.better.master.pack(fill="x", pady=(2, 0))
        ttk.Label(f, text="3. Das steht dann im Bericht. Er ist öffentlich, verschickt wird nichts von selbst:").pack(anchor="w", pady=(10, 0))
        self.out = app._textbox(f, height=9, mono=False)
        self.out.master.pack(fill="both", expand=True, pady=(2, 0))
        for t in (self.better, self.out):
            t.bind("<Destroy>", lambda e, t=t: t in app.texts and app.texts.remove(t))
        self.better.bind("<KeyRelease>", lambda e: self.show())
        self.var.trace_add("write", lambda *_: self.search())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.search()
        self.ent.focus_set()

    def search(self):
        if self.german and self.var.get() != (lang.word(self.german) or self.german):
            self.german = ""
        self.shown = hits(self.rows, self.var.get())[:SHOWN]
        self.list.delete(0, "end")
        self.list.insert("end", *(" ".join(a.split())[:200] for a, _ in self.shown))
        self.show()

    def pick(self):
        if sel := self.list.curselection():
            text, self.german = self.shown[sel[0]]
            self.var.set(text)

    @property
    def ready(self) -> bool:
        return bool(self.var.get().strip() and self.better.get("1.0", "end").strip())

    def text(self) -> str:
        return report(lang.current, self.version, self.var.get(), self.german, self.better.get("1.0", "end")) if self.ready else ""

    def show(self):
        self.app._set_text(self.out, self.text())
        for b in (self.btn_copy, self.btn_web):
            b.configure(state="normal" if self.ready else "disabled")

    def copy(self) -> bool:
        if not self.ready:
            return False
        self.app.copy_str(self.text())
        self.lbl.configure(text="Kopiert.")
        return True

    def browser(self):
        if self.copy():
            webbrowser.open(trouble.address(f"[Translation] {lang.current}", tr("Hier alles markieren (Strg + A) und Strg + V drücken, der Bericht ist schon kopiert.")))
            self.lbl.configure(text="Kopiert. Im Browser in das große Textfeld klicken, Strg + A, dann Strg + V, und selbst abschicken.")


def show(app) -> Window:
    import gui
    win = getattr(app, "_wrongtext", None)
    if win and win.winfo_exists():
        win.destroy()                                        # vielleicht in einer anderen Sprache geöffnet
    win = app._wrongtext = Window(app, gui.VERSION)
    return win

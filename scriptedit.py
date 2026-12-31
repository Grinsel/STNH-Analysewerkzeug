"""
Eingebauter Editor für die Kopien in der Testmod: links die Datei, rechts die Lösung der Analyse und der Unterschied zum Original.

Er soll kein zweites Notepad++ werden: suchen, ersetzen, springen, rückgängig, Klammern. Gespeichert wird nur in der Testmod (TestMod.own),
die Mod selbst liest er nur. Hervorgehoben wird nur, was gerade zu sehen ist, sonst stockte das Tippen in langen Dateien.
"""
from __future__ import annotations

import re
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk

import bars
import cloud
import devtalk
import panes
import places
import proposals
import aibutton
import ais
import scriptfile as sf
from lang import tr
from tips import tip

ENDINGS = {".txt", ".yml", ".yaml", ".gui", ".gfx", ".asset", ".csv", ".md", ".mod", ".json", ".log"}
WAIT, KEEP = 350, 1200                           # Millisekunden nach dem letzten Tastendruck: Unterschied zeigen, Entwurf sichern


class Window(tk.Toplevel):
    def __init__(self, app, tm, rel: str, line: int = 0, saved=lambda: None):
        """saved() nach jedem Speichern. ValueError, wenn rel nicht in die Testmod gehört, OSError, wenn es die Datei nicht gibt."""
        self.file = tm.own(rel)
        doc = sf.read(self.file)
        super().__init__(app)
        self.app, self.tm, self.rel, self.saved, self.doc = app, tm, rel, saved, doc
        self.drafts = sf.Drafts(app.app_dir / "testmod_entwuerfe", tm.root, rel)
        self.case = app.case_id(create=False)                # zu diesem Fall gehören Lösung und Fundstellen
        self.backed = False                                  # gibt es in dieser Sitzung schon eine Sicherung?
        self.original: list[str] = []
        self.raw = tk.Text(self)                             # was die KI gerade schreibt, bleibt unsichtbar
        self.badge = ttk.Label(self)
        self.offers: list[proposals.Change] = []
        self.at_offer, self.engine = 0, ""
        self.origins: list[tuple[str, str]] = []             # (von welcher KI, eingebauter Text)
        self._jobs: dict[str, str] = {}
        self._run = 0                                        # Kennung des letzten Vergleichs
        self.spots = self._spots()
        s, p = app.scale, app.pal
        self.title(f"{rel.rsplit('/', 1)[-1]} – Testmod")
        places.remember(app, self, "scriptedit", (int(1240 * s), int(760 * s)))
        self.minsize(int(700 * s), int(420 * s))
        f = ttk.Frame(self, padding=(12, 10))
        f.pack(fill="both", expand=True)
        top = ttk.Frame(f)
        top.pack(fill="x", pady=(0, 6))
        self.btn_save = tip(ttk.Button(top, text="💾 Speichern", style="Accent.TButton", command=self.save), "Strg + S. Nur in der Testmod, die Mod selbst bleibt unverändert.")
        self.btn_save.pack(side="left")
        tip(ttk.Button(top, text="↶", width=3, command=lambda: self._do("edit_undo")), "Rückgängig (Strg + Z).").pack(side="left", padx=(6, 0))
        tip(ttk.Button(top, text="↷", width=3, command=lambda: self._do("edit_redo")), "Wiederholen (Strg + Y).").pack(side="left", padx=(2, 0))
        tip(ttk.Button(top, text="🔍 Suchen", command=self.show_find), "Suchen und ersetzen (Strg + F).").pack(side="left", padx=(6, 0))
        tip(ttk.Button(top, text="Zeile …", command=self.ask_line), "Zu einer Zeile springen (Strg + G).").pack(side="left", padx=(6, 0))
        self.btn_spot = tip(ttk.Button(top, text="⏭ Fundstelle", command=self.next_spot, state="normal" if self.spots else "disabled"), "Zur nächsten Stelle, die der Fall in dieser Datei nennt.")
        self.btn_spot.pack(side="left", padx=(6, 0))
        self.extra = ttk.Frame(top)                          # Platz für weitere Knöpfe
        self.extra.pack(side="left", padx=(6, 0))
        self.btn_ai = tip(ttk.Menubutton(self.extra, text="✨ Änderung vorschlagen lassen"), "Eine KI schreibt die Lösung der Analyse als Änderung an dieser Stelle. Eingebaut wird sie erst, wenn du es willst.")
        self.btn_ai.pack(side="left")
        self.menu_ai = tk.Menu(self.btn_ai, tearoff=False, postcommand=self._fill_menu)
        self.btn_ai.configure(menu=self.menu_ai)
        self.lbl_at = ttk.Label(top, style="Muted.TLabel")
        self.lbl_at.pack(side="right")
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(6, 0))
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right", anchor="s", padx=(12, 0))
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.find = ttk.Frame(f)                             # kommt und geht
        self._build_find()

        pan = self.pan = ttk.PanedWindow(f, orient="horizontal")
        pan.pack(fill="both", expand=True)
        left, right = ttk.Frame(pan), ttk.PanedWindow(pan, orient="vertical")
        pan.add(left, weight=3)
        pan.add(right, weight=2)
        panes.Panes(pan, s)
        panes.Panes(right, s)
        box = app.look.frame(left)
        box.pack(fill="both", expand=True)
        self.numbers = tk.Canvas(box, width=int(48 * s), highlightthickness=0, borderwidth=0, bg=p["bg"])
        self.txt = t = tk.Text(box, wrap="none", undo=True, maxundo=-1, autoseparators=True, font=("Consolas", 10), relief="flat", padx=6, pady=4, borderwidth=0, tabs=(int(28 * s),), tabstyle="wordprocessor")
        side = ttk.Scrollbar(box, orient="horizontal", command=t.xview)
        side.pack(side="bottom", fill="x")
        self.numbers.pack(side="left", fill="y")
        bar = bars.upright(t)
        t.configure(xscrollcommand=side.set, yscrollcommand=lambda a, b: (bar.set(a, b), self.later("show", 15, self.paint)))
        app.texts.append(t)

        def part(title: str, height: int) -> tk.Text:
            fr = ttk.Frame(right, padding=(10, 0, 0, 0))
            ttk.Label(fr, text=title, style="Head.TLabel").pack(anchor="w", pady=(0, 2))
            w = app._textbox(fr, height=height)
            w.master.pack(fill="both", expand=True)
            right.add(fr, weight=1)
            w.bind("<Destroy>", lambda e: w in app.texts and app.texts.remove(w))
            return w
        self.sol = part("Lösung laut KI-Analyse", 12)
        self.sol.tag_configure("bold", font=("Consolas", 10, "bold"))
        self.dif = part("Unterschied zum Original (- alt, + neu)", 12)
        self.btn_code = tip(ttk.Button(self.sol.master.master, text="⤵ Markiertes einfügen", style="Small.TButton", command=self.insert_code), "Fügt den markierten Text an der Schreibmarke ein, ohne KI.")
        self.btn_code.pack(side="bottom", anchor="w", pady=(4, 0), before=self.sol.master)
        self._build_proposals(right)
        self.sol.bind("<Key>", self._readonly)
        self.dif.bind("<Key>", self._readonly)
        t.bind("<Destroy>", lambda e: t in app.texts and app.texts.remove(t))
        for seq, fn in (("<Control-s>", self.save), ("<Control-f>", self.show_find), ("<Control-h>", self.show_find), ("<Control-g>", self.ask_line), ("<F3>", lambda: self.step(1)), ("<Shift-F3>", lambda: self.step(-1))):
            for w in (t, self.ent_find, self.ent_new):
                w.bind(seq, lambda e, fn=fn: (fn(), "break")[1])
        t.bind("<<Modified>>", self._modified)
        for seq in ("<KeyRelease>", "<ButtonRelease-1>", "<<Undo>>", "<<Redo>>"):
            t.bind(seq, lambda e: self.later("mark", 20, self.mark), add="+")
        for seq in ("<KeyPress>", "<<Paste>>", "<<Cut>>", "<<Undo>>", "<<Redo>>"):
            t.bind(seq, lambda e: self.after_idle(self._typed), add="+")
        t.bind("<Configure>", lambda e: self.later("show", 30, self.paint), add="+")
        t.bind("<Return>", self._return)
        self.bind("<Escape>", lambda e: self.find.winfo_manager() and self.hide_find())
        self.bind("<FocusIn>", lambda e: e.widget is self and self.look_outside())
        self.protocol("WM_DELETE_WINDOW", self.close)
        app.apply_theme()
        self._colours()
        devtalk.rich(self.sol, app.testmod_page.solution() or tr("Dieser Fall hat noch keine Analyse mit einer Lösung."))
        self._load_original()
        self._fill(doc)
        self._offer_draft()
        if line or self.spots:
            self.jump(line or self.spots[0])
        t.focus_set()

    # ---------- Laden ----------
    def _fill(self, doc: sf.Doc):
        t, self.doc = self.txt, doc
        t.configure(state="normal")
        t.delete("1.0", "end")
        t.insert("1.0", doc.text)
        same = doc.fine and self.text == doc.text            # was Tk nicht unverändert zurückgibt, wird nicht gespeichert
        t.edit_reset()
        t.edit_modified(False)
        self.locked = not same
        if self.locked:
            t.configure(state="disabled")
            self.btn_save.configure(state="disabled")
            self.tell("Diese Datei lässt sich nicht fehlerfrei lesen. Du kannst sie nur ansehen, sonst ginge beim Speichern etwas kaputt.", "warn")
        self._title()
        self.compare()
        self.later("show", 30, self.paint)

    def _load_original(self):
        try:
            self.original = sf.read(self.tm.place(self.tm.mod_root, self.rel)).lines
        except (OSError, ValueError):
            self.original = []

    def _offer_draft(self):
        """Ungespeichertes von einem Absturz. Es baut vielleicht auf einem anderen Stand auf, darum wird gefragt."""
        kept = self.drafts.get()
        if not kept or self.locked or kept[0] == self.doc.text:
            self.drafts.drop()
            return
        other = "" if kept[1] == self.doc.sha else "\n\nAchtung: Die Datei hat sich seitdem geändert. Vergleiche rechts, was dabei verloren ginge."
        if messagebox.askyesno("Nicht gespeicherter Text", f"Zu {self.rel} gibt es noch Text, der nicht gespeichert wurde. Wiederherstellen?{other}", parent=self, default="yes"):
            self.replace_all_text(kept[0])
            self.tell("Wiederhergestellt, aber noch nicht gespeichert.", "warn")
        else:
            self.drafts.drop()

    def replace_all_text(self, text: str):
        """In einem Schritt, der sich als Ganzes zurücknehmen lässt."""
        self.as_one(lambda: self.txt.replace("1.0", "end-1c", text))

    def as_one(self, change):
        t = self.txt
        t.edit_separator()
        t.configure(autoseparators=False)
        try:
            change()
        finally:
            t.configure(autoseparators=True)
            t.edit_separator()

    # ---------- Zustand ----------
    @property
    def text(self) -> str:
        return self.txt.get("1.0", "end-1c")

    @property
    def dirty(self) -> bool:
        return not self.locked and bool(self.txt.edit_modified())

    def tell(self, text: str, colour: str = "muted"):
        self.lbl.configure(text=text, foreground=self.app.pal[colour])

    def _title(self):
        name = self.rel.rsplit("/", 1)[-1]
        self.title(f"{'● ' if self.dirty else ''}{name} – Testmod")

    def later(self, name: str, ms: int, fn):
        """Höchstens einmal je Name, erst nach einer kurzen Pause."""
        if name in self._jobs:
            if name == "show":                               # beim Rollen nicht immer weiter nach hinten schieben
                return
            self.after_cancel(self._jobs[name])

        def go():
            self._jobs.pop(name, None)
            if self.winfo_exists():
                fn()
        self._jobs[name] = self.after(ms, go)

    def _modified(self, e=None):
        self._title()
        if self.txt.edit_modified():
            self.later("diff", WAIT, self.compare)
            self.later("keep", KEEP, self.keep)
            self.later("show", 15, self.paint)

    def _typed(self):
        """<<Modified>> kommt nur beim ersten Mal, darum zählt jede Taste. Pfeiltasten ändern nichts."""
        if self.winfo_exists() and (self.dirty or self.title().startswith("● ")):
            self.changed()

    def changed(self):
        """Nach jeder Änderung: Unterschied, Entwurf und Farben nachziehen."""
        if not self.winfo_exists():
            return
        self._title()
        self.later("diff", WAIT, self.compare)
        self.later("keep", KEEP, self.keep)
        self.later("show", 15, self.paint)

    def keep(self):
        """Ungespeichertes übersteht einen Absturz."""
        if not self.dirty:                                   # alles wieder zurückgenommen
            self.drafts.drop()
        elif not self.drafts.keep(self.text, self.doc.sha):
            self.tell("Der Entwurf ließ sich nicht sichern. Bitte bald speichern.", "bad")

    # ---------- Anzeige ----------
    def _colours(self):
        t, p = self.txt, self.app.pal
        t.tag_configure("comment", foreground=p["muted"])
        t.tag_configure("quote", foreground=p["ok"])
        t.tag_configure("key", foreground=p["accent"])
        t.tag_configure("pair", background=p["sel"], foreground=p["selfg"])
        t.tag_configure("find", background=p["hit"])
        t.tag_configure("line", background=p["hit"])
        t.tag_raise("sel")
        self.numbers.configure(bg=p["bg"])

    def paint(self):
        """Zeilennummern und Farben, nur für den sichtbaren Teil."""
        t, c, p = self.txt, self.numbers, self.app.pal
        first, last = int(t.index("@0,0").split(".")[0]), int(t.index(f"@0,{t.winfo_height()}").split(".")[0])
        c.delete("all")
        wide = c.winfo_width() - round(6 * self.app.scale)
        for n in range(first, last + 1):
            if box := t.dlineinfo(f"{n}.0"):
                c.create_text(wide, box[1], anchor="ne", text=str(n), fill=p["muted"], font=("Consolas", 9))
        a, b = f"{first}.0", f"{last}.end"
        for tag in ("comment", "quote", "key"):
            t.tag_remove(tag, a, b)
        for n, line in enumerate(t.get(a, b).split("\n"), first):
            if len(line) > 2000:                             # eine riesige Zeile einzufärben dauerte länger als sie anzusehen
                continue
            shown = sf.code(line)
            for m in sf.QUOTED.finditer(line):
                t.tag_add("quote", f"{n}.{m.start()}", f"{n}.{m.end()}")
            if (at := len(shown.rstrip())) < len(line) and "#" in line[at:]:
                t.tag_add("comment", f"{n}.{line.index('#', at)}", f"{n}.end")
            if m := re.match(r"\s*([\w@.:\-]+)\s*=", shown):
                t.tag_add("key", f"{n}.{m.start(1)}", f"{n}.{m.end(1)}")

    def mark(self):
        """Stelle der Schreibmarke und das Klammerpaar dort."""
        t = self.txt
        n, col = (int(x) for x in t.index("insert").split("."))
        self.lbl_at.configure(text=f"Zeile {n}, Spalte {col + 1}")
        t.tag_remove("pair", "1.0", "end")
        here = t.get(f"{n}.0", f"{n}.end")
        at = next((k for k in (col, col - 1) if 0 <= k < len(here) and here[k] in "{}"), None)
        if at is None:
            return
        lines = self.text.split("\n")
        if other := sf.partner(lines, n - 1, at):
            for line, k in ((n, at), (other[0] + 1, other[1])):
                t.tag_add("pair", f"{line}.{k}", f"{line}.{k + 1}")

    def compare(self):
        """Unterschied zum Original, im Hintergrund: Bei einer langen Datei stockte sonst das Tippen."""
        self._run += 1
        run, old, new = self._run, self.original, self.text.split("\n")

        def work():
            text = sf.diff(old, new) if old else "?"
            self.app.q.put(("callback", lambda: self.winfo_exists() and run == self._run and self._show_diff(text)))
        threading.Thread(target=work, daemon=True).start()

    def _show_diff(self, text: str):
        w, p = self.dif, self.app.pal
        top = w.yview()[0]
        w.delete("1.0", "end")
        w.tag_configure("new", foreground=p["ok"])
        w.tag_configure("old", foreground=p["bad"])
        if text == "?":
            w.insert("1.0", tr("Das Original gibt es in der Mod nicht mehr."))
            return
        for line in text[:200000].split("\n") if text else [tr("(noch keine Änderung gegenüber dem Original)")]:
            w.insert("end", line + "\n", ("new",) if line.startswith("+") else ("old",) if line.startswith("-") else ())
        w.yview_moveto(top)

    @staticmethod
    def _readonly(e):
        """Markieren und kopieren geht, tippen nicht."""
        return None if e.keysym in ("Up", "Down", "Left", "Right", "Prior", "Next", "Home", "End") or e.state & 0x4 and e.keysym.lower() in ("c", "a", "insert") else "break"

    # ---------- Springen ----------
    def _spots(self) -> list[int]:
        """Zeilen, die der Fall in dieser Datei nennt."""
        app = self.app
        first = app.testmod_page.line_of(self.rel)
        return list(dict.fromkeys([x for x in (first, *sorted(h.line for h in app.bug_hits if h.file == self.rel and h.line)) if x]))

    def jump(self, line: int):
        t = self.txt
        t.mark_set("insert", f"{line}.0")
        t.tag_remove("line", "1.0", "end")
        t.tag_add("line", f"{line}.0", f"{line + 1}.0")
        t.see(f"{max(1, line - 6)}.0")
        t.see(f"{line + 6}.0")
        t.see(f"{line}.0")
        t.focus_set()
        self.later("flash", 1500, lambda: self.txt.tag_remove("line", "1.0", "end"))
        self.mark()

    def next_spot(self):
        now = int(self.txt.index("insert").split(".")[0])
        rest = sorted(self.spots)
        if rest:
            self.jump(next((x for x in rest if x > now), rest[0]))

    def ask_line(self):
        n = simpledialog.askinteger("Zeile", "Zu welcher Zeile?", parent=self, minvalue=1, maxvalue=int(self.txt.index("end-1c").split(".")[0]))
        if n:
            self.jump(n)

    def _return(self, e):
        """Neue Zeile so weit eingerückt wie die alte."""
        t = self.txt
        if self.locked:
            return "break"
        if t.tag_ranges("sel"):
            t.delete("sel.first", "sel.last")
        t.insert("insert", "\n" + re.match(r"[ \t]*", t.get("insert linestart", "insert"))[0])
        t.see("insert")
        self.changed()
        return "break"

    def _do(self, name: str):
        try:
            getattr(self.txt, name)()
        except tk.TclError:                                  # nichts mehr rückgängig zu machen
            return
        self._title()
        self.changed()
        self.compare()
        self.mark()

    # ---------- Suchen und ersetzen ----------
    def _build_find(self):
        f = self.find
        self.var_find, self.var_new, self.var_case = tk.StringVar(self), tk.StringVar(self), tk.BooleanVar(self, False)
        ttk.Label(f, text="Suchen:").pack(side="left")
        self.ent_find = ttk.Entry(f, textvariable=self.var_find, width=26)
        self.ent_find.pack(side="left", padx=4)
        for text, step in (("▲", -1), ("▼", 1)):
            ttk.Button(f, text=text, width=3, command=lambda s=step: self.step(s)).pack(side="left", padx=1)
        ttk.Checkbutton(f, text="Aa", variable=self.var_case).pack(side="left", padx=6)
        ttk.Label(f, text="Ersetzen durch:").pack(side="left", padx=(6, 0))
        self.ent_new = ttk.Entry(f, textvariable=self.var_new, width=26)
        self.ent_new.pack(side="left", padx=4)
        ttk.Button(f, text="Ersetzen", command=self.replace_one).pack(side="left")
        ttk.Button(f, text="Alle ersetzen", command=self.replace_every).pack(side="left", padx=4)
        ttk.Button(f, text="✕", width=3, command=self.hide_find).pack(side="left")
        self.ent_find.bind("<Return>", lambda e: self.step(1))
        self.ent_find.bind("<Shift-Return>", lambda e: self.step(-1))
        self.ent_new.bind("<Return>", lambda e: self.replace_one())

    def show_find(self):
        t = self.txt
        if t.tag_ranges("sel") and "\n" not in (chosen := t.get("sel.first", "sel.last")):
            self.var_find.set(chosen)
        self.find.pack(fill="x", pady=(0, 6), before=self.pan)
        self.ent_find.focus_set()
        self.ent_find.selection_range(0, "end")

    def hide_find(self):
        self.find.pack_forget()
        self.txt.focus_set()

    def _finder(self) -> re.Pattern | None:
        want = self.var_find.get()
        return re.compile(re.escape(want), 0 if self.var_case.get() else re.I) if want else None

    def _pick(self, n: int, a: int, b: int):
        t = self.txt
        t.tag_remove("sel", "1.0", "end")
        t.tag_add("sel", f"{n}.{a}", f"{n}.{b}")
        t.mark_set("insert", f"{n}.{b}")
        t.see(f"{n}.{a}")
        self.mark()

    def step(self, way: int):
        rx = self._finder()
        if not rx:
            self.show_find()
            return
        hits = [(n, m.start(), m.end()) for n, line in enumerate(self.text.split("\n"), 1) for m in rx.finditer(line)]
        if not hits:
            self.tell("Kein Treffer.", "bad")
            return
        t = self.txt
        at = t.index("sel.first" if t.tag_ranges("sel") else "insert").split(".")
        now = int(at[0]), int(at[1])
        chosen = bool(t.tag_ranges("sel"))
        if way > 0:
            i = next((i for i, h in enumerate(hits) if (h[:2] > now if chosen else h[:2] >= now)), 0)
        else:
            i = next((i for i in range(len(hits) - 1, -1, -1) if hits[i][:2] < now), len(hits) - 1)
        self._pick(*hits[i])
        self.tell(f"Treffer {i + 1} von {len(hits)}")

    def replace_one(self):
        rx, t = self._finder(), self.txt
        if not rx or self.locked:
            return
        if t.tag_ranges("sel") and rx.fullmatch(t.get("sel.first", "sel.last")):
            at = t.index("sel.first")
            t.edit_separator()
            t.replace("sel.first", "sel.last", self.var_new.get())
            t.edit_separator()
            t.mark_set("insert", f"{at}+{len(self.var_new.get())}c")
            self.changed()
        self.step(1)

    def replace_every(self):
        rx = self._finder()
        if not rx or self.locked:
            return
        new, n = rx.subn(lambda m: self.var_new.get(), self.text)
        if n:
            at, top = self.txt.index("insert"), self.txt.yview()[0]
            self.replace_all_text(new)
            self.txt.mark_set("insert", at)
            self.txt.yview_moveto(top)
            self.changed()
        self.tell(f"{n} Stellen ersetzt. Strg + Z nimmt alle zurück." if n != 1 else "1 Stelle ersetzt.")

    # ---------- Speichern ----------
    def _now(self) -> str:
        """Prüfsumme der Datei auf der Platte, leer, wenn es sie nicht gibt."""
        try:
            return sf.sha(self.file.read_bytes())
        except OSError:
            return ""

    def look_outside(self):
        """Hat ein anderes Programm gespeichert? Ohne eigene Änderungen wird einfach neu geladen."""
        now = self._now()
        if not now or now == self.doc.sha:
            return
        if self.dirty:
            self.tell("Ein anderes Programm hat diese Datei inzwischen geändert. Beim Speichern wirst du gefragt.", "warn")
            return
        at, top = self.txt.index("insert"), self.txt.yview()[0]
        self._fill(sf.read(self.file))
        self.txt.mark_set("insert", at)
        self.txt.yview_moveto(top)
        self.tell("Neu geladen: Ein anderes Programm hat die Datei geändert.")

    def save(self) -> bool:
        """Nur in der Testmod. Vor dem ersten Mal je Sitzung kommt der alte Stand in die Sicherung."""
        if self.locked:
            return False
        try:
            self.file = self.tm.own(self.rel)                # jedes Mal neu geprüft
            if (now := self._now()) != self.doc.sha:
                said = "Ein anderes Programm hat die Datei inzwischen geändert." if now else "Die Datei gibt es in der Testmod nicht mehr."
                if not messagebox.askyesno("Speichern", f"{said}\n\nMit deinem Text überschreiben? Der andere Stand kommt vorher in die Sicherung.", parent=self, default="no"):
                    self.tell("Nicht gespeichert.", "warn")
                    return False
                self.backed = False
            text = self.text
            if not self.backed:
                sf.backup(self.file, self.app.app_dir / "testmod_archiv" / "sicherung", self.rel)
                self.backed = True
            self.file.parent.mkdir(parents=True, exist_ok=True)
            sf.write(self.file, sf.encode(self.doc, text))
            self.doc = sf.read(self.file)
        except (OSError, ValueError) as exc:
            self.tell(f"Nicht gespeichert: {exc}", "bad")
            return False
        self.txt.edit_modified(False)
        self.drafts.drop()
        self._title()
        for who in dict.fromkeys(w for w, new in self.origins if new.strip() and new.strip() in text):      # wieder Zurückgenommenes zählt nicht
            self.tm.add_note(self.rel, f"Änderung vorgeschlagen von {who}")
        odd = [] if self.file.suffix.lower() in (".yml", ".yaml", ".csv", ".md", ".json", ".log") else sf.brackets(text)
        if odd:
            self.tell(f"Gespeichert. ⚠ Zeile {odd[0][0]}: {tr(odd[0][1])}", "warn")
        else:
            self.tell("Gespeichert. Zum Testen Stellaris neu starten.", "ok")
        self.app.jlog("Testmod: Datei gespeichert", meta={"Datei": self.rel})
        self.saved()
        return True

    def close(self):
        if self.dirty:
            got = messagebox.askyesnocancel("Editor", f"{self.rel} ist noch nicht gespeichert. Jetzt speichern?", parent=self)
            if got is None or got and not self.save():
                return
        self.drafts.drop()
        self.destroy()

    def leave(self):
        """Das Werkzeug geht zu: Ungespeichertes liegt beim nächsten Öffnen wieder bereit."""
        self.keep()


    # ---------- Vorschläge der KI ----------
    def _build_proposals(self, right: ttk.PanedWindow):
        self.right = right
        f = self.prop = ttk.Frame(right, padding=(10, 0, 0, 0))      # kommt und geht
        top = ttk.Frame(f)
        top.pack(fill="x", pady=(0, 2))
        self.lbl_prop = ttk.Label(top, style="Head.TLabel")
        self.lbl_prop.pack(side="left")
        ttk.Button(top, text="▶", width=3, command=lambda: self.turn(1)).pack(side="right")
        ttk.Button(top, text="◀", width=3, command=lambda: self.turn(-1)).pack(side="right", padx=2)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(4, 6))
        self.btn_take = ttk.Button(low, text="✓ Einbauen", style="Accent.TButton", command=self.take)
        self.btn_take.pack(side="left")
        ttk.Button(low, text="Verwerfen", style="Stop.TButton", command=self.drop).pack(side="left", padx=6)
        self.lbl_odd = self.app._wrapped(ttk.Label(f, foreground=self.app.pal["warn"]))
        self.lbl_odd.pack(side="bottom", fill="x", pady=(4, 0))
        self.box = self.app._textbox(f, height=12)
        self.box.master.pack(fill="both", expand=True)
        self.box.bind("<Key>", self._readonly)
        self.box.bind("<Destroy>", lambda e: self.box in self.app.texts and self.app.texts.remove(self.box))

    def _fill_menu(self):
        app, m, p = self.app, self.menu_ai, self.app.pal
        m.delete(0, "end")
        m.configure(bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"], disabledforeground=p["muted"])
        for a in ais.table().values():
            if ais.used(app, a.id) and (not ais.online(a.id) or cloud.ready(a.id)):
                m.add_command(label=tr("Lokale KI") if ais.local(a.id) else a.name, command=lambda e=a.id: self.suggest(e))

    def suggest(self, engine: str) -> bool:
        """Eine Anfrage, nach der üblichen Rückfrage. Gefragt wird nur nach der Stelle, die der Fall nennt oder die markiert ist."""
        app, t = self.app, self.txt
        if app.case_id(create=False) != self.case:
            self.tell("Inzwischen ist ein anderer Fall offen. Bitte zuerst den Fall öffnen, zu dem diese Datei gehört.", "warn")
            return False
        analysis = str(getattr(app, "_last_bug_analysis", "") or "")
        if self.locked or not analysis.strip():
            self.tell("Dafür braucht der offene Fall eine Analyse mit einer Lösung.", "warn")
            return False
        if app.hindered():
            self.tell(app.why_busy(), "warn")
            return False
        if not app.engine_ready(engine):
            self.tell("Diese KI ist gerade nicht bereit.", "warn")
            aibutton.answer(app, aibutton.lacks(app, engine), self.winfo_toplevel())
            return False
        lines = self.text.split("\n")
        if t.tag_ranges("sel"):
            first, last = int(t.index("sel.first").split(".")[0]), int(t.index("sel.last").split(".")[0])
            last = min(last, first + proposals.MOST)
        else:
            first, last = proposals.piece(lines, int(t.index("insert").split(".")[0]))
        if not app.may_ask(engine):
            self.tell("Nicht gestartet, die KI wurde nicht gefragt.")
            return False
        text = proposals.prompt(self.rel, analysis, lines[first - 1:last], first)
        mod, game = app._paths()
        rel = self.rel
        self.engine = engine

        def job(complete) -> str:
            answer = complete(engine, text)
            found = proposals.parse(answer)
            try:
                known = proposals.knows(app, mod, game) if found else None
            except (OSError, ValueError, AttributeError, KeyError):
                known = None
            files = set(getattr(app.search, "lines", None) or ()) | {rel}
            job.found = [proposals.check(c, rel, lines, files, known) for c in found]
            return answer
        job.found = []
        app._ai_case, app._extra_dirs = "", []
        self.tell("Die KI schreibt einen Vorschlag. Du kannst weiterarbeiten.")
        app.run_ai(engine, "", self.raw, self.badge, lambda answer: self.winfo_exists() and self.offer(job.found, answer), job=job, apart=True)
        return True

    def offer(self, found: list, answer: str = ""):
        self.offers, self.at_offer = found, 0
        if not found:
            self._hide_offers()
            self.tell("Die KI schlägt keine Änderung vor." if "KEINE ÄNDERUNG" in answer.upper() else "In der Antwort steht keine Änderung, die sich auswerten lässt. Sie steht im Debug-Ordner.", "warn")
            return
        self.right.insert(0, self.prop, weight=2)
        self.show_offer()
        self.tell("1 Vorschlag. Bitte prüfen, die KI kann sich irren." if len(found) == 1 else f"{len(found)} Vorschläge. Bitte prüfen, die KI kann sich irren.")

    def _hide_offers(self):
        if str(self.prop) in [str(x) for x in self.right.panes()]:
            self.right.forget(self.prop)

    def show_offer(self):
        c, w, p = self.offers[self.at_offer], self.box, self.app.pal
        if c.line:                                           # inzwischen wurde vielleicht weitergetippt
            found = proposals.places(self.text.split("\n"), c.old)
            c.line = found[0] if len(found) == 1 else 0
        self.lbl_prop.configure(text=f"Vorschlag {self.at_offer + 1} von {len(self.offers)}")
        w.delete("1.0", "end")
        w.tag_configure("new", foreground=p["ok"])
        w.tag_configure("old", foreground=p["bad"])
        w.insert("end", tr("Vorher:") + "\n", "head")
        w.insert("end", c.old.strip("\n") + "\n\n", "old")
        w.insert("end", tr("Nachher:") + "\n", "head")
        w.insert("end", c.new.strip("\n") or tr("(nichts, die Zeilen fallen weg)"), "new")
        self.lbl_odd.configure(text="\n".join("⚠ " + tr(x) for x in c.objections), foreground=p["warn"])
        self.btn_take.configure(state="normal" if c.line else "disabled")
        if c.line or c.near:
            self.jump(c.line or c.near)

    def turn(self, step: int):
        if self.offers:
            self.at_offer = (self.at_offer + step) % len(self.offers)
            self.show_offer()

    def take(self):
        """In das Textfeld, gespeichert wird erst mit „Speichern“. Strg + Z nimmt den Vorschlag als Ganzes zurück."""
        c, t = self.offers[self.at_offer], self.txt
        self.show_offer()                                    # sucht die Stelle noch einmal
        if not c.line or self.locked:
            return
        last = c.line + len(c.old.strip("\n").split("\n")) - 1
        new = c.new.strip("\n")
        if new.strip():
            self.as_one(lambda: t.replace(f"{c.line}.0", f"{last}.end", new))
        else:
            self.as_one(lambda: t.delete(f"{c.line}.0", f"{last + 1}.0"))
        self.origins.append((self.app.engine_name(self.engine), c.new))
        self.changed()
        self.jump(c.line)
        self.drop()
        self.tell("Eingebaut, aber noch nicht gespeichert. Strg + Z nimmt es zurück.")

    def drop(self):
        """Diesen Vorschlag weglegen."""
        if self.offers:
            self.offers.pop(self.at_offer)
        if self.offers:
            self.at_offer %= len(self.offers)
            self.show_offer()
        else:
            self._hide_offers()

    def insert_code(self):
        """Markierter Text aus der Lösung an die Schreibmarke."""
        w, t = self.sol, self.txt
        text = w.get("sel.first", "sel.last") if w.tag_ranges("sel") else ""
        if not text.strip():
            self.tell("Bitte zuerst oben rechts in der Lösung den Code markieren.", "warn")
            return
        if self.locked:
            return
        self.as_one(lambda: t.insert("insert", text))
        by = next((str(x.get("by") or "") for x in reversed(self.app._answers) if text.strip() in str(x.get("text") or "")), "")
        self.origins.append((by or tr("einer KI"), text))
        self.changed()
        t.focus_set()


def show(app, tm, rel: str, line: int = 0, saved=lambda: None) -> Window:
    """Je Datei ein Fenster."""
    for w in app.winfo_children():
        if isinstance(w, Window) and w.rel == rel and Path(w.tm.root) == Path(tm.root):
            w.lift()
            w.focus_set()
            return w
    return Window(app, tm, rel, line, saved)

"""
Ein Bericht, ein Fall oder eine Fundstelle in einem eigenen großen Fenster: Wie sah die Stelle damals aus, wie sieht sie jetzt aus? Nur lesend, ohne KI.

  Place     eine genannte Stelle, geändert oder unverändert, mit beiden Texten
  places_   alle genannten Stellen zwischen zwei Fassungen
  beside    zwei Texte Zeile für Zeile nebeneinander
  Window    links die Stellen, rechts „Damals“ und „Jetzt“, unten, was man damit tun kann
"""
from __future__ import annotations

import difflib
import re
import threading
import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk

import cases as cs
import flow
import followup
import level
import look
import modnews
import online
import places
import planlists
import postlink
import reposync
import seenmark
import sides
import standpick
import tables
import uptodate
from lang import tr
from tips import tip

SAME = uptodate.SAME
MARK = {"geändert": "✎", "neu": "+", "entfernt": "−", SAME: "="}
MOST = 200                                       # so viele Stellen stehen höchstens in der Liste
LONG = 6000                                      # so viele Zeichen gehen höchstens in den Auftrag


@dataclass
class Place:
    name: str
    file: str
    kind: str
    state: str
    old: str = ""
    new: str = ""

    def text(self) -> str:
        """Der Unterschied zum Kopieren."""
        diff = "\n".join(list(difflib.unified_diff(self.old.splitlines(), self.new.splitlines(), lineterm="", n=3))[2:]) if self.state != SAME else ""
        return f"{self.name}  ({tr(self.state)})\n{self.file}" + (f"\n{diff}" if diff else "")


def _where(side, names: set[str], say) -> dict[str, tuple[str, str, str]]:
    """Name -> (Name, wie er dort steht, Datei, Text). Zuerst zählt, wo die Stelle festgelegt ist, sonst die erste Zeile, die sie nennt."""
    out, said = {}, {}
    want = {n.encode() for n in names}
    for path, blob in side.files(say).items():
        if not path.startswith(uptodate.FAST) or not path.lower().endswith((".txt", ".yml")) or len(out) == len(names):
            continue
        text = side.text(path, blob)
        hit = {n.decode() for n in want & {w.lower() for w in uptodate.WORD.findall(text.encode("utf-8", "replace"))}} - set(out)
        if not hit:
            continue
        there = {m[1]: m[2] for m in map(modnews.LOC.match, text.splitlines()) if m} if path.endswith(".yml") else modnews.definitions(text)
        for name, block in there.items():
            if name.lower() in hit:
                out[name.lower()] = name, path, block
        for n in hit - set(out) - set(said):
            lines = text.splitlines()
            at = next((k for k, line in enumerate(lines) if re.search(rf"(?<![\w.]){re.escape(n)}(?![\w.])", line, re.I)), 0)
            said[n] = n, path, "\n".join(lines[max(0, at - 6):at + 7])
    return said | out


def places_(judge: uptodate.Judge, a: tuple, names: set[str], files: set[str] = frozenset()) -> list[Place]:
    """Geändertes zuerst. Was es in keiner der beiden Fassungen gibt, fehlt."""
    judge.changes(a)
    got = [c for c in judge.all_of(a) if sides.base(c.name).lower() in names or c.file.lower() in files]
    got.sort(key=lambda c: (sides.base(c.name).lower() not in names, c.name.lower()))
    out = [Place(c.name, c.file, c.kind, c.state, c.old or (c.text if c.state != "neu" else ""), c.new or (c.text if c.state != "entfernt" else "")) for c in got[:MOST]]
    rest = names - {sides.base(c.name).lower() for c in got}
    for name, file, text in _where(judge.side(judge.mine), rest, judge.say).values() if rest else ():
        out.append(Place(name, file, "", SAME, text, text))
    return out


def beside(old: str, new: str) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Beide Seiten mit gleich vielen Zeilen: (Zeichen, Text). „ “ gleich, „−“ weg, „+“ dazu, „·“ Lücke."""
    a, b, left, right = old.splitlines(), new.splitlines(), [], []
    for tag, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        x = [(" " if tag == "equal" else "−", s) for s in a[i:j]]
        y = [(" " if tag == "equal" else "+", s) for s in b[k:m]]
        most = max(len(x), len(y))
        left += x + [("·", "")] * (most - len(x))
        right += y + [("·", "")] * (most - len(y))
    return left, right


def tint(color: str, ground: str, part: float) -> str:
    return "#%02x%02x%02x" % look.mix(look.rgb(ground), look.rgb(color), part)


class Window(tk.Toplevel):
    def __init__(self, app, title: str, names=(), files=(), no: int = 0, version: str = "", case=None, parent=None, get=reposync.fetch):
        """no: Nummer im Berichte-Repo, dann kommen Titel, Fassung und Stellen von dort. case: der eigene Fall dazu"""
        super().__init__(parent or app)
        self.app, self.name, self.no, self.version, self.case, self.get = app, title, no, version, case, get
        self.names = {n.lower() for n in names if n}
        self.files = {f.replace("\\", "/").lower() for f in files if f}
        self.got: list[Place] = []
        self.pair = None                                     # die verglichenen Seiten
        self.busy, self.ready_, self.run_, self.why = False, not no, 0, ""
        self._placed = False                                 # sind A und B schon eingestellt?
        s = app.scale
        self.title("Mit anderer Fassung vergleichen")
        places.remember(app, self, "comparewin", (int(1240 * s), int(800 * s)))
        self.minsize(int(620 * s), int(520 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 8))
        self.btn_there = tip(ttk.Button(head, text="↗ Bericht ansehen", command=lambda: postlink.report(app, self.no)), "Öffnet den Bericht auf der Webseite.")
        if no:
            self.btn_there.pack(side="right", padx=(8, 0))
        self.lbl_title = app._wrapped(ttk.Label(head, style="Title.TLabel"))
        self.lbl_title.pack(side="left", fill="x", expand=True)
        self.book = standpick.Book(app, self.loaded, self.more)
        self.drop = standpick.Drop(app, self, self.book)
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(0, 8))
        self.pick = {}
        for side, text, hint in (("old", "Gemeldet zu:" if no or version else "Damals:", "Die Fassung, zu der gemeldet wurde. Liegt sie nicht auf deinem PC, wähle hier eine andere."), ("new", "gegen", "Mit dieser Fassung wird verglichen. Voreingestellt ist die neueste.")):
            ttk.Label(row, text=text).pack(side="left", padx=(0, 4))
            self.pick[side] = standpick.Pick(row, self.drop, "Fassung damals" if side == "old" else "Fassung jetzt", hint, self.chosen)
            self.pick[side].pack(side="left", padx=(0, 10))
        self.btn = tip(ttk.Button(row, text="▶  Prüfen", style="Accent.TButton", command=self.run, state="disabled"), "Vergleicht noch einmal, nur lesend.")
        self.btn.pack(side="left")
        flow.Wrap(row, s)
        self.lbl_result = app._wrapped(ttk.Label(f, style="Head.TLabel"))
        self.lbl_result.pack(fill="x")
        self.lbl_more = app._wrapped(ttk.Label(f, style="Muted.TLabel"))
        self.lbl_more.pack(fill="x", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        ttk.Label(low, text="Und jetzt?", style="Muted.TLabel").pack(side="left", padx=(0, 8))
        self.btn_plan = tip(ttk.Button(low, text="✅ In den Testplan", style="Accent.TButton", command=self.to_plan), "Legt einen Punkt mit Nummer und Titel an.")
        self.btn_plan.pack(side="left")
        self.btn_state = tip(ttk.Menubutton(low, text="◐ Status ändern"), "")
        self.btn_state.menu = tables.new_menu(self.btn_state)
        self.btn_state.menu.configure(postcommand=self.fill_states)
        self.btn_state.configure(menu=self.btn_state.menu)
        self.btn_state.pack(side="left", padx=(6, 0))
        self.btn_ai = tip(ttk.Button(low, text="🤖 An KI geben", command=self.to_ai), "Legt den Unterschied als Auftrag in die Fehlersuche. Gefragt wird die KI erst, wenn du dort auf ihren Knopf klickst.")
        self.btn_copy = tip(ttk.Button(low, text="📋 Kopieren", command=self.copy), "Kopiert die Stellen mit ihren Unterschieden.")
        self.btn_copy.pack(side="left", padx=(6, 0))
        flow.Wrap(low, s)
        self.mid = ttk.Frame(f)
        self.mid.pack(fill="both", expand=True)
        self.left, self.old, self.new = (ttk.Frame(self.mid) for _ in range(3))
        self.tree = app._tree(self.left, (("mark", "", 60, False), ("name", "Stelle", 230, True)), sort=False, wide=False, name="compare-places")
        self.tree.configure(show="", selectmode="browse", style="Lists.Treeview", height=3)
        self.tree.column("mark", width=int(34 * s), minwidth=int(34 * s))
        self.tree.log_ids = True
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show())
        self.txt = {}
        for side, frame, text in (("old", self.old, "Damals"), ("new", self.new, "Jetzt")):
            ttk.Label(frame, text=text, style="Head.TLabel").pack(anchor="w")
            t = self.txt[side] = app._textbox(frame, height=4)
            across = ttk.Scrollbar(t.master, orient="horizontal", command=t.xview)
            across.pack(side="bottom", fill="x", before=t.master.pack_slaves()[0])
            t.configure(wrap="none", undo=False, xscrollcommand=across.set)
            t.across = across
            t.master.pack(fill="both", expand=True)
            t.bind("<Destroy>", lambda e, t=t: t in app.texts and app.texts.remove(t))
        self._link()
        self.wide = None
        self.mid.bind("<Configure>", lambda e: self.arrange(e.width))
        self.bind("<Escape>", lambda e: self.drop.shut() if self.drop.of else self.destroy())
        self.bind("<Configure>", lambda e: e.widget is self and self.drop.follow(), add="+")
        app.apply_theme()
        self.look()
        self.load()

    # ---------- Aussehen ----------
    def _link(self):
        """Beide Texte rollen zusammen."""
        for side, other in (("old", "new"), ("new", "old")):
            t, o = self.txt[side], self.txt[other]
            real = t.cget("yscrollcommand")

            def moved(a, b, o=o, real=real):
                self.tk.call(real, a, b)
                if abs(o.yview()[0] - float(a)) > 0.0005:
                    o.yview_moveto(a)
            t.configure(yscrollcommand=moved)

    def arrange(self, width: int):
        """Breit: Stellen, Damals, Jetzt nebeneinander. Schmal: untereinander."""
        wide = width >= int(860 * self.app.scale)
        if wide == self.wide:
            return
        self.wide, gap = wide, int(8 * self.app.scale)
        for n in range(3):
            self.mid.columnconfigure(n, weight=0, uniform="")
            self.mid.rowconfigure(n, weight=0, uniform="")
        if wide:
            for n, (w, share) in enumerate(((self.left, 2), (self.old, 3), (self.new, 3))):
                w.grid(row=0, column=n, sticky="nsew", padx=(gap if n else 0, 0), pady=0)
                self.mid.columnconfigure(n, weight=share, uniform="x")
            self.mid.rowconfigure(0, weight=1)
        else:
            for n, w in enumerate((self.left, self.old, self.new)):
                w.grid(row=n, column=0, sticky="nsew", padx=0, pady=(gap if n else 0, 0))
                self.mid.rowconfigure(n, weight=3 if n else 2, uniform="y")      # sonst bliebe im niedrigen Fenster für die Texte nichts übrig
            self.mid.columnconfigure(0, weight=1)

    # ---------- Laden ----------
    def load(self):
        self.lbl_result.configure(text="Einen Moment, die Fassungen werden gelesen …")
        self.book.load()
        if not self.no:
            return
        app = self.app

        def work():
            row = None
            try:
                row = next((r for r in self.get()[0] if r.get("number") == self.no), None)
            except online.NotThere:                          # ohne Netz gilt, was vom letzten Abgleich da ist
                pass
            app.q.put(("callback", lambda: self.winfo_exists() and self.told(row)))
        threading.Thread(target=work, daemon=True).start()

    def told(self, r: dict | None):
        if r:
            self.name = online.title(r)
            self.version = online.text(r.get("mod_version"), 30) or self.version
            self.names |= reposync.names(r)
        self.ready_ = True
        self.start()
        self.after(1500, lambda: self.winfo_exists() and seenmark.opened(self.app, self.no))

    def loaded(self):
        self.start()

    def more(self, source):
        for p in self.pick.values():
            if p.source is source:
                p.look_again()
        if self.drop.of:
            self.drop.fill()
        self.start()

    def start(self):
        """Voreinstellen und gleich prüfen, sobald alles gelesen ist."""
        book = self.book
        if self._placed or not self.ready_ or not book.done or any(s.id not in book.stands for s in book.sources):
            self.look()
            return
        self._placed = True
        beta = book.beta()
        new = beta or next((s for s in book.sources if s.key != sides.DEV), None) or next(iter(book.sources), None)
        old = uptodate.told_in(self.version, book.sources, lambda s: book.stands.get(s.id, []))
        self.pick["new"].set(new)
        if old:
            self.pick["old"].set(old[0], old[1].sha)
        elif not self.version and new:                       # niemand hat gesagt, zu welcher Fassung es gehört
            self.pick["old"].set(beta, standpick.BEFORE) if beta else self.pick["old"].set(next((s for s in book.sources if s is not new), None))
        self.run()

    # ---------- Prüfen ----------
    def chosen(self):
        self.run()

    @property
    def secret(self) -> bool:
        return any(p.source and p.source.key == sides.DEV for p in self.pick.values())

    def run(self):
        app, a, b = self.app, self.pick["old"].now, self.pick["new"].now
        self.got, self.pair, self.why = [], None, ""
        if not a or not b or standpick.key(a) == standpick.key(b) or not self.names and not self.files:
            self.look()
            return
        self.busy = True
        self.run_ += 1
        now, alive = self.run_, lambda: self.winfo_exists() and now == self.run_
        say = lambda m: app.q.put(("callback", lambda: alive() and self.lbl_more.configure(text=m)))
        self.look()

        def work():
            got, why = [], ""
            try:
                got = places_(uptodate.Judge(self.book.sources, b, None, say), a, set(self.names), set(self.files))
            except Exception as exc:  # noqa: BLE001
                why = "Der Vergleich ist fehlgeschlagen" + ("." if sides.DEV in (a[0].key, b[0].key) else f": {exc}")      # die Meldung kann Namen aus dem Entwicklungsstand enthalten
            app.q.put(("callback", lambda: alive() and self.done(a, b, got, why)))
        threading.Thread(target=work, daemon=True).start()

    def done(self, a, b, got: list[Place], why: str):
        self.busy, self.got, self.why, self.pair = False, got, why, None if why else (a, b)
        self.look()
        if got:
            self.tree.selection_set("0")

    # ---------- Ansehen ----------
    def said(self) -> tuple[str, str]:
        """Ergebnis und eine Zeile dazu."""
        a, b = self.pick["old"], self.pick["new"]
        n, changed = len(self.got), sum(p.state != SAME for p in self.got)
        if self.busy:
            return "Vergleiche …", ""
        if self.why:
            return self.why, ""
        if not self._placed:
            return "Einen Moment, die Fassungen werden gelesen …", ""
        if not self.book.sources:
            return "Es ist noch keine Fassung eingetragen.", "Das geht unter ⚙ Einstellungen, „Ordner“."
        if not self.names and not self.files:
            return "Der Bericht nennt keine Stelle, die sich vergleichen lässt.", "Such in der Fehlersuche nach einem Wort daraus. Mit Rechtsklick auf einen Treffer kommst du wieder hierher."
        if not a.source:
            return f"Die gemeldete Fassung {self.version or '?'} liegt nicht auf deinem PC.", "Wähle bei „Gemeldet zu“ eine andere, die ihr nahe kommt."
        if not a.now or not b.now:
            return "Der Git-Verlauf wird noch gelesen.", ""
        if standpick.key(a.now) == standpick.key(b.now):
            return "Beide Seiten sind derselbe Stand.", "Eine neuere Fassung ist nicht da. Wähle auf einer Seite eine andere."
        if not n:
            return "Keine der genannten Stellen gibt es in diesen beiden Fassungen.", "Such in der Fehlersuche nach einem Wort aus dem Bericht. Mit Rechtsklick auf einen Treffer kommst du wieder hierher."
        return ("1 Stelle geändert" if n == changed == 1 else f"{changed} von {n} Stellen geändert") if changed else "Die genannten Stellen sind unverändert.", "Ob der Fehler weg ist, zeigt nur das Spiel." if changed else "Der Fehler ist wahrscheinlich noch da."

    def look(self):
        t, app = self.tree, self.app
        self.lbl_title.configure(text=f"#{self.no} {self.name}" if self.no else self.name)
        head, more = self.said()
        self.lbl_result.configure(text=head)
        self.lbl_more.configure(text=more)
        a, b = self.pick["old"].now, self.pick["new"].now
        self.btn.configure(state="normal" if a and b and not self.busy and (self.names or self.files) and standpick.key(a) != standpick.key(b) else "disabled")
        t.delete(*t.get_children())
        for n, p in enumerate(self.got):
            t.insert("", "end", iid=str(n), values=(MARK.get(p.state, "·"), f"{p.name}\n{p.file.split('/')[0]}, {tr(p.state)}"))
        c = self.own_case()
        self.btn_state.configure(state="normal" if c and not self.app.locked else "disabled")
        self.btn_state._tip.text = "Ändert den Status deines Falls dazu. Ins Repo geht davon nichts." if c else "Dazu hast du keinen eigenen Fall."
        self.btn_copy.configure(state="normal" if self.got else "disabled")
        ai = bool(self.pair and self.got) and not self.secret and app.mode == level.EXPERT
        self.btn_ai.pack(side="left", padx=(6, 0), before=self.btn_copy) if ai else self.btn_ai.pack_forget()
        self.show()

    def one(self) -> Place | None:
        n = next(iter(self.tree.selection()), "")
        return self.got[int(n)] if n and int(n) < len(self.got) else None

    def show(self):
        p, pal = self.one(), self.app.pal
        for side, lines in zip(("old", "new"), beside(p.old, p.new) if p else ([], [])):
            t = self.txt[side]
            text = p is not None and p.kind.startswith("Text")
            t.configure(wrap="word" if text else "none")     # Texte sind eine einzige lange Zeile
            t.delete("1.0", "end")
            for sign, color in (("−", pal["bad"]), ("+", pal["ok"]), ("·", pal["muted"])):
                t.tag_configure(sign, background=tint(color, pal["field"], 0.28 if sign != "·" else 0.1))
            t.tag_configure("said", foreground=pal["muted"])
            if p and not (p.old if side == "old" else p.new):
                t.insert("end", tr("Gibt es hier nicht."), "said")
                continue
            for sign, s in lines:
                t.insert("end", f"{sign if sign != '·' else ' '} {s}\n", () if sign == " " else (sign,))
        if p and (first := next((n for n, (x, y) in enumerate(zip(*beside(p.old, p.new)), 1) if x[0] != " " or y[0] != " "), 0)):
            for t in self.txt.values():
                t.see(f"{first}.0")

    # ---------- Und jetzt? ----------
    def own_case(self) -> cs.Case | None:
        if self.case:
            return next((c for c in self.app.known_cases if c.id == self.case.id), None)
        return next((c for c in self.app.known_cases if not c.kind and followup.issue(self.app, c.link, c.report) == self.no), None) if self.no else None

    def fill_states(self):
        m, c = self.btn_state.menu, self.own_case()
        m.delete(0, "end")
        for st in cs.STATUS if c else ():
            m.add_command(label=("✓ " if st == c.status else "") + tr(st), command=lambda st=st: self.set_state(st))

    def set_state(self, status: str):
        if c := self.own_case():
            self.app.cases_page.apply_status(status, [c])
            self.lbl_more.configure(text=self.app.var_info.get())

    def to_plan(self):
        """Nur Nummer und Titel. Welche Stellen sich geändert haben, kommt nicht hinein, sie könnten aus dem Entwicklungsstand sein."""
        app = self.app
        app.show_testplan()
        plan, title = app._testplan.plan, f"#{self.no} {self.name}" if self.no else self.name
        p = next((p for p in plan.points if p["title"] == title), None) or plan.add(list=plan.make(planlists.OWN)["id"], title=title, head=tr("Berichte nachtesten"))
        app._testplan.save() and app._testplan.fill(p["id"])
        app._testplan.var_info.set("Steht jetzt im Testplan.")

    def words(self) -> str:
        a, b = (sides.title(*x) for x in self.pair)
        return f"{self.lbl_title.cget('text')}\n{a} → {b}\n\n" + "\n\n".join(p.text() for p in self.got)

    def copy(self):
        if self.secret and not messagebox.askyesno("Nicht öffentlich", "Der Vergleich enthält Angaben aus dem Entwicklungsstand, die nicht jeder sehen darf.\n\nBitte nur dort einfügen, wo das alle wissen dürfen, nicht in einem öffentlichen Kanal. Trotzdem kopieren?", icon="warning", default="no", parent=self):
            return
        self.app.copy_str(self.words())
        self.lbl_more.configure(text="Kopiert.")

    def to_ai(self):
        """In den Auftrag des eigenen Falls, sonst in einen neuen. Gesendet wird hier nichts."""
        app = self.app
        if not self.pair or self.secret:
            return
        if app.locked:
            app.hindered()
            return
        text = tr("Seit der gemeldeten Fassung haben sich diese Stellen geändert. Ist der Fehler damit behoben?") + "\n\n" + self.words()
        if c := self.own_case():
            if c.id != app.case_id(create=False):
                app.open_case_file(c.file)
        elif self.no:
            app.new_case()
            app._set_text(app.txt_desc, f"#{self.no} {self.name}")
        app.var_task.set("\n\n".join(x for x in (app.var_task.get().strip(), text[:LONG] + (" …" if len(text) > LONG else "")) if x))
        app.main.select(app.page_bug)
        app.lift()
        app.var_info.set("Der Unterschied steht jetzt als Auftrag in der Fehlersuche. Gesendet wird erst, wenn du dort auf eine KI klickst.")

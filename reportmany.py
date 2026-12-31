"""
Mehrere gemeldete Fälle auf einmal ins Berichte-Repo geben, der Reihe nach. Öffentlich wird nur, was angehakt ist und hier vorher zu lesen war.

  prepare  je Fall der fertige Text und was dagegen spricht. Mit Hinweis ist ein Fall nicht vorgewählt
  Window   Liste, Vorschau, melden, anhalten. Nach jedem Bericht steht seine Adresse sofort im Fall, ein Abbruch kostet also nichts:
           Vor jedem Bericht sieht tellrepo.post bei GitHub nach, ob es zu diesem Beitrag schon einen gibt
"""
from __future__ import annotations

import json
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

import attach
import caseflow
import casereport
import cases as cs
import followup
import places
import proof
import pullcase
import report as rp
import reposync
import signin
import signwin
import tellrepo
import whose
from lang import tr
from online import NotThere

PAUSE = 3000                                     # Millisekunden zwischen zwei Berichten, wie beim Import im Repo: GitHub bremst, wer zu schnell schreibt
ON, OFF = "☑", "☐"


@dataclass
class Item:
    case: cs.Case
    head: str = ""
    text: str = ""
    link: str = ""
    hints: tuple = ()
    stop: bool = False                           # so geht er gar nicht hinaus
    on: bool = False
    state: str = ""                              # was daraus wurde
    files: tuple = ()                            # Namen der Anhänge, sie gehen nicht von selbst mit

    @property
    def order(self) -> str:
        """Status, der über „Open“ hinausgeht."""
        return "" if self.case.status in ("", "gemeldet", cs.ASKS, cs.TWIN) else reposync.SHOWN.get(self.case.status, "")


def fitting(known: list[cs.Case]) -> list[cs.Case]:
    """Gemeldet, mit Beitrag im Forum, und noch ohne Bericht im Repo."""
    return [c for c in known if not c.kind and not c.archived and not c.report and c.status not in cs.UNSENT and cs.DISCORD_LINK.fullmatch(c.link)]


def prepare(app, c: cs.Case) -> Item:
    try:
        d = json.loads(c.file.read_text(encoding="utf-8"))
        r, tags, link = casereport.from_case(app, c.id, d)
    except (OSError, ValueError, AttributeError, TypeError, KeyError):
        return Item(c, hints=("Der Fall lässt sich nicht lesen.",), stop=True)
    head, text = tellrepo.title(r), tellrepo.body(r, tags, link)
    hints, stop = [], False
    if c.held:
        hints, stop = [proof.WHY], True
    if gaps := tellrepo.missing(r):
        hints.append(f"Dafür fehlt noch: {', '.join(tr(x) for x in gaps)}.")
        stop = True
    if rp.german_left(f"{head}\n{text}"):
        hints.append("Ein Teil ist noch deutsch.")
    if tellrepo.named(f"{head}\n{text}"):
        hints.append("Dein Benutzername kommt im Text vor.")
    if like := app.repo.like(set(cs.case_names({"desc": text})), link):
        hints.append(f"Das gibt es dort vielleicht schon: Nr. {like['no']}")
    return Item(c, head, text, link, tuple(hints), stop, not hints, files=tuple(attach.names(r)))


class Window(signwin.Signing, tk.Toplevel):
    LESS = True

    def __init__(self, app, parent, chosen: list[cs.Case], account: signin.Account | None = None):
        super().__init__(parent)
        app.report_page.link_entered()
        app.keep_case()                                      # im offenen Fall kann noch etwas Getipptes stehen
        app.refresh_cases()
        self.app, self.parent, self.account, self.may = app, parent, account or signin.Account(), False
        self.running = self.halt = False
        self.queue: list[Item] = []
        self.done = self.count = 0
        wanted = {c.id for c in chosen}
        self.items = [prepare(app, c) for c in fitting(app.known_cases) if c.id in wanted]
        self.title("Mehrere ins Berichte-Repo melden")
        s = app.scale
        places.remember(app, self, "reportmany", (int(980 * s), int(700 * s)))
        self.minsize(int(680 * s), int(480 * s))
        self.transient(parent)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Head.TLabel", text="Öffentlich, für jeden im Internet und unter deinem GitHub-Namen. Ein Klick auf eine Zeile zeigt darunter genau den Text.")).pack(fill="x")
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, style="Accent.TButton", command=self.start)
        self.btn.pack(side="right", anchor="n")
        self.btn_halt = ttk.Button(low, text="Anhalten", style="Stop.TButton", command=self.stop_it, state="disabled")
        self.btn_halt.pack(side="right", padx=8, anchor="n")
        self.btn_files = ttk.Button(low, text="📎 Dateien nachreichen …", command=lambda: attach.Window(app, self, self.account))      # kommt, wenn es etwas nachzureichen gibt
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right", anchor="n")
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.bar = ttk.Progressbar(f, maximum=1)
        self.bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.sign_line(f)
        self.line.pack(side="bottom", fill="x", pady=(8, 0))
        self.sign_code(f)
        self.var_status = tk.BooleanVar(self, True)
        self.chk_status = ttk.Checkbutton(f, text="Einen weiteren Status als „gemeldet“ danach als Kommentar mitgeben", variable=self.var_status)
        self.last = self.line
        self.box = app._textbox(f, height=11, mono=False)
        self.box.master.pack(side="bottom", fill="both", expand=True, pady=(8, 0))
        self.box.bind("<Destroy>", lambda e: self.box in app.texts and app.texts.remove(self.box))
        self.tree = app._tree(f, (("on", "Melden", 70, False), ("title", "Titel", 360, True), ("status", "Status", 150, False), ("hint", "Hinweis", 300, True), ("state", "Ergebnis", 150, True)), sort=False, name="reportmany")
        self.tree.log_ids = True                             # Titel gehören nicht ins Protokoll
        self.tree.configure(height=8, selectmode="browse")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.preview())
        self.tree.bind("<ButtonRelease-1>", self._clicked)
        self.tree.bind("<space>", lambda e: self.toggle(next(iter(self.tree.selection()), "")))
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        self.fill()
        if self.items:
            self.tree.selection_set("0")
        else:
            self.lbl.configure(text="Es fehlt keiner: Jeder gemeldete Fall mit Beitrag im Forum steht schon im Repo.")
        self.ask_may()

    # ---------- Liste ----------
    def values(self, x: Item) -> tuple:
        return ON if x.on else OFF if not x.stop and not x.state else "–", x.case.title, tr(x.case.status), " ".join(tr(h) for h in x.hints), tr(x.state)

    def fill(self):
        self.tree.delete(*self.tree.get_children())
        for n, x in enumerate(self.items):
            self.tree.insert("", "end", iid=str(n), values=self.values(x))
        self.look()

    def show(self, x: Item):
        n = str(next(i for i, y in enumerate(self.items) if y is x))
        self.tree.item(n, values=self.values(x))
        self.tree.see(n)

    def preview(self):
        sel = self.tree.selection()
        x = self.items[int(sel[0])] if sel else None
        self.box.configure(state="normal")
        self.app._set_text(self.box, f"{x.head}\n\n{x.text}" if x else "")
        self.box.configure(state="disabled")

    def _clicked(self, e):
        t = self.tree
        if t.identify_region(e.x, e.y) == "cell" and t.identify_column(e.x) == "#1":
            self.toggle(t.identify_row(e.y))

    def toggle(self, row: str):
        if row and not self.running and not (x := self.items[int(row)]).stop and not x.state:
            x.on = not x.on
            self.tree.item(row, values=self.values(x))
            self.look()

    def look(self):
        super().look()
        n = sum(x.on for x in self.items)
        self.btn.configure(text="🌐 1 öffentlich melden" if n == 1 else f"🌐 {n} öffentlich melden", state="normal" if n and self.account.login and not self.busy and not self.running else "disabled")
        self.btn_halt.configure(state="normal" if self.running and not self.halt else "disabled")
        if self.running:
            self.btn_sign.configure(state="disabled")

    def ask_may(self):
        """Still nachsehen, ob dieser Mensch dort einen Status setzen darf, wenn es etwas zu setzen gibt."""
        if self.account.login and not self.busy and any(x.order for x in self.items):
            def done(got, exc):
                self.may = got is True
                if self.may:
                    self.chk_status.pack(side="bottom", anchor="w", pady=(6, 0), after=self.last)
            self._work(self.account.trusted, done)

    def _signed(self, me, exc):
        super()._signed(me, exc)
        if not exc:
            self.after_idle(self.ask_may)

    # ---------- Melden ----------
    def start(self):
        self.queue = [x for x in self.items if x.on]
        if not self.queue or self.running or self.busy:
            return
        self.running, self.halt, self.done, self.count = True, False, 0, len(self.queue)
        self.bar.configure(maximum=self.count, value=0)
        self.next()

    def stop_it(self):
        self.halt = True
        self.lbl.configure(text="Hält nach diesem Bericht an …")
        self.look()

    def end(self, why: str = ""):
        self.running = False
        made = sum(bool(x.state) for x in self.items)
        self.app.activity.note("Fall", f"mehrere ins Berichte-Repo: {self.done} von {self.count}")
        self.lbl.configure(text=why or followup.join(f"Fertig: {self.done} von {self.count}.", "Bei einigen fehlen noch Dateien." if made and any(c.due for c in self.app.known_cases) else ""))
        self.look()
        if not self.btn_files.winfo_manager() and any(c.due for c in self.app.known_cases):
            self.btn_files.pack(side="right", padx=8, anchor="n")
        if self.parent.winfo_exists():
            self.parent.fill()

    def next(self):
        if self.halt:
            self.end(f"Angehalten: {self.done} von {self.count}. Ein Klick macht beim Rest weiter.")
            return
        if not self.queue:
            self.end()
            return
        x = self.queue.pop(0)
        if (c := self.now(x)) is None or c.report:           # inzwischen gelöscht oder schon gemeldet
            self.settle(x, "steht schon im Repo" if c else "gibt es nicht mehr")
            self.next()
            return
        self.lbl.configure(text=f"Melde {self.done + 1} von {self.count} …")
        self.sending = True
        status = f"Status: {x.order}" if self.may and x.order and self.var_status.get() else ""

        def job():
            try:
                no, new = tellrepo.post(self.account, x.head, x.text, x.link)
            except tellrepo.Taken as exc:                    # darüber entscheidet der Mensch, einzeln im Fall
                return exc
            late = False
            if new and status:
                try:
                    self.account.comment(no, status)
                except NotThere:                      # der Bericht steht, das zählt
                    late = True
            return no, new, late
        self._work(job, lambda got, exc: self.sent(x, got, exc))

    def now(self, x: Item) -> cs.Case | None:
        return next((c for c in self.app.known_cases if c.id == x.case.id), None)

    def settle(self, x: Item, state: str):
        x.on, x.state = False, state
        self.done += 1
        self.bar.configure(value=self.done)
        self.show(x)

    def sent(self, x: Item, got, exc):
        self.sending = False
        if isinstance(exc, signin.Refused):                  # nur dieser eine, die übrigen gehen
            self.settle(x, "nicht angenommen")
            self.after(PAUSE, self.go_on)
            return
        if exc:
            self.end("Angehalten. Bei diesem Bericht ist unklar, ob er angekommen ist. Beim nächsten Start sieht das Werkzeug zuerst nach und legt keinen zweiten an." if isinstance(exc, signin.Unsure) else followup.join("Angehalten.", str(exc)))
            return
        if isinstance(got, tellrepo.Taken):
            self.settle(x, f"nicht gemeldet: Der Link gehört zu Nr. {got.no}, bitte einzeln melden")
            self.after(1, self.go_on)
            return
        no, new, late = got
        if not self.keep(x, no, new):
            self.end(f"Angehalten. Der Bericht Nr. {no} steht im Repo, aber der Fall ließ sich nicht speichern.")
            return
        self.settle(x, f"Nr. {no}, Status fehlt" if late else f"Nr. {no}" if new else f"stand schon dort, Nr. {no}")
        self.after(PAUSE if new else 1, self.go_on)

    def go_on(self):
        if self.winfo_exists() and self.running:
            self.next()

    def keep(self, x: Item, no: int, new: bool = True) -> bool:
        """Die Adresse sofort in den Fall. Der Link zum Forum bleibt."""
        app, url = self.app, f"{pullcase.REPO}/issues/{no}"
        due = attach.due(no, list(x.files)) if new else {}
        app.activity.note("Fall", f"ins Berichte-Repo gemeldet: Nr. {no}")
        if app.case_id(create=False) == x.case.id:           # offen: sonst überschriebe das nächste Speichern die Adresse
            with caseflow.at(app, x.case.id):
                app._report, app._sent, app._belongs, app._due = url, True, whose.OWN, due
            app.save_case()
            ok = True
        else:
            c = self.now(x)
            ok = c is not None and cs.write_fields(c.file, report=url, sent=True, belongs=whose.OWN, due=due)
        app.refresh_cases()
        app.cases_page.fill()
        return ok

    def close(self):
        if self.sending:                                     # die Nummer käme sonst nirgends an
            self.lbl.configure(text="Dieser Bericht wird noch gesendet. Danach lässt sich das Fenster schließen.")
            self.halt = True
            return
        self.running, self.closed = False, True
        self.destroy()

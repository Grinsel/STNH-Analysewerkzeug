"""
Anfänger-Modus: „Meine Meldungen“. Eine einfache Liste der eigenen Fälle, ohne KI, ohne Vorsortieren und Zusammenlegen. Alles andere kann der Reiter „Meldungen“ ab „Fortgeschritten“.

  own    welche Fälle dazugehören: eigene, keine geholten, keine Vorschläge, keine archivierten
  where  wo ein Fall steht, in Worten
  Page   die Seite selbst. Sie steht statt der vier Schritte da
"""
from __future__ import annotations

from tkinter import ttk

import cases as cs
import devtalk
import followup
import postlink
import pullcase
import refuse
import reposync
import tellrepo
import vanished
from lang import tr


def own(known: list[cs.Case]) -> list[cs.Case]:
    return sorted((c for c in known if not c.kind and not c.archived and (c.sent or c.belongs or not c.report)), key=lambda c: c.id, reverse=True)


def where(c: cs.Case, no: int, lost: bool = False) -> str:
    out = [tr("Discord")] if cs.DISCORD_LINK.fullmatch(c.link) else []
    return " + ".join(out + [tr("im Repo gelöscht") if lost else f"{tr('Berichte-Repo')} Nr. {no}"] * bool(no)) or "–"


class Page(ttk.Frame):
    def __init__(self, parent, app, begin, resume):
        """begin: noch einen Bericht schreiben. resume: Der gewählte Fall ist geladen, zurück zu den Schritten"""
        super().__init__(parent)
        self.app, self.begin, self.resume = app, begin, resume
        self.lbl_done = app._wrapped(ttk.Label(self, style="Head.TLabel"))      # nur gleich nach dem Abschließen
        top = self.top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 10))
        ttk.Button(top, text="＋ Noch einen Bericht schreiben", style="Accent.TButton", command=begin).pack(side="left")
        self.lbl_none = ttk.Label(top, text="Hier stehen deine Berichte, sobald du einen angefangen hast.", style="Muted.TLabel")
        low = ttk.Frame(self)
        low.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_open = ttk.Button(low, text="Öffnen", command=self.open)
        self.btn_talk = ttk.Button(low, text="Antwort der Entwickler", command=self.talk)
        self.btn_post = ttk.Button(low, text="↗ Beitrag in Discord", command=self.post)
        self.btn_report = ttk.Button(low, text="↗ Bericht im Berichte-Repo", command=self.report)
        postlink.both_ways(app, self.btn_report, lambda: f"{pullcase.REPO}/issues/{self.number(self.one())}" if self.one() and self.number(self.one()) else "")
        self.btn_tell = ttk.Button(low, text="🌐 Auch ins Berichte-Repo melden …", command=self.tell)
        for b in (self.btn_open, self.btn_talk, self.btn_post, self.btn_report, self.btn_tell):
            b.pack(side="left", padx=(0, 8))
        self.tree = app._tree(self, (("title", "Titel", 420, True), ("day", "Datum", 100, False), ("status", "Status", 200, False), ("where", "Steht in", 260, True)), sort=False, name="myreports")
        self.tree.log_ids = True                             # Titel gehören nicht ins Protokoll
        self.tree.configure(selectmode="browse")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.tree.bind("<Double-1>", lambda e: self.tree.identify_row(e.y) and self.open())
        self.tree.bind("<Return>", lambda e: self.open())
        self.shown: dict[str, cs.Case] = {}

    def status(self, c: cs.Case) -> str:
        """Was im Berichte-Repo steht, denn nur dort ändert ihn das Team. Steht der Bericht dort nicht, der eigene."""
        r = self.app.repo.of(c)
        return r["status"] if r and r.get("kind") == "bug" and r.get("raw") and not vanished.gone(self.app, r["no"]) else c.status

    def number(self, c: cs.Case) -> int:
        return followup.issue(self.app, c.link, c.report)

    def fill(self, done: str = ""):
        """done: Dieser Fall ist gerade abgeschlossen worden, er ist markiert."""
        self.app.refresh_cases()
        self.shown = {c.id: c for c in own(self.app.known_cases)}
        before = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        for c in self.shown.values():
            self.tree.insert("", "end", iid=c.id, values=(c.title, c.day, tr(s) if (s := self.status(c)) else "–", where(c, no := self.number(c), vanished.gone(self.app, no))))
        self.lbl_none.pack_forget() if self.shown else self.lbl_none.pack(side="left", padx=12)
        want = done if done in self.shown else before[0] if before and before[0] in self.shown else next(iter(self.shown), "")
        if want:
            self.tree.selection_set(want)
            self.tree.focus(want)
            self.tree.see(want)
        if done in self.shown:
            self.lbl_done.configure(text=f"✓ Fertig, danke! „{self.shown[done].title[:80]}“ ist abgeschlossen.")
            self.lbl_done.pack(fill="x", pady=(0, 10), before=self.top)
        else:
            self.lbl_done.pack_forget()
        self.look()

    def one(self) -> cs.Case | None:
        sel = self.tree.selection()
        return self.shown.get(sel[0]) if sel else None

    def look(self):
        c = self.one()
        no = self.number(c) if c else 0
        no = 0 if vanished.gone(self.app, no) else no        # neu melden geht dann in „Fortgeschritten“, erst nach dem Lösen
        on = {self.btn_open: bool(c), self.btn_talk: bool(c) and c.status not in cs.UNSENT, self.btn_post: bool(c) and bool(cs.DISCORD_LINK.fullmatch(c.link)), self.btn_report: bool(no),
              self.btn_tell: bool(c) and not self.number(c) and c.status not in cs.UNSENT}
        for b, yes in on.items():
            b.configure(state="normal" if yes else "disabled")
        self.btn_talk.configure(text=f"{tr('Antwort der Entwickler')} ({c.talks})" if c and c.talks else "Antwort der Entwickler")

    # ---------- Mit dem markierten Fall ----------
    def _load(self) -> bool:
        app, c = self.app, self.one()
        if not c:
            refuse.why(app, "Bitte zuerst einen Fall auswählen.")
            return False
        if app.locked:
            app.hindered()
            return False
        if c.id != app.case_id(create=False):
            app.keep_case()
            app._load_case(c.file)
        return True

    def open(self):
        if self._load():
            self.resume()

    def talk(self):
        if self._load():
            reposync.collect(self.app, self.one().id)        # was das Team im Berichte-Repo dazu geschrieben hat
            win = self.app.dev_talk()
            win.bind("<Destroy>", lambda e: e.widget is win and self.winfo_exists() and self.winfo_manager() and self.after_idle(self.fill), add="+")

    def post(self):
        if c := self.one():
            self.app.report_page.show_post(c.link)

    def report(self):
        if (c := self.one()) and (no := self.number(c)):
            postlink.report(self.app, no)

    def tell(self):
        """Fehlt noch im Berichte-Repo: dieselbe Vorschau wie sonst, gemeldet wird erst dort."""
        if self._load() and (win := tellrepo.show(self.app)):
            win.bind("<Destroy>", lambda e: e.widget is win and self.winfo_exists() and self.winfo_manager() and self.after_idle(self.fill), add="+")

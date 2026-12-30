"""
Berichte, die im Berichte-Repo gelöscht wurden. Von selbst löscht oder ändert das Werkzeug deshalb nie etwas.

  suspects  welche Fälle zeigen auf einen Bericht, der in der Liste fehlt, obwohl er darin stehen müsste?
  check     einzeln bei GitHub nachsehen: ohne Anmeldung, nur lesend, nur für diese Fälle
  gone      ist dieser Bericht gelöscht? Dann geht dorthin nichts mehr hinaus
  let_go    den Fall vom Bericht lösen. Ein Link nach Discord bleibt
  too       danach die Frage, ob auch der Fall selbst in den Papierkorb soll
  Page      die Gruppe „Im Repo gelöscht“ in „🔄 Abgleichen“
"""
from __future__ import annotations

import re
import threading
import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk

import caseflow
import cases as cs
import online
import pullcase
from lang import tr
from tips import tip

MANY = 5                                         # verschwinden mehr auf einmal, stimmt vielleicht etwas anderes nicht
MOST = 10                                        # so viele fragt es je Durchgang höchstens einzeln nach
KEPT, SURE, GUESS = "kept", "sure", "guess"
WHY = "Der Bericht ist im Berichte-Repo gelöscht. Dorthin geht nichts mehr hinaus."


@dataclass
class Lost:
    case: cs.Case
    no: int
    sure: bool


def number(c: cs.Case) -> int:
    """Nummer des Berichts, auf den der Fall selbst zeigt."""
    m = next((m for x in (c.report, c.link) if x and cs.REPORT_LINK.fullmatch(x) and (m := re.search(r"/(\d+)/?$", x))), None)
    return int(m[1]) if m else 0


def suspects(rows: list[dict], known: list[cs.Case], last: dict[str, dict]) -> list[Lost]:
    """Der Bericht fehlt, obwohl er schon einmal in der Liste stand oder es dort neuere gibt. Eine leere Liste heißt nie „gelöscht“."""
    there = {r["number"] for r in rows}
    if not there:
        return []
    return [Lost(c, no, False) for c in known if not c.kind and (no := number(c)) and no not in there and (c.id in last or max(there) > no)]


def check(no: int, get=online.issue_code) -> bool | None:
    """True = gelöscht, False = es gibt ihn, None = weiß man nicht."""
    try:
        code = get(no)
    except online.NotThere:
        return None
    return True if code == 410 else False if code == 200 else None


class Memory:
    """Was darüber feststeht, je Fall: {"no", "how"}. Liegt in reposync.Store und wird dort gespeichert."""

    def __init__(self, rows):
        self.rows = {str(k): v for k, v in rows.items() if isinstance(v, dict) and isinstance(v.get("no"), int) and v.get("how") in (KEPT, SURE, GUESS)} if isinstance(rows, dict) else {}

    def of(self, c: cs.Case) -> dict | None:
        got = self.rows.get(c.id)
        return got if got and got["no"] == number(c) else None

    def numbers(self) -> set[int]:
        """Sicher gelöschte. „So lassen“ heißt nur: nicht noch einmal fragen."""
        return {v["no"] for v in self.rows.values() if v["how"] in (SURE, KEPT) and v.get("sure", v["how"] == SURE)}

    def learn(self, found: list[tuple[Lost, bool | None]], known: list[cs.Case], there: set[int]) -> None:
        """found: (Verdacht, Ergebnis von check). Was wieder in der Liste steht oder nicht mehr zum Fall gehört, wird vergessen."""
        now = {c.id: number(c) for c in known}
        self.rows = {k: v for k, v in self.rows.items() if now.get(k) == v["no"] and v["no"] not in there}
        for x, got in found:
            old = self.rows.get(x.case.id, {})
            if got is False:
                self.rows.pop(x.case.id, None)
            else:
                sure = got is True or bool(old.get("sure"))
                self.rows[x.case.id] = {"no": x.no, "how": KEPT if old.get("how") == KEPT else SURE if sure else GUESS, "sure": sure}

    def open(self, known: list[cs.Case]) -> list[Lost]:
        """Worüber noch zu entscheiden ist."""
        return [Lost(c, v["no"], bool(v.get("sure"))) for c in known if (v := self.of(c)) and v["how"] != KEPT]

    def keep(self, case: str) -> None:
        if case in self.rows:
            self.rows[case]["how"] = KEPT


def look(store, rows: list[dict], known: list[cs.Case], ask=check) -> list[tuple[Lost, bool | None]]:
    """Im Hintergrund. Was schon sicher feststeht, wird nicht noch einmal gefragt."""
    out, asked = [], 0
    for x in suspects(rows, known, store.last):
        if (old := store.gone.of(x.case)) and old.get("sure"):
            out.append((x, True))
        elif asked < MOST:
            asked += 1
            out.append((x, ask(x.no)))
        else:
            out.append((x, None))
    return out


def learn(app, rows: list[dict], found) -> None:
    app.repo.gone.learn(found, app.known_cases, {r["number"] for r in rows})
    app.repo.save()


def gone(app, no: int) -> bool:
    return bool(no) and no in app.repo.gone.numbers()


def let_go(app, case: str) -> bool:
    """Der Fall ist wieder ein Entwurf. Steht er auch in Discord, gilt er dort weiter als gemeldet, und der Link bleibt. False = den Fall gibt es nicht mehr."""
    with caseflow.at(app, case) as place:
        if place.gone:
            return False
        page = app.report_page
        app._report, app._sent, app._belongs, app._due = "", False, "", {}
        if not cs.DISCORD_LINK.fullmatch(page._saved_link):
            page.var_link.set("")
            page._saved_link = ""
            page.status = "Entwurf"
            page.show_status()
        app.save_case()
        page.show_repo()
    app.repo.gone.rows.pop(case, None)
    app.repo.save()
    app.activity.note("Fall", "vom gelöschten Bericht gelöst")
    return True


def too(app, case: str, parent=None) -> bool:
    """Nach dem Lösen: Soll der Fall auch hier weg? Vorgabe Nein, und nie endgültig. Ergebnis: Liegt er im Papierkorb?"""
    c = next((c for c in app.known_cases if c.id == case), None)
    if not c or app.locked:
        return False
    text = (f"Der Fall ist gelöst. Soll er auch hier in den Papierkorb?\n\n{c.title[:70]}\n\n⚠ Er steht auch in Discord. Der Link dorthin geht dann verloren." if cs.DISCORD_LINK.fullmatch(c.link) else
            f"Der Fall ist gelöst. Soll er auch hier in den Papierkorb?\n\n{c.title[:70]}")
    if not messagebox.askyesno("Fall löschen", text, default="no", parent=parent or app):
        return False
    app.close_suggestion([c.file])
    return case in app.delete_cases([c])


class Page(ttk.Frame):
    """Immer nur ein Fall auf einmal, für alle zusammen gibt es mit Absicht nichts."""

    def __init__(self, parent, app, changed):
        super().__init__(parent, padding=(0, 8, 0, 0))
        self.app, self.changed, self.rows = app, changed, []
        bar = ttk.Frame(self)
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.btns = [tip(ttk.Button(bar, text=text, command=command, **more), hint) for text, command, hint, more in (
            ("Vom Bericht lösen …", self.release, "Der Fall ist danach wieder ein Entwurf. Steht er auch in Discord, gilt er dort weiter als gemeldet", {}),
            ("Neu melden …", self.again, "Löst den Fall vom alten Bericht und öffnet die Vorschau. Gemeldet wird erst dort", {}),
            ("So lassen", self.keep, "Nichts ändert sich, und das Werkzeug fragt dazu nicht noch einmal", {}),
            ("🗑 Fall in den Papierkorb …", self.drop, "Nach einer Rückfrage", {"style": "Stop.TButton"}))]
        for b in self.btns[:3]:
            b.pack(side="left", padx=(0, 6))
        self.btns[3].pack(side="right")
        self.lbl = app._wrapped(ttk.Label(self, style="Muted.TLabel"))
        self.lbl.pack(side="bottom", fill="x", pady=(6, 0))
        self.many = app._wrapped(ttk.Label(self, foreground=app.pal["warn"]))
        self.tree = app._tree(self, (("no", "Repo-Nr.", 75, False), ("title", "Titel", 380, True), ("status", "Status", 165, False), ("where", "Steht auch in", 130, False), ("sure", "Gelöscht?", 160, False)), name="repo-gone")
        self.tree.log_ids = True
        self.tree.configure(selectmode="browse")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())

    def fill(self) -> int:
        self.rows = self.app.repo.gone.open(self.app.known_cases)
        before = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        for x in self.rows:
            self.tree.insert("", "end", iid=x.case.id, values=(f"#{x.no}", x.case.title, tr(x.case.status), tr("Discord") if cs.DISCORD_LINK.fullmatch(x.case.link) else "–", tr("ja") if x.sure else tr("nicht sicher")))
        if before and self.tree.exists(before[0]):
            self.tree.selection_set(before)
        if len(self.rows) > MANY:
            self.many.configure(text=f"⚠ Auf einmal fehlen {len(self.rows)} Berichte. Vielleicht stimmt gerade etwas mit dem Repo nicht. Bitte sieh erst dort nach, bevor du hier etwas änderst.")
            self.many.pack(fill="x", pady=(0, 6), before=self.tree.master)
        else:
            self.many.pack_forget()
        self.look()
        return len(self.rows)

    def one(self) -> Lost | None:
        sel = self.tree.selection()
        return next((x for x in self.rows if sel and x.case.id == sel[0]), None)

    def look(self, busy: bool = False):
        x = self.one()
        for b in self.btns:
            b.configure(state="normal" if x and not busy and not self.app.locked else "disabled")
        self.lbl.configure(text="Diese Berichte stehen nicht mehr im Berichte-Repo. Dorthin geht nichts mehr hinaus. Ohne Klick ändert sich nichts." if not x else
                           f"GitHub sagt: Nr. {x.no} wurde gelöscht." if x.sure else f"Nr. {x.no} fehlt in der Liste. GitHub hat es nicht bestätigt, vielleicht gibt es den Bericht noch.")

    def loosen(self) -> bool:
        x = self.one()
        if not x or self.app.locked:
            return False
        done = let_go(self.app, x.case.id)
        self.changed("Gelöst." if done else "Den Fall gibt es hier nicht mehr.")
        return done

    def release(self):
        x = self.one()
        if x and self.loosen() and too(self.app, x.case.id, self):
            self.changed("")

    def again(self):
        import tellrepo
        x = self.one()
        if x and self.loosen():
            self.app.open_case_file(x.case.file)
            self.app.lift()
            tellrepo.show(self.app)

    def keep(self):
        if x := self.one():
            self.app.repo.gone.keep(x.case.id)
            self.app.repo.save()
            self.changed("Bleibt so.")

    def drop(self):
        app, x = self.app, self.one()
        if x and not app.locked and messagebox.askyesno("Fall löschen", cs.delete_question([x.case], more=app.same_title), icon="warning", default="no", parent=self):
            app.close_suggestion([x.case.file])
            app.delete_cases([x.case])
            self.changed("")


def at_start(app, rows: list[dict], ask=check) -> None:
    """Zum stillen Nachsehen beim Start: Nur wenn etwas fehlt, geht es noch einmal ins Netz."""
    if not suspects(rows, app.known_cases, app.repo.last):
        learn(app, rows, [])
        return
    known = list(app.known_cases)

    def work():
        found = look(app.repo, rows, known, ask)
        app.q.put(("callback", lambda: (learn(app, rows, found), app.cases_page.fill())))
    threading.Thread(target=work, daemon=True).start()

"""
„Status ändern“ im Rechtsklick-Menü von „Meldungen“: ein Klick stellt den Fall um und schreibt den Status gleich ins Berichte-Repo, ohne weiteres Fenster.
Dort ist es derselbe öffentliche Kommentar „Status: …“ wie in statuspush.py, und es gelten dieselben Regeln: nur mit Anmeldung und Rechten, nie an den Bericht von jemand anderem.

  choices  welche Status zur Wahl stehen
  target   wohin er geht: (Nummer, Status dort), oder warum nicht (Satz)
  ask      was zu „Rückfrage“ und „Duplikat“ dazugehört: der Text der Frage, die Nummer des ersten Berichts
  fill     das Untermenü. Die letzte Zeile sagt vorher, ob es öffentlich wird
  change   umstellen und schicken. Klappt es dort nicht, steht das unten im Fenster, hier gilt der neue Status trotzdem
  there    für „Meldungen“: der Status aus dem Repo, wenn er sich nur dort geändert hat. So sehen ihn auch alle anderen
  adopt    nach dem stillen Nachsehen: übernehmen, wenn „Neuere Stände aus dem Repo von selbst übernehmen“ an ist
"""
from __future__ import annotations

import re
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

import cases as cs
import followup
import online
import places
import reposync
import seenmark
import signin
import statuspush
import vanished
import whose
from lang import tr
from tips import tip

LABEL = "🏷 Status ändern"
CALM = 30 * 60                                   # Sekunden, so lange zählt der eben geschickte Status mehr als die Seite: Sie wird erst nach ein paar Minuten neu gebaut
PUBLIC = "🌐 Geht sofort öffentlich ins Berichte-Repo"
SIGN = "🌐"


def _row(app, no: int) -> dict:
    return next((v for v in app.repo.links.values() if v["no"] == no), {}) if no else {}


def target(app, c: cs.Case) -> tuple[int, str]:
    """(Nummer, ""), oder (0, Grund). Nur mit dem, was hier schon bekannt ist."""
    no = 0 if c.kind else followup.issue(app, c.link, c.report)
    if not no:
        return 0, "Gilt nur bei dir, im Berichte-Repo steht dazu nichts"
    if vanished.gone(app, no):
        return 0, "Gilt nur bei dir, der Bericht ist im Berichte-Repo gelöscht"
    if whose.strange(app, c.id):
        return 0, "Gilt nur bei dir, der Bericht ist von jemand anderem"
    if _row(app, no).get("kind") == "suggestion":
        return 0, "Gilt nur bei dir, im Berichte-Repo ist es ein Vorschlag"
    return no, ""


def choices(app, sel: list[cs.Case]) -> list[str]:
    """Alle. Steht der Fall im Berichte-Repo, nur die, die es dort gibt: „Entwurf“ wäre ein gemeldeter Bericht nicht mehr."""
    return [s for s in cs.STATUS if s in reposync.SHOWN or not any(target(app, c)[0] for c in sel)]


def fill(app, m: tk.Menu, sel: list[cs.Case], after=lambda: None) -> None:
    now = {c.status for c in sel}
    m.now = tk.StringVar(m, cs.with_forum(next(iter(now))) if len(now) == 1 else "")      # am Menü, sonst räumt Python sie weg und der Punkt fehlt
    for s in choices(app, sel):
        m.add_radiobutton(label=cs.with_forum(s), value=cs.with_forum(s), variable=m.now, command=lambda s=s: (change(app, s, sel), after()))
    m.add_separator()
    why = {target(app, c)[1] for c in sel}
    m.add_command(label=tr(PUBLIC if "" in why else next(iter(why)) if len(why) == 1 else "Gilt nur bei dir"), state="disabled")


class Ask(tk.Toplevel):
    """Ein Feld und zwei Knöpfe. said ist danach der Text für den Kommentar, None = nicht geschickt."""

    def __init__(self, app, status: str, no: int, parent=None):
        super().__init__(parent or app)
        self.no, self.twin, self.said = no, status == cs.TWIN, None
        self.title(cs.with_forum(status))
        self.transient(parent or app)
        s = app.scale
        places.remember(app, self, "statusask", (int(560 * s), int(200 * s if self.twin else 300 * s)))
        self.minsize(int(420 * s), int(180 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text=f"Bericht Nr. {no} ist ein Duplikat. Welche Nummer hat der erste Bericht dazu?" if self.twin else
                               f"Was möchtest du zum Bericht Nr. {no} wissen? Die Frage steht danach öffentlich darunter, am besten auf Englisch.")).pack(fill="x", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        tip(ttk.Button(low, text="🌐 Öffentlich schreiben", style="Accent.TButton", command=self.go), PUBLIC).pack(side="right")
        ttk.Button(low, text="Abbrechen", style="Stop.TButton", command=self.destroy).pack(side="right", padx=8)
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        if self.twin:
            self.box = ttk.Entry(f, width=12)
            self.box.log_name = "Nummer des ersten Berichts"
            self.box.pack(anchor="w")
            self.box.bind("<Return>", lambda e: self.go())
        else:
            self.box = app._textbox(f, height=5)
            self.box.master.pack(fill="both", expand=True)
            self.box.bind("<Destroy>", lambda e, t=self.box: t in app.texts and app.texts.remove(t))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.box.focus_set()

    def go(self):
        got = self.box.get() if self.twin else self.box.get("1.0", "end")
        if said := twin(got, self.no) if self.twin else question(got):
            self.said = said
            self.destroy()
        else:
            self.lbl.configure(text="⚠ Bitte die Nummer eines anderen Berichts eintragen, zum Beispiel 12." if self.twin else "⚠ Bitte die Frage eintragen.")


def twin(text: str, no: int) -> str:
    m = re.fullmatch(r"\s*#?(\d{1,7})\s*", text)
    return f"Duplicate of #{int(m[1])}" if m and int(m[1]) not in (0, no) else ""


def question(text: str) -> str:
    """Eine Zeile „Status: …“ in der Frage darf dort nichts umstellen, darum tellrepo.calm."""
    import tellrepo
    return tellrepo.calm(cs.private(text.strip()))[:tellrepo.BODY]


def ask(app, status: str, no: int, parent=None) -> str | None:
    w = Ask(app, status, no, parent)
    w.grab_set()
    app.wait_window(w)
    return w.said


def send(account, no: int, status: str, always: bool = False, more: str = "") -> bool:
    """False: Dort steht er schon so. Entscheidend ist, was jetzt bei GitHub steht, nicht der Stand vom letzten Abgleich.
    always: Eben ging schon ein Status hinaus. Das Repo braucht etwas, bis er gilt, so lange steht dort noch der alte."""
    if not account.trusted():
        raise online.NotThere(f"Das geht nicht: Nur wer im Berichte-Repo Rechte hat, darf dort einen Status ändern. „{account.login}“ hat sie nicht. Spock kann sie geben.")
    names = [n[8:].lower() for n in seenmark.names(account.ask(f"{signin.API}/issues/{int(no)}")) if n.lower().startswith("status: ")]
    if not always and not more and len(names) == 1 and names[0] == reposync.SHOWN[status].lower():
        return False
    account.comment(no, f"Status: {reposync.SHOWN[status]}" + (f"\n\n{more}" if more else ""))
    return True


class Changed(online.NotThere):
    """Jemand war schneller. raw: der Status, der jetzt dort steht, notes: die Kommentare von jetzt"""

    def __init__(self, said: str, raw: str, notes: list[dict]):
        super().__init__(said)
        self.raw, self.notes = raw, notes


def still(account, no: int, raw: str) -> None:
    """Steht er noch so da wie in der Liste? Sonst Changed: Zwei Leute übernähmen denselben Bericht, ohne es zu merken."""
    now = [n[8:].lower() for n in seenmark.names(account.ask(f"{signin.API}/issues/{int(no)}")) if n.lower().startswith("status: ")]
    if len(now) != 1 or now[0] == raw:
        return
    team = ("OWNER", "MEMBER", "COLLABORATOR")
    notes = [{"by": (c.get("user") or {}).get("login", ""), "team": c.get("author_association") in team, "date": str(c.get("created_at") or "")[:10], "text": c.get("body") or ""} for c in account.comments(no)]
    raise Changed("", now[0], notes)


def rate(account, no: int, word: str) -> None:
    """Die Schwere setzen, mit denselben Regeln wie ein Status. word: wie in labels.json, „None“ nimmt sie weg."""
    if not account.trusted():
        raise online.NotThere(f"Das geht nicht: Nur wer im Berichte-Repo Rechte hat, darf dort die Schwere setzen. „{account.login}“ hat sie nicht. Spock kann sie geben.")
    account.comment(no, f"Severity: {word}")


def change(app, status: str, sel: list[cs.Case], account=None, undo: bool = True) -> None:
    if app.locked or not sel or status not in choices(app, sel):
        return
    account, more, first = account or signin.Account(), "", [no for c in sel if (no := target(app, c)[0])]
    if len(first) == 1 and account.login:                    # sonst fragt das Fenster mit allen Zeilen
        if status in statuspush.NEEDS:
            if not (more := ask(app, status, first[0])):
                return
        elif undo and status in cs.CLOSED and not messagebox.askyesno("Status ändern", f"Bericht Nr. {first[0]} auf „{cs.with_forum(status)}“ stellen? Damit ist er im Berichte-Repo für alle abgeschlossen.", parent=app):
            return
    before = [(c, c.status) for c in sel]
    app.cases_page.apply_status(status, sel)
    known = {c.id: c.status for c in app.known_cases}
    goes = [(c, no) for c in sel if known.get(c.id) == status and (no := target(app, c)[0])]
    if not goes:
        return
    if len(goes) > 1 or not account.login:                   # mehrere auf einmal, oder erst anmelden: dafür gibt es das Fenster mit allen Zeilen
        if items := [statuspush.Item(c.id, no, c.title, str(_row(app, no).get("status") or "gemeldet"), status) for c, no in goes]:
            statuspush.Window(app, app, items, account, done=app.cases_page.fill)
        return
    c, no = goes[0]
    was, theirs = next(s for x, s in before if x is c), str(_row(app, no).get("status") or "")
    again = calm(app, c.id)
    app.repo.decide(c.id, status, theirs, reposync.UNSURE)    # endet das Werkzeug jetzt, weiß es das beim nächsten Mal
    app.var_info.set(f"Schreibe den Status in den Bericht Nr. {no} …")

    def work():
        try:
            new = send(account, no, status, again, more)
        except online.NotThere as exc:
            app.q.put(("callback", lambda exc=exc: failed(app, c, no, status, exc)))
            return
        app.q.put(("callback", lambda: done(app, c, no, status, theirs, was if undo and new else "", account)))
    threading.Thread(target=work, daemon=True).start()


def failed(app, c: cs.Case, no: int, status: str, exc: Exception) -> None:
    unsure = isinstance(exc, signin.Unsure)
    if not unsure:
        app.repo.forget(c.id)
    app.activity.note("Berichte-Repo", f"#{no}: Status nicht geschickt")
    app.cases_page.fill()
    app.var_info.set(" ".join(tr(x) for x in (f"⚠ „{tr(status)}“ gilt nur bei dir. Ob es im Bericht Nr. {no} ankam, ist unklar, bitte dort nachsehen." if unsure else f"⚠ „{tr(status)}“ gilt nur bei dir, im Bericht Nr. {no} hat sich nichts geändert.", str(exc))))


def done(app, c: cs.Case, no: int, status: str, theirs: str, was: str, account) -> None:
    app.repo.decide(c.id, status, theirs, reposync.SENT)
    app.activity.note("Berichte-Repo", f"#{no}: Status geschickt")
    app.cases_page.fill()
    app.report_page.show_repo()
    text = f"Bericht Nr. {no} steht jetzt auch im Berichte-Repo auf „{tr(status)}“."
    app.var_info.set(text)
    if was in reposync.SHOWN and was not in statuspush.NEEDS and was != status:
        seenmark.bar(app, text, f"Stellt den Bericht hier und im Berichte-Repo wieder auf „{tr(was)}“. Auch das ist dort zu sehen.",
                     lambda: change(app, was, [x for x in app.known_cases if x.id == c.id], account, undo=False))


# ---------- Bei allen anderen ----------
def calm(app, case: str) -> bool:
    return 0 <= time.time() - app.repo.sent.get(case, 0) < CALM


def there(app, c: cs.Case) -> str:
    """Leer: gleich, schon entschieden, oder hier wurde auch etwas geändert. Dann gilt der eigene, und „Abgleichen“ fragt."""
    r = None if c.kind else app.repo.of(c)
    theirs, base = str((r or {}).get("status") or ""), app.repo.base.get(c.id) or {}
    if not r or r.get("kind") != "bug" or theirs not in reposync.SHOWN or theirs == c.status or base.get("mine") != c.status or base.get("theirs") == theirs or calm(app, c.id) or app.repo.told(c.id, c.status, theirs) is not None:
        return ""
    return theirs


def adopt(app) -> int:
    """Nur mit der Einstellung, und nur, wo sich allein das Repo geändert hat."""
    if app.cfg.get(reposync.AUTO) is not True or app.locked:
        return 0
    n = 0
    for c, theirs in [(c, t) for c in app.known_cases if (t := there(app, c))]:
        if c.id == app.case_id(create=False):                # offener Fall: sonst überschriebe das nächste Speichern den Status
            app.report_page.set_status(theirs)
        elif not cs.write_fields(c.file, status=theirs):
            continue
        app.repo.decide(c.id, theirs, theirs)
        n += 1
    if n:
        app.refresh_cases()
        app.activity.note("Fall", f"{n} Stände aus dem Repo übernommen")
    return n

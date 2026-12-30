"""
Wem gehört der Bericht, auf den ein Fall zeigt? Ein Link zum falschen Beitrag führt sonst still zu einem fremden Bericht, und der eigene Status landet dort.

  Im Fall steht dazu „belongs“: OWN = der eigene Bericht, OTHER = ein fremder, zu dem dieser Fall gehört. Leer = nie gefragt, dann entscheiden Titel, Melder und
  gemeinsame Event-IDs und Schlüssel.

  alike    derselbe Titel? Groß und klein, Satzzeichen und „[Bug]“ zählen nicht
  strange  der fremde Bericht zu einem Fall. Dorthin geht nie ein Status
  settle   was der Mensch dazu gesagt hat, in den offenen Fall
  Row      die Zeile mit der Frage, im Bugreport und im Anfänger-Modus
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import messagebox, ttk

import cases as cs
from lang import tr

OWN, OTHER = "own", "other"
NICK = "discord_name"                             # Einstellung: unter diesem Namen hat der Tester in Discord gemeldet
SAME, WRONG, NEW = "same", "wrong", "new"        # Antworten beim Melden: gehört dazu, falscher Link, trotzdem ein eigener Bericht


def clean(v) -> str:
    return v if v in (OWN, OTHER) else ""


def _flat(title: str) -> str:
    return re.sub(r"[\W_]+", "", re.sub(r"^\s*(\[[^\]]*\]\s*)+", "", str(title or "")).lower())


def alike(a: str, *others: str) -> bool:
    return bool(_flat(a)) and _flat(a) in {_flat(x) for x in others}


def from_discord(row: dict, nick) -> bool:
    """Hat der Tester diesen Bericht unter seinem Namen in Discord geschrieben? Nur bei übernommenen Berichten: Sonst könnte jemand mit demselben Namen bei GitHub gemeint sein."""
    flat = lambda x: " ".join(str(x or "").split()).lower()
    return row.get("bot") is True and bool(flat(nick)) and flat(row.get("who")) == flat(nick)


def said(no: int, title: str, who: str) -> str:
    """Welcher Bericht unter diesem Link steht. Ohne Titel oder Namen fällt der Teil weg."""
    title = " ".join(title.split())[:80] or "–"
    return tr(f"Unter diesem Link steht schon Nr. {no}: „{title}“ von {who}.") if who else tr(f"Unter diesem Link steht schon Nr. {no}: „{title}“.")


def _about(app, case: str) -> dict | None:
    if case == app.case_id(create=False):
        page = app.report_page
        return {"titles": (app._case_title(), page.vars["title"].get(), page.vars["title_en"].get()), "link": page._saved_link, "report": app._report, "sent": app._sent, "belongs": app._belongs,
                "names": set(cs.case_names({"desc": "\n".join((app.txt_desc.get("1.0", "end"), page.vars["title"].get(), page.vars["title_en"].get(), page.vars["recent_event"].get()))}))}
    c = next((c for c in app.known_cases if c.id == case), None)
    return c and {"titles": (c.title, c.forum), "link": c.link, "report": c.report, "sent": c.sent, "belongs": c.belongs, "names": c.words}


def strange(app, case: str) -> dict | None:
    """Zeile aus dem Berichte-Repo ({no, title, who, …}), wenn der Bericht nicht sicher der eigene ist. None: eigener, geholter, keiner oder unbekannt."""
    x = _about(app, case)
    if not x or x["belongs"] == OWN or x["report"] and not x["sent"] and not x["belongs"]:       # ein geholter Bericht ist mit Absicht hier
        return None
    import followup
    no = followup.issue(app, x["link"], x["report"])
    if not no:
        return None
    row = next((v for v in app.repo.links.values() if v["no"] == no), None)
    if x["belongs"] == OTHER:
        return row or {"no": no, "title": "", "who": ""}
    if not row or from_discord(row, app.cfg.get(NICK)) or row.get("who") and str(row["who"]).lower() == app.repo.me.lower() or alike(row.get("title", ""), *x["titles"]) or set(row.get("names") or ()) & x["names"]:
        return None
    return row


def settle(app, answer: str):
    """Für den offenen Fall. WRONG löst ihn ganz vom Bericht, dann ist er wieder ein Entwurf."""
    page = app.report_page
    if answer in (OWN, OTHER):
        import followup
        import pullcase
        no = followup.issue(app, page._saved_link, app._report)
        app._belongs = answer
        if no:
            app._report, app._sent = f"{pullcase.REPO}/issues/{no}", answer == OWN
    else:
        app._report, app._sent, app._belongs, app._due = "", False, "", {}
        page.var_link.set("")
        page._saved_link = ""
        page.status = "Entwurf"
        page.show_status()
    app.activity.note("Fall", f"Zugehörigkeit zum Bericht im Repo: {answer}")
    app.save_case()
    page.show_repo()


def undo(app, parent=None) -> bool:
    import followup
    import vanished
    if vanished.gone(app, followup.issue(app, app.report_page._saved_link, app._report)):      # hier bleibt ein Link nach Discord stehen
        return messagebox.askyesno("Vom Bericht lösen", "Den Fall vom gelöschten Bericht lösen? Steht er auch in Discord, gilt er dort weiter als gemeldet. Sonst ist er wieder ein Entwurf.", default="no", parent=parent or app) and vanished.let_go(app, app.case_id())
    if not messagebox.askyesno("Vom Bericht lösen", "Den Fall von diesem Bericht lösen? Der Link wird aus dem Fall genommen, und er ist wieder ein Entwurf.\n\nIm Berichte-Repo und in Discord ändert sich nichts.", default="no", parent=parent or app):
        return False
    settle(app, WRONG)
    return True


class Row(ttk.Frame):
    """Kommt nur, wenn der offene Fall auf einen fremden Bericht zeigt."""

    def __init__(self, parent, app, after, wrap: int = 0, corrected=lambda: None):
        """after: Zeile, unter der sie steht. Sie muss immer da sein, auch ohne Discord und in jeder Stufe. corrected: danach, wenn der Link falsch war"""
        super().__init__(parent)
        self.app, self.place, self.corrected, self.shown = app, after, corrected, None
        self.lbl = ttk.Label(self, justify="left", foreground=app.pal["warn"])
        self.lbl.configure(wraplength=wrap) if wrap else app._wrapped(self.lbl)
        self.lbl.pack(fill="x")
        ways = ttk.Frame(self)
        ways.pack(fill="x", pady=(2, 4))
        self.btns = {}
        for answer, text in ((OTHER, "Gehört dazu"), (WRONG, "Falscher Link"), (OWN, "Das ist mein eigener Bericht")):
            b = self.btns[answer] = ttk.Button(ways, text=text, style="Small.TButton", command=lambda a=answer: self.answer(a))
            b.pack(side="left", padx=(0, 6))

    def look(self):
        app = self.app
        got = strange(app, app.case_id(create=False)) if app.case_id(create=False) else None
        now = got and (got["no"], app._belongs, tr("Falscher Link"))
        if now == self.shown:
            return
        self.shown = now
        if not got:
            self.pack_forget()
            return
        mine = app._belongs == OTHER
        self.lbl.configure(foreground=app.pal["warn"], text=tr(f"Dein Fall gehört zu Nr. {got['no']}, dem Bericht von jemand anderem. Dein Status geht nicht dorthin.") if mine else
                           f"⚠ {said(got['no'], got.get('title', ''), got.get('who', ''))} {tr('Ist das derselbe Fehler? Bis du antwortest, geht kein Status dorthin.')}")
        self.btns[OTHER].configure(state="disabled" if mine else "normal")
        self.pack(fill="x", pady=(4, 0), after=self.place)

    def answer(self, a: str):
        settle(self.app, a)
        self.look()
        if a == WRONG:
            self.corrected()

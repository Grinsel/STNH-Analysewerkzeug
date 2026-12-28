"""
Fehler, Vorschlag oder Frage? Ein Hinweis vor dem Melden, wenn der Text danach klingt, dass etwas nur nicht eingebaut ist.

  sounds   klingt der Text danach?
  question „Question: “ vor den englischen Titel, nie doppelt
  Row      Hinweis mit drei Knöpfen, im Bugreport und in der Vorschau fürs Berichte-Repo. Er sperrt nichts. Nach einem Klick kommt er in diesem Fall nicht wieder (Feld „nature“)
"""
from __future__ import annotations

import re
from tkinter import ttk

import cases as cs

HINT = "Ist das ein Fehler, oder fehlt es nur? Dann passt ein Vorschlag oder eine Frage besser."
BUG, IDEA, ASK = "Fehler, so melden", "💡 Als Vorschlag", "Als Frage"
RULE = "Nur nicht eingebaut ist kein Fehler: Fehlt etwas bloß, ohne dass die Mod es irgendwo verspricht oder benutzt, ist es ein Vorschlag oder eine Frage."      # für die KI in MIDAS
MARK = "Question: "
SOUNDS = re.compile(r"\b(?:nicht|nie) (?:eingebaut|umgesetzt|implementiert)\b|\bfehl(?:t|en) noch\b|\bzu wenige?\b|\bnot (?:yet )?(?:been )?(?:implemented|added)\b|\btoo (?:few|little)\b|\bmissing feature\b|\bwäre (?:schön|gut|besser)\b|\bwould be (?:nice|better)\b", re.I)


def sounds(*texts: str) -> bool:
    return any(SOUNDS.search(" ".join(t.split())) for t in texts)


def question(title: str) -> str:
    title = " ".join(title.split())
    return title if title.lower().startswith("question") else MARK + title


def wanted(app) -> bool:
    """Ein falscher Text oder ein Absturz ist immer ein Fehler, auch wenn darin steht, dass etwas fehlt."""
    r = app.report_page
    if app._nature or r.kind in ("text", "crash") or r._text_issue():
        return False
    return sounds(r.vars["title"].get(), r.vars["title_en"].get(), app.txt_desc.get("1.0", "end"), *(r.txt[k].get("1.0", "end") for k in ("summary", "problem", "cause")))


def choose(app, what: str) -> None:
    r, app._nature = app.report_page, True
    if what == ASK:
        r.vars["title_en"].set(question(r.vars["title_en"].get().strip() or r.vars["title"].get().strip()))
    if what == IDEA and r.status not in cs.UNSENT:           # ein Entwurf ist noch nirgends gemeldet: Er kommt nach dem Vorschlag auf Wunsch ins Archiv
        r.set_status("so gewollt")
    r.preview()
    app.save_case()
    if what == IDEA:
        import digest
        digest.to_suggestion(app)


class Row(ttk.Frame):
    def __init__(self, parent, app, chosen):
        """chosen(Wahl) kommt nach dem Eintragen"""
        super().__init__(parent)
        app._wrapped(ttk.Label(self, text=HINT, foreground=app.pal["warn"])).pack(fill="x")
        row = ttk.Frame(self)
        row.pack(fill="x", pady=(2, 0))
        self.btns = {}
        for what in (BUG, IDEA, ASK):
            self.btns[what] = b = ttk.Button(row, text=what, style="Small.TButton", command=lambda what=what: (choose(app, what), chosen(what)))
            b.pack(side="left", padx=(0, 6))

    def show(self, on: bool, **where) -> None:
        """where: wohin damit, wie bei pack"""
        if on and not self.winfo_manager():
            self.pack(fill="x", pady=(6, 0), **where)
        elif not on:
            self.pack_forget()

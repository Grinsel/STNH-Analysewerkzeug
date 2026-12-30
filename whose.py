"""
Wem gehört der Bericht, auf den ein Fall zeigt? Ein Link zum falschen Beitrag führt sonst still zu einem fremden Bericht, und der eigene Status landet dort.

  Im Fall steht dazu „belongs“: OWN = der eigene Bericht, OTHER = ein fremder, zu dem dieser Fall gehört. Leer = nie gefragt, dann entscheiden Titel, Melder und
  gemeinsame Event-IDs und Schlüssel.

  alike    derselbe Titel? Groß und klein, Satzzeichen und „[Bug]“ zählen nicht
  strange  der fremde Bericht zu einem Fall. Dorthin geht nie ein Status
  settle   was der Mensch dazu gesagt hat, in den offenen Fall
  names    unter diesen Namen stehen eigene Berichte dort, learn merkt sich einen dazu
  Row      die Zeile mit der Frage, im Bugreport und im Anfänger-Modus
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import messagebox, ttk

import cases as cs
from lang import tr

OWN, OTHER = "own", "other"
NICK = "discord_name"                             # früher: ein einziger Name. Er zählt weiter mit
NAMES = "report_names"                            # Einstellung: unter diesen Namen stehen eigene Berichte im Repo, die aus Discord übernommen sind
SAME, WRONG, NEW = "same", "wrong", "new"        # Antworten beim Melden: gehört dazu, falscher Link, trotzdem ein eigener Bericht


def clean(v) -> str:
    return v if v in (OWN, OTHER) else ""


def _flat(title: str) -> str:
    return re.sub(r"[\W_]+", "", re.sub(r"^\s*(\[[^\]]*\]\s*)+", "", str(title or "")).lower())


def alike(a: str, *others: str) -> bool:
    return bool(_flat(a)) and _flat(a) in {_flat(x) for x in others}


def _name(x) -> str:
    return " ".join(x.split())[:60] if isinstance(x, str) else ""


def names(cfg: dict) -> list[str]:
    got = cfg.get(NAMES)
    return list({_name(x).lower(): _name(x) for x in (cfg.get(NICK), *(got if isinstance(got, list) else ())) if _name(x)}.values())


def keep_names(app, all_: list[str]) -> None:
    app.cfg.pop(NICK, None)
    app.set_option(NAMES, names({NAMES: all_}))


def learn(app, who: str) -> None:
    if _name(who) and _name(who).lower() not in {x.lower() for x in names(app.cfg)}:
        keep_names(app, [*names(app.cfg), who])


def offered(app) -> list[str]:
    """Namen, die in übernommenen Berichten vorkommen und noch nicht eingetragen sind."""
    have = {x.lower() for x in names(app.cfg)}
    return sorted({_name(v.get("who")) for v in app.repo.links.values() if v.get("bot") is True and _name(v.get("who")) and _name(v.get("who")).lower() not in have}, key=str.lower)


def from_discord(row: dict, mine: list[str]) -> bool:
    """Steht einer der eigenen Namen an diesem Bericht? Nur bei übernommenen Berichten: Sonst könnte jemand mit demselben Namen bei GitHub gemeint sein."""
    return row.get("bot") is True and _name(row.get("who")).lower() in {x.lower() for x in mine}


def said(no: int, title: str, who: str) -> str:
    """Die Frage zu diesem Bericht. Ohne Titel oder Namen fällt der Teil weg."""
    title = " ".join(title.split())[:80]
    if who:
        return tr(f"Den Bericht Nr. {no} („{title}“) hat {who} geschrieben. Bist du das?") if title else tr(f"Den Bericht Nr. {no} hat {who} geschrieben. Bist du das?")
    return tr(f"Unter diesem Link steht schon Nr. {no}: „{title or '–'}“. Ist das dein Bericht?")


YES, SAME_FAULT, WRONG_LINK = "Ja, das bin ich", "Nein, aber es ist derselbe Fehler", "Nein, der Link ist falsch"


def after_yes(row: dict) -> str:
    """Was „Ja“ bewirkt. Merken lässt sich nur ein Name aus Discord, der Name bei GitHub kommt mit der Anmeldung."""
    who = _name(row.get("who"))
    return tr(f"Merkt sich „{who}“ und fragt bei Berichten mit diesem Namen nie wieder.") if who and row.get("bot") is True else tr("Gilt nur für diesen Bericht.")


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
    if not row or from_discord(row, names(app.cfg)) or row.get("who") and str(row["who"]).lower() == app.repo.me.lower() or alike(row.get("title", ""), *x["titles"]) or set(row.get("names") or ()) & x["names"]:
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
        row = next((v for v in app.repo.links.values() if v["no"] == no), {})
        if answer == OWN and row.get("bot") is True:
            learn(app, row.get("who", ""))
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


def _let_go(app, parent) -> bool:
    import vanished
    case = app.case_id()
    if not vanished.let_go(app, case):
        return False
    vanished.too(app, case, parent)
    return True


def undo(app, parent=None) -> bool:
    import followup
    import vanished
    if vanished.gone(app, followup.issue(app, app.report_page._saved_link, app._report)):      # hier bleibt ein Link nach Discord stehen
        return messagebox.askyesno("Vom Bericht lösen", "Den Fall vom gelöschten Bericht lösen? Steht er auch in Discord, gilt er dort weiter als gemeldet. Sonst ist er wieder ein Entwurf.", default="no", parent=parent or app) and _let_go(app, parent)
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
        self.btns, self.then = {}, {}
        for answer, text, then in ((OWN, YES, ""), (OTHER, SAME_FAULT, "Der Fall bleibt damit verbunden, dein Status geht nicht dorthin."), (WRONG, WRONG_LINK, "Löst den Fall vom Bericht. Er ist danach wieder ein Entwurf.")):
            way = ttk.Frame(self)
            way.pack(fill="x", pady=(2, 0))
            b = self.btns[answer] = ttk.Button(way, text=text, style="Small.TButton", command=lambda a=answer: self.answer(a))
            b.pack(side="left", padx=(0, 8))
            self.then[answer] = app._wrapped(ttk.Label(way, text=then, style="Muted.TLabel"))
            self.then[answer].pack(side="left", fill="x", expand=True)

    def look(self):
        app = self.app
        got = strange(app, app.case_id(create=False)) if app.case_id(create=False) else None
        now = got and (got["no"], app._belongs, tr(YES))
        if now == self.shown:
            return
        self.shown = now
        if not got:
            self.pack_forget()
            return
        mine = app._belongs == OTHER
        self.lbl.configure(foreground=app.pal["warn"], text=tr(f"Dein Fall gehört zu Nr. {got['no']}, dem Bericht von jemand anderem. Dein Status geht nicht dorthin.") if mine else
                           f"⚠ {said(got['no'], got.get('title', ''), got.get('who', ''))} {tr('Bis du antwortest, geht kein Status dorthin.')}")
        self.then[OWN].configure(text=after_yes(got))
        self.btns[OTHER].configure(state="disabled" if mine else "normal")
        self.pack(fill="x", pady=(4, 8), after=self.place)

    def answer(self, a: str):
        settle(self.app, a)
        self.look()
        if a == WRONG:
            self.corrected()

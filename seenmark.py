"""
„Angesehen“ im Berichte-Repo: Öffnet ein Entwickler einen Bericht, der dort noch auf „Open“ steht, bekommt er das Label „status: seen“. Das ist die einzige Stelle, an der das
Werkzeug ohne Rückfrage je Mal etwas Öffentliches schreibt. Darum fragt es beim ersten Mal, und danach gibt es einen Schalter und jedes Mal „Rückgängig“.

  opened   ein Bericht wurde wirklich geöffnet, nicht nur geladen, durchgeblättert oder mit vielen geholt
  fits     kommt er überhaupt infrage? Nur mit dem, was hier schon bekannt ist
  mark     bei GitHub nachsehen und das Label setzen. Ohne Internet oder ohne Rechte geschieht still nichts, und es wird nichts nachgeholt
  back     zurücknehmen: wieder „status: open“

Den alten Status räumt das Berichte-Repo selbst weg (tools/triage.py dort).
"""
from __future__ import annotations

import threading
from tkinter import messagebox, ttk

import online
import pullcase
import role
import signin
from lang import tr
from tips import tip

KEY = "mark_seen"                                # Einstellung: fehlt = noch nicht gefragt
OPEN, SEEN = "status: open", "status: seen"
SIGN = "👀"
STAY = 15000                                     # Millisekunden, so lange steht „Rückgängig“ da
ASK = ("Sollen andere sehen, dass du einen Bericht geöffnet hast?\n\nBei „Ja“ steht er im Berichte-Repo auf „Angesehen“, sobald du ihn öffnest, für alle zu sehen und mit deinem Namen bei GitHub. Das gilt nur für Berichte, die noch auf „Offen“ stehen und nicht "
       "von dir sind.\n\nDas Werkzeug fragt nur dieses eine Mal. Ändern geht unter ⚙ Einstellungen, „Meldungen“.")


def row(app, no: int) -> dict:
    return next((v for v in app.repo.links.values() if v["no"] == no), {}) if no else {}


def fits(app, no: int) -> bool:
    r = row(app, no)
    return role.of(app.cfg) == role.DEV and app.cfg.get(KEY) is not False and r.get("kind") == "bug" and r.get("raw") == "open" and (not app.repo.me or str(r.get("who") or "").lower() != app.repo.me.lower())


def opened(app, no: int, account=None) -> None:
    if not fits(app, no):
        return
    account = account or signin.Account()
    if not account.login:                                    # zum Anmelden drängt es nicht
        return
    if app.cfg.get(KEY) is None:
        app.set_option(KEY, bool(messagebox.askyesno("Angesehene Berichte", ASK, parent=app)))
        if not app.cfg[KEY]:
            return

    def work():
        try:
            done = mark(account, no)
        except online.NotThere:
            return
        if done:
            app.q.put(("callback", lambda: said(app, account, no)))
    threading.Thread(target=work, daemon=True).start()


def names(issue: dict) -> list[str]:
    return [x["name"] for x in issue.get("labels") or [] if isinstance(x, dict) and isinstance(x.get("name"), str)]


def mark(account, no: int) -> bool:
    """Entscheidend ist, was jetzt bei GitHub steht, nicht der Stand vom letzten Abgleich."""
    if not account.trusted():
        return False
    issue = account.ask(f"{signin.API}/issues/{int(no)}")
    there = [n for n in names(issue) if n.startswith("status: ")]
    who = issue.get("user") if isinstance(issue.get("user"), dict) else {}
    if issue.get("state") != "open" or there != [OPEN] or str(who.get("login") or "").lower() == account.login.lower():
        return False
    account.ask(f"{signin.API}/issues/{int(no)}/labels", {"labels": [SEEN]})
    return True


def back(account, no: int) -> bool:
    """Nur, solange es noch bei „Angesehen“ ist: Einen Status, den inzwischen jemand gesetzt hat, ändert es nie."""
    if [n for n in names(account.ask(f"{signin.API}/issues/{int(no)}")) if n.startswith("status: ")] not in ([SEEN], [OPEN, SEEN], [SEEN, OPEN]):
        return False
    account.ask(f"{signin.API}/issues/{int(no)}/labels", {"labels": [OPEN]})
    return True


def said(app, account, no: int) -> None:
    """Hier gleich zeigen, und eine Weile „Rückgängig“ anbieten."""
    show(app, no, "seen")
    app.activity.note("Berichte-Repo", f"#{no} als angesehen markiert")

    def undo():
        def work():
            try:
                ok = back(account, no)
            except online.NotThere as exc:
                app.q.put(("info", str(exc)))
                return
            app.q.put(("callback", lambda: (ok and show(app, no, "open"), app.var_info.set(f"Bericht #{no} steht wieder auf „Offen“." if ok else f"Bericht #{no} hat inzwischen einen anderen Status, der bleibt."))))
        threading.Thread(target=work, daemon=True).start()
    bar(app, f"{SIGN} {tr(f'Bericht #{no} als angesehen markiert.')}", "Stellt den Bericht im Berichte-Repo wieder auf „Offen“.", undo)


def bar(app, text: str, hint: str, undo) -> None:
    """Oben im Fenster eine Weile ein Satz mit „Rückgängig“. Es gibt immer nur eine solche Zeile."""
    if getattr(app, "note_seen", None):
        app.note_seen.destroy()
    f = app.note_seen = ttk.Frame(app, padding=(10, 4))

    def away():
        if f.winfo_exists():
            f.destroy()
        if app.note_seen is f:
            app.note_seen = None
    tip(ttk.Button(f, text="↩ Rückgängig", style="Small.TButton", command=lambda: (away(), undo())), hint).pack(side="right", padx=(10, 0))
    ttk.Label(f, text=text).pack(side="left")
    there = app.pack_slaves()
    f.pack(side="top", fill="x", **({"before": there[0]} if there else {}))
    app.after(STAY, away)


def show(app, no: int, raw: str) -> None:
    for v in app.repo.links.values():
        if v["no"] == no:
            v["raw"], v["status"] = raw, pullcase.STATUS.get(raw, "gemeldet")
    app.repo.save()
    app.cases_page.fill()

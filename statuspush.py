"""
Den eigenen Status ins Berichte-Repo geben, für einen oder mehrere Fälle. Je Zeile ein öffentlicher Kommentar „Status: …“, auf den das Repo hört.
Auf demselben Weg wird dort aus einem Fehler ein Vorschlag: „Kind: Suggestion“ (tools/triage.py im Berichte-Repo).

  Item     eine Zeile: Fall, Nummer, Stand im Repo, eigener Stand
  pending  steht zu diesem Fall im Repo ein anderer Status? Für den Knopf im Bugreport
  idea     dasselbe für „Das ist ein Vorschlag“
  rights   darf dieser Mensch dort etwas ändern? Einmal je Anmeldung gefragt, still und nur lesend
  Window   die eine Rückfrage mit allen Zeilen, danach der Reihe nach mit Pause. Vor jedem Kommentar steht im Merkzettel (reposync.Store), dass er unterwegs ist,
           und danach, dass er da ist. Ein Abbruch schickt darum nichts doppelt
"""
from __future__ import annotations

import threading
import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk

import cases as cs
import places
import reposync
import signin
import signwin
import vanished
import whose
from lang import tr

NEEDS = (cs.ASKS, cs.TWIN)                        # ohne den Text der Frage oder die Nummer des ersten Berichts hilft der Status niemandem
PAUSE = 3000                                     # Millisekunden zwischen zwei Kommentaren, wie beim Melden mehrerer Fälle
BUTTON = "🌐 Status auch ins Repo geben …"
KIND, BUG, SUGGESTION = reposync.KIND, reposync.BUG, reposync.SUGGESTION


@dataclass
class Item:
    case: str
    no: int
    title: str
    theirs: str
    mine: str
    state: str = ""                              # was daraus wurde
    ok: bool = False
    text: str = ""                               # der Kommentar, leer = der Status
    more: str = ""                               # was unter dem Status steht, siehe NEEDS

    @property
    def said(self) -> str:
        return self.text or f"Status: {reposync.SHOWN[self.mine]}" + (f"\n\n{self.more}" if self.more else "")

    @property
    def key(self) -> str:
        """Unter dieser Kennung steht im Merkzettel, ob er schon draußen ist."""
        return f"{self.case} {self.text}" if self.text else self.case


def join(*parts: str) -> str:
    return " ".join(tr(p) for p in parts if p)


def pending(app, case: str, status: str, no: int) -> Item | None:
    """None: gleich, schon abgeschickt, oder das Repo kennt diesen Status nicht. Gilt für den Stand vom letzten Abgleich."""
    if vanished.gone(app, no) or whose.strange(app, case):   # der Bericht von jemand anderem: Der eigene Status gehört dort nicht hin
        return None
    got = _row(app, no)
    theirs = str(got.get("status") or "")
    if not theirs or got.get("kind") == "suggestion" or app.repo.told(case + " " + KIND, SUGGESTION, BUG) or theirs == status or status not in reposync.SHOWN or app.repo.told(case, status, theirs) == reposync.SENT:
        return None
    return Item(case, no, "", theirs, status)


def _row(app, no: int) -> dict:
    return next((v for v in app.repo.links.values() if v["no"] == no), {}) if no else {}


def idea(app, case: str, title: str, no: int) -> Item | None:
    """None: Dort gibt es keinen Bericht, er ist schon ein Vorschlag, oder der Kommentar ging schon hinaus."""
    if not no or vanished.gone(app, no) or whose.strange(app, case) or _row(app, no).get("kind") == "suggestion" or app.repo.told(case + " " + KIND, SUGGESTION, BUG) == reposync.SENT:
        return None
    return Item(case, no, title, BUG, SUGGESTION, text=KIND)


def rights(app, account: signin.Account, then) -> None:
    """then(True oder False). Ohne Anmeldung geht nichts ins Netz."""
    who, known = account.login, app.repo.rights
    if not who or who in known:
        then(known.get(who, False))
        return

    def work():
        try:
            known[who] = account.trusted() is True
        except signin.NotThere:                              # beim nächsten Mal noch einmal
            return
        app.q.put(("callback", lambda: then(known[who])))
    threading.Thread(target=work, daemon=True).start()


class Window(signwin.Signing, tk.Toplevel):
    LESS = True

    def __init__(self, app, parent, items: list[Item], account: signin.Account | None = None, done=lambda: None):
        """done: danach, auch wenn nur ein Teil hinausging"""
        super().__init__(parent)
        self.app, self.items, self.account, self.done = app, items, account or signin.Account(), done
        self.may: bool | None = None                         # darf er dort einen Status setzen? None = noch nicht gefragt
        self.running = self.halt = False
        self.skip: list[Item] = []                           # vielleicht schon abgeschickt, darum ausgelassen
        for x in items:
            if how := app.repo.told(x.key, x.mine, x.theirs):
                x.state = "schon abgeschickt" if how == reposync.SENT else "vielleicht schon abgeschickt"
        self.title("Als Vorschlag kennzeichnen" if items[0].text else "Status ins Repo geben")
        s = app.scale
        places.remember(app, self, "statuspush", (int(860 * s), int(440 * s)))
        self.minsize(int(620 * s), int(340 * s))
        self.transient(parent)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Unter den Bericht kommt dieser Kommentar, öffentlich und unter deinem GitHub-Namen: „Kind: Suggestion“. Das Repo macht daraus einen Vorschlag. Der Bericht bleibt mit Nummer und Verlauf bestehen." if items[0].text else "Je Zeile kommt unter den Bericht ein Kommentar „Status: …“, öffentlich und unter deinem GitHub-Namen. Das Repo stellt den Status danach selbst um.")).pack(fill="x", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, style="Accent.TButton", command=self.start)
        self.btn.pack(side="right", anchor="n")
        self.btn_halt = ttk.Button(low, text="Anhalten", style="Stop.TButton", command=self.stop_it, state="disabled")
        self.btn_halt.pack(side="right", padx=8, anchor="n")
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right", anchor="n")
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.sign_line(f)
        self.line.pack(side="bottom", fill="x", pady=(8, 0))
        self.sign_code(f)
        self.tree = app._tree(f, (("no", "Repo-Nr.", 75, False), ("title", "Titel", 300, True), ("theirs", "Im Repo", 160, False), ("mine", "Danach", 160, False), ("state", "Ergebnis", 170, True)), sort=False, name="statuspush")
        self.tree.log_ids = True                             # Titel gehören nicht ins Protokoll
        self.tree.configure(height=min(12, max(4, len(items))), selectmode="none")
        for i, x in enumerate(items):
            self.tree.insert("", "end", iid=str(i), values=self.values(x))
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        self.look()
        self.ask_may()

    @staticmethod
    def values(x: Item) -> tuple:
        return f"#{x.no}", x.title, tr(x.theirs), tr(x.mine), tr(x.state)

    def look(self):
        super().look()
        n = sum(not x.ok for x in self.items)
        self.btn.configure(text="🌐 1 Kommentar öffentlich schreiben" if n == 1 else f"🌐 {n} Kommentare öffentlich schreiben", state="normal" if n and self.may and self.account.login and not self.busy and not self.running else "disabled")
        self.btn_halt.configure(state="normal" if self.running and not self.halt else "disabled")
        if self.running:
            self.btn_sign.configure(state="disabled")

    # ---------- Rechte ----------
    def ask_may(self):
        if not self.account.login:
            self.lbl.configure(text="Dafür brauchst du eine Anmeldung bei GitHub.")
            return

        def done(got, exc):
            self.may = got is True
            if not exc:
                self.app.repo.rights[self.account.login] = self.may
            self.lbl.configure(text=join("Das Werkzeug konnte nicht nachsehen, ob du dort Rechte hast.", str(exc)) if exc else "" if self.may else
                               f"Das geht nicht: Nur wer im Berichte-Repo Rechte hat, darf dort einen Status ändern. „{self.account.login}“ hat sie nicht. Spock kann sie geben.")
        self._work(self.account.trusted, done)

    def sign(self):
        super().sign()
        if not self.account.login:                           # eben abgemeldet
            self.may = None
            self.look()

    def _signed(self, me, exc):
        super()._signed(me, exc)
        if not exc:
            self.after_idle(self.ask_may)

    # ---------- Der Reihe nach ----------
    def start(self):
        if self.running or self.busy or not self.may:
            return
        again = [x for x in self.items if x.state and not x.ok]
        self.skip = []
        if again:
            got = messagebox.askyesnocancel("Status ins Repo geben", f"Diese sind vielleicht schon abgeschickt: {', '.join(f'#{x.no}' for x in again)}\n\nBitte zuerst im Bericht nachsehen. Trotzdem noch einmal schreiben?\n\nNein lässt sie aus.", icon="warning", default="cancel", parent=self)
            if got is None:
                return
            self.skip = [] if got else again
        import statusnow
        for x in self.open():
            if not x.text and x.mine in NEEDS and not x.more:
                x.more = statusnow.ask(self.app, x.mine, x.no, self) or ""
                if not x.more:                               # abgebrochen: Es ging noch nichts hinaus
                    return
        self.running, self.halt = True, False
        self.next()

    def stop_it(self):
        self.halt = True
        self.lbl.configure(text="Hält nach diesem Kommentar an …")
        self.look()

    def open(self) -> list[Item]:
        return [x for x in self.items if not x.ok and x not in self.skip]

    def next(self):
        x = next(iter(self.open()), None)
        if x is None or self.halt:
            self.end("Abgeschickt. Die Seite zeigt es in ein paar Minuten." if x is None and any(y.ok for y in self.items) else "Angehalten.")
            return
        self.lbl.configure(text=f"Schreibe unter Bericht Nr. {x.no} …")
        self.sending = True
        self.app.repo.decide(x.key, x.mine, x.theirs, reposync.UNSURE)      # endet das Werkzeug jetzt, weiß es das beim nächsten Mal
        self._work(lambda: self.account.comment(x.no, x.said), lambda _, exc: self.sent(x, exc))

    def sent(self, x: Item, exc):
        self.sending = False
        if exc:
            unsure = isinstance(exc, signin.Unsure)
            if not unsure:
                self.app.repo.forget(x.key)
            x.state = "vielleicht schon abgeschickt" if unsure else ""
            self.show(x)
            self.end(join("Angehalten.", str(exc)))
            return
        x.ok, x.state = True, "✓ abgeschickt"
        self.app.repo.decide(x.key, x.mine, x.theirs, reposync.SENT)      # bis die Seite neu gebaut ist, steht dort noch der alte
        self.show(x)
        self.after(PAUSE if self.open() and not self.halt else 1, lambda: self.winfo_exists() and self.running and self.next())

    def show(self, x: Item):
        i = str(next(i for i, y in enumerate(self.items) if y is x))
        self.tree.item(i, values=self.values(x))
        self.tree.see(i)

    def end(self, why: str):
        self.running = False
        out, rest = [f"#{x.no}" for x in self.items if x.ok], [f"#{x.no}" for x in self.items if not x.ok]
        self.app.activity.note("Fall", f"Status ins Berichte-Repo: {len(out)} von {len(self.items)}")
        self.lbl.configure(text=join(why, f"Schon draußen: {', '.join(out)}." if out and rest else "Nichts ist hinausgegangen." if rest else "", f"Noch nicht: {', '.join(rest)}. Ein Klick macht dort weiter." if rest else ""))
        self.look()
        self.app.report_page.show_repo()
        self.done()

    def close(self):
        if self.sending:                                     # sonst wüsste niemand, ob es angekommen ist
            self.stop_it()
            return
        if self.running:                                     # gerade in der Pause
            self.end("Angehalten.")
        self.closed = True
        self.destroy()


def show(app, item: Item) -> Window:
    """Aus dem Bugreport, für den offenen Fall."""
    item.title = app._case_title()
    return Window(app, app, [item], done=lambda: app.cases_page.fill())

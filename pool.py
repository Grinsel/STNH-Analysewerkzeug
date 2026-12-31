"""
Testpool: Wer testet welchen Punkt aus den Plänen der Entwickler? Der Stand kommt mit der öffentlichen Liste (index.json), geschrieben wird ein Kommentar unter dem Plan.

  state   frei, wird getestet, getestet oder abgeschlossen, dazu wer gerade testet und wer was herausbekam. Mehrere am selben Punkt sind gewollt. Nach 14 Tagen ohne Lebenszeichen ist ein Punkt wieder frei
  line    eine Zeile für den Kommentar, so wie sie das Repo versteht: „Taking: 1.2 …“, „1.2 bug … #45“
  body    ein Kommentar je Tester und Plan: Neues kommt als Zeile mit Datum dazu, das verschickt keine Nachricht an alle. Was sonst darin steht, bleibt
  post    vorher frisch lesen, dann den eigenen Kommentar ergänzen, sonst einen neuen schreiben
  Window  ansehen, Punkte nehmen und zurückgeben, Ergebnisse senden. Abgeschickt wird erst nach der Vorschau

Niemand wird ausgesperrt: Auch ein vergebener Punkt lässt sich nehmen, zwei Ergebnisse schaden nicht.
"""
from __future__ import annotations

import datetime
import re
import time
import tkinter as tk
import webbrowser
from dataclasses import dataclass, field
from tkinter import messagebox, ttk

import cases as cs
import flow
import followup
import online
import places
import postlink
import refuse
import report as rp
import reposync
import signin
import signwin
import uptodate
import whatnext
from lang import tr
from tips import tip

QUIET = 14                                       # Tage ohne ein Wort, dann ist ein Punkt wieder frei
SEE = re.compile(r"(?m)^\s*See #(\d{1,6})\s*$")    # so steht im Plan, aus welchem Bericht ein Punkt stammt
NO_PLAN = "Der Testpool ist leer, weil es zurzeit keinen offenen Testplan mit Punkten gibt. Entwickler legen einen auf der Seite „Neuer Testplan“ an, danach steht er nach ein paar Minuten hier."
MARK = "<!-- A.R.G.U.S. test pool -->"           # steht am Anfang des eigenen Kommentars. Nur so einen ändert das Werkzeug
MOST = 60000                                     # Zeichen je Kommentar
NOTE = 200                                       # Zeichen je Notiz
FRESH = 3 * 3600                                 # so lange gilt das eben Gesendete, auch wenn die Seite es noch nicht zeigt
TAKE, BACK, OK, BUG, SKIP, CLOSE, REOPEN = "take", "back", "ok", "bug", "skip", "close", "reopen"
RESULTS = {"ok": OK, "fehler": BUG, "nicht": SKIP}      # Stand im eigenen Testplan -> Wort im Repo
SAYS = {OK: "✓ in Ordnung", BUG: "✗ Fehler", SKIP: "– nicht prüfbar"}
TEAM = {CLOSE: "Close", REOPEN: "Reopen"}
FREE, TESTING, DONE, APART, CLOSED = "frei", "wird getestet", "getestet", "Ergebnisse gehen auseinander", "abgeschlossen"


def _day(v) -> str:
    return v if isinstance(v, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", v) else ""


def _gone(day: str, today: str) -> int:
    """Tage dazwischen."""
    try:
        return (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(day)).days
    except ValueError:
        return 0


@dataclass
class Point:
    plan: int
    no: str
    title: str
    empire: str
    takers: list[dict]
    results: list[dict]
    closed: str
    reports: dict[int, str] = field(default_factory=dict)      # Nummern der Berichte, aus denen er stammt

    @property
    def key(self) -> str:
        return f"{self.plan} {self.no.lower()}"


def points(r: dict) -> list[Point]:
    """Punkte eines Plans mit dem, was der Testpool dazu weiß. Alles darin ist fremder Text."""
    out, name = [], lambda v: " ".join(online.text(v, 40).split())
    for raw, p in zip([p for p in r.get("points") or [] if isinstance(p, dict) and " ".join(online.text(p.get("title"), 200).split())], online.points(r)):
        rows = lambda k, raw=raw: [x for x in raw.get(k) or [] if isinstance(x, dict) and name(x.get("by"))] if isinstance(raw.get(k), list) else []
        out.append(Point(r["number"], p["no"], p["title"], p["empire"], [{"by": name(x["by"]), "since": _day(x.get("since")), "last": _day(x.get("last")) or _day(x.get("since"))} for x in rows("takers")],
                         [{"by": name(x["by"]), "state": x["state"], "note": online.text(x.get("note"), 300), "date": _day(x.get("date")), "old": x.get("old") is True, "mod": online.text(x.get("mod"), 12)} for x in rows("results") if x.get("state") in SAYS], _day(raw.get("closed")), dict.fromkeys((int(n) for n in SEE.findall(p["steps"])), "")))
    return out


def known(repo, now: float | None = None) -> dict[str, dict]:
    """Eben erst Gesendetes: Schlüssel -> {"what", "at"}"""
    now = time.time() if now is None else now
    return {k: v for k, v in repo.pool.items() if now - v["at"] < FRESH}


@dataclass
class State:
    kind: str
    testing: str = ""                            # „Grinsel, Spock (du)“
    results: str = ""                            # „✓ Grinsel · ✗ Spock (du)“
    mine: bool = False                           # man testet ihn selbst gerade
    tested: bool = False                         # man hat ihn schon getestet
    others: tuple[str, ...] = ()                 # wer sonst gerade testet


def state(p: Point, me: str, today: str, sent: dict | None = None) -> State:
    """sent: was man selbst eben abgeschickt hat, die Seite zeigt es erst nach ein paar Minuten."""
    just, own = (sent or {}).get("what", ""), lambda x: bool(me) and x["by"].lower() == me.lower()
    called = lambda x: f"{x['by']} ({tr('du')})" if own(x) else x["by"]
    here = [t for t in p.takers if _gone(t["last"], today) < QUIET and not (own(t) and just in (BACK, OK, BUG, SKIP))]
    if just == TAKE and not any(map(own, here)):
        here.append({"by": me or "?"})
    last = {}                                    # je Person zählt ihr letztes Ergebnis zu dieser Fassung
    for x in p.results:
        if not x["old"] and not (own(x) and just in SAYS):
            last[x["by"].lower()] = x
    if just in SAYS:
        last[(me or "?").lower()] = {"by": me or "?", "state": just}
    out = State(FREE, ", ".join(called(t) for t in here), " · ".join(f"{SAYS[x['state']][0]} {called(x)}" for x in last.values()), any(map(own, here)) or just == TAKE, any(map(own, last.values())) or just in SAYS, tuple(t["by"] for t in here if not own(t) and t["by"] != "?"))
    out.kind = CLOSED if just == CLOSE or p.closed and just != REOPEN else APART if {OK, BUG} <= {x["state"] for x in last.values()} else TESTING if here else DONE if last else FREE
    return out


def each(p: Point) -> str:
    """Wer was herausbekam, mit Datum, Version der Mod und Notiz."""
    return "\n".join(f"{SAYS[x['state']][0]} {x['by']}" + "".join(f", {t}" for t in (_show(x["date"]), x.get("mod") and f"Mod {x['mod']}", tr("für eine ältere Fassung des Punkts") if x["old"] else "") if t) + (f": {' '.join(x['note'].split())}" if x["note"] else "") for x in p.results)


def _show(day: str) -> str:
    return reposync.day(day)


# --------------------------------------------------------------------------
# Der Kommentar
# --------------------------------------------------------------------------

def line(no: str, what: str, today: str, version: str = "", note: str = "", report: int = 0) -> str:
    if what in (TAKE, BACK, CLOSE, REOPEN):
        return f"{ {TAKE: 'Taking', BACK: 'Giving back'}.get(what) or TEAM[what]}: {no} {today}"
    # Die Notiz ist eine Zeile und kann keinen anderen Befehl anfangen, denn die Nummer des Punkts steht davor
    note = re.sub(r"\s+", " ", cs.private(note)).replace("<!--", "").replace("`", "'").replace("@", "@\u200b").strip()[:NOTE].strip(" ,")
    note = re.sub(r"(?<![\w/&])#(?=\d)", "no. ", note)       # sonst hielte das Repo die Zahl für den Bericht dazu
    note = re.sub(r"\b(20\d\d)-([01]\d)-([0-3]\d)\b", r"\1.\2.\3", note)      # und ein Datum darin für den Tag des Ergebnisses
    return " ".join(x for x in (no, what, note, f"{today}{f', Mod {version}' if version else ''}", f"#{report}" if report else "") if x)


def body(old: str, lines: list[str]) -> str:
    """old: der eigene Kommentar, wie er gerade dort steht, leer = noch keiner."""
    new = "\n".join(lines)
    if not old.strip():
        return f"{MARK}\n{new}"
    fence = "" if len(re.findall(r"^[ \t]*(?:```|~~~)", old, re.M)) % 2 == 0 else "\n```"      # ein offener Kasten verschluckte die neuen Zeilen
    return f"{old.rstrip()}{fence}\n{new}"


def own(comments: list[dict], me: str) -> dict | None:
    """Der eigene Kommentar des Werkzeugs. Einen von Hand geschriebenen ändert es nie."""
    return next((c for c in reversed(comments) if isinstance(c.get("body"), str) and c["body"].startswith(MARK) and isinstance(c.get("id"), int) and isinstance(c.get("user"), dict) and str(c["user"].get("login")).lower() == me.lower()), None)


def post(account: signin.Account, plan: int, lines: list[str]) -> bool:
    """Ergebnis: True = vorhandenen Kommentar ergänzt, False = neuer."""
    mine = own(account.comments(plan), account.login)
    if mine and len(text := body(mine["body"], lines)) <= MOST:
        try:
            account.edit(mine["id"], text)
            return True
        except (signin.Unsure, signin.SignIn, signin.Refused):
            raise
        except online.NotThere:                              # die Anmeldung darf das nicht: dann ein neuer
            pass
    account.comment(plan, body("", lines))
    return False


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Window(signwin.Signing, tk.Toplevel):
    LESS = True

    def __init__(self, win, get=online.fetch, account: signin.Account | None = None):
        """win: testplan.Window"""
        super().__init__(win)
        self.win, self.app, self.get, self.account = win, win.app, get, account or signin.Account()
        self.rows: dict[str, Point] = {}
        self.plans: list[dict] = []
        self.todo: dict[str, str] = {}                       # Schlüssel -> was gesendet werden soll
        self.may = self.loaded = self.chose = False
        self.said = ""                                       # der eigene Hinweis unten, damit er keine Meldung überschreibt
        app, s = win.app, win.app.scale
        self.title("Testpool")
        self.attributes("-topmost", win.var_top.get())
        places.remember(app, self, "pool", (int(960 * s), int(680 * s)))
        self.minsize(int(620 * s), int(520 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Punkte aus den Plänen der Entwickler. Sag den anderen, was du testest. Niemand wird ausgesperrt, zwei Ergebnisse schaden nicht. Nach 14 stillen Tagen ist ein Punkt wieder frei.")).pack(fill="x", pady=(0, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right", anchor="n")
        self.btn = ttk.Button(low, text="🌐 Öffentlich senden", style="Accent.TButton", command=self.send)
        self.btn.pack(side="right", padx=8, anchor="n")
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.sign_line(f)
        self.line.pack(side="bottom", fill="x", pady=(8, 0))
        self.sign_code(f)
        self.box = app._textbox(f, height=6)
        self.box.master.pack(side="bottom", fill="x", pady=(2, 0))
        self.box.configure(state="disabled")
        self.box.log_name = "Das geht hinaus"
        self.box.bind("<Destroy>", lambda e: self.box in app.texts and app.texts.remove(self.box))
        ttk.Label(f, text="Das geht hinaus", style="Head.TLabel").pack(side="bottom", anchor="w", pady=(8, 0))
        bar = ttk.Frame(f)
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.btns = {}
        for what, text in ((TAKE, "✋ Ich teste das"), (BACK, "↩ Zurückgeben"), (CLOSE, "Abschließen"), (REOPEN, "Wieder öffnen")):
            self.btns[what] = ttk.Button(bar, text=text, command=lambda w=what: self.mark(w))
        look = ttk.Frame(f)                                  # zum markierten Punkt
        look.pack(side="bottom", fill="x", pady=(8, 0))
        self.ways = {}
        for key, text, command in (("report", "↗ Bericht ansehen", lambda: postlink.report(app, next(iter(self.one().reports)))), ("plan", "↗ Plan ansehen", lambda: postlink.report(app, self.one().plan)), ("still", uptodate.BUTTON, self.still), ("case", "Meinen Fall öffnen", self.open_case)):
            b = self.ways[key] = tip(ttk.Button(look, text=text, command=command, state="disabled"), "")
            b.pack(side="left", padx=(0, 6))
        self.lbl_way = app._wrapped(ttk.Label(look, style="Muted.TLabel"))
        self.lbl_way.pack(side="left", fill="x", expand=True, padx=(6, 0))
        for what in (TAKE, BACK):
            self.btns[what].pack(side="left", padx=(0, 6))
        self.btn_mine = ttk.Button(bar, text="Ergebnisse aus meinem Testplan", command=self.results)
        self.btn_mine.pack(side="left", padx=(6, 6))
        self.btn_none = ttk.Button(bar, text="Doch nicht", command=self.unmark)
        self.btn_none.pack(side="left")
        flow.Wrap(bar, s)
        top = ttk.Frame(f)
        top.pack(fill="x", pady=(0, 4))
        self.var_free = tk.BooleanVar(self, False)
        ttk.Checkbutton(top, text="Nur freie Punkte", variable=self.var_free, command=self.fill).pack(side="left")
        self.var_new = tk.BooleanVar(self, False)
        ttk.Checkbutton(top, text="Noch nicht von mir getestet", variable=self.var_new, command=self.fill).pack(side="left", padx=(12, 0))
        ttk.Button(top, text="↻ Neu laden", command=self.load).pack(side="right")
        self.btn_point = tip(ttk.Button(top, text="🌐 Punkt für andere Tester …", command=self.new_point), "Einen neuen Punkt anlegen, in einem neuen oder vorhandenen Testplan. Vorher siehst du den ganzen Text.")
        self.btn_point.pack(side="right", padx=(0, 6))
        self.tree = app._tree(f, (("no", "Nr.", 60, False), ("title", "Punkt", 330, True), ("empire", "Reich", 130, True), ("plan", "Plan", 60, False), ("report", "Bericht", 80, False), ("state", "Stand", 150, False), ("who", "Testet gerade", 170, True), ("results", "Ergebnisse", 190, True)), name="pool", picks=("plan", "state", "empire"), count=True)
        self.tree.log_ids = True
        whatnext.reports(app, self.tree, self.rows.__getitem__, True)
        self.lbl_each = app._wrapped(ttk.Label(f))           # nur, wenn es zum markierten Punkt Ergebnisse gibt
        self.none = ttk.Frame(f)                             # nur, wenn die Tabelle leer ist
        self.btn_new = ttk.Button(self.none, text="↗ Seite „Neuer Testplan“", command=self.new_plan)
        self.btn_new.pack(side="right", padx=(10, 0), anchor="n")
        self.lbl_none = app._wrapped(ttk.Label(self.none))
        self.lbl_none.pack(side="left", fill="x", expand=True)
        self.top = top
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        self.look()
        self.load()
        self.ask_may()

    @property
    def me(self) -> str:
        return self.account.login or self.app.repo.me

    @staticmethod
    def today() -> str:
        return time.strftime("%Y-%m-%d")

    # ---------- Laden ----------
    def load(self):
        if self.busy:
            return
        self.lbl.configure(text="Lade die Testpläne …")

        def done(got, exc):
            self.lbl.configure(text=str(exc) if exc else "")
            if got is not None:
                self.loaded = True
                self.plans = got
                self.rows.clear()
                self.rows.update({p.key: p for r in got for p in points(r)})
                self.todo = {k: v for k, v in self.todo.items() if k in self.rows}
                self.fill()
        self._work(lambda: online.plans(self.get()), done)

    def ask_may(self):
        """Abschließen darf nur das Team. Wer keine Rechte hat, sieht die Knöpfe nicht."""
        def then(yes: bool):
            if self.winfo_exists() and yes and not self.may:
                self.may = True
                for what in (CLOSE, REOPEN):
                    self.btns[what].pack(side="left", padx=(6, 0))
                self.look()
        import statuspush
        statuspush.rights(self.app, self.account, then)

    def _signed(self, me, exc):
        super()._signed(me, exc)
        if not exc:
            self.fill()
            self.ask_may()

    # ---------- Liste ----------
    def fill(self):
        chosen, sent, today = self.tree.selection(), known(self.app.repo), self.today()
        self.tree.delete(*self.tree.get_children())
        for key, p in self.rows.items():
            x = state(p, self.me, today, sent.get(key))
            if key not in self.todo and (self.var_free.get() and x.kind != FREE or self.var_new.get() and (x.tested or x.kind == CLOSED)):
                continue
            self.tree.insert("", "end", iid=key, values=(p.no, p.title, p.empire, f"#{p.plan}", ", ".join(f"#{n}" for n in p.reports), ("➤ " if key in self.todo else "⚡ " if x.kind == APART else "") + tr(x.kind), x.testing, x.results))
        self.tree.selection_set([k for k in chosen if self.tree.exists(k)])
        self.tell_none()
        self.look()

    def tell_none(self):
        """Warum ist die Tabelle leer?"""
        if not self.loaded or self.tree.get_children():
            self.none.pack_forget()
            return
        self.lbl_none.configure(text="Gerade ist kein Punkt frei. Ohne den Haken bei „Nur freie Punkte“ siehst du alle." if self.rows else NO_PLAN)
        self.btn_new.pack_forget() if self.rows else self.btn_new.pack(side="right", padx=(10, 0), anchor="n", before=self.lbl_none)
        self.none.pack(fill="x", pady=(0, 8), after=self.top)

    def new_point(self):
        """Aus dem markierten Punkt kommt nichts mit: Es wird ein neuer."""
        import newpoint
        return newpoint.Window(self.app, self, get=self.get, account=self.account)

    def new_plan(self):
        webbrowser.open(online.NEW_PLAN)

    def look(self):
        super().look()
        sel, text = self.tree.selection(), self.preview()
        for b in (*self.btns.values(), self.btn_none):
            b.configure(state="normal" if sel and not self.busy else "disabled")
        self.btn_mine.configure(state="normal" if self.mine() and not self.busy else "disabled")
        self.look_ways()
        p = self.one()
        busy = p and state(p, self.me, self.today(), known(self.app.repo).get(p.key))
        self.btns[TAKE].configure(text="✋ Ich teste es auch" if busy and busy.others and not busy.mine else "✋ Ich teste das")
        said = each(p) if p else ""
        self.lbl_each.configure(text=(tr("Die Ergebnisse gehen auseinander. Das ist eine wichtige Auskunft, kein Fehler: Vielleicht liegt es an der Version oder am Spielstand.") + "\n" if busy and busy.kind == APART else "") + said)
        self.lbl_each.pack(side="bottom", fill="x", pady=(6, 0), before=self.tree.master) if said else self.lbl_each.pack_forget()
        if self.todo and not self.busy:
            self.hint("Noch nicht gesendet. Klicke auf „🌐 Öffentlich senden“, dann sehen es die anderen." if self.account.login else "Noch nicht gesendet. Melde dich zuerst bei GitHub an, danach klicke auf „🌐 Öffentlich senden“.")
        elif self.said and not self.busy and str(self.lbl.cget("text")) == self.said:
            self.hint("")
        self.btn.configure(state="normal" if text and self.account.login and not self.busy else "disabled")
        self.box.configure(state="normal")
        self.app._set_text(self.box, text)
        self.box.configure(state="disabled")

    def hint(self, text: str):
        """Was als Nächstes zu tun ist. Eine Fehlermeldung bleibt stehen, bis sich an der Auswahl etwas ändert."""
        now = str(self.lbl.cget("text"))
        if not now or now == self.said or self.chose:
            self.said, self.chose = text, False
            self.lbl.configure(text=text)

    # ---------- Zum markierten Punkt ----------
    def one(self) -> Point | None:
        sel = self.tree.selection()
        return self.rows.get(sel[0]) if len(sel) == 1 else None

    def my_case(self) -> "cs.Case | None":
        """Der eigene Fall zu dem Bericht, aus dem der Punkt stammt."""
        p = self.one()
        return next((c for c in self.app.known_cases if not c.kind and followup.issue(self.app, c.link, c.report) in p.reports), None) if p and p.reports else None

    def look_ways(self):
        p = self.one()
        none = "" if p else "Bitte zuerst genau einen Punkt auswählen."
        for key, why in (*((k, none or ("" if p.reports else "Dieser Punkt stammt aus keinem Bericht.")) for k in ("report", "still")), ("plan", none), ("case", none or ("" if self.my_case() else "Du hast keinen Fall zu diesem Bericht." if p.reports else "Dieser Punkt stammt aus keinem Bericht."))):
            self.ways[key].configure(state="disabled" if why else "normal")
            self.ways[key]._tip.text = why
        self.lbl_way.configure(text=none if not p else self.ways["report"]._tip.text or self.ways["case"]._tip.text)

    def still(self):
        nos = sorted(self.one().reports)
        uptodate.Window(self.app, self, nos) if len(nos) > 1 else self.app.compare_at(self.one().title, no=nos[0], parent=self)

    def open_case(self):
        if self.app.locked:
            self.app.hindered()
        elif c := self.my_case():
            self.app.open_case_file(c.file)
            self.app.lift()

    # ---------- Auswählen ----------
    def mark(self, what: str):
        for key in self.tree.selection():
            self.todo[key] = what
        self.chose = True
        self.fill()

    def unmark(self):
        for key in self.tree.selection():
            self.todo.pop(key, None)
        self.chose = True
        self.fill()

    def mine(self) -> dict[str, dict]:
        """Ergebnisse im eigenen Testplan, die noch nicht draußen sind: Schlüssel -> Punkt"""
        out = {}
        for p in self.win.plan.points:
            key = f"{p['plan']} {p['no'].lower()}"
            if p["plan"] and p["state"] in RESULTS and key in self.rows and p.get("pooled") != self.print(p):
                out[key] = p
        return out

    @staticmethod
    def print(p: dict) -> str:
        """Woran sich zeigt, ob dieses Ergebnis schon so hinausging."""
        return f"{p['state']} {' '.join(p['note'].split())}"

    def results(self):
        self.win.keep_note()
        for key, p in self.mine().items():
            self.todo[key] = RESULTS[p["state"]]
        self.chose = True
        self.fill()

    def lines(self) -> dict[int, list[str]]:
        """Plan -> Zeilen für seinen Kommentar"""
        out: dict[int, list[str]] = {}
        today, version, mine = self.today(), rp.mod_hash(self.app.version), {f"{p['plan']} {p['no'].lower()}": p for p in self.win.plan.points if p["plan"]}
        for key, what in self.todo.items():
            p, x = self.rows[key], mine.get(key)
            out.setdefault(p.plan, []).append(line(p.no, what, today, version, x["note"] if x else "", self.report(x)) if what in SAYS else line(p.no, what, today))
        return out

    def report(self, x: dict | None) -> int:
        """Nummer des Berichts zu einem Fehler, wenn der Entwurf dazu schon gemeldet ist."""
        case = x and (x["linked"] or x["case"])
        c = next((c for c in self.app.known_cases if c.id == case), None) if case else None
        return followup.issue(self.app, c.link, c.report) if c else 0

    def preview(self) -> str:
        got = self.lines() if self.rows else {}
        return "\n\n".join(f"{tr('Unter Plan')} #{plan}:\n" + "\n".join(rows) for plan, rows in got.items())

    # ---------- Senden ----------
    def send(self):
        if self.busy or not self.lines() or not self.account.login:
            return
        self.lbl.configure(text="Sehe noch einmal nach, wer gerade testet …")
        self._work(lambda: online.plans(self.get()), lambda fresh, exc: self._ask(fresh))      # klappt das nicht, geht es ohne: Aufhalten soll es niemanden

    def met(self, fresh: list[dict] | None) -> list[str]:
        """Wer hat inzwischen angefangen, einen Punkt zu testen, den man gerade nehmen will?"""
        if fresh is None:
            return []
        now, today, out = {p.key: p for r in fresh for p in points(r)}, self.today(), []
        for key, what in self.todo.items():
            if what == TAKE and key in now:
                before, after = state(self.rows[key], self.me, today).others, state(now[key], self.me, today).others
                if new := [n for n in after if n not in before]:
                    out.append(f"{now[key].no}: {', '.join(new)}")
        return out

    def _ask(self, fresh: list[dict] | None):
        import tellrepo
        self.lbl.configure(text="")
        met, got = self.met(fresh), self.lines()
        if not got:
            return
        text = self.preview()
        warn = ["⚠ Ein Teil ist noch deutsch."] * bool(rp.german_left("\n".join(x for rows in got.values() for x in rows))) + ["⚠ Dein Benutzername kommt im Text vor."] * tellrepo.named(text)
        if not messagebox.askyesno("Testpool", "\n\n".join([tr("Diese Zeilen öffentlich unter den Plan schreiben, unter deinem GitHub-Namen? Hast du dort schon einen Kommentar des Werkzeugs, kommen sie dort dazu, und niemand bekommt eine Nachricht."), *([tr("Inzwischen testet das auch jemand anderes. Zwei Ergebnisse schaden nicht:") + "\n" + "\n".join(met)] if met else []), *(tr(w) for w in warn), text[:1200]]),
                                   icon="warning" if warn else "question", default="no" if warn else "yes", parent=self):
            return
        self.took = False
        self._next(list(got.items()), [])

    def _next(self, rest: list, out: list):
        if not rest:
            self.lbl.configure(text=followup.join("Gesendet, die anderen sehen es in ein paar Minuten.", "Der Punkt steht jetzt in deinem Testplan. Teste ihn im Spiel, hake ihn dort ab und sende das Ergebnis mit „Ergebnisse aus meinem Testplan“." if self.took else ""))
            return
        (plan, rows), rest = rest[0], rest[1:]
        self.sending = True
        self.lbl.configure(text=f"Schreibe unter Plan Nr. {plan} …")

        def done(_, exc):
            self.sending = False
            if exc:
                self.lbl.configure(text=followup.join(str(exc), f"Schon draußen: {', '.join(f'#{n}' for n in out)}." if out else ""))
                return
            self._keep(plan)
            self.fill()
            self.after_idle(lambda: self.winfo_exists() and self._next(rest, [*out, plan]))
        self._work(lambda: post(self.account, plan, rows), done)

    def _keep(self, plan: int):
        """Merken, was draußen ist, und genommene Punkte in den eigenen Testplan holen."""
        repo, now = self.app.repo, time.time()
        keys = [k for k in self.todo if self.rows[k].plan == plan]
        taken = {self.rows[k].no for k in keys if self.todo[k] == TAKE}
        repo.pool = known(repo) | {k: {"what": self.todo[k], "at": now} for k in keys}
        repo.me = self.account.login or repo.me
        repo.save()
        for p in self.win.plan.points:
            if (k := f"{p['plan']} {p['no'].lower()}") in keys and self.todo[k] in SAYS:
                p["pooled"] = self.print(p)
        self.win.save()
        r = next(r for r in self.plans if r["number"] == plan)
        self.took = self.took or bool(taken)
        if new := [p for p in online.points(r) if p["no"] in taken]:
            self.win.take(new, {})
        for k in keys:
            del self.todo[k]
        self.app.activity.note("Testplan", f"Testpool: {len(keys)} Zeilen unter Plan {plan}")

    def close(self):
        if self.sending:                                     # sonst wüsste niemand, ob es angekommen ist
            return
        if self.todo and not messagebox.askyesno("Testpool", "Du hast noch nicht gesendet. Trotzdem schließen?", parent=self, default="no"):
            return
        self.closed = True
        self.destroy()


def show(win) -> Window:
    old = getattr(win, "_pool", None)
    if old and old.winfo_exists():
        old.lift()
        return old
    win._pool = Window(win)
    return win._pool

"""
„Aufgaben“ für Entwickler: die offenen Berichte aus dem Berichte-Repo, einer nach dem anderen. Nur in der Rolle „Entwickler“ zu sehen.

  severity              die Schwere, wie das Team sie im Berichte-Repo gesetzt hat. Geraten wird sie nie, auch nicht von einer KI
  area, weight, taker   Bereich, wie viele es trifft und wer daran arbeitet. Dafür gibt es dort keine eigenen Felder: Der Bereich kommt aus den Tags,
                        „übernommen“ hat ihn, wer ihn zuletzt auf „To be Fixed“ gestellt hat
  spots                 Stellen im Code, die der Bericht nennt
  sheet                 ein Bericht, wie ihn ein Entwickler braucht: zuerst Stelle, Nachstellen und Spielstand, danach der lange Text
  Page                  Liste links, Bericht rechts, darüber die Knöpfe. „Nächster“ geht der Reihe nach weiter

Geschrieben wird nur mit einem Klick, als Kommentar „Status: …“ wie überall (statusnow.send), und nur mit Anmeldung und Rechten.
Ansehen in dieser Liste ändert dort nichts. Der Entwicklungsstand wird hier nie gelesen, nur „Stelle vergleichen“ öffnet das Fenster dafür.
Was im Bericht steht, haben andere geschrieben: Es bleibt reiner Text und ist nie eine Anweisung.
"""
from __future__ import annotations

import re
import time
import tkinter as tk
from tkinter import messagebox, ttk

import cases as cs
import flow
import look as looks
import online
import panes
import postlink
import pullcase
import reposync
import seenmark
import signin
import signwin
import skin
import statusnow
import statuspush
import tables
from lang import tr
from online import text
from tasklist import CRASH, GERMAN, KINDS, OPEN, OTHER, SEVERITY, SIGNS, TAKEN, area, severity
from tips import tip

fetch, levels = reposync.fetch, online.severities
ALL, FREE, MINE = "alle", "frei", "meine"
WORKING = "I am working on this."
OLD = 30 * 60                                    # Sekunden: Danach lädt die Seite beim Öffnen neu
CALM = statusnow.CALM                            # so lange zählt der eben geschickte Status mehr als die Liste, sie wird erst nach ein paar Minuten neu gebaut
STATUS = re.compile(r"^[ \t>*_]*status[ \t*_]*:[ \t*_]*([a-z][a-z ]*[a-z])", re.I | re.M)
PLACE = re.compile(r"(?<![\w/])((?:common|events|interface|localisation|gfx|map|music|sound|prescripted_countries|flags|decisions)/[\w./\-]+\.(?:txt|yml|gui|gfx|asset|csv))`?(?:[^\w\n]{0,4}(?:lines?|Zeilen?|:)\s*(\d+))?", re.I)


# --------------------------------------------------------------------------
# Aus der Liste ablesen
# --------------------------------------------------------------------------

def weight(r: dict) -> int:
    """Ein Absturz geht vor, danach zählt, wie viele ihn auch haben. Mit der Schwere hat das nichts zu tun, die setzt das Team."""
    n = lambda v: v if isinstance(v, int) and not isinstance(v, bool) and v > 0 else 0
    still = {a.get("by") for a in r.get("again") if isinstance(a, dict) and a.get("works") is False} if isinstance(r.get("again"), list) else set()
    return (1000 if area(r) == CRASH else 0) + n(r.get("too")) + len(still)


def heavy(r: dict) -> str:
    n = weight(r) % 1000
    return " · ".join(x for x in ("💥 " + tr("Absturz") if weight(r) >= 1000 else "", f"+{n} " + tr("auch betroffen") if n else "") if x)


def rank(r: dict, levels: dict) -> int:
    """Platz der Schwere, die schlimmste zuerst. Nicht eingeschätzt steht immer am Ende."""
    v = severity(r)
    return list(levels).index(v) if v in levels else len(levels)


def rated(v: str, levels: dict) -> str:
    """Zeichen und Wort für die Liste. Kein farbiges Schild: So sieht nur der Status aus."""
    return f"{SIGNS.get(v, '●')} {tr(GERMAN[v][0]) if v in GERMAN else levels[v][0]}" if v in levels else ""


def notes(r: dict) -> list[dict]:
    return [n for n in r.get("notes") if isinstance(n, dict) and isinstance(n.get("text"), str)] if isinstance(r.get("notes"), list) else []


def taker(r: dict) -> str:
    """Wer arbeitet daran? Der letzte aus dem Team, der den Status als Kommentar gesetzt hat. Kam er anders dorthin, ist es nicht bekannt."""
    if r.get("status") not in TAKEN:
        return ""
    for n in reversed(notes(r)):
        if n.get("team") is True and (said := STATUS.findall(n["text"])):
            return " ".join(text(n.get("by"), 40).split()) if said[-1].strip().lower() in TAKEN else ""
    return ""


def spots(r: dict) -> list[str]:
    """Datei und Zeile, jede Datei mit ihrer ersten genannten Zeile."""
    out: dict[str, str] = {}
    for k in ("where", "cause", "fix", "problem"):
        for m in PLACE.finditer(text(r.get(k), 20000)):
            if ".." not in m[1] and not out.get(m[1]):
                out[m[1]] = m[2] or ""
    return [f"{f}:{n}" if n else f for f, n in out.items()][:12]


def tasks(rows: list[dict], kind: str = "", who: str = ALL, me: str = "", done: bool = False, keep: int = 0) -> list[dict]:
    """keep: Nummer, die auf jeden Fall stehen bleibt, solange man sie ansieht."""
    def fits(r):
        by = taker(r)
        return ((done or r.get("status") in OPEN and not r.get("closed")) and (not kind or area(r) == kind)
                and (who == ALL or who == FREE and r.get("status") not in TAKEN or who == MINE and bool(me) and by.lower() == me.lower()))
    return [r for r in rows if r.get("kind") == "bug" and (r["number"] == keep or fits(r))]


def after(order: list[int], now: int) -> int:
    """Die nächste Nummer in der Liste, am Ende wieder von vorn. 0 = es gibt keine andere."""
    rest = order[order.index(now) + 1:] + order[:order.index(now)] if now in order else order
    return rest[0] if rest else 0


def sheet(r: dict) -> list[tuple[str, str]]:
    """(Überschrift, Text). Was fehlt, steht da: Dann weiß man, was man fragen muss."""
    line = lambda name, k: f"{tr(name)}: {v}" if (v := " ".join(text(r.get(k), 300).split())) else ""
    where = spots(r)
    if not where and (v := text(r.get("where"), 300)):
        where = [v]
    found, left = pullcase.parts(r)
    saves = [str(p) for p in found if p.name.lower().endswith((".sav", ".zip"))]
    save = " ".join(text(r.get("save"), 200).split())
    steps = [line(n, k) for n, k in (("Letzte Aktion", "recent_action"), ("Letztes Event", "recent_event"), ("Reich", "empire"), ("Jahr", "year"), ("Karte", "map"), ("Gespielt im", "mode"), ("Mod-Version", "mod_version"), ("Spielversion", "game_version"))]
    out = [("Stelle im Code", "\n".join(where) or tr("Der Bericht nennt keine.")),
           ("Nachstellen", "\n".join(x for x in steps if x) or tr("Keine Angaben.")),
           ("Spielstand", "\n".join(saves) or save or tr("Keiner angehängt."))]
    strip = lambda k: pullcase.IMAGE.sub("", text(r.get(k), 20000)).strip()
    out += [(name, v) for name, k in (("Kurzfassung", "summary"), ("Problem", "problem"), ("Mögliche Ursache", "cause"), ("Lösungsvorschlag", "fix")) if (v := strip(k))]
    if rest := [str(p) for p in found if str(p) not in saves] + left:
        out.append(("Weitere Anhänge", "\n".join(rest)))
    if said := notes(r)[-6:]:
        out.append(("Kommentare", "\n\n".join(f"{text(n.get('by'), 40)}, {reposync.day(n.get('date'))}\n{pullcase.IMAGE.sub('', text(n['text'], 2000)).strip()}" for n in said)))
    return out


def fetch_now():
    return fetch(), levels()                                 # erst hier nachschlagen: Die Tests tauschen beide aus


# --------------------------------------------------------------------------
# Seite
# --------------------------------------------------------------------------

class Page(signwin.Signing, flow.Back):
    LESS = True

    def __init__(self, app, page: ttk.Frame, account: signin.Account | None = None):
        super().__init__(page)
        self.app, self.page, self.account, self.now, self.at = app, page, account or signin.Account(), 0, 0.0
        self.levels = dict(SEVERITY)                         # Schweregrade, nach dem Laden die aus labels.json
        self.ranked: dict[int, tuple[float, str]] = {}       # Nummer -> (wann, Schwere): eben gesetzt, wie sent
        self.sent: dict[int, tuple[float, str, dict]] = {}   # Nummer -> (wann, Status, Kommentar): eben geschickt, in der Liste vielleicht noch nicht zu sehen
        self.shown: dict[str, dict] = {}
        self.pack(fill="both", expand=True)
        s, near = app.scale, round(4 * app.scale)
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 6))
        self.btn_load = tip(ttk.Button(top, text="🔄 Neu laden", command=self.load), "Holt die offenen Berichte aus dem Berichte-Repo. Nur lesend.")
        self.btn_load.pack(side="right")
        ttk.Label(top, text="Bereich:").pack(side="left")
        self.cmb_area = ttk.Combobox(top, state="readonly", width=22)
        self.cmb_area.log_name = "Bereich der Aufgaben"
        self.cmb_area.pack(side="left", padx=near)
        ttk.Label(top, text="Wer:").pack(side="left")
        self.cmb_who = ttk.Combobox(top, state="readonly", width=9)
        self.cmb_who.log_name = "Wer"
        self.cmb_who.pack(side="left", padx=near)
        for c in (self.cmb_area, self.cmb_who):
            c.bind("<<ComboboxSelected>>", lambda e: self.fill())
        self.var_done = tk.BooleanVar(self, False)
        tip(ttk.Checkbutton(top, text="auch erledigte", variable=self.var_done, command=self.fill), "Zeigt auch Berichte, an denen im Code nichts mehr zu tun ist.").pack(side="left", padx=near)
        self.lbl = app._wrapped(ttk.Label(top, style="Muted.TLabel"))
        self.lbl.pack(side="left", fill="x", expand=True, padx=near)
        self.sign_line(self)
        self.sign_code(self)
        pan = self.pan = ttk.PanedWindow(self, orient="horizontal")
        panes.Panes(pan, s)
        pan.pack(fill="both", expand=True)
        left, right = flow.Back(pan, (0, 0, 6, 0)), flow.Back(pan, (6, 0, 0, 0))
        pan.add(left, weight=1)
        pan.add(right, weight=1)
        self.tree = app._tree(left, (("no", "Nr.", 50, False), ("title", "Titel", 250, True), ("status", "Status", 130, False), ("severity", "Schwere", 100, False), ("area", "Bereich", 130, False), ("weight", "Betroffen", 125, False), ("who", "Wer", 100, False), ("day", "Gemeldet", 90, False)), name="tasks", picks=("severity", "area", "status", "who"), count=True)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look_at())
        self.tree.bind("<Double-1>", lambda e: self.tree.identify_row(e.y) and self.now and postlink.report(app, self.now, True))
        self.skin = skin.Skin(app, self.tree, ("weight", round(10 * s), lambda row: ""), ("status", self._pill))
        first = ttk.Frame(right)
        first.pack(fill="x", pady=(0, 4))
        self.btn_next = tip(ttk.Button(first, text="Nächster ▶", command=self.next), "Der nächste Bericht in dieser Liste.")
        self.btn_next.pack(side="right", anchor="n", padx=(near, 0))      # immer an derselben Stelle, auch im schmalen Fenster
        self.head = app._wrapped(ttk.Label(first, style="Title.TLabel"))
        self.head.pack(side="left", fill="x", expand=True)
        row = ttk.Frame(right)
        row.pack(fill="x", pady=(0, 4))
        self.btn_take = tip(ttk.Button(row, text="🙋 Übernehme ich", command=self.take), "Schreibt öffentlich, dass du daran arbeitest, und stellt den Bericht auf „To be Fixed“.")
        self.btn_ask = tip(ttk.Button(row, text="❓ Rückfrage …", command=lambda: self.put(cs.ASKS)), "Stellt öffentlich eine Frage unter dem Bericht.")
        self.btn_done = tip(ttk.Button(row, text="✔ In Entwicklung behoben", command=lambda: self.put("in Entwicklung behoben")), "Stellt den Bericht öffentlich auf „Fixed in Dev“.")
        self.btn_not = tip(ttk.Button(row, text="So gewollt", command=lambda: self.put("so gewollt")), "Kein Fehler: schließt den Bericht öffentlich ab, nach einer Rückfrage.")
        self.btn_rank = tip(ttk.Menubutton(row, text="Schwere"), "Wie schlimm ist der Fehler? Setzt die Schwere öffentlich, sie lässt sich jederzeit ändern. Der Status bleibt.")
        self.btn_rank.menu = tables.new_menu(self.btn_rank)
        self.btn_rank.menu.configure(postcommand=self._fill_rank)
        self.btn_rank.configure(menu=self.btn_rank.menu)
        self.btns = (self.btn_take, self.btn_ask, self.btn_done, self.btn_not, self.btn_rank)
        for b in self.btns:
            b.pack(side="left", padx=(0, near))
        more = ttk.Frame(right)
        more.pack(fill="x", pady=(0, 6))
        self.btns_more = [tip(ttk.Button(more, text=name, style="Small.TButton", command=go), hint) for name, go, hint in (
            ("↔ Stelle vergleichen", self.compare, "Zeigt diese Stellen in zwei Fassungen der Mod nebeneinander. Hier darfst du auch den Entwicklungsstand wählen, er wird nur verglichen."),
            ("📋 Stellen kopieren", lambda: app.copy_str("\n".join(spots(self.row))), "Kopiert Dateien und Zeilen, zum Beispiel für deinen Editor."),
            ("🌐 Als Fall holen …", self.fetch_case, "Holt den Bericht als eigenen Fall, zum Suchen und Analysieren."),
            ("↗ Auf GitHub öffnen", lambda: postlink.report(app, self.now, True), "Öffnet den Bericht im Browser."))]
        for b in self.btns_more:
            b.pack(side="left", padx=(0, near))
        self.txt = app._textbox(right, mono=False)
        self.txt.configure(height=8)
        self.txt.master.pack(fill="both", expand=True)
        self.relabel()

    @property
    def row(self) -> dict:
        return next((r for r in self.app.repo.rows if r["number"] == self.now), {})

    @property
    def me(self) -> str:
        return self.account.login or self.app.repo.me

    def relabel(self):
        """Auswahllisten in der gewählten Sprache. Die Bereiche heißen wie die Tags im Berichte-Repo."""
        area_, who = max(0, self.cmb_area.current()), max(0, self.cmb_who.current())
        self.cmb_area.configure(values=[tr("alle"), *KINDS, OTHER])
        self.cmb_area.current(area_)
        self.cmb_who.configure(values=[tr(x) for x in (ALL, FREE, MINE)])
        self.cmb_who.current(who)

    def only(self, who: str, status: str = ""):
        """Von der Startseite: gleich das Richtige zeigen."""
        self.cmb_area.current(0)
        self.cmb_who.current((ALL, FREE, MINE).index(who))
        self.var_done.set(False)
        self.now = 0
        self.tree.table.clear()
        if status:
            self.tree.table.pick("status", {tr(pullcase.STATUS.get(status, "gemeldet"))})
        self.fill()

    # ---------- Laden ----------
    def visit(self):
        """Die Seite geht auf. Geladen wird nur, wenn nichts da ist oder es alt ist."""
        self.look()
        if not self.busy and time.monotonic() - self.app.repo.rows_at > OLD:
            self.load()
        else:
            self.fill()

    def load(self):
        if self.busy:
            return
        self.lbl.configure(text="Lade die Berichte …")
        self._work(fetch_now, self._loaded)

    def _loaded(self, got, exc):
        if exc:
            self.fill()
            self.lbl.configure(text=str(exc))
            return
        rows, found = got
        self.levels = found or self.levels
        self.app.repo.take(*rows)
        self.app.cases_page.fill()
        self.fill()

    def _fresh(self):
        """Eben Geschicktes gilt, bis die Liste es auch weiß."""
        for r in self.app.repo.rows:
            when, raw, note = self.sent.get(r["number"], (0, "", {}))
            if raw and r.get("status") != raw and time.time() - when < CALM:
                r["status"], r["notes"] = raw, [*notes(r), note]
            when, v = self.ranked.get(r["number"], (0, ""))
            if time.time() - when < CALM:
                r["severity"] = v

    def fill(self):
        self._fresh()
        n, who = self.cmb_area.current(), (ALL, FREE, MINE)[max(0, self.cmb_who.current())]
        rows = tasks(self.app.repo.rows, (*KINDS, OTHER)[n - 1] if n > 0 else "", who, self.me, self.var_done.get(), self.now)
        self.shown = {str(r["number"]): r for r in rows}
        self.tree.table.ranks = {"severity": tuple(rated(v, self.levels) for v in self.levels)}
        value = lambda r: (r["number"], online.title(r), tr(reposync.status(r)), rated(severity(r), self.levels), area(r), heavy(r), taker(r), reposync.day(r.get("created")))
        rows.sort(key=lambda r: (rank(r, self.levels), -weight(r), r["number"]))      # erst nach der Schwere, dann Abstürze, sonst der Reihe nach, wie sie gemeldet wurden. Andere Spalten sortiert die Tabelle selbst
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert("", "end", iid=str(r["number"]), values=value(r))
        if not self.app.repo.rows:
            self.lbl.configure(text="Noch nichts geladen.")
        else:
            free = sum(r.get("status") not in TAKEN for r in tasks(self.app.repo.rows))
            self.lbl.configure(text="1 offener Bericht ist noch frei." if free == 1 else f"{free} offene Berichte sind noch frei." if free else "Alle offenen Berichte sind übernommen.")
        if not self.tree.exists(str(self.now)):
            self.now = rows[0]["number"] if rows else 0
        if self.now:
            self.tree.selection_set(str(self.now))
            self.tree.see(str(self.now))
        self.show()

    def _pill(self, row: str) -> tuple | None:
        r = self.shown.get(row)
        colours = looks.pill(reposync.status(r)) if r else None
        return (*colours, tr(reposync.status(r))) if colours else None

    # ---------- Ein Bericht ----------
    def look_at(self):
        if (sel := self.tree.selection()) and int(sel[0]) != self.now:
            self.now = int(sel[0])
            self.show()

    def show(self):
        r = self.row
        self.head.configure(text=f"#{r['number']}  {online.title(r)}" if r else tr("Kein Bericht gewählt"))
        said = rated(severity(r), self.levels)
        self.btn_rank.configure(text=f"{tr('Schwere')}: {said}" if said else "Schwere")
        t = self.txt
        self.app._set_text(t, "")
        for name, said in sheet(r) if r else ():
            t.insert("end", f"{tr(name)}\n", "head")
            t.insert("end", f"{said}\n\n")
        t.yview_moveto(0)
        self.look()

    def look(self) -> None:
        super().look()
        r, by = self.row, taker(self.row)
        me = bool(self.account.login)
        if not me:
            self.lbl_me.configure(text="Zum Übernehmen, Fragen und Abschließen bitte bei GitHub anmelden.")
        self.line.pack_forget() if me else self.line.pack(fill="x", pady=(0, 6), before=self.pan)
        mine = bool(by) and by.lower() == self.me.lower() and r.get("status") == "to be fixed"      # was behoben ist, gibt niemand mehr frei
        self.btn_take.configure(text="↩ Wieder freigeben" if mine else "🙋 Übernehme ich", style="TButton" if by else "Accent.TButton")
        self.btn_take._tip.text = "Schreibt öffentlich, dass du nicht mehr daran arbeitest, und stellt den Bericht auf „Confirmed“." if mine else "Schreibt öffentlich, dass du daran arbeitest, und stellt den Bericht auf „To be Fixed“."
        self.btn_done.configure(style="Accent.TButton" if mine else "TButton")      # je Bericht ein Hauptknopf
        for b in self.btns:
            b.configure(state="normal" if r and me and not self.busy else "disabled")
        self.btn_next.configure(state="normal" if len(self.tree.get_children()) > 1 else "disabled")
        self.btn_load.configure(state="disabled" if self.busy else "normal")
        for b in self.btns_more:
            b.configure(state="normal" if r else "disabled")
        if r and not spots(r):
            self.btns_more[1].configure(state="disabled")

    def next(self):
        """Der nächste in der Liste. Was inzwischen erledigt ist, verschwindet dabei."""
        n = after([int(i) for i in self.tree.get_children()], self.now)
        if n:
            self.now = n
            self.fill()

    def compare(self):
        r = self.row
        self.app.compare_at(online.title(r), reposync.names(r), [s.partition(":")[0] for s in spots(r)], no=r["number"])

    def fetch_case(self):
        w = pullcase.Window(self.app)
        w.var.set(str(self.now))
        w.find()

    # ---------- Schwere ----------
    def _fill_rank(self):
        m, p = self.btn_rank.menu, self.app.pal
        m.delete(0, "end")
        m.configure(bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"])
        m.now = tk.StringVar(m, severity(self.row))
        for v, (name, about) in self.levels.items():
            word, hint = (tr(x) for x in GERMAN[v]) if v in GERMAN else (name, about)
            m.add_radiobutton(label=f"{SIGNS.get(v, '●')} {word}:  {hint}", value=v, variable=m.now, command=lambda v=v: self.rate(v))
        m.add_separator()
        m.add_radiobutton(label=tr("Nicht eingeschätzt"), value="", variable=m.now, command=lambda: self.rate(""))

    def rate(self, v: str):
        """Dieselbe Art Kommentar wie beim Status, eine Zeile „Severity: …“. Auf GitHub stehen immer die englischen Wörter."""
        no = self.now
        if not self.row or self.busy or not self.account.login or v == severity(self.row) or v and v not in self.levels:
            return
        self.lbl.configure(text=f"Schreibe die Schwere in den Bericht Nr. {no} …")
        self._work(lambda: statusnow.rate(self.account, no, self.levels[v][0] if v else "None"), lambda got, exc: self._rated(no, v, exc))

    def _rated(self, no: int, v: str, exc):
        self.app.activity.note("Berichte-Repo", f"#{no}: Schwere {'nicht ' if exc else ''}geschickt")
        if exc:
            self.lbl.configure(text=str(exc))
            return
        self.ranked[no] = time.time(), v
        self.fill()
        self.lbl.configure(text=f"Bericht Nr. {no}: Schwere „{tr(GERMAN[v][0]) if v in GERMAN else self.levels[v][0] if v else tr('Nicht eingeschätzt')}“ ist eingetragen.")

    # ---------- Schreiben ----------
    def take(self):
        by, mine = taker(self.row), self.btn_take.cget("text").startswith("↩")
        if by and not mine and by.lower() != self.me.lower() and not messagebox.askyesno("Übernehmen", f"{by} arbeitet schon daran.\n\nTrotzdem übernehmen?", parent=self, default="no"):
            return
        self.put("bestätigt" if mine else "angenommen", "I am not working on this any more." if mine else WORKING)

    def put(self, status: str, more: str = "", undo: bool = True):
        r, no = self.row, self.now
        if not r or self.busy or not self.account.login:
            return
        if status == cs.ASKS:
            if not (more := statusnow.ask(self.app, status, no) or ""):
                return
        elif undo and status in cs.CLOSED and not messagebox.askyesno("Status ändern", f"Bericht Nr. {no} auf „{cs.with_forum(status)}“ stellen? Damit ist er im Berichte-Repo für alle abgeschlossen.", parent=self):
            return
        was, again = reposync.status(r), time.time() - self.sent.get(no, (0,))[0] < CALM
        self.lbl.configure(text=f"Schreibe den Status in den Bericht Nr. {no} …")
        raw = str(r.get("status") or "")

        def job():
            if not again:                                    # eben selbst Geschicktes gilt dort erst nach einem Augenblick
                statusnow.still(self.account, no, raw)
            return statusnow.send(self.account, no, status, again, more)
        self._work(job, lambda got, exc: self._put(no, status, more, was if undo else "", exc))

    def _put(self, no: int, status: str, more: str, was: str, exc):
        app = self.app
        if isinstance(exc, statusnow.Changed):
            app.activity.note("Berichte-Repo", f"#{no}: inzwischen geändert, nichts geschickt")
            for r in app.repo.rows:
                if r["number"] == no:
                    r["status"], r["notes"] = exc.raw, exc.notes
            seenmark.show(app, no, exc.raw)
            self.fill()
            by, now = taker(self.row), tr(pullcase.STATUS.get(exc.raw, "gemeldet"))
            self.lbl.configure(text=f"{by} war schneller: Bericht Nr. {no} steht inzwischen auf „{now}“. Geschickt wurde nichts." if by else f"Jemand war schneller: Bericht Nr. {no} steht inzwischen auf „{now}“. Geschickt wurde nichts.")
            return
        if exc:
            app.activity.note("Berichte-Repo", f"#{no}: Status nicht geschickt")
            self.lbl.configure(text=str(exc))
            return
        raw, today = cs.REPO[status].lower(), time.strftime("%Y-%m-%d")
        self.sent[no] = time.time(), raw, {"by": self.account.login, "team": True, "date": today, "text": f"Status: {cs.REPO[status]}" + (f"\n\n{more}" if more else "")}
        app.activity.note("Berichte-Repo", f"#{no}: Status geschickt")
        seenmark.show(app, no, raw)                          # auch in „Meldungen“
        self.fill()
        said = f"Bericht Nr. {no} steht jetzt im Berichte-Repo auf „{tr(status)}“."
        if was not in cs.REPO or was in statuspush.NEEDS or was == status:
            self.lbl.configure(text=said)
        else:                                                # sonst steht der Satz oben neben „Rückgängig“
            seenmark.bar(app, said, f"Stellt den Bericht im Berichte-Repo wieder auf „{tr(was)}“. Auch das ist dort zu sehen.", lambda: self._undo(no, was))

    def _undo(self, no: int, was: str):
        self.now = no
        self.fill()
        self.put(was, undo=False)

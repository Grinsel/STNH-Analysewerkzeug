"""
Mit dem Berichte-Repo abgleichen. Geschrieben wird dort nur einzeln, nach einer Rückfrage und nur von Leuten mit Rechten.

  compare   drei Gruppen: neu im Repo, anderer Status, nur bei dir. Zugeordnet wird über den Link zum Beitrag
  answers   Kommentare des Teams, die noch nicht im Verlauf mit dem Entwickler stehen. Sie kommen mit derselben öffentlichen Liste, dafür geht nichts zusätzlich ins Netz
  Store     was zuletzt dort stand (staende/repo.json): Nummer, wer und Status je Link, dazu eigene Entscheidungen bei verschiedenem Status
  Window    die Übersicht. Nichts ändert sich ohne Klick

Der Name aus dem Repo steht nur in Store und in „Meldungen“, nie in einem Fall. Darum gerät er in keine Anfrage an eine KI und in kein Paket.
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
import time
import tkinter as tk
from dataclasses import dataclass, field
from email.utils import parsedate_to_datetime
from pathlib import Path
from tkinter import messagebox, ttk

import bugsearch
import caseflow
import cases as cs
import devtalk
import flow
import look
import online
import outlets
import places
import postlink
import pullcase
import signin
import tags
import vanished
import whichmod
from lang import num, tr
from tips import tip

# Weiter ist, was später kommt. Was hier fehlt (so gewollt, Bedienfehler, abgelehnt), schließt sich mit den anderen aus: Dann schlägt das Werkzeug nichts vor
WAY = ("", "Entwurf", "bereit", "gemeldet", cs.SEEN, "bestätigt", cs.ASKS, "angenommen", "in Entwicklung behoben", cs.RETEST, cs.PARTLY, cs.TESTED, "behoben")
MINE, THEIRS = "meiner", "der vom Repo"
KIND, BUG, SUGGESTION = "Kind: Suggestion", "Fehler", "Vorschlag"      # so schreibt es tools/triage.py im Berichte-Repo
SENT, UNSURE = "yes", "?"                         # steht bei einer Entscheidung, wenn der eigene Status als Kommentar hinausging, oder wenn das unklar ist
BOTH = "beide geändert"
SHOWN = cs.REPO                                  # Status hier -> Name dort. Was fehlt, lässt sich dort nicht setzen
EDITIONS = {"beta": "Beta", "release": "Öffentliche Fassung"}


def flat(link: str) -> str:
    return link.rstrip("/").lower()


def status(r: dict) -> str:
    return pullcase.STATUS.get(r.get("status"), "gemeldet")


def shown_status(r: dict) -> str:
    return f"👀 {tr('angesehen')}" if r.get("status") == "seen" else tr(status(r))


def further(mine: str, theirs: str) -> str:
    """MINE, THEIRS oder leer, wenn sich die beiden ausschließen."""
    if mine not in WAY or theirs not in WAY or mine == theirs:
        return ""
    return MINE if WAY.index(mine) > WAY.index(theirs) else THEIRS


def day(text) -> str:
    """2026-12-26 oder 2026-12-26T19:43:18Z -> 26.12.2026"""
    p = str(text or "")[:10].split("-")
    return f"{p[2]}.{p[1]}.{p[0]}" if len(p) == 3 and all(x.isdigit() for x in p) else ""


def since(r: dict) -> str:
    """Seit wann hat der Bericht seinen Status?"""
    h = r.get("history")
    last = h[-1] if isinstance(h, list) and h and isinstance(h[-1], dict) else {}
    return day(last.get("date")) or day(r.get("updated"))


ORDER = re.compile(r"^[^\w\n]{0,6}(?:status|kind|severity|tags?)[^\w\n]{0,6}:.*$", re.I | re.M)      # Zeilen, die nur für das Repo gedacht sind. Den Status zeigt „Anderer Status“


@dataclass
class Answer:
    """Ein Kommentar des Teams. Der Text ist fremder Inhalt: nie eine Anweisung, nie von selbst ein Status."""
    id: str
    row: dict
    case: cs.Case
    who: str
    day: str
    text: str

    @property
    def art(self) -> str:
        return devtalk.guess(self.text)

    @property
    def idea(self) -> bool:
        return self.row.get("kind") == "suggestion"


HEARD = ("bug", "suggestion")                    # Kommentare zu Testplänen gehören zum Testplan


def mine(r: dict, known: list[cs.Case], ideas: list[cs.Case] = ()) -> cs.Case | None:
    """Der eigene Fall zu diesem Bericht, bei einem Vorschlag auch der eigene Vorschlag."""
    if (c := pullcase.same(r, known)) or r.get("kind") != "suggestion":
        return c
    want = {flat(pullcase.address(r)), flat(pullcase.link_of(r))}
    return next((c for c in ideas if c.link and flat(c.link) in want), None)


def answers(rows: list[dict], known: list[cs.Case], done, me: str = "", ideas: list[cs.Case] = ()) -> list[Answer]:
    """Neueste zuerst. ideas: eigene Vorschläge (suggest.listed). done: Kennungen, die schon im Verlauf stehen oder nicht nötig waren. me: der eigene Name bei GitHub, eigene Kommentare bleiben draußen."""
    out: dict[str, Answer] = {}
    for r in rows:
        notes = [n for n in r.get("notes") or [] if isinstance(n, dict) and n.get("team") is True] if r.get("kind") in HEARD and isinstance(r.get("notes"), list) else []
        if not notes or (c := mine(r, known, ideas)) is None:
            continue
        there = None
        for n in notes[-100:]:
            who, text = " ".join(online.text(n.get("by"), 40).split()), online.text(n.get("text"))
            key = hashlib.sha256(json.dumps([r["number"], who, str(n.get("date")), text]).encode("utf-8")).hexdigest()[:16]
            if key in done or not ORDER.sub("", text).strip() or who.lower() == me.lower() or who.lower().endswith("[bot]"):
                continue
            if there is None:                                # schon von Hand hineinkopiert?
                there = _talked(c)
            if " ".join(text.split()) not in there:
                out[key] = Answer(key, r, c, who, day(n.get("date")), text)
    return sorted(out.values(), key=lambda a: (a.day[6:], a.day[3:5], a.day[:2], a.row["number"]), reverse=True)


def why_none(rows: list[dict], known: list[cs.Case], done, me: str = "", ideas: list[cs.Case] = ()) -> str:
    """Warum „Antworten“ leer ist, mit Zahlen: So ist zu sehen, dass nichts übersehen wurde."""
    team = [(r, n) for r in rows if r.get("kind") in HEARD and isinstance(r.get("notes"), list) for n in r["notes"] if isinstance(n, dict) and n.get("team") is True]
    if not team:
        return "Im Berichte-Repo hat noch niemand aus dem Team etwas geschrieben."
    own = [(r, n) for r, n in team if me and " ".join(online.text(n.get("by"), 40).split()).lower() == me.lower()]
    rest = [(r, n) for r, n in team if (r, n) not in own]
    strange = sum(mine(r, known, ideas) is None for r, n in rest)
    return " ".join(tr(x) for x in (f"Keine neue Antwort. Nachgesehen: {len(team)} Kommentare aus dem Team.", f"Von dir selbst: {len(own)}." if own else "",
                                    f"Zu Berichten und Vorschlägen, die nicht von hier sind: {strange}." if strange else "", f"Schon im Verlauf, abgelehnt oder nur ein Befehl: {len(rest) - strange}." if len(rest) > strange else "") if x)


def _talked(c: cs.Case) -> set[str]:
    try:
        return {" ".join(x["q"].split()) for x in devtalk.clean(json.loads(c.file.read_text(encoding="utf-8")).get("talk" if c.kind else "dialog"))}
    except (OSError, ValueError, AttributeError):
        return set()


def names(r: dict) -> set[str]:
    """Event-IDs und Schlüssel, um die es im Bericht geht, klein geschrieben."""
    said = "\n".join(online.text(r.get(k)) for k in ("title", "summary", "problem", "recent_event"))
    return {n.lower() for n in bugsearch.find_event_ids(said) + bugsearch.find_debug_keys(said)}


REPO, HERE = "repo", "here"                      # nur dort oder nur hier hat sich der Stand geändert


@dataclass
class Differs:
    row: dict
    case: cs.Case
    mine: str
    theirs: str
    both: bool = False                           # haben sich seit dem letzten Abgleich beide Seiten geändert?
    how: str = ""                                # SENT, UNSURE
    settled: bool = False                        # schon entschieden
    side: str = ""                               # REPO, HERE: Nur diese Seite hat sich seit dem gemeinsamen Stand geändert. Leer: beide, oder es gab nie einen

    @property
    def proposal(self) -> str:
        return further(self.mine, self.theirs)


@dataclass
class Overview:
    new: list[tuple[dict, str]] = field(default_factory=list)          # (Bericht, Hinweis)
    newer: list[Differs] = field(default_factory=list)                 # nur im Repo geändert: der Stand von dort gilt
    differs: list[Differs] = field(default_factory=list)               # beide geändert, oder kein gemeinsamer Stand bekannt: Das entscheidet der Mensch
    ahead: list[Differs] = field(default_factory=list)                 # nur hier geändert: bei dir weiter
    settled: list[Differs] = field(default_factory=list)               # schon entschieden, seitdem hat sich keine Seite geändert
    only: list[tuple[cs.Case, str]] = field(default_factory=list)      # (Fall, Hinweis)
    soon: int = 0                                                      # schon gemeldet, die Seite zeigt es nur noch nicht
    rest: int = 0                                                      # Entwürfe, Vorschläge und Archiviertes, die hier nicht zählen

    @property
    def news(self) -> int:
        return len(self.new) + len(self.newer) + len(self.differs)


def compare(rows: list[dict], known: list[cs.Case], decided: dict[str, dict] | None = None, before: dict[str, dict] | None = None, gone: "vanished.Memory | None" = None) -> Overview:
    """gone: gelöschte Berichte, sie stehen in einer eigenen Gruppe. decided: Fall-ID -> {"mine", "theirs"}, bei welchen Ständen der Tester schon entschieden hat. before: Fall-ID -> der letzte gemeinsame Stand (Store.base)."""
    out, decided, met = Overview(), decided or {}, set()
    bugs = [r for r in rows if r.get("kind") == "bug"]
    met |= {c.id for r in rows if r.get("kind") == "suggestion" and (c := pullcase.same(r, known))}      # dort inzwischen ein Vorschlag: fehlt nicht, und sein Status zählt anders
    for r in sorted(bugs, key=lambda r: -r["number"]):
        c = pullcase.same(r, known)
        if c is None:
            about = names(r)
            like = next((x for x in known if not x.kind and about & x.names.keys()), None)
            out.new.append((r, like.title if like else ""))
            continue
        met.add(c.id)
        mine, theirs = c.status, status(r)
        if mine != theirs and _told(decided, f"{c.id} {KIND}", SUGGESTION, BUG) != SENT:      # eben erst dort als Vorschlag gekennzeichnet, die Seite zeigt es noch nicht
            was, how = (before or {}).get(c.id) or {}, _told(decided, c.id, mine, theirs)
            here, there = bool(was) and was.get("mine") != mine, was.get("theirs") != theirs if was else (mine, theirs) == ("gemeldet", cs.SEEN)      # „angesehen“ ist nie ein Konflikt
            x = Differs(r, c, mine, theirs, here and there, how or "", how is not None and how != UNSURE, REPO if there and not here else HERE if here and not there else "")
            (out.settled if x.settled else out.differs if x.how == UNSURE else {REPO: out.newer, HERE: out.ahead}.get(x.side, out.differs)).append(x)
    for c in known:
        if c.id in met:
            continue
        if gone and gone.of(c):
            continue
        if c.kind or c.archived or c.status in cs.UNSENT:
            out.rest += 1
            continue
        if c.report:
            out.soon += 1
            continue
        like = next((r for r in bugs if names(r) & c.names.keys()), None)
        out.only.append((c, f"#{like['number']} {online.title(like)}" if like else ""))
    return out


def _told(decided: dict[str, dict], case: str, mine: str, theirs: str) -> str | None:
    """Was bei genau diesen beiden Ständen entschieden wurde: SENT, UNSURE, leer = nur hier behalten. None = noch nichts."""
    d = decided.get(case) or {}
    return str(d.get("sent") or "") if (d.get("mine"), d.get("theirs")) == (mine, theirs) else None


class Store:
    """Merkt sich den letzten Stand, damit „Meldungen“ Nummer und Namen auch ohne Internet zeigt."""

    def __init__(self, file: Path):
        self.file = file
        try:
            d = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        d = d if isinstance(d, dict) else {}
        part = lambda k: d[k] if isinstance(d.get(k), dict) else {}
        self.rights: dict[str, bool] = {}                    # Name bei GitHub -> darf er dort etwas ändern? Nur für diesen Programmlauf
        self.links = {str(k): v for k, v in part("links").items() if isinstance(v, dict) and isinstance(v.get("no"), int)}      # Link -> {no, who, title, names}
        self.decided = {str(k): v for k, v in part("decided").items() if isinstance(v, dict)}
        self.when = str(d.get("when") or "")
        self.tested = [v for v in d.get("tested") or [] if isinstance(v, str)] if isinstance(d.get("tested"), list) else []      # Versionen der Beta
        self.published = [v for v in d.get("published") or [] if isinstance(v, str)] if isinstance(d.get("published"), list) else []      # Versionen der öffentlichen Fassung
        self.rows: list[dict] = []                           # die ganze Liste vom letzten Laden, nur für diesen Programmlauf (tasks.py)
        self.rows_at = -1e9                                  # wann das war, time.monotonic()
        self.me = str(d.get("me") or "")                     # Name bei GitHub von der letzten Anmeldung, damit eigene Kommentare auch ohne sie erkannt werden
        self.heard = {str(x) for x in d["heard"]} if isinstance(d.get("heard"), list) else set()      # Kommentare, die erledigt sind
        self.sent = {str(k): v for k, v in part("sent").items() if isinstance(v, (int, float))}      # Fall-ID -> wann der eigene Status zuletzt hinausging, siehe statusnow.calm
        self.pool = {str(k): v for k, v in part("pool").items() if isinstance(v, dict) and isinstance(v.get("at"), (int, float)) and isinstance(v.get("what"), str)}      # eben in den Testpool Gesendetes, siehe pool.known
        self.listed = {n for n in d["listed"] if isinstance(n, int)} if isinstance(d.get("listed"), list) else {v["no"] for v in self.links.values()}      # alles, wofür es eine Seite gibt, auch Testpläne
        self.gone = vanished.Memory(part("gone"))            # im Repo gelöschte Berichte
        self.last = {str(k): v for k, v in part("last").items() if isinstance(v, dict)}      # Fall-ID -> beide Stände beim letzten Abgleich, auch wenn niemand entschieden hat
        self.base = {str(k): v for k, v in part("base").items() if isinstance(v, dict)} or {k: v for k, v in self.last.items() if v.get("mine") == v.get("theirs")}      # Fall-ID -> letzter gemeinsamer Stand: beide Seiten gleich, oder der Mensch hat entschieden. Nur daran zeigt sich, welche Seite sich geändert hat

    changed = 0                                              # zählt mit, damit „Meldungen“ weiß, ob sich etwas geändert hat

    def save(self):
        self.changed += 1
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            new = self.file.with_suffix(".tmp")
            new.write_text(json.dumps({"when": self.when, "published": self.published, "tested": self.tested, "links": self.links, "decided": self.decided, "last": self.last, "base": self.base, "gone": self.gone.rows, "sent": self.sent, "pool": self.pool, "me": self.me, "heard": sorted(self.heard), "listed": sorted(self.listed)}, ensure_ascii=False, indent=1), encoding="utf-8")
            new.replace(self.file)
        except OSError:                                      # dann gilt es nur bis zum Schließen
            pass

    def take(self, rows: list[dict], when: str):
        self.links, self.when = {}, when
        self.rows, self.rows_at = rows, time.monotonic()
        self.listed = {r["number"] for r in rows}
        for r in rows:
            if r.get("kind") in ("bug", "suggestion"):       # ein Fall, der dort inzwischen ein Vorschlag ist, steht trotzdem dort
                got = {"no": r["number"], "who": " ".join(online.text(r.get("reporter"), 40).split()), "title": online.title(r), "names": sorted(names(r))[:20], "status": status(r), "raw": online.text(r.get("status"), 40), "kind": r["kind"],
                       "severity": online.text(r.get("severity"), 20).lower(), "tags": [online.text(t, 40) for t in r["tags"][:12] if isinstance(t, str)] if isinstance(r.get("tags"), list) else []} | ({"bot": True} if r.get("bot") is True else {})      # bot: aus Discord übernommen, dort steht der Name von Discord
                for link in {pullcase.address(r), pullcase.link_of(r)}:
                    self.links[flat(link)] = got
        self.save()

    def of(self, c: cs.Case) -> dict | None:
        """Was das Repo zu diesem Fall kennt."""
        return next((self.links[k] for x in (c.report, c.link) if x and (k := flat(x)) in self.links), None)

    def like(self, about: set[str], link: str = "") -> dict | None:
        """Bericht mit demselben Event oder Schlüssel, aber einem anderen Beitrag."""
        if link and flat(link) in self.links:
            return None
        return next((v for v in self.links.values() if about & set(v.get("names") or ())), None)

    def seen(self, rows: list[dict], known: list[cs.Case]):
        """Beide Stände merken. Als gemeinsamer gilt er nur, wenn beide gleich sind: Laden allein entscheidet nichts."""
        for r in rows:
            if r.get("kind") == "bug" and (c := pullcase.same(r, known)):
                self.last[c.id] = now = {"mine": c.status, "theirs": status(r)}
                if now["mine"] == now["theirs"]:
                    self.base[c.id] = now
        self.save()

    def told(self, case: str, mine: str, theirs: str) -> str | None:
        return _told(self.decided, case, mine, theirs)

    def decide(self, case: str, mine: str, theirs: str, sent: str = ""):
        if sent == SENT and not case.endswith(f" {KIND}"):
            self.sent[case] = time.time()
        sent = sent or (SENT if self.told(case, mine, theirs) == SENT else "")      # was hinausging, bleibt gemerkt
        self.decided[case] = {"mine": mine, "theirs": theirs} | ({"sent": sent} if sent else {})
        if not case.endswith(f" {KIND}") and sent != UNSURE:
            self.base[case] = {"mine": mine, "theirs": theirs}
        self.save()

    def forget(self, case: str):
        if self.decided.pop(case, None) is not None:
            self.save()


def fetch() -> tuple[list[dict], str]:
    """(alle Berichte, von wann die Seite ist)"""
    heads: dict = {}
    rows = online.fetch(heads)
    try:
        when = parsedate_to_datetime(heads.get("Last-Modified", "")).astimezone().strftime("%d.%m.%Y %H:%M")
    except (TypeError, ValueError):
        when = ""
    return rows, when


def editions_known(app, get=online.versions, switch=online.discord_wanted) -> None:
    """Welche Versionen sind veröffentlicht, und wird Discord noch benutzt? Still, neben dem Abgleich. Klappt es nicht, gilt das vom letzten Mal."""
    def work():
        there = switch()
        if there is not None:
            app.q.put(("callback", lambda: app.discord_for_all(there)))
        try:
            got = get()
        except online.NotThere:
            return

        def keep():
            public, beta = got
            if public and got != (app.repo.published, app.repo.tested):
                app.repo.published, app.repo.tested = public, beta
                whichmod.know(public, beta)
                app.repo.save()
            app.ask_what_it_is()
        app.q.put(("callback", keep))
    threading.Thread(target=work, daemon=True).start()


def asked(app) -> set[str]:
    """Eigene Fälle, bei denen der Bericht im Repo auf „Rückfrage“ steht. So merkt es auch, wer nie abgleicht. Antwortet der Melder dort, stellt das Repo ihn selbst wieder um."""
    return {c.id for c in app.known_cases if not c.kind and not c.archived and (c.sent or c.belongs or not c.report) and (r := app.repo.of(c)) and r.get("kind") == "bug" and r.get("raw") == "question"}


def collect(app, case: str) -> int:
    """Was das Team zu diesem Fall geschrieben hat, in seinen Verlauf. Dasselbe wie „In den Verlauf“ im Abgleich, nur für einen Fall und ohne das Fenster."""
    got = [a for a in answers(app.repo.rows, app.known_cases, app.repo.heard, app.repo.me) if a.case.id == case and not a.case.kind]
    ok = [a.id for a in reversed(got) if app.talk_from(case, a.who, a.text, a.day, show=False)]
    if ok:
        app.repo.heard |= set(ok)
        app.repo.save()
        app.refresh_cases()
    return len(ok)


def own_ideas(app) -> list[cs.Case]:
    import suggest
    return suggest.listed(app.SUGGESTIONS)


def at_start(app, get=fetch):
    """Nur mit der Einstellung: still nachsehen und die Zahl an den Knopf schreiben. Ohne Internet passiert nichts."""
    def work():
        try:
            rows, when = get()
        except online.NotThere:
            return
        app.q.put(("callback", lambda: _quietly(app, rows, when)))
    threading.Thread(target=work, daemon=True).start()


def _quietly(app, rows: list[dict], when: str) -> None:
    import statusnow
    app.repo.take(rows, when)
    vanished.at_start(app, rows)
    statusnow.adopt(app)
    app.repo.seen(rows, app.known_cases)                     # ab hier ist bekannt, was als gleich galt. Nur so fällt die nächste Änderung dort auf
    app.cases_page.fill()
    app.cases_page.show_news(compare(rows, app.known_cases, app.repo.decided, app.repo.base).news + len(answers(rows, app.known_cases, app.repo.heard, app.repo.me, own_ideas(app))) + len(app.repo.gone.open(app.known_cases)))


class Part(ttk.Frame):
    """Eine Zeile mit Anzahl, die sich aufklappen lässt. Darunter liegt page."""

    def __init__(self, parent, name: str, changed):
        super().__init__(parent)
        self.name, self.changed, self.n, self.open = name, changed, 0, False
        self.part_name = name                                # im Protokoll steht, wo etwas geschah
        self.row = ttk.Frame(self)
        self.row.pack(fill="x", pady=1)
        self.btn = tip(ttk.Button(self.row, command=self.turn), "Klappt die Liste auf oder zu.")
        self.btn.pack(side="left")
        self.page = ttk.Frame(self, padding=(12, 6, 0, 8))

    def turn(self, open_: bool | None = None):
        self.open = not self.open if open_ is None else open_
        self.page.pack(fill="both", expand=True) if self.open else self.page.pack_forget()
        self.show(self.n)
        self.changed()

    def show(self, n: int, always: bool = False) -> bool:
        """Leeres fehlt ganz. Ergebnis: Ist sie zu sehen?"""
        self.n = n
        self.btn.configure(text=("▾ " if self.open else "▸ ") + f"{tr(self.name)}: {n}")
        self.pack(fill="x") if n or always else self.pack_forget()
        return bool(n or always)


AUTO = "repo_auto"                               # Einstellung: neuere Stände aus dem Repo von selbst übernehmen


class Window(tk.Toplevel):
    def __init__(self, app, get=fetch, account: signin.Account | None = None, ask=vanished.check, parent=None):
        """parent: Fenster darunter, wenn app nicht das Werkzeug selbst ist (practice.py). ask: sieht bei GitHub nach einem einzelnen Bericht, siehe vanished.check"""
        super().__init__(parent or app)
        self.ask = ask
        self.app, self.get, self.rows, self.busy, self.later = app, get, [], False, set()
        self.account = account or signin.Account()
        self.undone: list[tuple] = []                        # (Fall, Stand davor), zum Zurücknehmen
        self.data = Overview()
        self.title("Mit dem Berichte-Repo abgleichen")
        s = app.scale
        places.remember(app, self, "reposync", (int(1040 * s), int(600 * s)))
        self.minsize(int(640 * s), int(400 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        top = self.top = ttk.Frame(f)
        top.pack(fill="x", pady=(0, 6))
        self.btn_again = ttk.Button(top, text="🔄 Neu laden", command=self.load)
        self.btn_again.pack(side="right", anchor="n")
        self.lbl = app._wrapped(ttk.Label(top))
        self.lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.told = app._wrapped(ttk.Label(low, style="Muted.TLabel"))
        self.told.pack(side="left", fill="x", expand=True)
        self.row_undo = ttk.Frame(f)                         # nur, wenn von selbst übernommen wurde
        self.btn_undo = tip(ttk.Button(self.row_undo, text="↩ Rückgängig", command=self.undo), "Stellt die Stände wieder her, die eben aus dem Repo übernommen wurden.")
        self.btn_undo.pack(side="right", padx=(8, 0))
        self.lbl_undo = app._wrapped(ttk.Label(self.row_undo))
        self.lbl_undo.pack(side="left", fill="x", expand=True)
        self.roll = flow.Scroll(f, s)
        self.roll.pack(fill="both", expand=True)
        self.lbl_even = app._wrapped(ttk.Label(self.roll.body, style="Head.TLabel"))
        self.blocks: dict[str, ttk.Frame] = {}
        self.parts: dict[str, Part] = {}
        for block, text, parts in (("you", "Neu für dich", (("newer", "Stände, die im Repo neuer sind"), ("new", "Neue Berichte im Repo"), ("talk", "Antworten aus dem Team"))),
                                   ("ask", "Bitte entscheiden", (("ask", "Auf beiden Seiten anders"), ("lost", "Im Repo gelöscht"))),
                                   ("own", "Nur bei dir", (("ahead", "Stände, die bei dir weiter sind"), ("only", "Fälle, die im Repo fehlen")))):
            self.blocks[block] = box = ttk.Frame(self.roll.body)
            ttk.Label(box, text=text, style="Head.TLabel").pack(anchor="w", pady=(6, 2))
            for key, name in parts:
                self.parts[key] = Part(box, name, lambda: self.roll.later())
        self.pages = [self.parts[k].page for k in ("new", "ask", "only", "talk")]

        bar = ttk.Frame(self.pages[0])
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_take = ttk.Button(bar, text="Markierte holen", style="Accent.TButton", command=self.take, state="disabled")
        self.btn_take.pack(side="left")
        self.btn_still = tip(ttk.Button(bar, text="Noch aktuell? …", command=lambda: self.still([int(i) for i in self.new.selection()]), state="disabled"), "Haben sich die Stellen, die der Bericht nennt, in deiner Fassung der Mod geändert? Nur ein Vergleich, ohne KI.")
        self.btn_still.pack(side="left", padx=6)
        import uptodate                                      # erst hier: uptodate braucht dieses Modul
        self.btn_still_all = tip(ttk.Button(self.top, text=uptodate.all_label(app.cfg), command=lambda: self.still(None)), "Prüft alle offenen Berichte im Repo auf einmal: Bei welchen hat sich die Stelle geändert? Dort lohnt sich ein Nachtest.")
        self.btn_still_all.pack(side="right", padx=6, anchor="n")
        app._wrapped(ttk.Label(self.pages[0], text="Geholte werden eigene Fälle. Der Text stammt von anderen.", style="Muted.TLabel")).pack(side="bottom", fill="x", pady=(6, 0))
        self.new = app._tree(self.pages[0], (("no", "Repo-Nr.", 75, False), ("title", "Titel", 330, True), ("edition", "Fassung", 130, False), ("version", "Mod-Version", 110, False), ("who", "Von", 110, False), ("day", "Datum", 95, False),
                                             ("status", "Status", 150, False), ("like", "Vielleicht dasselbe wie", 230, True)), name="repo-new", picks=("edition", "version", "who", "status"), count=True)

        bar = ttk.Frame(self.pages[1])
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_theirs = ttk.Button(bar, text="Der vom Repo", command=lambda: self.decide(THEIRS), state="disabled")
        self.btn_mine = ttk.Button(bar, text="Nur hier behalten", command=lambda: self.decide(MINE), state="disabled")
        self.btn_later = ttk.Button(bar, text="Später", command=self.put_off, state="disabled")
        self.btn_post = ttk.Button(bar, text="↗ Beitrag", command=self.post, state="disabled")
        for b in (self.btn_theirs, self.btn_mine, self.btn_later):
            b.pack(side="left", padx=(0, 6))
        self.btn_push = ttk.Button(bar, text="🌐 Meinen ins Repo geben …", command=self.push, state="disabled")
        self.btn_push.pack(side="left", padx=(6, 0))
        self.btn_post.pack(side="right")
        self.var_settled = tk.BooleanVar(self)
        ttk.Checkbutton(bar, text="Schon entschiedene zeigen", variable=self.var_settled, command=self.fill).pack(side="right", padx=8)
        app._wrapped(ttk.Label(self.pages[1], style="Muted.TLabel", text="Hier haben sich beide Seiten geändert, oder das Werkzeug kennt noch keinen gemeinsamen Stand. Vorschlag ist der weitere von beiden. „Nur hier behalten“ ändert im Repo nichts, das Werkzeug fragt danach erst wieder, "
                              "wenn sich eine Seite ändert.")).pack(side="bottom", fill="x", pady=(6, 0))
        self.differs = app._tree(self.pages[1], (("no", "Repo-Nr.", 75, False), ("title", "Titel", 330, True), ("mine", "Bei dir", 170, False), ("since", "zuletzt geändert", 115, False), ("theirs", "Im Repo", 170, False), ("when", "seit", 95, False),
                                                 ("hint", "Vorschlag", 120, False)), name="repo-status", picks=("mine", "theirs", "hint"), count=True)

        columns = (("no", "Repo-Nr.", 75, False), ("title", "Titel", 360, True), ("mine", "Bei dir", 170, False), ("since", "zuletzt geändert", 115, False), ("theirs", "Im Repo", 170, False), ("when", "seit", 95, False))
        part = self.parts["newer"]
        self.btn_adopt = tip(ttk.Button(part.row, text="Alle übernehmen", style="Accent.TButton", command=lambda: self.adopt()), "Setzt bei dir den Stand, den das Repo hat. Texte, Notizen und Bilder deiner Fälle bleiben, wie sie sind.")
        self.btn_adopt.pack(side="left", padx=8)
        bar = ttk.Frame(part.page)
        bar.pack(side="bottom", fill="x", pady=(6, 0))
        self.btn_adopt_some = tip(ttk.Button(bar, text="Markierte übernehmen", command=lambda: self.adopt(self.of(self.newer, self.data.newer))), "Nur die markierten Zeilen.")
        self.btn_adopt_some.pack(side="left")
        self.btn_refuse = tip(ttk.Button(bar, text="Meinen behalten", command=lambda: self.decide(MINE, self.of(self.newer, self.data.newer))), "Bei dir bleibt dein Stand. Im Repo ändert sich nichts.")
        self.btn_refuse.pack(side="left", padx=6)
        self.newer = app._tree(part.page, columns, name="repo-newer", picks=("mine", "theirs"))
        self.var_auto = tk.BooleanVar(self, bool(app.cfg.get(AUTO)))
        box = tip(ttk.Checkbutton(bar, text="Neuere Stände aus dem Repo von selbst übernehmen", variable=self.var_auto, command=lambda: app.set_option(AUTO, self.var_auto.get())), "Beim nächsten Abgleich geht es dann ohne Klick, mit „Rückgängig“. Ins Repo schreibt das Werkzeug nie von selbst.")
        box.pack(side="right")
        part = self.parts["ahead"]
        bar = ttk.Frame(part.page)
        bar.pack(side="bottom", fill="x", pady=(6, 0))
        self.btn_give = tip(ttk.Button(bar, text="🌐 Meinen ins Repo geben …", command=lambda: self.push(self.of(self.ahead, self.data.ahead) or self.data.ahead)), "Öffnet die Vorschau für die markierten, ohne Markierung für alle. Gesendet wird erst dort und nach einem Ja.")
        self.btn_give.pack(side="left")
        self.ahead = app._tree(part.page, columns, name="repo-ahead", picks=("mine", "theirs"))

        bar = ttk.Frame(self.pages[2])
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_open = ttk.Button(bar, text="Fall öffnen", command=self.open_case, state="disabled")
        self.btn_open.pack(side="left")
        self.btn_tell = ttk.Button(bar, text="🌐 Melden …", command=self.tell, state="disabled")
        self.btn_tell.pack(side="left", padx=6)
        self.btn_all = ttk.Button(bar, text="🌐 Alle fehlenden melden …", command=self.tell_all, state="disabled")
        if outlets.discord():                                # meldet Fälle nach, die nur in Discord stehen
            self.btn_all.pack(side="left")
        self.btn_files = ttk.Button(bar, command=self.files)      # nur, wenn bei einem Bericht noch Dateien fehlen
        self.lbl_rest = app._wrapped(ttk.Label(bar, style="Muted.TLabel"))
        self.lbl_rest.pack(side="left", fill="x", expand=True, padx=8)
        self.only = app._tree(self.pages[2], (("title", "Titel", 380, True), ("status", "Status", 165, False), ("day", "Angelegt", 95, False), ("like", "Vielleicht dasselbe wie", 300, True)), name="repo-only", picks=("status",), count=True)

        self.told_me: list[Answer] = []
        bar = ttk.Frame(self.pages[3])
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_hear = tip(ttk.Button(bar, text="💬 In den Verlauf legen", style="Accent.TButton", command=self.hear, state="disabled"), "In den Verlauf mit dem Entwickler am Fall. Der Status ändert sich dadurch nicht.")
        self.btn_skip = tip(ttk.Button(bar, text="Nicht nötig", command=lambda: self.heard([a.id for a in self.picked()]), state="disabled"), "Der Kommentar kommt hier nicht wieder. Im Repo bleibt er stehen.")
        self.btn_there = ttk.Button(bar, text="↗ Bericht", command=lambda: self.app.report_page.show_post(pullcase.address(self.picked()[0].row)), state="disabled")
        self.btn_hear.pack(side="left", padx=(0, 6))
        self.btn_skip.pack(side="left")
        self.btn_there.pack(side="right")
        postlink.both_ways(app, self.btn_there, lambda: pullcase.address(got[0].row) if (got := self.picked()) else "")
        self.lbl_me = app._wrapped(ttk.Label(self.pages[3], style="Muted.TLabel"))
        self.lbl_me.pack(side="bottom", fill="x", pady=(6, 0))
        self.box = app._textbox(self.pages[3], height=6, mono=False)
        self.box.master.pack(side="bottom", fill="both", expand=True, pady=(8, 0))
        self.box.bind("<Destroy>", lambda e: self.box in app.texts and app.texts.remove(self.box))
        self.talk = app._tree(self.pages[3], (("no", "Repo-Nr.", 75, False), ("title", "Titel", 270, True), ("who", "Von", 110, False), ("day", "Datum", 95, False), ("art", "Das ist", 170, False), ("text", "Text", 330, True)), name="repo-talk", picks=("who", "art"), count=True)
        self.talk.configure(height=6)
        self.lost = vanished.Page(self.parts["lost"].page, app, self.settled_)
        self.lost.pack(fill="both", expand=True)
        self.new.table.extra = lambda m, row: (r := next((r for r in self.data.new if str(r["number"]) == row), None)) and (got := names(r)) and m.add_command(label=tr(app.COMPARE), command=lambda: app.compare_at(online.title(r), got, no=r["number"], parent=self, get=lambda: (self.rows, "")))
        for t in (self.new, self.newer, self.differs, self.ahead, self.only, self.talk):
            t.log_ids = True                                 # Titel und Namen der Melder bleiben aus dem Protokoll
            t.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.only.bind("<Double-1>", lambda e: self.only.identify_row(e.y) and self.open_case())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.load()

    # ---------- Laden ----------
    def _work(self, job, done):
        self.busy = True
        self.look()

        def run():
            try:
                got, why = job(), ""
            except online.NotThere as exc:
                got, why = None, str(exc)

            def back():
                if self.winfo_exists():
                    self.busy = False
                    done(got, why)
                    self.look()
            self.app.q.put(("callback", back))
        threading.Thread(target=run, daemon=True).start()

    def load(self):
        if not self.busy:
            self.lbl.configure(text="Lade die Berichte …")
            self._work(self.get, self.loaded)

    def loaded(self, got, why: str):
        if got is None:
            self.lbl.configure(text=why)
            return
        self.rows, when = got
        self.app.repo.take(self.rows, when)
        if self.get is fetch:                                # Tests reichen eigene Zeilen herein und gehen nie ins Netz
            editions_known(self.app)
        self.lbl.configure(text="Gelesen wird nur die öffentliche Seite des Berichte-Repos, ohne Anmeldung." + (f" Stand der Seite: {when}." if when else ""))
        self.app.refresh_cases()
        self.app.cases_page.fill()
        vanished.learn(self.app, self.rows, [(x, None) for x in vanished.suspects(self.rows, self.app.known_cases, self.app.repo.last)])
        self.fill()
        d = self.data
        self.app.activity.note("Fall", f"Abgleich mit dem Berichte-Repo: {len(self.rows)} Berichte, {len(d.new)} neu, {len(d.newer) + len(d.differs) + len(d.ahead)} mit anderem Status, {len(d.only)} nur hier")
        self.app.repo.seen(self.rows, self.app.known_cases)
        import statusnow
        newer = [x for x in self.data.newer if not statusnow.calm(self.app, x.case.id)]      # eben selbst geschickt: Die Seite hinkt nach, ihr alter Stand ist nicht neuer
        if self.var_auto.get() and newer and not self.app.locked:
            self.adopt(newer, quiet=True)
        if not any(p.open for p in self.parts.values()):     # das Erste, wozu etwas zu tun ist, steht offen da. „Nur bei dir“ bleibt zu
            if first := next((k for k in ("ask", "newer", "talk", "lost", "new") if self.parts[k].n), ""):
                self.parts[first].turn(True)
        if self.lost.rows:                                   # fehlt etwas: einzeln nachsehen, ob es wirklich gelöscht ist
            rows, known = self.rows, list(self.app.known_cases)
            self.after_idle(lambda: self._work(lambda: vanished.look(self.app.repo, rows, known, self.ask), lambda found, why: (vanished.learn(self.app, rows, found or []), self.fill())))

    def settled_(self, text: str):
        """Nach einer Entscheidung zu einem gelöschten Bericht."""
        self.app.refresh_cases()
        self.app.cases_page.fill()
        self.fill()
        self.told.configure(text=text)

    def fill(self):
        app = self.app
        d = self.data = compare(self.rows, app.known_cases, app.repo.decided, app.repo.base, app.repo.gone)
        d.differs = [x for x in d.differs if x.case.id not in self.later]
        if self.account.login and self.account.login != app.repo.me:
            app.repo.me = self.account.login
            app.repo.save()
        ideas = own_ideas(app)
        self.told_me = answers(self.rows, app.known_cases, app.repo.heard, app.repo.me, ideas)
        for t in (self.new, self.newer, self.differs, self.ahead, self.only, self.talk):
            t.delete(*t.get_children())
            for word in SHOWN:                               # dieselbe Farbe wie das Schild in „Meldungen“ und im Berichte-Repo, nur leiser
                t.tag_configure(f"is {word}", background=look.soft(word, app.pal), foreground=app.pal["fg"])
        for a in self.told_me:
            self.talk.insert("", "end", iid=a.id, values=(f"#{a.row['number']}", (f"💡 {tr('Vorschlag')}: " if a.idea else "") + a.case.title, a.who, a.day, tr(devtalk.ARTS[a.art][0]), " ".join(a.text.split())[:160]))
        self.lbl_me.configure(text=" ".join(tr(x) for x in ("Kommentare von Leuten mit Rechten im Berichte-Repo, zu deinen Fällen und Vorschlägen.", "" if app.repo.me else "Du warst noch nie bei GitHub angemeldet, darum können auch eigene dabei sein.") if x))
        if not self.told_me:
            self.lbl_me.configure(text=why_none(self.rows, app.known_cases, app.repo.heard, app.repo.me, ideas))
        for r, like in d.new:
            self.new.insert("", "end", iid=str(r["number"]), values=(f"#{r['number']}", online.title(r), tr(EDITIONS.get(r.get("edition"), "")), online.text(r.get("mod_version"), 30), " ".join(online.text(r.get("reporter"), 40).split()), day(r.get("created")), shown_status(r), like))
        for x in self.shown():
            hint = "schon abgeschickt" if x.how == SENT else "vielleicht schon abgeschickt" if x.how else "nur hier behalten" if x.settled else BOTH if x.both else x.proposal
            self.differs.insert("", "end", iid=x.case.id, values=(f"#{x.row['number']}", x.case.title, tr(x.mine) or "–", _changed(x.case.file), shown_status(x.row), since(x.row), tr(hint)), tags=(f"is {x.theirs}",))
        for t, rows in ((self.newer, d.newer), (self.ahead, d.ahead)):
            for x in rows:
                t.insert("", "end", iid=x.case.id, values=(f"#{x.row['number']}", x.case.title, tr(x.mine) or "–", _changed(x.case.file), shown_status(x.row), since(x.row)), tags=(f"is {x.theirs}",))
        for c, like in d.only:
            self.only.insert("", "end", iid=c.id, values=(c.title, tr(c.status), c.day, like), tags=(f"is {c.status}",))
        self.lbl_rest.configure(text=" ".join(tr(x) for x in (f"Schon gemeldet, auf der Seite in ein paar Minuten zu sehen: {d.soon}." if d.soon else "", f"Entwürfe, Vorschläge und Archiviertes zählen hier nicht: {d.rest}." if d.rest else "") if x))
        lost = self.lost.fill()
        for t in (self.new, self.newer, self.differs, self.ahead, self.only):
            t.configure(height=min(10, max(3, len(t.get_children()))))
        counts = {"newer": len(d.newer), "new": len(d.new), "talk": len(self.told_me), "ask": len(self.shown()), "lost": lost, "ahead": len(d.ahead), "only": len(d.only)}
        for block, keys in (("you", ("newer", "new", "talk")), ("ask", ("ask", "lost")), ("own", ("ahead", "only"))):
            seen = [self.parts[k].show(counts[k], k == "ask" and bool(d.settled)) for k in keys]
            self.blocks[block].pack(fill="x") if any(seen) else self.blocks[block].pack_forget()
        if not any(counts[k] for k in ("newer", "new", "talk", "ask", "lost")) and self.rows:
            self.lbl_even.configure(text=f"✓ Alles auf demselben Stand, nachgesehen um {time.strftime('%H:%M')} Uhr.")
            self.lbl_even.pack(fill="x", pady=(4, 6), before=next((b for b in self.blocks.values() if b.winfo_manager()), None)) if any(b.winfo_manager() for b in self.blocks.values()) else self.lbl_even.pack(fill="x", pady=(4, 6))
        else:
            self.lbl_even.pack_forget()
        app.cases_page.show_news(d.news + len(self.told_me) + lost)
        if n := sum(bool(c.due) for c in app.known_cases):
            self.btn_files.configure(text=f"📎 Dateien nachreichen ({n}) …")
            self.btn_files.pack(side="left", padx=6, before=self.lbl_rest)
        else:
            self.btn_files.pack_forget()
        self.look()

    def look(self):
        on = lambda ok: "normal" if ok and not self.busy else "disabled"
        sel, busy = self.chosen(), self.app.locked
        self.btn_again.configure(state=on(True))
        self.btn_take.configure(state=on(self.new.selection() and not busy))
        self.btn_still.configure(state=on(self.new.selection()))
        for b in (self.btn_mine, self.btn_theirs, self.btn_later):
            b.configure(state=on(sel and not busy))
        self.btn_adopt.configure(state=on(self.data.newer and not busy))
        for b in (self.btn_adopt_some, self.btn_refuse):
            b.configure(state=on(self.newer.selection() and not busy))
        want = {x.proposal if not x.both else "" for x in sel}
        may = self.app.repo.rights.get(self.account.login) is not False      # steht fest, dass er dort nichts ändern darf, gibt es den Knopf nicht
        if may != bool(self.btn_push.winfo_manager()):
            self.btn_push.pack(side="left", padx=(6, 0)) if may else self.btn_push.pack_forget()
        self.btn_give.configure(state=on(may and self.data.ahead and not busy))
        self.btn_push.configure(state=on(any(x.mine in SHOWN for x in sel) and not busy))
        self.btn_theirs.configure(style="Accent.TButton" if want == {THEIRS} else "TButton")
        self.btn_mine.configure(style="Accent.TButton" if want == {MINE} else "TButton")
        self.btn_post.configure(state=on(len(sel) == 1))
        self.btn_open.configure(state=on(len(self.only.selection()) == 1 and not busy))
        self.btn_tell.configure(state=on(self.only.selection() and not busy))
        self.btn_all.configure(state=on(self.posts() and not busy))
        self.lost.look(self.busy)
        got = self.picked()
        self.btn_hear.configure(state=on(got and not busy))
        self.btn_skip.configure(state=on(got))
        self.btn_there.configure(state=on(len(got) == 1))
        if (text := "\n\n———\n\n".join(f"{a.who}, {a.day}:\n{a.text}" for a in got)) != self.box.get("1.0", "end-1c"):
            self.app._set_text(self.box, text)

    def chosen(self) -> list[Differs]:
        marked = set(self.differs.selection())
        return [x for x in self.shown() if x.case.id in marked]

    def shown(self) -> list[Differs]:
        return self.data.differs + (self.data.settled if self.var_settled.get() else [])

    # ---------- Antworten ----------
    def picked(self) -> list[Answer]:
        marked = set(self.talk.selection())
        return [a for a in self.told_me if a.id in marked]

    def hear(self):
        """In den Verlauf am Fall, älteste zuerst."""
        app, ok = self.app, []
        got = self.picked()
        if app.locked:
            return
        for a in reversed(got):
            if self._to_idea(a) if a.case.kind else app.talk_from(a.case.id, a.who, a.text, a.day, show=False):
                ok.append(a.id)
        self.heard(ok)
        self.told.configure(text="1 Nachricht steht jetzt im Verlauf." if len(ok) == 1 else f"{len(ok)} Nachrichten stehen jetzt im Verlauf.")

    def _to_idea(self, a: Answer) -> bool:
        """Zu einem eigenen Vorschlag: Die Nachricht steht dann in seinem Fenster unter „💬 Antworten“."""
        import suggest
        return suggest.answered(self.app, a.case.file, devtalk.message(a.text, a.who, a.day))

    def heard(self, ids: list[str]):
        self.app.repo.heard |= set(ids)
        self.app.repo.save()
        self.app.refresh_cases()
        self.fill()

    # ---------- Neu im Repo ----------
    def still(self, numbers: list[int] | None):
        import uptodate
        if numbers and len(numbers) == 1:
            return self.app.compare_at("", no=numbers[0], parent=self, get=lambda: (self.rows, ""))
        return uptodate.Window(self.app, self, numbers, lambda: (self.rows, ""))      # schon geladen, noch einmal muss es nicht sein

    def take(self):
        """Markierte als eigene Fälle anlegen. Anhänge erst nach einer Frage für alle zusammen."""
        marked = {int(i) for i in self.new.selection()}
        rows = [r for r, _ in self.data.new if r["number"] in marked]
        if not rows or self.busy or self.app.locked:
            return
        self.told.configure(text="Sehe nach, welche Anhänge es gibt …")

        def job():
            found = [(r, pullcase.parts(r)[0]) for r in rows]
            pullcase.measure([p for _, ps in found for p in ps][:40])
            return found
        self._work(job, self._ask_files)

    def _ask_files(self, found, why: str):
        n = sum(len(ps) for _, ps in found)
        size = sum(max(0, p.size) for _, ps in found for p in ps)
        want = bool(n) and messagebox.askyesno("Anhänge laden", f"Zu den gewählten Berichten gehören {n} Anhänge von GitHub, zusammen {num(size / 1_048_576)} MB. Mit laden?\n\nBei „Nein“ kommen die Fälle ohne sie.", parent=self)
        base = self.app.app_dir / "bugreports" / "_anhang"
        self.told.configure(text="Lade die Anhänge …" if want else "")
        self._work(lambda: [(r, *(pullcase.load(ps, base / f"bericht_{r['number']}") if want else ([], []))) for r, ps in found], self._store)

    def _store(self, got, why: str):
        app, made, failed = self.app, 0, []
        for r, files, missing in got:
            failed += missing
            if pullcase.same(r, app.known_cases):            # inzwischen da
                continue
            try:
                app.CASES.mkdir(exist_ok=True)
                f = app.CASES / f"{cs.new_id(app.CASES)}.json"
                caseflow.write(f, pullcase.build(r, files, tags.names(app.cfg)))
                app.activity.note("Fall", pullcase.told(r, f.stem, None, len(files), len(missing), len(pullcase.parts(r)[1])))
                made += 1
            except (OSError, ValueError) as exc:
                failed.append(f"#{r['number']}: {exc}")
        app.refresh_cases()
        app.cases_page.fill()
        self.fill()
        self.told.configure(text=("1 Fall angelegt." if made == 1 else f"{made} Fälle angelegt.") + (f" Nicht geladen: {', '.join(failed)}" if failed else ""))

    # ---------- Anderer Status ----------
    def of(self, tree: ttk.Treeview, rows: list[Differs]) -> list[Differs]:
        """Die markierten dieser Liste."""
        marked = set(tree.selection())
        return [x for x in rows if x.case.id in marked]

    def adopt(self, rows: list[Differs] | None = None, quiet: bool = False):
        """Neuere Stände aus dem Repo gelten auch hier. Nur der Status, sonst nichts. Lässt sich zurücknehmen."""
        rows = self.data.newer if rows is None else rows
        if self.app.locked or not rows:
            return
        before = [(x, x.mine) for x in rows]
        self.decide(THEIRS, rows)
        now = {c.id: c.status for c in self.app.known_cases}
        self.undone = [(x, was) for x, was in before if now.get(x.case.id) == x.theirs]
        if self.undone:
            n = len(self.undone)
            self.lbl_undo.configure(text="1 Stand aus dem Repo übernommen." if n == 1 else f"{n} Stände aus dem Repo übernommen.")
            self.row_undo.pack(fill="x", pady=(0, 6), before=self.roll)

    def undo(self):
        """Wieder wie vorher. Danach stehen sie erneut unter „im Repo neuer“."""
        app = self.app
        if app.locked:
            return
        for x, was in self.undone:
            now = next((c.status for c in app.known_cases if c.id == x.case.id), None)
            if now != x.theirs:                              # inzwischen von Hand geändert: das gilt
                continue
            if x.case.id == app.case_id(create=False):
                app.report_page.set_status(was)
            else:
                cs.write_fields(x.case.file, status=was)
            app.repo.base[x.case.id] = {"mine": was, "theirs": was}
            app.repo.forget(x.case.id)
        app.repo.save()
        self.undone = []
        self.row_undo.pack_forget()
        app.refresh_cases()
        app.cases_page.fill()
        self.fill()

    def decide(self, which: str, sel: list[Differs] | None = None):
        app, failed = self.app, 0
        sel = self.chosen() if sel is None else sel
        for x in sel:
            mine = x.mine
            if which == THEIRS:
                if x.case.id == app.case_id(create=False):   # offener Fall: sonst überschriebe das nächste Speichern den Status
                    app.report_page.set_status(x.theirs)
                elif not cs.write_fields(x.case.file, status=x.theirs):
                    failed += 1
                    continue
                mine = x.theirs
            app.repo.decide(x.case.id, mine, x.theirs)
        app.refresh_cases()
        app.cases_page.fill()
        self.fill()
        self.told.configure(text=" ".join(tr(x) for x in (f"{failed} Fälle ließen sich nicht ändern." if failed else "1 entschieden." if len(sel) == 1 else f"{len(sel)} entschieden.", "Im Repo hat sich nichts geändert." if which == MINE else "") if x))

    def push(self, rows: list[Differs] | None = None):
        """Den eigenen Status öffentlich machen, auch für mehrere. Anmeldung, Rechte und die Rückfrage stehen im nächsten Fenster."""
        import statuspush
        import whose
        rows = self.chosen() if rows is None else rows
        own = [x for x in rows if not whose.strange(self.app, x.case.id)]
        sel = [x for x in own if x.mine in SHOWN]
        if self.busy or self.app.locked:
            return None
        less, alien = len(own) - len(sel), len(rows) - len(own)
        self.told.configure(text=" ".join(tr(x) for x in (f"{less} davon haben einen Status, den das Repo nicht kennt." if less else "", f"{alien} davon zeigen auf den Bericht von jemand anderem, dorthin geht kein Status." if alien else "") if x))
        if not sel:
            return None
        return statuspush.Window(self.app, self, [statuspush.Item(x.case.id, x.row["number"], x.case.title, x.theirs, x.mine) for x in sel], self.account, lambda: self.winfo_exists() and self.fill())

    def put_off(self):
        """Nur für dieses Fenster. Beim nächsten Abgleich steht es wieder da."""
        self.later |= {x.case.id for x in self.chosen()}
        self.fill()

    def post(self):
        if len(sel := self.chosen()) == 1:
            self.app.report_page.show_post(sel[0].case.link or pullcase.address(sel[0].row))

    # ---------- Nur bei dir ----------
    def open_case(self):
        marked = self.only.selection()
        c = next((c for c, _ in self.data.only if marked and c.id == marked[0]), None)
        if c and not self.app.locked:
            self.app.open_case_file(c.file)
            self.app.lift()
            return True
        return False

    def tell(self):
        """Fall öffnen und die Vorschau zeigen. Gemeldet wird erst dort. Bei mehreren eine Liste mit allen."""
        import tellrepo
        if len(marked := set(self.only.selection())) > 1 and not outlets.discord():
            self.told.configure(text="Bitte nur einen Fall auswählen. Jeder wird einzeln gemeldet, mit Vorschau.")
            return
        if len(marked) > 1:
            self.tell_all([c for c in self.posts() if c.id in marked])
            return
        if self.open_case():
            tellrepo.show(self.app)

    def files(self):
        import attach
        attach.Window(self.app, self, self.account)

    def posts(self) -> list[cs.Case]:
        """Was dort fehlt und einen Beitrag im Forum hat."""
        import reportmany
        return reportmany.fitting([c for c, _ in self.data.only])

    def tell_all(self, chosen: list[cs.Case] | None = None):
        import reportmany
        if self.busy or self.app.locked:
            return
        chosen = self.posts() if chosen is None else chosen
        if not chosen:
            self.told.configure(text="Dafür braucht ein Fall den Link zu seinem Beitrag in Discord.")
            return
        reportmany.Window(self.app, self, chosen, self.account)


def _changed(f: Path) -> str:
    try:
        return time.strftime("%d.%m.%Y", time.localtime(f.stat().st_mtime))
    except OSError:
        return ""

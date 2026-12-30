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
WAY = ("", "Entwurf", "bereit", "gemeldet", "bestätigt", "angenommen", "in Entwicklung behoben", cs.RETEST, cs.PARTLY, cs.TESTED, "behoben")
MINE, THEIRS = "meiner", "der vom Repo"
KIND, BUG, SUGGESTION = "Kind: Suggestion", "Fehler", "Vorschlag"      # so schreibt es tools/triage.py im Berichte-Repo
SENT, UNSURE = "yes", "?"                         # steht bei einer Entscheidung, wenn der eigene Status als Kommentar hinausging, oder wenn das unklar ist
BOTH = "beide geändert"
# Status hier -> Name, auf den das Repo in einem Kommentar „Status: …“ hört (labels.json dort). Was fehlt, lässt sich dort nicht setzen
SHOWN = {"gemeldet": "Open", "bestätigt": "Confirmed", "angenommen": "To be Fixed", "in Entwicklung behoben": "Fixed in Dev", cs.RETEST: "Pending Beta Testing", cs.PARTLY: "Partly Fixed", cs.TESTED: "Tester Says Fixed", "behoben": "Fixed", "so gewollt": "Working as Intended",
         "Bedienfehler": "User Error", "abgelehnt": "Rejected"}
EDITIONS = {"beta": "Beta", "release": "Öffentliche Fassung"}


def flat(link: str) -> str:
    return link.rstrip("/").lower()


def status(r: dict) -> str:
    return pullcase.STATUS.get(r.get("status"), "gemeldet")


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


ORDER = re.compile(r"^[^\w\n]{0,6}(?:status|kind|tags?)[^\w\n]{0,6}:.*$", re.I | re.M)      # Zeilen, die nur für das Repo gedacht sind. Den Status zeigt „Anderer Status“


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


@dataclass
class Differs:
    row: dict
    case: cs.Case
    mine: str
    theirs: str
    both: bool = False                           # haben sich seit dem letzten Abgleich beide Seiten geändert?
    how: str = ""                                # SENT, UNSURE
    settled: bool = False                        # schon entschieden

    @property
    def proposal(self) -> str:
        return further(self.mine, self.theirs)


@dataclass
class Overview:
    new: list[tuple[dict, str]] = field(default_factory=list)          # (Bericht, Hinweis)
    differs: list[Differs] = field(default_factory=list)
    settled: list[Differs] = field(default_factory=list)               # schon entschieden, seitdem hat sich keine Seite geändert
    only: list[tuple[cs.Case, str]] = field(default_factory=list)      # (Fall, Hinweis)
    soon: int = 0                                                      # schon gemeldet, die Seite zeigt es nur noch nicht
    rest: int = 0                                                      # Entwürfe, Vorschläge und Archiviertes, die hier nicht zählen

    @property
    def news(self) -> int:
        return len(self.new) + len(self.differs)


def compare(rows: list[dict], known: list[cs.Case], decided: dict[str, dict] | None = None, before: dict[str, dict] | None = None, gone: "vanished.Memory | None" = None) -> Overview:
    """gone: gelöschte Berichte, sie stehen in einer eigenen Gruppe. decided: Fall-ID -> {"mine", "theirs"}, bei welchen Ständen der Tester schon entschieden hat. before: dasselbe vom letzten Abgleich."""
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
            x = Differs(r, c, mine, theirs, bool(was) and was.get("mine") != mine and was.get("theirs") != theirs, how or "", how is not None and how != UNSURE)
            (out.settled if x.settled else out.differs).append(x)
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
        self.me = str(d.get("me") or "")                     # Name bei GitHub von der letzten Anmeldung, damit eigene Kommentare auch ohne sie erkannt werden
        self.heard = {str(x) for x in d["heard"]} if isinstance(d.get("heard"), list) else set()      # Kommentare, die erledigt sind
        self.pool = {str(k): v for k, v in part("pool").items() if isinstance(v, dict) and isinstance(v.get("at"), (int, float)) and isinstance(v.get("what"), str)}      # eben in den Testpool Gesendetes, siehe pool.known
        self.listed = {n for n in d["listed"] if isinstance(n, int)} if isinstance(d.get("listed"), list) else {v["no"] for v in self.links.values()}      # alles, wofür es eine Seite gibt, auch Testpläne
        self.gone = vanished.Memory(part("gone"))            # im Repo gelöschte Berichte
        self.last = {str(k): v for k, v in part("last").items() if isinstance(v, dict)}      # Fall-ID -> beide Stände beim letzten Abgleich

    def save(self):
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            new = self.file.with_suffix(".tmp")
            new.write_text(json.dumps({"when": self.when, "published": self.published, "tested": self.tested, "links": self.links, "decided": self.decided, "last": self.last, "gone": self.gone.rows, "pool": self.pool, "me": self.me, "heard": sorted(self.heard), "listed": sorted(self.listed)}, ensure_ascii=False, indent=1), encoding="utf-8")
            new.replace(self.file)
        except OSError:                                      # dann gilt es nur bis zum Schließen
            pass

    def take(self, rows: list[dict], when: str):
        self.links, self.when = {}, when
        self.listed = {r["number"] for r in rows}
        for r in rows:
            if r.get("kind") in ("bug", "suggestion"):       # ein Fall, der dort inzwischen ein Vorschlag ist, steht trotzdem dort
                got = {"no": r["number"], "who": " ".join(online.text(r.get("reporter"), 40).split()), "title": online.title(r), "names": sorted(names(r))[:20], "status": status(r), "kind": r["kind"]} | ({"bot": True} if r.get("bot") is True else {})      # bot: aus Discord übernommen, dort steht der Name von Discord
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
        """Beide Stände merken. Beim nächsten Mal zeigt sich, ob sich seitdem eine Seite geändert hat oder beide."""
        for r in rows:
            if r.get("kind") == "bug" and (c := pullcase.same(r, known)):
                self.last[c.id] = {"mine": c.status, "theirs": status(r)}
        self.save()

    def told(self, case: str, mine: str, theirs: str) -> str | None:
        return _told(self.decided, case, mine, theirs)

    def decide(self, case: str, mine: str, theirs: str, sent: str = ""):
        sent = sent or (SENT if self.told(case, mine, theirs) == SENT else "")      # was hinausging, bleibt gemerkt
        self.decided[case] = {"mine": mine, "theirs": theirs} | ({"sent": sent} if sent else {})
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
        app.q.put(("callback", lambda: (app.repo.take(rows, when), vanished.at_start(app, rows), app.cases_page.fill(), app.cases_page.show_news(compare(rows, app.known_cases, app.repo.decided).news + len(answers(rows, app.known_cases, app.repo.heard, app.repo.me, own_ideas(app))) + len(app.repo.gone.open(app.known_cases))))))
    threading.Thread(target=work, daemon=True).start()


class Window(tk.Toplevel):
    def __init__(self, app, get=fetch, account: signin.Account | None = None, ask=vanished.check):
        """ask: sieht bei GitHub nach einem einzelnen Bericht, siehe vanished.check"""
        super().__init__(app)
        self.ask = ask
        self.app, self.get, self.rows, self.busy, self.later = app, get, [], False, set()
        self.account, self.before = account or signin.Account(), dict(app.repo.last)
        self.data = Overview()
        self.title("Mit dem Berichte-Repo abgleichen")
        s = app.scale
        places.remember(app, self, "reposync", (int(1040 * s), int(600 * s)))
        self.minsize(int(640 * s), int(400 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        top = ttk.Frame(f)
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
        self.nb = ttk.Notebook(f)
        self.nb.pack(fill="both", expand=True)
        self.pages = [ttk.Frame(self.nb, padding=(0, 8, 0, 0)) for _ in range(4)]
        for p, name in zip(self.pages, ("Neu im Repo", "Anderer Status", "Nur bei dir", "Antworten")):
            self.nb.add(p, text=name)                        # die Anzahl kommt mit fill dazu

        bar = ttk.Frame(self.pages[0])
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_take = ttk.Button(bar, text="Markierte holen", style="Accent.TButton", command=self.take, state="disabled")
        self.btn_take.pack(side="left")
        self.btn_still = tip(ttk.Button(bar, text="Noch aktuell? …", command=lambda: self.still([int(i) for i in self.new.selection()]), state="disabled"), "Haben sich die Stellen, die der Bericht nennt, in deiner Fassung der Mod geändert? Nur ein Vergleich, ohne KI.")
        self.btn_still.pack(side="left", padx=6)
        self.btn_still_all = tip(ttk.Button(bar, text="Alle offenen gegen meine Fassung prüfen …", command=lambda: self.still(None)), "Dasselbe für alle offenen Berichte im Repo, auch wenn du sie nicht geholt hast.")
        self.btn_still_all.pack(side="left")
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
        app._wrapped(ttk.Label(self.pages[1], style="Muted.TLabel", text="Vorschlag ist der weitere Stand. Steht dort nichts, schließen sich die beiden aus. Ohne Klick ändert sich nichts. „Nur hier behalten“ ändert im Repo nichts, das Werkzeug fragt danach erst wieder, "
                              "wenn sich eine Seite ändert.")).pack(side="bottom", fill="x", pady=(6, 0))
        self.differs = app._tree(self.pages[1], (("no", "Repo-Nr.", 75, False), ("title", "Titel", 330, True), ("mine", "Bei dir", 170, False), ("since", "zuletzt geändert", 115, False), ("theirs", "Im Repo", 170, False), ("when", "seit", 95, False),
                                                 ("hint", "Vorschlag", 120, False)), name="repo-status", picks=("mine", "theirs", "hint"), count=True)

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
        self.btn_hear = tip(ttk.Button(bar, text="💬 In den Verlauf legen", style="Accent.TButton", command=self.hear, state="disabled"), "In den Verlauf mit dem Entwickler am Fall. Der Status ändert sich dadurch nicht")
        self.btn_skip = tip(ttk.Button(bar, text="Nicht nötig", command=lambda: self.heard([a.id for a in self.picked()]), state="disabled"), "Der Kommentar kommt hier nicht wieder. Im Repo bleibt er stehen")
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
        self.lost = vanished.Page(self.nb, app, self.settled_)
        self.nb.add(self.lost, text="Im Repo gelöscht", state="hidden")      # nur zu sehen, wenn es etwas gibt
        self.new.table.extra = lambda m, row: (r := next((r for r in self.data.new if str(r["number"]) == row), None)) and (got := names(r)) and m.add_command(label=tr(app.COMPARE), command=lambda: app.compare_at(f"#{r['number']} {online.title(r)}", got))
        for t in (self.new, self.differs, self.only, self.talk):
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
        self.app.activity.note("Fall", f"Abgleich mit dem Berichte-Repo: {len(self.rows)} Berichte, {len(d.new)} neu, {len(d.differs)} mit anderem Status, {len(d.only)} nur hier")
        self.app.repo.seen(self.rows, self.app.known_cases)
        self.nb.select(3 if self.told_me else next((i for i, x in enumerate((self.data.new, self.data.differs, self.data.only)) if x), 4 if self.lost.rows else 0))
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
        d = self.data = compare(self.rows, app.known_cases, app.repo.decided, self.before, app.repo.gone)
        d.differs = [x for x in d.differs if x.case.id not in self.later]
        if self.account.login and self.account.login != app.repo.me:
            app.repo.me = self.account.login
            app.repo.save()
        ideas = own_ideas(app)
        self.told_me = answers(self.rows, app.known_cases, app.repo.heard, app.repo.me, ideas)
        for t in (self.new, self.differs, self.only, self.talk):
            t.delete(*t.get_children())
        for a in self.told_me:
            self.talk.insert("", "end", iid=a.id, values=(f"#{a.row['number']}", (f"💡 {tr('Vorschlag')}: " if a.idea else "") + a.case.title, a.who, a.day, tr(devtalk.ARTS[a.art][0]), " ".join(a.text.split())[:160]))
        self.lbl_me.configure(text=" ".join(tr(x) for x in ("Kommentare von Leuten mit Rechten im Berichte-Repo, zu deinen Fällen und Vorschlägen.", "" if app.repo.me else "Du warst noch nie bei GitHub angemeldet, darum können auch eigene dabei sein.") if x))
        if not self.told_me:
            self.lbl_me.configure(text=why_none(self.rows, app.known_cases, app.repo.heard, app.repo.me, ideas))
        for r, like in d.new:
            self.new.insert("", "end", iid=str(r["number"]), values=(f"#{r['number']}", online.title(r), tr(EDITIONS.get(r.get("edition"), "")), online.text(r.get("mod_version"), 30), " ".join(online.text(r.get("reporter"), 40).split()), day(r.get("created")), tr(status(r)), like))
        for x in self.shown():
            hint = "schon abgeschickt" if x.how == SENT else "vielleicht schon abgeschickt" if x.how else "nur hier behalten" if x.settled else BOTH if x.both else x.proposal
            self.differs.insert("", "end", iid=x.case.id, values=(f"#{x.row['number']}", x.case.title, tr(x.mine) or "–", _changed(x.case.file), tr(x.theirs), since(x.row), tr(hint)))
        for c, like in d.only:
            self.only.insert("", "end", iid=c.id, values=(c.title, tr(c.status), c.day, like))
        for i, (name, n) in enumerate((("Neu im Repo", len(d.new)), ("Anderer Status", len(d.differs)), ("Nur bei dir", len(d.only)), ("Antworten", len(self.told_me)))):
            self.nb.add(self.pages[i], text=f"{name} ({n})")
        self.lbl_rest.configure(text=" ".join(tr(x) for x in (f"Schon gemeldet, auf der Seite in ein paar Minuten zu sehen: {d.soon}." if d.soon else "", f"Entwürfe, Vorschläge und Archiviertes zählen hier nicht: {d.rest}." if d.rest else "") if x))
        lost = self.lost.fill()
        self.nb.add(self.lost, text=f"Im Repo gelöscht ({lost})", state="normal" if lost else "hidden")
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
        want = {x.proposal if not x.both else "" for x in sel}
        may = self.app.repo.rights.get(self.account.login) is not False      # steht fest, dass er dort nichts ändern darf, gibt es den Knopf nicht
        if may != bool(self.btn_push.winfo_manager()):
            self.btn_push.pack(side="left", padx=(6, 0)) if may else self.btn_push.pack_forget()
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
    def decide(self, which: str):
        app, failed = self.app, 0
        sel = self.chosen()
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

    def push(self):
        """Den eigenen Status öffentlich machen, auch für mehrere. Anmeldung, Rechte und die Rückfrage stehen im nächsten Fenster."""
        import statuspush
        import whose
        own = [x for x in self.chosen() if not whose.strange(self.app, x.case.id)]
        sel = [x for x in own if x.mine in SHOWN]
        if self.busy or self.app.locked:
            return None
        less, alien = len(own) - len(sel), len(self.chosen()) - len(own)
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

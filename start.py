"""
Startseite: „Was möchtest du tun?“ Karten für das Häufigste, passend zur Rolle, darunter „Weitermachen“ und „Wartet auf dich“.

  CARDS    alle Karten mit ihrem Ziel. USUAL: welche davon je Rolle zu sehen sind, in dieser Reihenfolge
  chosen   die eigene Auswahl, sonst die übliche
  waiting  was auf den Menschen wartet, aus den bekannten Fällen
  Card     ein Kasten zum Anklicken, auch mit Tab und Enter
  Page     die Seite
  Adjust   Karten ein- und ausblenden und umsortieren

Die Seite bremst den Start nicht: Gezählt wird nur, was schon geladen ist. Testplan und MIDAS liest sie danach im Hintergrund. Solange eine Zahl nicht bekannt ist, steht dort ein Satz und keine Zahl.
"""
from __future__ import annotations

import threading
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Callable

import cases as cs
import devtalk
import flow
import glance
import lang
import places
import reposync
import role
import tasks
from lang import tr
from tips import tip

KEY = "start_cards"                              # Einstellung: Rolle -> Karten in eigener Reihenfolge


@dataclass(frozen=True)
class Kind:
    name: str
    said: str                                    # was darunter steht, solange keine Zahl bekannt ist
    go: Callable
    expert: bool = False


CARDS: dict[str, Kind] = {
    "report": Kind("🐞 Fehler melden", "Beschreiben, suchen, Bericht", lambda app: app.go_to("bug")),
    "mine": Kind("📋 Meine Meldungen", "Was wurde daraus?", lambda app: app.go_to("cases")),
    "guide": Kind("❓ Kurz erklärt", "In fünf Minuten zum ersten Bericht", lambda app: app.show_guide()),
    "log": Kind("📄 Log ansehen", "Was das Spiel zuletzt gemeldet hat", lambda app: app.go_to("log")),
    "plan": Kind("✅ Testplan weiterführen", "Punkte, die du im Spiel prüfen willst", lambda app: app.go_to("plan")),
    "midas": Kind("🔬 MIDAS, Großprüfung", "Die ganze Mod nach festen Regeln", lambda app: app.go_to("midas"), True),
    "news": Kind("🔄 Neue Beta vergleichen", "Was hat sich geändert?", lambda app: app.go_to("news")),
    "sync": Kind("🌐 Meldungen abgleichen", "Neues aus dem Berichte-Repo", lambda app: (app.go_to("cases"), app.cases_page.btn_sync.invoke())),
    "next": Kind("✅ Nächsten Fehler lösen", "Offene Berichte der Reihe nach", lambda app: app.show_tasks()),
    "own": Kind("🙋 Meine Aufgaben", "Was du übernommen hast", lambda app: app.show_tasks(tasks.MINE)),
    "fresh": Kind("📥 Neu gemeldet", "Noch nicht angesehen", lambda app: app.show_tasks(status="open")),
    "versions": Kind("🔄 Fassungen vergleichen", "Entwicklungsstand gegen Beta", lambda app: app.go_to("news")),
    "plays": Kind("🎮 Partien", "Was wann gespielt wurde", lambda app: app.go_to("plays")),
    "idea": Kind("💡 Vorschlag machen", "Eine Idee statt eines Fehlers", lambda app: app.new_suggestion()),
}
USUAL = {role.PLAYER: ("report", "mine", "guide"), role.TESTER: ("report", "log", "plan", "midas", "news", "sync"), role.DEV: ("next", "own", "fresh", "midas", "versions", "sync")}
LINES = 3                                        # so viele Zeilen je Spalte unten


def chosen(cfg: dict, expert: bool = True) -> list[str]:
    """Ohne „Experte“ fehlen Karten, die dort nirgends hinführten. Anfänger haben immer dieselben drei."""
    if cfg.get("mode") == "anfaenger":
        return list(USUAL[role.PLAYER])
    who, own = role.of(cfg), cfg.get(KEY)
    got = own.get(who) if isinstance(own, dict) else None
    keys = [k for k in got if k in CARDS] if isinstance(got, list) else list(USUAL[who])
    return [k for k in dict.fromkeys(keys) if expert or not CARDS[k].expert]


def keep(app, keys: list[str] | None) -> None:
    """None: wieder die übliche Auswahl"""
    own = dict(app.cfg[KEY]) if isinstance(app.cfg.get(KEY), dict) else {}
    own.pop(role.of(app.cfg), None)
    app.cfg[KEY] = own | ({role.of(app.cfg): keys} if keys is not None else {})
    app.save_cfg()


def many(n: int, one: str, more: str) -> str:
    return one if n == 1 else more.replace("{}", str(n))


def waiting(app) -> list[tuple[str, str, Callable]]:
    """(Überschrift, Satz, wohin)"""
    out, (asked, again) = [], cs.waiting(app.known_cases, reposync.asked(app))
    easy = app.mode == "anfaenger"
    if asked:
        out.append((many(len(asked), "1 Rückfrage", "{} Rückfragen"), asked[0].title, lambda: app.answer_team(asked[0]) if len(asked) == 1 else app.go_to("cases") if easy else app.show_cases("title", (devtalk.ASKED,)) if any(c.asked for c in asked) else app.show_cases("status", (cs.ASKS,))))
    if again:
        out.append((many(len(again), "1 Bericht nachtesten", "{} Berichte nachtesten"), "Laut Team behoben, bitte im Spiel prüfen", lambda: app.show_cases("status", (cs.RETEST, "in Entwicklung behoben"))))
    if n := app.cases_page.news:
        if not easy:
            out.append((many(n, "1 Neuigkeit im Berichte-Repo", "{} Neuigkeiten im Berichte-Repo"), "„Abgleichen“ zeigt sie", lambda: (app.go_to("cases"), app.cases_page.btn_sync.invoke())))
        elif not asked:                                      # das Fenster zum Abgleichen ist nichts für Anfänger, der Stand steht in ihrer Liste
            out.append((many(n, "1 Neuigkeit im Berichte-Repo", "{} Neuigkeiten im Berichte-Repo"), "„Meine Meldungen“ zeigt den Stand", lambda: app.go_to("cases")))
    if app.cfg.get(app.OFFER) and app.mode != "anfaenger":
        out.append(("Neue Fassung der Mod", "Offene Berichte damit prüfen", lambda: app.go_to("news")))
    return out[:LINES]


def going_on(app) -> list[tuple[str, str, Callable]]:
    """Der offene Fall und die neuesten Entwürfe, dazu MIDAS, wenn es läuft."""
    out = []
    if app._beside and not app._beside.case:
        out.append(("🔬 MIDAS", "läuft gerade", app.side_go))
    now = app.case_id(create=False)
    drafts = [c for c in reversed(app.known_cases) if not c.kind and not c.archived and c.status in cs.UNSENT and not c.auto]
    for c in sorted(drafts, key=lambda c: c.id != now)[:LINES - len(out)]:
        out.append((c.title or "–", "Offener Fall" if c.id == now else f"Entwurf vom {c.day}", lambda c=c: app.go_to("bug") if c.id == app.case_id(create=False) else (app.open_case_file(c.file), app.mode == "anfaenger" and app.show_easy("case"))))
    return out


class Card(ttk.Frame):
    """title und said sind deutsch, übersetzt wird beim Anzeigen. todo: mit orangem Rand, denn hier ist etwas zu tun"""

    def __init__(self, parent, app, title: str, said: str, go: Callable, todo: bool = False, big: bool = False):
        super().__init__(parent, style="Box.TFrame" if app.look.modern else "Card.TFrame", padding=round(4 * app.scale), takefocus=1, cursor="hand2")
        self.app, self.go = app, go
        self.log_name = title
        if todo:
            tk.Frame(self, width=round(4 * app.scale), bg=app.pal["warn"]).pack(side="left", fill="y", padx=(0, round(6 * app.scale)))
        inner = ttk.Frame(self, style="Card.TFrame", padding=(round(10 * app.scale), round((8 if big else 4) * app.scale)))
        inner.pack(fill="both", expand=True)
        self.name = ttk.Label(inner, text=title, style="CardBig.TLabel" if big else "CardHead.TLabel")
        self.name.pack(anchor="w")
        self.said = ttk.Label(inner, text=said, style="Card.TLabel")
        self.said.pack(anchor="w")
        for w in (self, inner, self.name, self.said):
            w.bind("<ButtonRelease-1>", lambda e: self.press())
            w.bind("<Enter>", lambda e: self._lit(True))
            w.bind("<Leave>", lambda e: self._lit(False))
        for seq in ("<Return>", "<space>"):
            self.bind(seq, lambda e: self.press() or "break")
        self.bind("<FocusIn>", lambda e: self._lit(True))
        self.bind("<FocusOut>", lambda e: self._lit(False))

    def press(self):
        if not (self.app.locked and self.app.hindered()):
            self.app.activity.note("Knopf", f"Start: {self.log_name}")
            self.go()

    def _lit(self, on: bool):
        self.name.configure(foreground=self.app.pal["accent" if on else "fg"])


class Page:
    def __init__(self, app, page: ttk.Frame):
        self.app, self.page, self.told = app, page, {}
        self.scroll = flow.Scroll(page, app.scale, padding=(round(14 * app.scale), round(8 * app.scale)))
        self.scroll.pack(fill="both", expand=True)
        body = self.scroll.body
        head = ttk.Frame(body)
        head.pack(fill="x")
        self.lbl = ttk.Label(head, style="Title.TLabel")
        self.lbl.pack(side="left")
        self.btn = tip(ttk.Button(head, text="Anpassen …", style="Small.TButton", command=lambda: Adjust(app)), "Karten ein- und ausblenden und umsortieren.")
        self.grid = ttk.Frame(body)
        self.grid.pack(fill="x", pady=(round(10 * app.scale), 0))
        self.low = ttk.Frame(body)
        self.low.pack(fill="x", pady=(round(14 * app.scale), 0))
        self.cards: dict[str, Card] = {}
        self._wide, self._filled = 0, None
        self._went: list[Callable] = []
        self._waits: list[Callable] = []
        body.bind("<Configure>", self._sized, add="+")

    def shown(self) -> bool:
        return str(self.app.main.select()) == str(self.page)

    def _sized(self, e):
        cols = self._cols(e.width)
        if cols != self._wide and self.cards:
            self._wide = cols
            self._lay()

    def _cols(self, wide: int) -> int:
        return max(1, min(3, wide // round(300 * self.app.scale)))

    def _lay(self):
        n = self._wide or 3
        for i, c in enumerate(self.cards.values()):
            c.grid_configure(row=i // n, column=i % n, sticky="nsew", padx=(0, round(10 * self.app.scale)), pady=(0, round(10 * self.app.scale)))
        for i in range(3):
            self.grid.columnconfigure(i, weight=int(i < n), uniform="card" if i < n else "")

    def fill(self):
        app = self.app
        self.lbl.configure(text="Woran arbeitest du?" if role.of(app.cfg) == role.DEV else "Was möchtest du tun?")
        self.btn.pack(side="right", anchor="s") if app.mode != "anfaenger" else self.btn.pack_forget()
        on, going, waits = [(k, self.sentence(k)) for k in chosen(app.cfg, app.expert)], going_on(app), waiting(app)
        now = on, [x[:2] for x in going], [x[:2] for x in waits], lang.current, app.cfg["theme"], app.look.form, glance.safe
        self._went, self._waits = [x[2] for x in going], [x[2] for x in waits]      # wohin die Zeilen unten führen, das ändert sich auch bei gleichem Wortlaut
        if now == self._filled and self.cards:
            self.count()
            return
        self._filled = now
        for w in (*self.grid.winfo_children(), *self.low.winfo_children()):
            w.destroy()
        self.cards = {}
        for k, said in on:
            kind = CARDS[k]
            self.cards[k] = Card(self.grid, app, kind.name, said, lambda kind=kind: kind.go(app), big=True)
            self.cards[k].grid()
        self._wide = self._cols(max(1, self.scroll.body.winfo_width())) if self.scroll.body.winfo_width() > 1 else 3
        self._lay()
        for col, (title, rows, none, todo) in enumerate((("Weitermachen", going, "Kein angefangener Fall.", False), ("Wartet auf dich", waits, "Gerade nichts.", True))):
            f = ttk.Frame(self.low)
            f.grid(row=0, column=col, sticky="nsew", padx=(0, round(10 * app.scale)))
            self.low.columnconfigure(col, weight=1, uniform="half")
            ttk.Label(f, text=title, style="Head.TLabel").pack(anchor="w", pady=(0, round(4 * app.scale)))
            for n, (name, said, _) in enumerate(rows):
                Card(f, app, name, said, lambda n=n, todo=todo: (self._waits if todo else self._went)[n](), todo).pack(fill="x", pady=(0, round(6 * app.scale)))
            if not rows:
                ttk.Label(f, text=none, style="Muted.TLabel").pack(anchor="w")
        self.count()

    def sentence(self, k: str) -> str:
        app = self.app
        if k in self.told:
            return self.told[k]
        known = [c for c in app.known_cases if not c.kind and not c.archived]
        if k == "mine" and known:
            return many(len(known), "1 Fall", "{} Fälle")
        if k in ("next", "fresh") and app.repo.links:        # vom letzten Laden, alle Berichte im Repo und nicht nur die eigenen Fälle
            raw = list({v["no"]: v.get("raw") for v in app.repo.links.values() if v.get("kind") == "bug"}.values())
            if k == "next":
                return many(n, "1 offener Bericht", "{} offene Berichte") if (n := sum(x in tasks.OPEN for x in raw)) else CARDS[k].said
            return many(n, "1 noch nicht angesehen", "{} noch nicht angesehen") if (n := raw.count("open")) else "Alles angesehen"
        if k == "own" and app.repo.rows and (me := app.tasks_page.me):
            return many(n, "1 Bericht", "{} Berichte") if (n := len(tasks.tasks(app.repo.rows, who=tasks.MINE, me=me))) else CARDS[k].said
        if k == "sync" and app.cases_page.news:
            return many(app.cases_page.news, "1 Neuigkeit", "{} Neuigkeiten")
        if k == "midas" and app._beside and not app._beside.case:
            return "läuft gerade"
        return CARDS[k].said

    def count(self):
        """Was gelesen werden muss, im Hintergrund. Fehlt etwas oder ist es kaputt, bleibt der Satz stehen."""
        app = self.app
        want = [k for k in ("plan", "midas") if k in self.cards]
        if not want or getattr(self, "_busy", False):
            return
        self._busy = True

        def work():
            got = {}
            for k in want:
                try:
                    got[k] = COUNT[k](app.app_dir, app.edition)
                except Exception:  # noqa: BLE001 – eine Zahl auf der Startseite ist nie einen Fehler wert
                    got[k] = ""
            app.q.put(("callback", lambda: self._counted(got)))
        threading.Thread(target=work, daemon=True).start()

    def _counted(self, got: dict[str, str]):
        self._busy = False
        for k, text in got.items():
            if text:
                self.told[k] = text
            else:
                self.told.pop(k, None)
            if k in self.cards and self.cards[k].winfo_exists():
                self.cards[k].said.configure(text=self.sentence(k))


def _plan(folder, edition: str) -> str:
    import testplan
    points = testplan.Plan(folder / "testplan.json").points if (folder / "testplan.json").is_file() else []
    return f"{sum(p['state'] not in testplan.TODO for p in points)} von {len(points)} Punkten erledigt" if points else ""


def _midas(folder, edition: str) -> str:
    import sweep
    files = ((area, folder / "grosspruefung" / f"{edition}_{name}.json") for name, area in sweep.AREAS.items())
    n = sum(g.ready for area, f in files if f.is_file() for g in sweep.groups(area, sweep.State(f)))
    return many(n, "1 bestätigter Fund", "{} bestätigte Funde") if n else ""


COUNT = {"plan": _plan, "midas": _midas}


class Adjust(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app, s = app, app.scale
        self.title("Startseite anpassen")
        self.transient(app)
        places.remember(app, self, "start", (int(440 * s), int(560 * s)))
        self.minsize(int(380 * s), int(420 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Was angehakt ist, steht auf der Startseite. Das gilt nur für deine jetzige Rolle.")).pack(fill="x", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        tip(ttk.Button(low, text="Zurücksetzen", command=self.reset), "Wieder die übliche Auswahl für deine Rolle.").pack(side="left")
        self.rows = ttk.Frame(f)
        self.rows.pack(fill="both", expand=True)
        self.bind("<Escape>", lambda e: self.destroy())
        self.fill()
        app.apply_theme()

    def fill(self):
        for w in self.rows.winfo_children():
            w.destroy()
        on = chosen(self.app.cfg)
        self.order = on + [k for k in CARDS if k not in on]
        self.vars = {}
        for n, k in enumerate(self.order):
            row = ttk.Frame(self.rows)
            row.pack(fill="x", pady=1)
            var = self.vars[k] = tk.BooleanVar(self, k in on)
            box = ttk.Checkbutton(row, text=CARDS[k].name, variable=var, command=self.changed)
            box.pack(side="left")
            for text, by, hint in (("▼", 1, "Eine Stelle nach unten."), ("▲", -1, "Eine Stelle nach oben.")):
                b = tip(ttk.Button(row, text=text, width=3, style="Small.TButton", command=lambda k=k, by=by: self.move(k, by)), hint)
                b.pack(side="right", padx=(4, 0))
                b.configure(state="normal" if k in on and 0 <= n + by < len(on) else "disabled")

    def changed(self):
        self.save([k for k in self.order if self.vars[k].get()])

    def move(self, k: str, by: int):
        on = [x for x in self.order if self.vars[x].get()]
        n = on.index(k)
        on.insert(n + by, on.pop(n))
        self.save(on)

    def reset(self):
        self.save(None)

    def save(self, keys):
        keep(self.app, keys)
        self.fill()
        self.app.start_page.fill()

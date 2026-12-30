"""
Nachgetestet: Ergebnis eines Nachtests festhalten und weitergeben, ganz ohne KI.

  Der Fall bekommt eine Liste „retests“, je Karte ein Eintrag: day, version, map, new_game, works, new (was neu oder anders ist, wie eingetippt), key (gehört zum Nachtrag mit derselben).
  message   der fertige Nachtrag. Zeilen mit „still there“ stehen immer zuletzt, denn das Berichte-Repo zählt je Tester den letzten Treffer
  outcome   welcher Status danach gilt
  Window    das Fenster. Unten ist es dasselbe wie bei einer Nachmeldung (followup.Out), und der Nachtrag liegt danach auch dort in der Liste
"""
from __future__ import annotations

import json
import time
import tkinter as tk
from tkinter import messagebox, ttk

import cases as cs
import devtalk
import flow
import followup
import report as rp
import refuse
import reposync
import whose
from lang import tr
from tips import tip

BUTTON = "🔁 Nachgetestet …"
BY = followup.RETEST
SEEN = "bestätigt"
CLOSED = ("behoben", "so gewollt", "Bedienfehler", "abgelehnt")      # hat das Team abgeschlossen. „Geht bei mir“ ändert daran nichts


def clean(v) -> list[dict]:
    """Aus einem gespeicherten Fall. Ältere haben keine Nachtests."""
    return [{k: " ".join(str(x.get(k) or "").split()) for k in ("day", "version", "map")} | {"new_game": x.get("new_game") is True, "works": x["works"], "new": str(x.get("new") or ""), "key": str(x.get("key") or "")}
            for x in (v if isinstance(v, list) else []) if isinstance(x, dict) and isinstance(x.get("works"), bool)]


def message(version: str, rows: list[dict], new: str = "") -> str:
    def line(r: dict) -> str:
        where = ", ".join(x for x in (r["map"], "new game" if r["new_game"] else "") if x)
        return f"{'works now' if r['works'] else 'still there'} in {version}" + (f": {where}" if where else "")
    news = [x.strip() for x in new.splitlines() if x.strip()]
    return "\n".join(["Retested:", *(line(r) for r in sorted(rows, key=lambda r: not r["works"])), *([f"New: {news[0]}"] if len(news) == 1 else ["New:", followup.points(new)] if news else [])])


def latest(tests: list[dict]) -> dict[str, dict]:
    """Karte -> ihr letzter Nachtest"""
    return {x["map"].casefold(): x for x in tests}


def tally(tests) -> tuple:
    """(Version, ((Karte, behoben?), …)): der letzte Nachtest je Karte, nur mit der zuletzt getesteten Version. Leer = nie getestet."""
    tests = clean(tests)
    version = tests[-1]["version"] if tests else ""
    return (version, tuple((x["map"], x["works"]) for x in latest([x for x in tests if x["version"] == version]).values())) if tests else ()


def share(got: tuple) -> str:
    """„2 von 3 behoben“, leer bei nur einer Karte: Dann sagt es schon der Status."""
    return f"{sum(works for _, works in got[1])} von {len(got[1])} behoben" if got and len(got[1]) > 1 else ""


def each(got: tuple) -> str:
    """Dasselbe mit den Karten dahinter, zum Draufzeigen."""
    return f"{tr(share(got))} ({got[0]}): " + ", ".join(("✓ " if works else "✗ ") + (where or tr("ohne Karte")) for where, works in got[1]) if share(got) else ""


def outcome(status: str, version: str, rows: list[dict], before: list[dict] = ()) -> str:
    """Status nach diesem Nachtest. Je Karte zählt der letzte mit derselben Mod-Version, frühere (before) und gerade eingetragene zusammen."""
    if not rows:
        return status
    found = {x["works"] for x in latest([*(x for x in before if x["version"] == version), *rows]).values()}
    if not all(r["works"] for r in rows) and status == "behoben":
        return cs.PARTLY if True in found else SEEN              # das Team hat abgeschlossen, aber etwas ist noch da: wieder offen
    if status in CLOSED:
        return status
    return cs.TESTED if found == {True} else cs.PARTLY if True in found else SEEN if status in (cs.RETEST, cs.PARTLY, cs.TESTED) else status


def left(tests: list[dict], version: str, about: str, maps: list[str]) -> list[str]:
    """Karten, die mit dieser Beta noch fehlen. Leer, wenn die Karte bei diesem Fall nie eine Rolle spielte."""
    known = {m.casefold(): m for m in (*maps, about.strip(), *(x["map"] for x in tests)) if m}
    done = {x["map"].casefold() for x in tests if x["version"] == version}
    return [m for k, m in known.items() if k not in done] if about.strip() or any(x["map"] for x in tests) else []


def for_ai(tests: list[dict]) -> str:
    """Was die KI davon wissen soll, wenn der Fall später doch analysiert wird."""
    if not tests:
        return ""
    return "## NACHTESTS DES TESTERS (im Spiel, der letzte zählt)\n" + "\n".join(
        f"- {x['day']}, Mod-Version {x['version']}" + (f", {x['map']}" if x["map"] else "") + (", neues Spiel" if x["new_game"] else "") + (": behoben" if x["works"] else ": Problem weiterhin vorhanden")
        + (f". Neu: {' '.join(x['new'].split())[:600]}" if x["new"] else "") for x in tests[-12:]) + "\n\n"


def facts(app, case: str) -> tuple[str, list[dict], str]:
    """(Status, frühere Nachtests, Karte aus dem Bericht)"""
    if app.case_id(create=False) == case:
        return app.report_page.status, clean(app._retests), app.report_page.vars["map"].get()
    try:
        d = json.loads(next(c for c in app.known_cases if c.id == case).file.read_text(encoding="utf-8"))
        return str(d.get("status") or ""), clean(d.get("retests")), str(d.get("bugreport", {}).get("vars", {}).get("map") or "")
    except (OSError, ValueError, AttributeError, StopIteration):
        return "", [], ""


def enter(app, case: str, version: str, rows: list[dict], new: str = "", text: str = "", files: list[str] = ()) -> tuple[dict, list[dict], str] | None:
    """Am Fall festhalten: Nachtests, Nachtrag und Status. Verschickt wird nichts. Ergebnis: (Nachtrag, Nachtests, neuer Status oder leer), None = den Fall gibt es nicht mehr."""
    old, before, _ = facts(app, case)
    turned = outcome(old, version, rows, before)
    turned = turned if turned != old else ""
    key = str(time.time_ns())
    tests = [{"day": devtalk.today(), "version": version, "key": key, "new": new if n == len(rows) - 1 else ""} | r for n, r in enumerate(rows)]      # was neu ist, steht einmal da
    item = followup.clean([{"day": devtalk.today(), "version": version, "text": text or message(version, rows, new), "files": list(files), "by": BY, "key": key}])[0]

    def change(app):
        app._retests = clean([*app._retests, *tests])
        app._adds = [*followup.clean(app._adds), item]
        app._retested = version
        if turned:
            app.report_page.set_status(turned)
    if not followup.write(app, case, change):
        return None
    app.activity.note("Fall", f"nachgetestet: {case}, {len(rows)} Zeilen, Status {old or '–'} -> {turned or old or '–'}")
    app.cases_page.hints.pop(case, None)
    app.cases_page.fill()
    return item, tests, turned


def take_back(app, key: str) -> None:
    """Läuft im richtigen Fall: ein Nachtest, der noch nirgends weitergegeben wurde, verschwindet samt seinem Nachtrag."""
    adds, tests = followup.clean(app._adds), clean(app._retests)
    gone = next((a for a in adds if key and a["key"] == key), None)
    if gone and not (gone["copied"] or gone["forum"] or gone["repo"]):
        app._adds, app._retests = [a for a in adds if a is not gone], [t for t in tests if t["key"] != key]


class Row:
    """Eine Karte mit ihrem Ergebnis."""

    def __init__(self, win: "Window", where: str = "", works: bool | None = None):
        self.win, s = win, win.app.scale
        self.var_map, self.var_new = tk.StringVar(win, where), tk.BooleanVar(win, False)
        self.var_works = tk.StringVar(win, "" if works is None else "yes" if works else "no")
        f = self.frame = flow.Flow(win.rows_at, s)
        f.pack(fill="x", pady=(4, 0))
        self.cmb = ttk.Combobox(f, textvariable=self.var_map, values=win.app.report_page.MAPS, width=24)
        self.chk = ttk.Checkbutton(f, text="in einem neuen Spiel", variable=self.var_new, command=win.follow)
        self.picks = [ttk.Radiobutton(f, text=text, value=v, variable=self.var_works, command=win.follow) for text, v in (("✓ Ist behoben", "yes"), ("✗ Problem ist weiterhin vorhanden", "no"))]
        self.btn = tip(ttk.Button(f, text="✕", width=3, command=lambda: win.less(self)), "Diese Karte weglassen.")
        f.add(tip(ttk.Label(f, text="Karte:"), "Leer lassen, wenn die Karte egal ist."), self.cmb)
        for w in (self.chk, *self.picks, self.btn):
            f.add(w)
        self.var_map.trace_add("write", lambda *_: win.follow())

    def result(self) -> dict | None:
        how = self.var_works.get()
        return {"map": " ".join(self.var_map.get().split()), "new_game": self.var_new.get(), "works": how == "yes"} if how else None

    def lock(self):
        for w in (self.cmb, self.chk, *self.picks, self.btn):
            w.configure(state="disabled")


class Window(followup.Out):
    KEY, HEAD, SIZE = "retested", "Nachgetestet", (900, 820)

    def __init__(self, app, case: str, account=None, works: bool | None = None, version: str = "", new: str = "", files: list[str] = (), done=lambda old, new, key: None, other=None):
        """works, version, new, files: was schon feststeht, zum Beispiel aus dem Testplan. done(Status vorher, neuer oder leer, Kennung) nach dem Eintragen. other: für „Das ist ein anderer Fehler“"""
        self.rows, self.item, self.turned, self.may, self.done_with, self.other = [], None, "", False, done, other
        super().__init__(app, case, account)
        self.auto = False                                    # bis zum Eintragen steht noch nichts im Fall
        _, self.tests, self.about = facts(app, case)
        self.var_version.set(version or rp.mod_hash(app.version))
        app._set_text(self.txt, new)
        self.attached = [str(p) for p in files]
        self.more(works=works)
        self.fill()
        self.show()
        self.ask_may()

    # ---------- Aufbau ----------
    def fields(self, f):
        app, s = self.app, self.app.scale
        sc = flow.Scroll(f, s, (0, 0, 8, 0))
        sc.canvas.configure(height=int(330 * s))
        sc.pack(fill="both", expand=True)
        b = sc.body
        self.tree = app._tree(b, (("day", "Tag", 95, False), ("version", "Mod-Version", 105, False), ("map", "Karte", 170, False), ("works", "Ergebnis", 200, True), ("new", "Was ist neu?", 220, True)), sort=False, name="retests")
        self.tree.configure(height=3, selectmode="browse")
        self.tree.bind("<Delete>", lambda e: self.drop())
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.btn_drop.configure(state="normal" if self.tree.selection() else "disabled"))
        row = ttk.Frame(b)
        row.pack(fill="x", pady=(2, 0))
        self.btn_drop = ttk.Button(row, text="🗑 Löschen", style="SmallStop.TButton", command=self.drop, state="disabled")
        self.btn_drop.pack(side="right")
        self.lbl_left = app._wrapped(ttk.Label(row, style="Muted.TLabel"))
        self.lbl_left.pack(side="left", fill="x", expand=True)
        row = ttk.Frame(b)
        row.pack(fill="x", pady=(8, 0))
        ttk.Label(row, text="Womit getestet?", style="Head.TLabel").pack(side="left")
        ttk.Label(row, text="Mod-Version:").pack(side="left", padx=(12, 4))
        self.var_version = tk.StringVar(self)
        self.ent = ttk.Entry(row, textvariable=self.var_version, width=12)
        self.ent.pack(side="left")
        self.var_version.trace_add("write", lambda *_: self.follow())
        self.rows_at = ttk.Frame(b)
        self.rows_at.pack(fill="x")
        self.btn_more = ttk.Button(b, text="＋ Noch eine Karte", style="Small.TButton", command=self.more)
        self.btn_more.pack(anchor="w", pady=(6, 0))
        ttk.Label(b, text="Was ist neu oder anders? Darf leer bleiben", style="Head.TLabel").pack(anchor="w", pady=(8, 2))
        self.txt = app._textbox(b, height=3, mono=False)
        self.txt.master.pack(fill="x")
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        for ev in ("<KeyRelease>", "<<Paste>>", "<<Cut>>", "<<Undo>>"):
            self.txt.bind(ev, lambda e: self.after_idle(self.follow), add="+")
        self.pin_row(b)

    def foot(self, f):
        super().foot(f)
        app = self.app
        line = ttk.Frame(f)
        line.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_put = tip(ttk.Button(line, text="✓ Eintragen", command=self.record), "Hält das Ergebnis am Fall fest und ändert den Status. Kopieren und Senden tragen es ebenfalls ein.")
        self.btn_put.pack(side="right", anchor="n")
        if self.other:
            ttk.Button(line, text="Das ist ein anderer Fehler", command=self.another).pack(side="right", anchor="n", padx=6)
        self.lbl_next = app._wrapped(ttk.Label(line))
        self.lbl_next.pack(side="left", fill="x", expand=True, padx=(0, 8))

    def more(self, works: bool | None = None):
        self.rows.append(Row(self, "" if self.rows else self.about, works))
        self.follow()

    def less(self, row: Row):
        if len(self.rows) > 1:
            self.rows.remove(row)
            row.frame.destroy()
            self.follow()

    def fill(self):
        t = self.tree
        t.delete(*t.get_children())
        for i, x in reversed(list(enumerate(self.tests))):   # neueste oben
            t.insert("", "end", iid=str(i), values=(x["day"], x["version"], x["map"] or "–", tr("✓ Ist behoben" if x["works"] else "✗ Problem ist weiterhin vorhanden") + (f" ({tr('neues Spiel')})" if x["new_game"] else ""), " ".join(x["new"].split())[:120]))
        self.btn_drop.configure(state="disabled")

    # ---------- Felder ----------
    def typed(self) -> str:
        return self.txt.get("1.0", "end").strip()

    def results(self) -> list[dict]:
        return [r for x in self.rows if (r := x.result())]

    def version(self) -> str:
        return " ".join(self.var_version.get().split())

    def compose(self) -> str:
        return message(self.version(), self.results(), self.said()) if self.results() else ""

    @property
    def status(self) -> str:
        return self.app.report_page.status if self.there() else c.status if (c := self._case()) else ""

    def goes(self) -> str:
        """Neuer Status durch diesen Nachtest, leer = er bleibt."""
        if self.item:
            return self.turned
        rows, now = self.results(), self.status
        new = outcome(now, self.version(), rows, self.tests) if rows else now
        return new if new != now else ""

    def order(self) -> str:
        """Nur wer im Repo Rechte hat, darf dort einen Status setzen. Er kommt allein aus der Auswahl hier, nie aus einem Text."""
        return f"Status: {reposync.SHOWN[self.goes()]}" if self.may and self.goes() in (cs.TESTED, cs.PARTLY, SEEN) and not whose.strange(self.app, self.case) else ""

    def look(self):
        super().look()
        rows, new, now = self.results(), self.goes(), self.status
        parts = share(tally([*self.tests, *([] if self.item else [{"version": self.version()} | r for r in rows])]))
        said = "" if not rows else followup.join(f"Status: „{tr(new)}“." if self.item and new else f"Der Fall wird danach „{tr(new)}“." if new else f"Der Status bleibt „{tr(now) or '–'}“.", parts and parts + ".",
                                                 "Er war schon „behoben“, der Bericht im Repo ist dann geschlossen." if new in (SEEN, cs.PARTLY) and now == "behoben" else "",
                                                 f"Im Repo kommt dazu: {self.order()}" if self.order() and self.no else "")
        self.lbl_next.configure(text=said or "Bitte je Karte „behoben“ oder „weiterhin vorhanden“ wählen.")
        self.btn_put.configure(state="disabled" if self.item or not rows else "normal", text="✓ Eingetragen" if self.item else "✓ Eintragen")
        self.btn_more.configure(state="disabled" if self.item else "normal")
        for r in self.rows:
            r.btn.configure(state="normal" if len(self.rows) > 1 and not self.item else "disabled")
        gone = left(self.tests, self.version(), self.about, self.app.report_page.MAPS)
        self.lbl_left.configure(text=f"Mit dieser Beta noch nicht getestet: {', '.join(gone)}" if gone else "")

    # ---------- Eintragen ----------
    def record(self) -> bool:
        if self.item:
            return True
        rows, version = self.results(), self.version()
        why = "Bitte die Mod-Version eintragen." if not version else "Bitte je Karte „behoben“ oder „weiterhin vorhanden“ wählen." if len(rows) < len(self.rows) else \
            "Eine Karte steht doppelt da." if len({r["map"].casefold() for r in rows}) < len(rows) else ""
        if why:
            self.lbl.configure(text=why)
            return False
        old = self.status
        got = enter(self.app, self.case, version, rows, self.typed(), self.text(), self.attached)
        if not got:
            self.lbl.configure(text="Den Fall gibt es nicht mehr.")
            return False
        self.item, tests, self.turned = got
        self.auto = True
        self.tests = [*self.tests, *tests]
        for r in self.rows:
            r.lock()
        self.ent.configure(state="disabled")
        self.txt.configure(state="disabled")
        self.fill()
        self.look()
        self.lbl.configure(text="Eingetragen. Zum Weitergeben kopieren oder ins Repo senden. Der Nachtrag liegt auch unter „➕ Nachmeldung“.")
        self.done_with(old, self.turned, self.item["key"])
        return True

    def keep(self) -> bool:
        """Vor dem Kopieren und Senden: eintragen, danach nur noch den Text des Nachtrags nachführen."""
        return self.record() and self.update_item({"text": self.text(), "files": list(self.attached)})

    def update_item(self, more: dict) -> bool:
        new = self.item | more
        if new == self.item:
            return True
        old, self.item = self.item, new

        def change(app):
            adds = followup.clean(app._adds)
            app._adds = [new if x == old else x for x in adds]
        return self.write(change)

    def sent(self, how: str, on: bool = True):
        if (self.item or self.record()) and self.item[how] != on:
            self.update_item({how: on})

    def ticked(self):
        super().ticked()
        if not self.item:                                    # noch kein Ergebnis gewählt
            self.var_forum.set(False)
            self.var_repo.set(False)

    def drop(self):
        got = self.tree.selection()
        if not got:
            return
        x = self.tests[int(got[0])]
        if not messagebox.askyesno("Nachtest löschen", f"Diesen Nachtest löschen?\n\n{x['day']}, {x['version']}, {x['map'] or '–'}\n\nDer Status und schon Gesendetes ändern sich dadurch nicht.", icon="warning", default="no", parent=self):
            return
        rest = [t for n, t in enumerate(self.tests) if n != int(got[0])]
        if self.write(lambda app: setattr(app, "_retests", rest)):
            self.tests = rest
            self.fill()
            self.look()

    def another(self):
        """Doch kein Nachtest: Der Fall bleibt, wie er ist."""
        if self.item or self.sending:
            self.lbl.configure(text="Der Nachtest ist schon eingetragen.")
            return
        self.closed = True
        self.destroy()
        self.other()

    # ---------- Repo ----------
    def ask_may(self):
        """Still nachsehen, ob dieser Mensch im Repo einen Status setzen darf. Ohne Anmeldung oder ohne Bericht dort geht nichts ins Netz."""
        if self.no and self.account.login and not self.busy:
            self._work(self.account.trusted, lambda got, exc: setattr(self, "may", got is True))

    def _signed(self, me, exc):
        super()._signed(me, exc)
        if not exc:
            self.after_idle(self.ask_may)

    # ---------- Schließen ----------
    def leave(self):
        """Das Werkzeug geht zu."""
        if not self.item and self.results() and messagebox.askyesno("Nachtest eintragen", "Der Nachtest ist noch nicht eingetragen. Jetzt eintragen?", parent=self):
            self.record()

    def close(self):
        if self.sending:
            return
        if self.item:
            self.keep()
        elif self.results() or self.typed():
            got = messagebox.askyesnocancel("Nachtest eintragen", "Der Nachtest ist noch nicht eingetragen. Jetzt eintragen?\n\nNein schließt das Fenster, ohne etwas zu ändern.", parent=self)
            if got is None or got and not self.record():
                return
        self.closed = True
        self.destroy()


def show(app, case: str, **start) -> Window | None:
    """Ein Fenster je Fall, nur für gemeldete."""
    if not followup.reported(app, case):
        refuse.why(app, "Nachtesten gibt es erst für gemeldete Fälle.")
        return None
    for w in [w for w in app.winfo_children() if isinstance(w, Window) and w.case == case]:
        if not start:
            w.lift()
            return w
        w.close()
        if w.winfo_exists():
            return w
    return Window(app, case, **start)

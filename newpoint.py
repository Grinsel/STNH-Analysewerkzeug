"""
Punkte für Tester anlegen, ohne die Seite von GitHub: in einem neuen Testplan oder am Ende eines vorhandenen. Aufbau wie auf der Seite „Neuer Testplan“ (plan.js im Berichte-Repo).

  points   ein Punkt als Text, so wie ihn das Repo liest
  whole    ein neuer Plan
  add      Punkte ans Ende des Abschnitts „### Points“, alles andere bleibt Zeichen für Zeichen, wie es war
  append   frisch lesen, anhängen, schreiben, nachsehen. Hat inzwischen jemand geändert, wird neu gelesen und nie überschrieben
  Window   Felder, Vorschau und Senden. Hinaus geht nur, was in der Vorschau steht, und erst nach einem Ja
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import messagebox, ttk

import cases as cs
import followup
import locate
import online
import places
import pullcase
import report as rp
import role
import signin
import signwin
import tellrepo
from lang import tr

HEAD = "[Test plan] "
POINT = re.compile(r"[ \t]*[-*•]?[ \t]*\[[ xX]\][ \t]*(?:(\d+)(?:[.\d]*[a-z]?)[.):]?[ \t]+)?.*")
SECTION, NEXT, FENCE = re.compile(r"(?m)^### Points[ \t]*\r?$"), re.compile(r"(?m)^### "), re.compile(r"[ \t]*(?:```|~~~)")
TRIES = 3                                        # so oft neu lesen, wenn gerade jemand anderes daran schreibt
SHOWN = 10                                       # so viele Pläne stehen zur Wahl, die neuesten


class Moved(online.NotThere):
    """Der Beitrag ändert sich gerade ständig, oder es kam nicht an."""


# --------------------------------------------------------------------------
# Text
# --------------------------------------------------------------------------

def _lines(text: str) -> list[str]:
    return [x for x in (line.strip() for line in tellrepo.calm(cs.private(text)).splitlines()) if x]


def _safe(line: str) -> str:
    """Eine Zeile darf nicht wie der Anfang eines anderen Punkts oder wie eine Überschrift aussehen."""
    return re.sub(r"^#+ ", "", re.sub(r"^[-*•]?\s*\[[ xX]\]", "", line)).strip()


def points(title: str, steps: str, expect: str, report: int, no: int = 1) -> str:
    want = [_safe(x) for x in _lines(expect)]
    rows = [f"- [ ] {no} {_safe(' '.join(_lines(title)))}", *(_safe(x) for x in _lines(steps)), f"See #{report}" if report else "", *([f"Expected: {want[0]}", *want[1:]] if want else [])]
    return "\n    ".join(x for x in rows if x)


def whole(version: str, about: str, text: str) -> str:
    return "\n\n".join(f"### {k}\n\n{v}" for k, v in (("Mod version", version), ("Summary", " ".join(_safe(x) for x in _lines(about)) or version), ("Points", text)) if v.strip())


def _section(body: str) -> tuple[int, int] | None:
    """Anfang und Ende dessen, was unter „### Points“ steht."""
    m = SECTION.search(body)
    if not m:
        return None
    end = NEXT.search(body, m.end())
    return m.end(), end.start() if end else len(body)


def following(body: str) -> int:
    """Nummer für den nächsten Punkt: eins mehr als die höchste."""
    at = _section(body)
    return 1 + max((int(m[1]) for line in (body[at[0]:at[1]] if at else "").splitlines() if (m := POINT.fullmatch(line)) and m[1]), default=0)


def add(body: str, text: str) -> str:
    """Leer, wenn es den Abschnitt nicht gibt."""
    at = _section(body)
    if not at:
        return ""
    nl = "\r\n" if "\r\n" in body else "\n"
    old, rest = body[at[0]:at[1]], body[at[1]:]
    kept = old.rstrip()
    rows, tail = kept.split("\n"), ""
    if len(rows) > 1 and FENCE.fullmatch(rows[-1].rstrip()):      # die Punkte stehen in einem Kasten: hinein, nicht dahinter
        kept, tail = "\n".join(rows[:-1]).rstrip(), nl + rows[-1]
    gap = old[len(old.rstrip()):]
    new = text.replace("\n", nl)
    return body[:at[0]] + (kept or "") + (nl if kept.strip() else nl * 2) + new + tail + (gap if rest else "") + (nl * 2 if rest and not gap else "") + rest


def _same(a: str, b: str) -> bool:
    return a.replace("\r\n", "\n").strip() == b.replace("\r\n", "\n").strip()


def append(account: signin.Account, plan: int, make) -> int:
    """make(Nummer): der Text des Punkts. Ergebnis: die Nummer, die er bekommen hat."""
    for _ in range(TRIES):
        before = account.body(plan)
        no = following(before)
        text = make(no)
        new = add(before, text)
        if not new:
            raise Moved("In diesem Plan gibt es keinen Abschnitt „Points“. Bitte lege einen neuen Plan an.")
        if account.body(plan) != before:                     # gerade eben hat jemand geändert: von vorn, nie überschreiben
            continue
        lost = None
        try:
            account.rewrite(plan, new)
        except signin.Unsure as exc:                         # vielleicht doch angekommen, das Nachsehen sagt es
            lost = exc
        try:
            now = account.body(plan).replace("\r\n", "\n")
        except online.NotThere as exc:
            raise signin.Unsure("Es ist unklar, ob der Punkt angekommen ist. Bitte sieh im Plan nach, bevor du noch einmal sendest.") from exc
        if _same(now, new) or text in now:
            return no
        raise lost or Moved("Der Punkt steht nicht im Plan, wahrscheinlich hat gerade jemand anderes gespeichert. Bitte noch einmal senden.")
    raise Moved("An diesem Plan schreibt gerade jemand anderes. Bitte in einer Minute noch einmal versuchen.")


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Window(signwin.Signing, tk.Toplevel):
    LESS = True

    def __init__(self, app, parent=None, title: str = "", report: int = 0, steps: str = "", expect: str = "", get=online.fetch, account: signin.Account | None = None, done=lambda: None):
        """title, report, steps, expect: aus einem Fall oder einem eigenen Punkt schon ausgefüllt. done: danach, wenn etwas hinausging"""
        super().__init__(parent or app)
        self.app, self.get, self.account, self.done = app, get, account or signin.Account(), done
        self.plans: list[dict] = []
        self.push: bool | None = None                        # darf er fremde Beiträge ändern? None = weiß man noch nicht
        s = app.scale
        self.title("Punkt für Tester")
        places.remember(app, self, "newpoint", (int(820 * s), int(720 * s)))
        self.minsize(int(560 * s), int(560 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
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
        ttk.Label(f, text="Wohin?", style="Head.TLabel").pack(anchor="w")
        self.var_plan = tk.IntVar(self, 0)
        self.where = ttk.Frame(f)
        self.where.pack(fill="x")
        self.fresh = ttk.Frame(f)                            # nur bei einem neuen Plan
        self.fresh.pack(fill="x", pady=(4, 0))
        self.var_about, self.var_version = tk.StringVar(self), tk.StringVar(self)
        ttk.Label(self.fresh, text="Mod-Version:").pack(side="left", padx=(0, 4))
        versions = [f"{v} (beta)" for v in app.repo.tested[:10]] + [f"{v} (release)" for v in app.repo.published[:10]]
        now = rp.mod_hash(app.version)
        own = next((v for v in versions if now and v.startswith(now)), f"{now} ({'beta' if app.edition == locate.BETA else 'release'})" if now else "")
        self.cmb_version = ttk.Combobox(self.fresh, textvariable=self.var_version, state="readonly", width=18, values=list(dict.fromkeys(x for x in (own, *versions) if x)))
        self.var_version.set(own or next(iter(versions), ""))
        self.cmb_version.pack(side="left")
        ttk.Label(self.fresh, text="Worum geht es im Plan?").pack(side="left", padx=(12, 6))
        ent = ttk.Entry(self.fresh, textvariable=self.var_about)
        ent.log_name = "Worum geht es im Plan?"
        ent.pack(side="left", fill="x", expand=True)
        self.var_title, self.var_expect, self.var_report = tk.StringVar(self, title), tk.StringVar(self, expect), tk.StringVar(self, f"#{report}" if report else "")
        ttk.Label(f, text="Titel").pack(anchor="w", pady=(8, 1))
        self.ent = ttk.Entry(f, textvariable=self.var_title)
        self.ent.pack(fill="x")
        ttk.Label(f, text="Was ist zu tun?").pack(anchor="w", pady=(6, 1))
        self.txt = app._textbox(f, height=4, mono=False)
        self.txt.master.pack(fill="x")
        self.txt.insert("1.0", steps)
        ttk.Label(f, text="Richtig wäre").pack(anchor="w", pady=(6, 1))
        ttk.Entry(f, textvariable=self.var_expect).pack(fill="x")
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(6, 0))
        ttk.Label(row, text="Bericht dazu (Nummer oder Link):").pack(side="left")
        ttk.Entry(row, textvariable=self.var_report, width=30).pack(side="left", padx=(6, 0))
        self.lbl_warn = app._wrapped(ttk.Label(f, foreground=app.pal["warn"]))
        self.lbl_warn.pack(fill="x", pady=(6, 0))
        ttk.Label(f, text="Das geht hinaus", style="Head.TLabel").pack(anchor="w", pady=(4, 2))
        self.box = app._textbox(f, height=8)
        self.box.log_name = "Das geht hinaus"
        self.box.master.pack(fill="both", expand=True)
        for t in (self.txt, self.box):
            t.bind("<Destroy>", lambda e, t=t: t in app.texts and app.texts.remove(t))
        for v in (self.var_title, self.var_expect, self.var_report, self.var_about, self.var_version, self.var_plan):
            v.trace_add("write", lambda *_: self.look())
        for event in ("<KeyRelease>", "<<Paste>>", "<<Cut>>"):
            self.txt.bind(event, lambda e: self.after_idle(self.look), add="+")
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        self.show_plans()
        app.apply_theme()
        self.look()
        self.load()
        self.txt.focus_set() if title else self.ent.focus_set()

    # ---------- Wohin ----------
    def load(self):
        def job():
            return online.plans(self.get()), self.account.login and self.account.may_push()

        def done(got, exc):
            self.lbl.configure(text=f"{exc} {tr('Ein neuer Plan geht trotzdem.')}" if exc else "")
            if got:
                self.plans, self.push = got[0], got[1] is True
            self.show_plans()
        self.lbl.configure(text="Lade die Testpläne …")
        self._work(job, done)

    def why_not(self, r: dict) -> str:
        """Warum man an diesen Plan nichts anhängen kann, sonst leer."""
        me = self.account.login
        if not me:
            return "erst nach der Anmeldung bei GitHub"
        mine = r.get("bot") is not True and str(r.get("reporter") or "").lower() == me.lower()
        return "" if mine or self.push else "gehört jemand anderem, ändern darf ihn nur das Team"

    def show_plans(self):
        for w in self.where.winfo_children():
            w.destroy()
        for no, name, why in [(0, tr("Neuer Testplan"), "")] + [(r["number"], f"#{r['number']} {online.title(r)[:80]}", self.why_not(r)) for r in self.plans[:SHOWN]]:
            row = ttk.Frame(self.where)
            row.pack(fill="x")
            ttk.Radiobutton(row, text=name, value=no, variable=self.var_plan, state="disabled" if why else "normal").pack(side="left")
            if why:
                ttk.Label(row, text=why, style="Muted.TLabel").pack(side="left", padx=8)
        if self.var_plan.get() and any(self.why_not(r) for r in self.plans if r["number"] == self.var_plan.get()):
            self.var_plan.set(0)

    @property
    def plan(self) -> dict | None:
        return next((r for r in self.plans if r["number"] == self.var_plan.get()), None)

    # ---------- Text ----------
    def make(self, no: int) -> str:
        return points(self.var_title.get(), self.txt.get("1.0", "end"), self.var_expect.get(), pullcase.number(self.var_report.get()), no)

    def head(self) -> str:
        about = " ".join(_safe(x) for x in _lines(self.var_about.get()))
        return HEAD + (about or self.var_version.get())[:150]

    def text(self) -> str:
        """Der ganze Text, der hinausgeht. Bei einem vorhandenen Plan nur der neue Punkt, seine Nummer steht erst beim Senden fest."""
        r = self.plan
        first = 1 + max((int(m[0]) for p in r.get("points") or [] if isinstance(p, dict) and (m := re.match(r"\d+", str(p.get("no") or "")))), default=0) if r else 1
        return self.make(first) if r else whole(self.var_version.get(), self.var_about.get(), self.make(1))

    def problems(self) -> list[str]:
        """Was das Senden verhindert."""
        entered, all_ = self.var_report.get().strip(), f"{self.head()}\n{self.text()}"
        return [x for x in ("" if self.var_title.get().strip() else "Der Titel fehlt noch.", "Das ist keine Nummer eines Berichts." if entered and not pullcase.number(entered) else "", role.SECRET if role.told(all_) else "",
                            "" if self.plan or self.var_version.get() else "Die Mod-Version fehlt noch.") if x]

    def look(self):
        super().look()
        if not hasattr(self, "box"):                         # noch im Aufbau
            return
        self.fresh.pack_forget() if self.plan else self.fresh.pack(fill="x", pady=(4, 0), after=self.where)
        text, bad = self.text(), self.problems()
        warn = [*bad, "⚠ Ein Teil ist noch deutsch." if rp.german_left(text) else "", "⚠ Dein Benutzername kommt im Text vor." if tellrepo.named(text) else ""]
        self.lbl_warn.configure(text=" ".join(tr(x) for x in warn if x))
        shown = (f"{tr('Neuer Testplan')}: {self.head()}\n\n" if not self.plan else f"{tr('Unter Plan')} #{self.plan['number']}:\n\n") + text
        self.box.configure(state="normal")
        if self.box.get("1.0", "end-1c") != shown:
            self.app._set_text(self.box, shown)
        self.box.configure(state="disabled")
        self.btn.configure(state="normal" if self.account.login and not bad and not self.busy else "disabled")

    def _signed(self, me, exc):
        super()._signed(me, exc)
        if not exc:
            self.after_idle(self.load)

    # ---------- Senden ----------
    def send(self):
        if self.busy or self.problems() or not self.account.login:
            return
        if self.unsure and not messagebox.askyesno("Punkt für Tester", "Es ist unklar, ob der letzte Versuch angekommen ist. Bitte sieh zuerst im Berichte-Repo nach.\n\nTrotzdem noch einmal senden?", icon="warning", default="no", parent=self):
            return
        r, text = self.plan, self.text()
        warn = bool(rp.german_left(text)) or tellrepo.named(text)
        ask = "Diesen Punkt öffentlich an den Plan anhängen, unter deinem GitHub-Namen?" if r else "Diesen Testplan öffentlich anlegen, unter deinem GitHub-Namen?"
        if not messagebox.askyesno("Punkt für Tester", "\n\n".join([tr(ask), str(self.lbl_warn.cget("text"))] if warn else [tr(ask)]) + f"\n\n{r and online.title(r) or self.head()}\n\n{text[:1500]}", icon="warning" if warn else "question", default="no" if warn else "yes", parent=self):
            return
        self.sending, head, entered = True, self.head(), (self.var_title.get(), self.txt.get("1.0", "end"), self.var_expect.get(), pullcase.number(self.var_report.get()))
        self.lbl.configure(text="Sende …")
        # Felder werden vor dem Faden gelesen: Tk gehört dem Fenster
        self._work((lambda: (r["number"], append(self.account, r["number"], lambda no: points(*entered, no)))) if r else (lambda: (self.account.report(head, text), 1)), lambda got, exc: self._sent(got, exc, r, head))

    def _sent(self, got, exc, r, head):
        self.sending = False
        if exc:
            self.unsure = isinstance(exc, signin.Unsure)
            self.lbl.configure(text=str(exc))
            return
        self.unsure = False
        plan, no = got
        if not r:                                            # die Seite kennt ihn erst in ein paar Minuten, der nächste Punkt darf trotzdem gleich hinein
            self.plans.insert(0, {"number": plan, "title": head, "reporter": self.account.login, "points": [{"no": "1", "title": "x"}]})
        else:
            r["points"] = [*(r.get("points") or []), {"no": str(no), "title": "x"}]
        self.app.repo.me = self.account.login
        self.app.activity.note("Testplan", f"Punkt für Tester gesendet: Plan {plan}, Punkt {no}")
        for v in (self.var_title, self.var_expect, self.var_report):
            v.set("")
        self.txt.delete("1.0", "end")
        self.var_plan.set(plan)
        self.show_plans()
        self.lbl.configure(text=followup.join(f"Gesendet: Punkt {no} im Plan #{plan}.", "Die Seite zeigt es in ein paar Minuten. Der nächste Punkt kommt in denselben Plan, wenn du oben nichts änderst."))
        self.done()

    def close(self):
        if self.sending:                                     # sonst wüsste niemand, ob es angekommen ist
            return
        if any(x.strip() for x in (self.txt.get("1.0", "end"), self.var_expect.get())) and not messagebox.askyesno("Punkt für Tester", "Du hast noch nicht gesendet. Trotzdem schließen?", parent=self, default="no"):
            return
        self.closed = True
        self.destroy()


def from_case(app, c: cs.Case) -> Window:
    """Titel und Bericht aus einem Fall, der im Berichte-Repo steht. Der Titel von dort ist schon englisch."""
    no = followup.issue(app, c.link, c.report)
    row = next((v for v in app.repo.links.values() if v["no"] == no), {})
    return Window(app, title=re.sub(r"^\s*(\[[^\]]*\]\s*)+", "", str(row.get("title") or c.forum or c.title)), report=no)

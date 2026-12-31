"""
Nachmeldungen: was zu einem schon gemeldeten Fall später dazukommt, ohne den Fall oder seinen Bericht zu ändern.

  Der Fall bekommt eine Liste „adds“, je Nachmeldung: day, version, said (wie eingetippt), english (davon die Übersetzung), text (so geht es hinaus), where, files (Bilder und Spielstände),
  copied (lag schon in der Zwischenablage), forum und repo (steht wirklich dort), by (leer = von Hand, MIDAS = aus einem Sammelfall, RETEST = Nachtest), key (nur bei Nachtests, dieselbe wie dort).
  Kopiert heißt nicht gesendet: Für das Forum setzt der Tester den Haken selbst, für das Berichte-Repo setzt ihn das Werkzeug, wenn GitHub den Kommentar angenommen hat.

  Out      unterer Teil des Fensters: englische Vorschau, übersetzen, kopieren, ins Repo, Haken
  Window   die Nachmeldungen eines Falls. Er gehört zu diesem Fall, auch wenn inzwischen ein anderer offen ist
"""
from __future__ import annotations

import json
import re
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import caseflow
import cases as cs
import cleansave
import devtalk
import english
import flow
import guard
import outlets
import places
import aibutton
import ais
import pullcase
import report as rp
import refuse
import signin
import signwin
import vanished
import whose
import winhelp
from lang import tr
from tips import tip

SIGN, AGAIN = "➕", "🔁"
OPEN, TEST_OPEN, GONE = "Nachmeldung offen", "Nachtest offen", "nachgetragen"        # Filter in „Meldungen“
MIDAS, RETEST = "midas", "retest"
BUTTON = f"{SIGN} Nachmeldung …"
SAV = ".sav"


# --------------------------------------------------------------------------
# Was im Fall steht
# --------------------------------------------------------------------------

def clean(v) -> list[dict]:
    """Aus einem gespeicherten Fall. Ältere haben keine Nachmeldungen."""
    out = []
    for x in v if isinstance(v, list) else []:
        if isinstance(x, dict) and any(str(x.get(k) or "").strip() for k in ("said", "text")):
            out.append({k: str(x.get(k) or "") for k in ("day", "version", "said", "english", "text", "where", "by", "key")} | {k: x.get(k) is True for k in ("copied", "forum", "repo")}
                       | {"files": [str(p) for p in x["files"]] if isinstance(x.get("files"), list) else []})
    return out


def is_open(x: dict, link: str = "") -> bool:
    """Fehlt sie noch? Es zählt der Ort, an dem der Fall steht: Mit einem Beitrag in Discord das Forum, sonst genügt auch das Berichte-Repo."""
    return not x["forum"] and (not x["repo"] or outlets.discord() and cs.DISCORD_LINK.fullmatch(link) is not None)


def kind(x: dict) -> str:
    return "Nachtest" if x["by"] == RETEST else "MIDAS" if x["by"] == MIDAS else "Nachmeldung"


def count(v, link: str = "") -> dict[str, int]:
    """Nachmeldungen und Nachtests getrennt, dazu wie viele davon noch fehlen."""
    all_ = clean(v)
    tests = [x for x in all_ if x["by"] == RETEST]
    return {"adds": len(all_) - len(tests), "adds_open": sum(is_open(x, link) for x in all_ if x["by"] != RETEST), "tests": len(tests), "tests_open": sum(is_open(x, link) for x in tests)}


def standing(adds: int, adds_open: int, tests: int, tests_open: int) -> str:
    """Zelle in „Meldungen“"""
    return " · ".join(f"{sign} {still} {tr('offen')}" if still else f"{sign} {n}" for sign, n, still in ((AGAIN, tests, tests_open), (SIGN, adds, adds_open)) if n)


def unsent(n: dict[str, int]) -> str:
    """Satz unter dem Bericht, leer = nichts offen"""
    a, t = n["adds_open"], n["tests_open"]
    return join("" if not t else "1 Nachtest ist noch nicht weitergegeben." if t == 1 else f"{t} Nachtests sind noch nicht weitergegeben.",
                "" if not a else "1 Nachmeldung ist noch nicht hinausgegangen." if a == 1 else f"{a} Nachmeldungen sind noch nicht hinausgegangen.")


def button(n: int) -> str:
    return f"{SIGN} Nachmeldung ({n})" if n else BUTTON


def head(version: str) -> str:
    return "**Addendum**" + (f" ({version})" if version else "") + ":"


def points(text: str) -> str:
    """Jede Zeile wird ein Punkt der Liste."""
    return "\n".join(x if re.match(r"[-*•] ", x) else f"- {x}" for line in text.splitlines() if (x := line.strip()))


def message(said: str, version: str, where: str = "") -> str:
    return "\n".join(x for x in (head(version), points(said), f"- Where: `{where}`" if where else "") if x)


def add(d: dict, text: str, version: str, by: str = "") -> dict:
    """Neue Nachmeldung in den Daten eines Falls, für Texte, die das Werkzeug selbst zusammenstellt."""
    return d | {"adds": [*clean(d.get("adds")), clean([{"day": devtalk.today(), "version": version, "text": f"{head(version)}\n{text}", "by": by}])[0]]}


def issue(app, link: str, report: str) -> int:
    """Nummer des Berichts im Berichte-Repo, 0 = es gibt keinen."""
    for x in (report, link):
        if cs.REPORT_LINK.fullmatch(x):
            return int(re.search(r"/(\d+)/?$", x)[1])
        if x and (got := app.repo.links.get(x.rstrip("/").lower())):
            return got["no"]
    return 0


def write(app, case: str, change) -> bool:
    """change(app) läuft im richtigen Fall, danach ist er gespeichert. False = den Fall gibt es nicht mehr."""
    with caseflow.at(app, case) as place:
        if place.gone:
            return False
        change(app)
        app.sync_files()
    if not place.other:
        app.save_case()
    app.refresh_cases()
    app.cases_page.fill()
    return True


def join(*parts: str) -> str:
    """Mehrere Sätze in der Anzeigesprache hintereinander."""
    return " ".join(tr(p) for p in parts if p)


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Out(signwin.Signing, tk.Toplevel):
    """Alles, was mit dem fertigen Text geschieht. Wer davon erbt, baut oben seine Felder (fields) und sagt, was hineingehört (typed, compose, keep)."""
    LESS = auto = True                                       # auto: Übersetzung und Anhänge gleich in den Fall
    KEY, HEAD, SIZE = "followup", "Nachmeldung", (860, 760)

    def __init__(self, app, case: str, account: signin.Account | None = None):
        super().__init__(app)
        self.app, self.case, self.account = app, case, account or signin.Account()
        self.made = ""                                       # was die Vorschau zuletzt von selbst bekam. Steht dort etwas anderes, hat jemand sie geändert
        self.done = "", ""                                   # (Eingetipptes, seine Übersetzung)
        self.attached: list[str] = []
        self.title(self.HEAD)
        s = app.scale
        places.remember(app, self, self.KEY, (int(self.SIZE[0] * s), int(self.SIZE[1] * s)))
        self.minsize(int(620 * s), int(560 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        top = ttk.Frame(f)
        top.pack(fill="x")
        self.btn_post = ttk.Button(top, text="↗ Beitrag", command=self.post)
        self.btn_post.pack(side="right", anchor="n")
        self.lbl_case = app._wrapped(ttk.Label(top, text=self.name(), style="Head.TLabel"))
        self.lbl_case.pack(side="left", fill="x", expand=True)
        self.foot(f)
        self.fields(f)
        self.preview(f)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()

    # ---------- Aufbau ----------
    def foot(self, f):
        """Von unten nach oben, damit in einem niedrigen Fenster zuerst die Textfelder kleiner werden."""
        app = self.app
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right", anchor="n")
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.sign_line(f)
        self.sign_code(f)
        ticks = ttk.Frame(f)
        ticks.pack(side="bottom", fill="x", pady=(6, 0))
        self.var_forum, self.var_repo = tk.BooleanVar(self), tk.BooleanVar(self)
        there = ttk.Checkbutton(ticks, text="steht im Forum", variable=self.var_forum, command=self.ticked)
        if outlets.discord():
            there.pack(side="left")
        self.chk_repo = ttk.Checkbutton(ticks, text="steht im Berichte-Repo", variable=self.var_repo, command=self.ticked)
        self.chk_repo.pack(side="left", padx=12)
        self.ticks = ticks
        flow.Wrap(ticks, app.scale)
        self.bar = ttk.Frame(f)
        self.bar.pack(side="bottom", fill="x", pady=(8, 0))
        self.copies = ttk.Frame(self.bar)
        self.copies.pack(side="left")
        self.btns: list[ttk.Button] = []
        self.btn_files = tip(ttk.Button(self.bar, text="📎 Anhänge kopieren", command=self.copy_files), "In Discord mit Strg + V einfügen. Spielstände gehen als Kopie ohne Spielernamen mit.")
        self.btn_repo = tip(ttk.Button(self.bar, text="🌐 Ins Berichte-Repo", command=self.send), "Öffentlich, als Kommentar unter deinem Bericht auf GitHub.")

    def preview(self, f):
        app = self.app
        top = ttk.Frame(f)
        top.loose = True                                     # „Vorschau neu“ kommt und geht
        top.pack(fill="x", pady=(8, 2))
        ttk.Label(top, text="So geht es hinaus, auf Englisch", style="Head.TLabel").pack(side="left")
        self.btn_tr = tip(aibutton.Button(top, app, "ollama", other="Ins Englische", text="🌐 Ins Englische", style="Small.TButton", command=self.translate), "Übersetzt mit der lokalen KI. Code und Spieltexte in „…“ bleiben, wie sie sind.")
        if app.expert:                                       # sonst übersetzt man selbst, der Hinweis darunter sagt es
            self.btn_tr.pack(side="right")
        self.btn_again = tip(ttk.Button(top, text="↻ Vorschau neu", style="Small.TButton", command=self.show), "Verwirft deine Änderungen an der Vorschau und nimmt den Text von oben.")
        self.lbl_hint = app._wrapped(ttk.Label(f))
        self.lbl_hint.pack(side="bottom", fill="x", pady=(4, 0))
        self.box = app._textbox(f, height=7, mono=False)
        self.box.master.pack(fill="both", expand=True)
        self.box.bind("<Destroy>", lambda e: self.box in app.texts and app.texts.remove(self.box))
        for ev in ("<KeyRelease>", "<<Paste>>", "<<Cut>>", "<<Undo>>"):
            self.box.bind(ev, lambda e: self.after_idle(self.look), add="+")

    # ---------- Der Fall ----------
    def there(self) -> bool:
        """Ist es der offene Fall?"""
        return self.app.case_id(create=False) == self.case

    def _case(self) -> cs.Case | None:
        return next((c for c in self.app.known_cases if c.id == self.case), None)

    def name(self) -> str:
        return self.app._case_title() if self.there() else c.title if (c := self._case()) else self.case

    @property
    def link(self) -> str:
        return self.app.report_page.link if self.there() else c.link if (c := self._case()) else ""

    @property
    def no(self) -> int:
        return issue(self.app, self.link, self.app._report if self.there() else c.report if (c := self._case()) else "")

    def _belongs(self) -> str:
        return self.app._belongs if self.there() else c.belongs if (c := self._case()) else ""

    def write(self, change) -> bool:
        ok = write(self.app, self.case, change)
        if not ok:
            self.lbl.configure(text="Den Fall gibt es nicht mehr.")
        return ok

    def post(self):
        if self.link:
            self.app.report_page.show_post(self.link, write=True)

    # ---------- Vorschau ----------
    def text(self) -> str:
        return self.box.get("1.0", "end").strip()

    def outgoing(self) -> str:
        """Der Text, wie er hinausgeht: ohne Benutzernamen in Pfaden, Bilder mit neutralem Namen."""
        kept, names = self.app.files.copies(self.case) if self.attached else {}, cleansave.neutral(self.files())
        typed = {Path(x): names[p] for x in self.attached if (p := kept.get(x) or Path(x)) in names}      # im Text steht der Name der Vorlage, im Fallordner kann die Kopie anders heißen
        return cs.private(cleansave.renamed(self.text(), typed | names))

    def said(self) -> str:
        """Das Eingetippte, übersetzt, wenn es dazu eine Übersetzung gibt."""
        now = self.typed()
        return self.done[1] if now and self.done[0] == now and self.done[1] else now

    def show(self, text: str | None = None):
        """Ohne text: was sich aus den Feldern ergibt."""
        self.made = self.compose()
        self.app._set_text(self.box, self.made if text is None else text)
        self.look()

    def follow(self):
        """Die Vorschau geht mit, solange niemand sie geändert hat."""
        if self.text() == self.made and self.compose() != self.made:
            self.show()
        else:
            self.look()

    def look(self):
        super().look()
        app, text, now = self.app, self.text(), self.typed()
        own = text != self.made
        raw, old = bool(now) and not own and self.said() == now, own and self.compose() not in ("", self.made)
        if old and not self.btn_again.winfo_manager():
            self.btn_again.pack(side="right", padx=(0, 6))
        elif not old:
            self.btn_again.pack_forget()
        model, german = english.model(app), rp.german_left(text)
        self.btn_tr.configure(state="normal" if raw and model and not self.busy else "disabled")
        said = ("Der Text oben hat sich seitdem geändert." if old else
                "" if not text or not raw and not german else
                join("Noch nicht übersetzt." if raw else "⚠ Ein Teil ist noch deutsch.", "„🌐 Ins Englische“ macht das." if raw and model else "Forum und Repo sind englisch, bitte hier selbst übersetzen."))
        self.lbl_hint.configure(text=said, foreground=app.pal["warn"] if german or old else app.pal["muted"])
        parts = rp.split_message(self.outgoing()) if text else []
        if len(parts) != len(self.btns):
            for b in self.btns:
                b.destroy()
            self.btns = [ttk.Button(self.copies, text="📋 Kopieren" if len(parts) == 1 else f"📋 Nachricht {n}", style="Accent.TButton", command=lambda n=n: self.copy(n - 1)) for n in range(1, len(parts) + 1)]
            for b in self.btns:
                b.pack(side="left", padx=(0, 6))
        self.btn_files.pack(side="left", padx=(0, 6)) if self.files() and outlets.discord() else self.btn_files.pack_forget()
        self.btn_files.configure(state="disabled" if self.busy else "normal")
        for w, on in ((self.btn_repo, bool(self.no)), (self.chk_repo, bool(self.no) or self.var_repo.get())):
            if on != bool(w.winfo_manager()):
                w.pack(side="left", padx=(0, 6)) if on else w.pack_forget()
        self.btn_repo.configure(state="normal" if text and self.account.login and not self.busy else "disabled")
        if self.no and not self.line.winfo_manager():
            self.line.pack(side="bottom", fill="x", pady=(8, 0), before=self.ticks)
        self.btn_post.configure(state="normal" if self.link else "disabled")
        self.lbl_files.configure(text=", ".join(Path(p).name for p in self.attached) or "Bild und Spielstand sind freiwillig.")
        self.btn_bare.configure(state="normal" if self.attached else "disabled")

    # ---------- Bild und Spielstand ----------
    def pin_row(self, f):
        app = self.app
        self.pins = ttk.Frame(f)
        self.pins.pack(fill="x", pady=(6, 0))
        ttk.Button(self.pins, text="🖼 Bild …", style="Small.TButton", command=self.pick_image).pack(side="left")
        ttk.Button(self.pins, text="💾 Spielstand …", style="Small.TButton", command=self.pick_save).pack(side="left", padx=6)
        self.btn_bare = ttk.Button(self.pins, text="Anhänge herausnehmen", style="Small.TButton", command=lambda: self.attach(None))
        self.btn_bare.pack(side="right")
        self.lbl_files = app._wrapped(ttk.Label(self.pins, style="Muted.TLabel"))
        self.lbl_files.pack(side="left", fill="x", expand=True)

    def files(self) -> list[Path]:
        kept = self.app.files.copies(self.case) if self.attached else {}
        return [p for x in self.attached if guard.there(p := kept.get(x) or Path(x))]      # der Pfad stammt aus dem Fall

    def pick_image(self):
        self.attach(filedialog.askopenfilenames(parent=self, filetypes=[("Bilder", "*.png *.jpg *.jpeg *.webp")]))

    def pick_save(self):
        self.attach(filedialog.askopenfilenames(parent=self, initialdir=str(self.app.save_root), filetypes=[("Spielstand", f"*{SAV}")]))

    def attach(self, more):
        """more = None nimmt alle heraus."""
        self.attached = [] if more is None else list(dict.fromkeys(self.attached + [str(Path(p)) for p in more]))
        if self.auto:
            self.keep()
        self.look()

    # ---------- Übersetzen ----------
    def translate(self):
        app, now = self.app, self.typed()
        if self.busy or not now:
            return
        if app._busy or app.batch:
            self.lbl.configure(text=app.why_busy())
            return
        name, store = english.model(app), []
        masked = english.mask(now, store)
        if not english.worth(masked):
            self.lbl.configure(text="Nichts zu übersetzen.")
            return
        cfg, able, engine = dict(app.cfg), app._abilities.get(name, ()), ais.pick(app, ais.LOCAL)
        self.busy = True
        self.lbl.configure(text=f"Übersetze mit {name if ais.local(engine) else aibutton.named(engine)} …")
        self.look()

        def done(got: str, why: str):
            if not self.winfo_exists():
                return
            self.busy = False
            if got and self.text() == self.made and self.typed() == now:      # inzwischen Getipptes gilt
                self.done = now, got
                self.show()
                if self.auto:
                    self.keep()
                self.lbl.configure(text="Übersetzt. Bitte lesen, bevor du es weitergibst.")
            else:
                self.lbl.configure(text=f"Übersetzen fehlgeschlagen: {why}" if why else "Inzwischen hat sich der Text geändert. Bitte noch einmal übersetzen." if got else "Die KI hat keine brauchbare Übersetzung geliefert.")
                self.look()

        def work():
            try:
                got, why = english.unmask(english.ask(cfg, name, able, {"text": masked}).get("text"), english.marks(masked), store), ""
            except Exception as exc:  # noqa: BLE001
                got, why = "", str(exc)
            app.q.put(("callback", lambda: done(got, why)))
        if ais.local(engine):
            threading.Thread(target=work, daemon=True).start()
        elif not english.far(app, engine, {"text": masked}, lambda out: done(english.unmask(out.get("text"), english.marks(masked), store), ""), lambda: done("", "")):
            self.busy = False
            self.lbl.configure(text="")
            self.look()

    # ---------- Hinaus ----------
    def copy(self, n: int):
        parts = rp.split_message(self.outgoing())
        if n >= len(parts) or not self.keep():
            return
        self.app.copy_str(parts[n])
        self.sent("copied")
        self.lbl.configure(text=join("Kopiert, aber noch nicht gesendet. Im Beitrag einfügen (Strg + V), danach hier „steht im Forum“ anhaken.", "Es sind mehrere Nachrichten." if len(parts) > 1 else ""))

    def copy_files(self):
        """Spielstände nur als Kopie ohne Spielernamen. Was sich nicht bereinigen lässt, bleibt da."""
        files, base = self.files()[:rp.MAX_FILES], self.app.app_dir / "bugreports"
        if self.busy or not files:
            return

        def job():
            try:
                return cleansave.several(files, base)
            except OSError as exc:
                raise signin.NotThere(str(exc)) from None

        def done(got, exc):
            if exc:
                self.lbl.configure(text=f"Das ging nicht: {exc}")
                return
            good, left = got
            ok = bool(good) and winhelp.copy_files(good, self.winfo_id())
            self.lbl.configure(text=join("" if left and not good else "Anhänge kopiert, jetzt in Discord einfügen (Strg + V)." if ok else "Die Anhänge ließen sich nicht kopieren.",
                                         f"Nicht dabei: {', '.join(p.name for p in left)}. Das Werkzeug konnte die Spielernamen nicht sicher herausnehmen." if left else ""))
        if any(p.suffix.lower() == SAV for p in files):
            self.lbl.configure(text="Nehme Spielernamen heraus …")
        self._work(job, done)

    def send(self):
        """Als Kommentar unter den Bericht, derselbe Weg wie beim Melden: ohne private Namen in Pfaden, ohne Befehle an das Repo."""
        import tellrepo
        no = self.no
        if self.busy or not no or not self.text() or not self.keep():
            return
        if vanished.gone(self.app, no):
            self.lbl.configure(text=vanished.WHY)
            return
        body = "\n\n".join(x for x in (tellrepo.calm(self.outgoing()), self.order()) if x)
        other = whose.strange(self.app, self.case)
        ask = [f"⚠ {tr('Das ist der Bericht von jemand anderem:')} {other['title']}"] if other and self._belongs() != whose.OTHER else []
        ask += ["⚠ Vielleicht steht das schon dort."] * (self.var_repo.get() or self.unsure) + ["⚠ Dein Benutzername kommt im Text vor."] * tellrepo.named(body) + ["⚠ Ein Teil ist noch deutsch."] * bool(rp.german_left(body))
        if not messagebox.askyesno("Ins Berichte-Repo", "\n\n".join([f"Diesen Text öffentlich unter Bericht Nr. {no} schreiben, unter deinem GitHub-Namen?", *ask, body[:700] + (" …" if len(body) > 700 else "")]),
                                   icon="warning" if ask else "question", default="no" if ask else "yes", parent=self):
            return
        self.sending = True
        self.lbl.configure(text="Sende …")
        told = self.goes() if self.order() else ""
        self._work(lambda: self.account.comment(no, body), lambda _, exc: (self._sent(no, exc), told and not exc and self.told(no, told)))

    def _sent(self, no: int, exc):
        self.sending = False
        if exc:
            self.unsure = self.unsure or isinstance(exc, signin.Unsure)
            self.lbl.configure(text=str(exc))
            return
        self.unsure = False
        self.var_repo.set(True)
        self.sent("repo")
        self.app.activity.note("Fall", f"Nachtrag ins Berichte-Repo: Nr. {no}")
        files = self.files()
        self.lbl.configure(text=join(f"Steht jetzt unter Bericht Nr. {no}.", "Nehme Spielernamen heraus …" if any(p.suffix.lower() == SAV for p in files) else "Stelle die Dateien zusammen …" if files else ""))
        if files:
            self._gather(no, files)

    def _gather(self, no: int, files: list[Path]):
        """Anhängen muss sie ein Mensch im Browser. Damit er nicht zum Original greift, liegt alles bereinigt in einem eigenen Ordner bereit."""
        import attach
        base = self.app.app_dir / "bugreports"
        saves = [p for p in files if p.suffix.lower() == SAV]

        def job():
            try:
                return attach.gather(rp.Report(screenshots=[p for p in files if p not in saves], saves=saves), base, no, strict=True)
            except OSError as exc:
                raise signin.NotThere(str(exc)) from None

        def done(kit, exc):
            if exc:
                self.lbl.configure(text=f"Das ging nicht: {exc}")
                return
            self.lbl.configure(text=join(f"Steht jetzt unter Bericht Nr. {no}.", attach.told(kit)) if kit.files else join(f"Steht jetzt unter Bericht Nr. {no}.", f"Nicht dabei: {', '.join(kit.left)}."))
            if kit.files:
                self.app.report_page._open(kit.folder)
                webbrowser.open(f"{pullcase.REPO}/issues/{no}")
        self._work(job, done)

    def goes(self) -> str:
        """Status, der mit dem Kommentar ins Repo geht, leer = keiner."""
        return ""

    def told(self, no: int, status: str):
        """Merken, dass dieser Status schon draußen ist. Sonst böte das Werkzeug an, ihn noch einmal zu schicken."""
        import reposync
        if theirs := next((v.get("status") for v in self.app.repo.links.values() if v["no"] == no), ""):
            self.app.repo.decide(self.case, status, theirs, reposync.SENT)

    def order(self) -> str:
        """Zeile für das Repo, die nicht aus dem Text stammt."""
        return ""

    def ticked(self):
        self.sent("forum", self.var_forum.get())
        self.sent("repo", self.var_repo.get())

    def leave(self):
        """Das Werkzeug geht zu."""
        self.keep()

    def close(self):
        if self.sending:                                     # sonst wüsste niemand, ob es angekommen ist
            return
        self.keep()
        self.closed = True
        self.destroy()


class Window(Out):
    def __init__(self, app, case: str, last: bool = False, account: signin.Account | None = None):
        """last: gleich die zuletzt dazugekommene zeigen, zum Beispiel aus MIDAS"""
        self.items, self.at = [], -1
        super().__init__(app, case, account)
        self.items = self.load()
        first = len(self.items) - 1 if last else next((i for i, x in enumerate(self.items) if is_open(x, self.link)), -1)
        self.choose(first)
        if first < 0:
            self.txt.focus_set()

    def load(self) -> list[dict]:
        if self.there():
            return clean(self.app._adds)
        try:
            c = self._case()
            return clean(json.loads(c.file.read_text(encoding="utf-8")).get("adds")) if c else []
        except (OSError, ValueError, AttributeError):
            return []

    def fields(self, f):
        app, s = self.app, self.app.scale
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Für Neues zu einem Fall, der schon gemeldet ist. Der Bericht und der Status bleiben, wie sie sind. Von selbst geht nichts hinaus.")).pack(fill="x", pady=(2, 6))
        self.tree = app._tree(f, (("day", "Tag", 100, False), ("version", "Mod-Version", 110, False), ("kind", "Art", 110, False), ("text", "Text", 330, True), ("forum", "Im Forum" if outlets.discord() else "Weitergegeben", 90, False), ("repo", "Im Repo", 90, False)), sort=False, name="followups")
        self.tree.configure(height=3, selectmode="browse")
        self.tree.master.pack_configure(expand=False)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.picked())
        self.tree.bind("<Delete>", lambda e: self.drop())
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(6, 0))
        ttk.Label(row, text="Was ist neu?", style="Head.TLabel").pack(side="left")
        self.btn_drop = ttk.Button(row, text="🗑 Löschen", style="SmallStop.TButton", command=self.drop)
        self.btn_drop.pack(side="right")
        self.btn_new = ttk.Button(row, text="＋ Noch eine", style="Small.TButton", command=self.new)
        self.btn_new.pack(side="right", padx=6)
        self.txt = app._textbox(f, height=4, mono=False)
        self.txt.master.pack(fill="x", pady=(2, 0))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        for ev in ("<KeyRelease>", "<<Paste>>", "<<Cut>>", "<<Undo>>"):
            self.txt.bind(ev, lambda e: self.after_idle(self.follow), add="+")
        line = ttk.Frame(f)
        line.pack(fill="x", pady=(6, 0))
        self.var_version, self.var_day, self.var_where = tk.StringVar(self), tk.StringVar(self), tk.StringVar(self)
        for text, var, wide in (("Mod-Version:", self.var_version, 12), ("Datum:", self.var_day, 11), ("Stelle, wenn bekannt:", self.var_where, 34)):
            ttk.Label(line, text=text).pack(side="left")
            ent = ttk.Entry(line, textvariable=var, width=wide)
            ent.pack(side="left", padx=(4, 12))
            ent.bind("<KeyRelease>", lambda e: self.after_idle(self.follow))
        flow.Wrap(line, s)
        self.pin_row(f)

    # ---------- Felder ----------
    def typed(self) -> str:
        return self.txt.get("1.0", "end").strip()

    def compose(self) -> str:
        said = self.said()
        return message(said, self.var_version.get().strip(), self.var_where.get().strip()) if said else ""

    def look(self):
        super().look()
        self.btn_drop.configure(state="normal" if self.at >= 0 else "disabled")
        self.btn_new.configure(state="normal" if self.at >= 0 or self.typed() else "disabled")

    # ---------- Liste ----------
    def fill(self):
        t = self.tree
        t.delete(*t.get_children())
        for i, x in enumerate(self.items):
            words = " ".join((x["said"] or x["text"].partition("\n")[2] or x["text"]).split())
            t.insert("", "end", iid=str(i), values=(x["day"], x["version"], tr(kind(x)), words[:120], "✓" if x["forum"] else tr("kopiert") if x["copied"] else tr("nein"), "✓" if x["repo"] else tr("nein") if self.no else "–"))
        if self.at >= 0:
            t.selection_set(str(self.at))
            t.see(str(self.at))

    def picked(self):
        got = self.tree.selection()
        if got and int(got[0]) != self.at:
            to = int(got[0])
            self.keep()
            self.choose(to)

    def choose(self, i: int):
        x = self.items[i] if 0 <= i < len(self.items) else {}
        self.at = i if x else -1
        self.var_version.set(x.get("version", "") or ("" if x else rp.mod_hash(self.app.version)))
        self.var_day.set(x.get("day") or devtalk.today())
        self.var_where.set(x.get("where", ""))
        self.var_forum.set(x.get("forum", False))
        self.var_repo.set(x.get("repo", False))
        self.attached, self.unsure = list(x.get("files", ())), False
        self.app._set_text(self.txt, x.get("said", ""))
        self.done = x.get("said", ""), x.get("english", "")
        self.show(x.get("text") or None)
        self.fill()

    def new(self):
        self.keep()
        self.choose(-1)
        self.txt.focus_set()

    def keep(self) -> bool:
        """Was in den Feldern steht, in den Fall. Ergebnis: Gibt es eine Nachmeldung, zu der sie gehören?"""
        now = {"said": self.typed(), "english": "" if self.said() == self.typed() else self.said(), "text": self.text(), "version": self.var_version.get().strip(), "day": self.var_day.get().strip() or devtalk.today(), "where": self.var_where.get().strip(), "files": list(self.attached),
               "forum": self.var_forum.get(), "repo": self.var_repo.get()}
        if not now["said"] and not now["text"]:
            return False
        old = self.items[self.at] if self.at >= 0 else {}
        if old and all(old[k] == v for k, v in now.items()):
            return True
        x = clean([old | now])[0]
        if old:
            self.items[self.at] = x
        else:
            self.items.append(x)
            self.at = len(self.items) - 1
        return self.save()

    def save(self) -> bool:
        ok = self.write(lambda app: setattr(app, "_adds", [dict(x) for x in self.items]))
        self.fill()
        return ok

    def sent(self, how: str, on: bool = True):
        if self.keep() and self.items[self.at][how] != on:
            self.items[self.at][how] = on
            self.save()

    def drop(self):
        if self.at < 0:
            return
        x = self.items[self.at]
        words = " ".join((x["said"] or x["text"]).split())
        if not messagebox.askyesno("Nachtrag löschen", f"Diesen Nachtrag löschen?\n\n{x['day']}: {words[:200]}{' …' if len(words) > 200 else ''}\n\nWas schon im Forum oder im Repo steht, bleibt dort.", icon="warning", default="no", parent=self):
            return
        self.items.pop(self.at)
        at, self.at = min(self.at, len(self.items) - 1), -1
        self.save()
        self.choose(at)


def reported(app, case: str) -> bool:
    c = next((c for c in app.known_cases if c.id == case), None)
    return app.reported if app.case_id(create=False) == case else bool(c and not c.kind and (c.link or c.status not in cs.UNSENT))


def settle(app, case: str) -> bool:
    """Offene Fenster zu diesem Fall sichern und schließen, bevor das Werkzeug selbst etwas dazulegt. False = eines bleibt offen."""
    for w in [w for w in app.winfo_children() if isinstance(w, Out) and w.case == case]:
        w.close()
        if w.winfo_exists():
            return False
    return True


def show(app, case: str, last: bool = False) -> Window | None:
    """Ein Fenster je Fall. Nur für gemeldete: In einen Entwurf gehört Neues direkt hinein."""
    if not reported(app, case):
        refuse.why(app, "Nachmeldungen gibt es erst für gemeldete Fälle. In einen Entwurf schreibst du Neues direkt hinein.")
        return None
    for w in [w for w in app.winfo_children() if isinstance(w, Window) and w.case == case]:
        w.lift()
        return w
    return Window(app, case, last)

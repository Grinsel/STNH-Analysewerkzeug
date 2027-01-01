"""
Die Arbeit an einem Fall als ein Weg mit drei Schritten: Beschreiben, Suchen, Bericht.

  STEPS    die Schritte
  rows     was der Fall schon hat, je Schritt. Nur aus dem, was geladen ist, denn gefragt wird mehrmals je Sekunde
  advice   der nächste sinnvolle Schritt als Satz, dazu der Knopf dorthin. Steht der Knopf schon auf der offenen Seite, bleibt es beim Satz
  Side     die Leiste links, auf beiden Seiten des Falls dieselbe. Ein Klick führt an die Stelle
  Bar      die Zeile darüber: Satz und Hauptknopf, rechts die Fallliste. Was man selten braucht, steckt unter „Mehr“

Hier wird nichts gespeichert und nichts verschickt.
"""
from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Callable

import devtalk
import flow
import glance
import tables
from lang import tr
from tips import tip

WRITE, SEARCH, REPORT = 1, 2, 3
STEPS = {WRITE: "Beschreiben", SEARCH: "Suchen", REPORT: "Bericht"}
SAID = {WRITE: "Was stimmt nicht? Dazu Bilder und Spielstände.", SEARCH: "Die Stelle in der Mod finden und bei Bedarf analysieren.", REPORT: "Angaben ergänzen, ansehen und melden."}
WIDE = 178                                       # Breite der Leiste, bei Vergrößerung 1
THERE, LACKS, OPEN = "✓", "–", "●"               # vorhanden, fehlt, hier ist etwas zu tun


@dataclass(frozen=True)
class Row:
    key: str
    step: int
    name: str
    sign: str
    value: str = ""                              # deutsch, oder eine Zahl


def rows(app) -> list[Row]:
    r, there = app.report_page, _sign
    said = bool(app.txt_desc.get("1.0", "end").strip())
    out = [Row("desc", WRITE, "Beschreibung", THERE if said else OPEN, "" if said else "fehlt"),
           Row("pics", WRITE, "Bilder", there(app.images), str(len(app.images) or "")),
           Row("saves", WRITE, "Spielstände", there(r.saves or app._save_text), str(len(r.saves) or "")),
           Row("hits", SEARCH, "Fundstellen", there(app._bug_ctx_text), str(len(app.bug_hits) or ""))]
    if app.expert or app._last_bug_analysis:
        out.append(Row("ai", SEARCH, "KI-Analyse", there(app._last_bug_analysis), glance.WORD.get(at, "") if app._last_bug_analysis and (at := glance.level({"verdict": app._verdict, "analysis": app._last_bug_analysis, "glance": app._glance, "stages": app._stages})) else ""))
    light = r.light
    out.append(Row("fields", REPORT, "Angaben", {"grün": THERE, "gelb": THERE}.get(light, OPEN), {"rot": "es fehlt noch etwas", "gelb": "besser wäre mehr", "grün": "vollständig"}.get(light, "")))
    out.append(Row("status", REPORT, "Status", there(app.reported), r.status or "Entwurf"))
    if app.reported or app._dialog:
        out.append(Row("talk", REPORT, "Entwickler", there(app._dialog), str(len(app._dialog) or "")))
    return out


def _sign(on) -> str:
    return THERE if on else LACKS


def advice(app, n: int) -> tuple[str, str, Callable | None]:
    """(Satz, Knopf, was er tut). n: steps.next_step"""
    at, report = app.case_step(), lambda: app.show_step(REPORT)
    if n == 1:
        return "Als Nächstes: Beschreibe, was nicht stimmt.", "" if at == WRITE else "Beschreiben", lambda: app.show_step(WRITE)
    if n == 3:
        return "Als Nächstes: Im Mod nach der Stelle suchen.", "" if at == SEARCH else "🔎  Im Mod suchen", app.search_now
    if n == 4 and not app._bug_ctx_text:
        return "Als Nächstes: Das Thema gleich analysieren.", "" if at == SEARCH else "Zur Analyse", lambda: app.show_step(SEARCH)
    if n == 4 and at == WRITE:
        return "Als Nächstes: Die Fundstellen ansehen.", "Fundstellen ansehen", lambda: app.show_step(SEARCH)
    if n in (4, 5) and at != REPORT:
        return "Als Nächstes: Fundstellen ansehen, wenn nötig analysieren. Danach kommt der Bericht." if n == 4 else "Als Nächstes: Den Bericht ausfüllen und melden.", "Weiter zum Bericht", report
    if n in (4, 5):
        return "Als Nächstes: Angaben ergänzen. Rechts steht, was fehlt." if app.report_page.light == "rot" else "Als Nächstes: Den Bericht noch einmal ansehen und melden.", "", None
    return devtalk.standing(app._dialog, app.report_page.status, app.reported), devtalk.button(len(app._dialog)), app.dev_talk


class Side(ttk.Frame):
    """Leiste links auf einer Seite des Falls. body: Dorthin kommt der Inhalt der Seite."""

    def __init__(self, app, page: ttk.Frame):
        s = app.scale
        super().__init__(page, width=round(WIDE * s))
        self.app, self.heads, self.lines, self._shown = app, {}, {}, None
        self.pack(side="left", fill="y", padx=(0, round(8 * s)))
        self.pack_propagate(False)
        ttk.Frame(page, style="Grip.TFrame", width=max(1, round(s))).pack(side="left", fill="y", padx=(0, round(8 * s)))
        self.body = flow.Back(page)
        self.body.pack(side="left", fill="both", expand=True)
        for n, name in STEPS.items():
            head = self.heads[n] = tip(ttk.Label(self, text=f"{n}  {tr(name)}", style="Strip.TLabel", cursor="hand2", takefocus=1), SAID[n])
            head.log_name = f"Schritt {name}"
            head.pack(fill="x", pady=(0 if n == WRITE else round(12 * s), round(2 * s)))
            self._link(head, lambda n=n: app.show_step(n))
            box = self.lines[n] = ttk.Frame(self)
            box.pack(fill="x")

    def _link(self, w: tk.Misc, go: Callable):
        def press(e=None):
            if not (self.app.locked and self.app.hindered()):
                self.app.activity.note("Knopf", getattr(w, "log_name", ""))
                go()
            return "break"
        w.bind("<ButtonRelease-1>", press)
        for seq in ("<Return>", "<space>"):
            w.bind(seq, press)
        return press

    def relabel(self):
        for n, head in self.heads.items():
            head.configure(text=f"{n}  {tr(STEPS[n])}")
        self._shown = None

    def show(self, got: list[Row], at: int):
        if (now := (tuple(got), at)) == self._shown:
            return
        self._shown = now
        for n, head in self.heads.items():
            head.state(["selected" if n == at else "!selected"])
        for n, box in self.lines.items():
            for w in box.winfo_children():
                w.destroy()
            for r in (r for r in got if r.step == n):
                self._line(box, r)

    def _line(self, box: ttk.Frame, r: Row):
        app, s = self.app, self.app.scale
        f = ttk.Frame(box, takefocus=1, cursor="hand2", padding=(round(10 * s), round(2 * s), round(4 * s), round(2 * s)))
        f.log_name, f.key = f"Leiste: {r.name}", r.key
        f.pack(fill="x")
        sign = ttk.Label(f, text=r.sign, width=2, foreground=app.pal[{THERE: "ok", OPEN: "warn"}.get(r.sign, "muted")])
        name, value = ttk.Label(f, text=r.name), ttk.Label(f, text=r.value, style="Muted.TLabel")
        sign.grid(row=0, column=0, sticky="nw")
        name.grid(row=0, column=1, sticky="w")
        f.columnconfigure(1, weight=1)
        room = round((WIDE - 14) * s) - sign.winfo_reqwidth() - name.winfo_reqwidth() - round(6 * s)
        if r.value and value.winfo_reqwidth() <= room:
            value.grid(row=0, column=2, sticky="e")
        elif r.value:                                        # zu lang für eine Zeile: darunter
            value.configure(wraplength=round((WIDE - 14) * s) - sign.winfo_reqwidth())
            value.grid(row=1, column=1, columnspan=2, sticky="w")
        press = self._link(f, lambda: go(app, r.key))
        for w in (sign, name, value):
            w.bind("<ButtonRelease-1>", press)
        lit = lambda on: name.winfo_exists() and name.configure(foreground=app.pal["accent" if on else "fg"])
        for seq, on in (("<Enter>", True), ("<FocusIn>", True), ("<Leave>", False), ("<FocusOut>", False)):
            f.bind(seq, lambda e, on=on: lit(on))


def go(app, key: str) -> None:
    """Wohin eine Zeile der Leiste führt."""
    if key == "talk":
        app.dev_talk()
    elif key in ("fields", "status"):
        app.show_step(REPORT)
    elif key in ("hits", "ai"):
        app.show_step(SEARCH)
        page = app.txt_bug_ctx.master if key == "hits" else app.txt_bug_ai.master
        if str(app.bug_nb.tab(page, "state")) != "hidden":
            app.bug_nb.select(page)
    else:
        app.show_step(WRITE)
        if key == "desc":
            app.txt_desc.focus_set()


class Bar(ttk.Frame):
    """parts: was unter „Mehr“ steht, (Name oder Funktion dafür, Befehl), None = Trennlinie"""

    def __init__(self, app, parts: tuple):
        super().__init__(app)
        self.app, self.parts, self._shown, self.go, near = app, parts, None, None, round(4 * app.scale)
        self.btn_more = tip(ttk.Menubutton(self, text="Mehr"), "Einen Vorschlag daraus machen, Hinweistexte, Debug-Ordner, Archiv und Verwerfen.")
        self.btn_more.log_name = "Mehr zum Fall"
        self.btn_more.menu = tables.new_menu(self.btn_more)
        self.btn_more.menu.configure(postcommand=self.fill)
        self.btn_more.configure(menu=self.btn_more.menu)
        self.btn_more.pack(side="right")
        self.btn_new = ttk.Button(self, text="＋ Neuer Fall", command=app.new_case)
        self.btn_new.pack(side="right", padx=near)
        self.btn_load = tip(ttk.Button(self, text="Laden", command=app.load_case), "Den gewählten Fall öffnen.")
        self.btn_load.pack(side="right")
        self.cmb = tip(ttk.Combobox(self, state="readonly", width=24), "Welcher gespeicherte Fall soll geöffnet werden?")
        self.cmb.pack(side="right", padx=near)
        self.btn = ttk.Button(self, style="Accent.TButton", command=lambda: self.go and self.go())
        self.btn.log_name = "Nächster Schritt"
        self.lbl = app._wrapped(ttk.Label(self, style="Next.TLabel"))
        self.lbl.pack(side="left", fill="x", expand=True, padx=(0, near))
        flow.Wrap(self, app.scale)

    def fill(self):
        m, p = self.btn_more.menu, self.app.pal
        m.delete(0, "end")
        m.configure(bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"])
        for x in self.parts:
            m.add_separator() if x is None else m.add_command(label=tr(x[0]() if callable(x[0]) else x[0]), command=x[1])

    def show(self, n: int):
        said, name, self.go = advice(self.app, n)
        if (now := (said, name)) == self._shown:
            return
        self._shown = now
        self.lbl.configure(text=said)
        if bool(name) != bool(self.btn.winfo_manager()):
            flow.free(self)
            self.btn.pack(side="left", padx=(0, round(10 * self.app.scale)), before=self.lbl) if name else self.btn.pack_forget()
        if name:
            self.btn.configure(text=name)

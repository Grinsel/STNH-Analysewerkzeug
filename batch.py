"""
Mehrere Entwürfe nacheinander analysieren: erst lokal vorsortieren, dann die unklaren an Claude.

Jeder Fall läuft durch dieselben Schritte wie von Hand: laden, wenn nötig im Mod suchen, analysieren, speichern. Solange liegt ein
Fenster davor, das die übrige Oberfläche sperrt. Sonst landete Getipptes im falschen Fall. Danach kommt der vorher offene Fall
mit allem zurück, was noch nicht gespeichert war.
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

import cases as cs
import costs
import places
from lang import tr

QUOTA = re.compile(r"\b(?:Kontingent|limit|quota|credit|billing|log ?in|authenticat\w*|401|429|529)|überlastet|nicht gefunden|nicht erreichbar", re.I)


def split(chosen: list[cs.Case], engine: str, edition: str) -> tuple[list[cs.Case], list[tuple[cs.Case, str]]]:
    """(die drankommen, übersprungene mit Grund). Älteste zuerst."""
    todo, skipped = [], []
    for c in sorted(chosen, key=lambda c: c.id):
        why = ("ist ein Vorschlag" if c.kind else "liegt im Archiv" if c.archived else "schon gemeldet" if c.status not in ("", "Entwurf") else
               "gehört zur anderen Fassung der Mod" if c.edition and c.edition != edition else
               "keine Beschreibung" if not c.described else
               "komplexes Thema, nur mit Claude" if c.hard and engine == "ollama" else "")
        if why:
            skipped.append((c, why))
        else:
            todo.append(c)
    return todo, skipped


def question(todo: list[cs.Case], skipped: list, check: int = 0) -> str:
    """Rückfrage vor Claude: Anzahl und Titel. check: Claude prüft nur, höchstens so oft je Entwurf."""
    one = len(todo) == 1
    lines = [("1 Entwurf lokal analysieren und Claude prüfen lassen?" if one else f"{len(todo)} Entwürfe lokal analysieren und Claude prüfen lassen?") if check else
             "1 Entwurf von Claude analysieren lassen?" if one else f"{len(todo)} Entwürfe nacheinander von Claude analysieren lassen?", ""] + [f"• {c.day} – {c.title[:70]}" for c in todo[:10]]
    lines += [cs.more_cases(len(todo) - 10)] if len(todo) > 10 else []
    lines += ["", (costs.text(1) if check * len(todo) == 1 else costs.text(check * len(todo))) if check else
              "Je Entwurf geht eine Anfrage an Claude, ohne Gegenprüfung. Das kostet Kontingent."]
    return "\n".join(lines + (["Übersprungen wird 1 markierter Fall." if len(skipped) == 1 else f"Übersprungen werden {len(skipped)} markierte Fälle."] if skipped else []))


class Batch(tk.Toplevel):
    """Fortschrittsfenster und Ablauf. Startet sofort."""

    def __init__(self, app, todo: list[cs.Case], skipped: list, engine: str, finished=lambda rest, unclear: None, review: str = "", model: str = "",
                 how: dict[str, tuple[str, str]] | None = None):
        """how: je Fall ein eigener Weg (KI, Prüfer), siehe triage.py. Sonst gilt für alle engine und review.
        review: Prüfer, leer = ohne. model: lokales Modell nur für diese Reihe, leer = das eingestellte."""
        super().__init__(app)
        self.how = how or {}
        self.review, self.model, self.model_before = review, model, app.cmb_model.get()
        self.app, self.engine, self.finished = app, engine, finished
        self.todo, self.pos, self.stop, self.step, self.over = todo, -1, False, "next", False
        self.done: dict[str, str] = {}                      # Fall -> Ergebnis
        self.failed: list[str] = []
        self.error, self.row = "", 0                        # Meldung des laufenden Falls, Fehler in Folge
        self.title("Mehrere Entwürfe analysieren")
        places.remember(app, self, "batch", (int(760 * app.scale), int(420 * app.scale)))
        self.minsize(int(560 * app.scale), int(300 * app.scale))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.var_head, self.var_now = tk.StringVar(), tk.StringVar()
        ttk.Label(f, textvariable=self.var_head, style="Head.TLabel").pack(anchor="w")
        app._wrapped(ttk.Label(f, textvariable=app.var_info, style="Muted.TLabel")).pack(fill="x", pady=(2, 4))
        self.bar = ttk.Progressbar(f, maximum=max(1, len(todo)))
        self.bar.pack(fill="x", pady=(0, 8))
        row = ttk.Frame(f)
        row.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(row, text="⏹ Nach diesem Fall anhalten", command=self.halt)
        self.btn.pack(side="right")
        ttk.Label(row, textvariable=self.var_now, style="Muted.TLabel").pack(side="left")
        self.list = app._tree(f, (("title", "Titel", 460, True), ("result", "Ergebnis", 230, True)), sort=False)
        for c in todo:
            self.list.insert("", "end", iid=c.id, values=(c.title, ""))
        for c, why in skipped:
            self.list.insert("", "end", values=(c.title, tr("übersprungen") + ": " + tr(why)))
        app.apply_theme()
        self.protocol("WM_DELETE_WINDOW", self.halt)
        self._keep()
        app.batch = self
        if model:
            app.cmb_model.set(model)
        try:
            self.grab_set()
        except tk.TclError:                                  # Fenster noch nicht zu sehen
            self.after(100, lambda: self.winfo_exists() and not self.over and self.grab_set())
        self._tick()

    # ---------- offener Fall ----------
    def _keep(self):
        """Offenen Fall sichern, dazu alles, was nicht im Fall gespeichert wird."""
        app = self.app
        app.report_page.link_entered()
        app.keep_case()
        self.kept = {"case": app.case_id(create=False), "ask": app.txt_ask.get("1.0", "end-1c"), "terms": app.var_terms.get(),
                     "task": app.var_task.get(), "auto": app._auto_terms, "complex": app.var_complex.get(), "states": app._save_states,
                     "link": app.report_page.var_link.get(), "tab": app.bug_nb.index("current")}

    def _give_back(self):
        app, k = self.app, self.kept
        f = app.CASES / f"{k['case']}.json"
        if k["case"] and f.is_file():
            app._load_case(f)
        else:                                                # war leer oder hatte nur eine Kennung
            app.new_case(keep=False)
            app._case_id = k["case"]
        app.var_terms.set(k["terms"])
        app.var_task.set(k["task"])
        app.var_complex.set(k["complex"])
        app._complex_changed()
        app._auto_terms, app._save_states = k["auto"], k["states"]
        app._set_text(app.txt_ask, k["ask"])
        app.report_page.var_link.set(k["link"])
        app.bug_nb.select(k["tab"])

    # ---------- Ablauf ----------
    def halt(self):
        """Abbrechen: Der laufende Fall wird noch fertig. Am Ende schließt derselbe Knopf das Fenster."""
        if self.over:
            self.destroy()
            return
        self.stop = True
        self.btn.configure(state="disabled")
        self.var_now.set("Hält nach dem laufenden Fall an …")

    def fail(self, msg: str):
        """Statt einer Fehlermeldung, die auf einen Klick wartet."""
        self.error = msg or "Fehler"

    def _tick(self):
        if not self.app._busy:
            try:
                getattr(self, "_" + self.step)()
            except Exception as exc:  # noqa: BLE001 – ein kaputter Fall darf die übrigen nicht aufhalten
                self.app.journal.error(self.app.case_id(create=False), f"Mehrere Entwürfe: {type(exc).__name__}: {exc}")
                self.error = f"{type(exc).__name__}: {exc}"
                self.step = "result"
        if not self.over:
            self.after(60, self._tick)

    def _next(self):
        self.pos += 1
        if self.stop or self.pos >= len(self.todo):
            self._finish()
            return
        c = self.todo[self.pos]
        self.error = ""
        self.var_head.set(f"Entwurf {self.pos + 1} von {len(self.todo)}: {c.title[:80]}")
        self.list.set(c.id, "result", tr("läuft …"))
        self.list.see(c.id)
        self.app._load_case(c.file)
        self.step = "search"

    def _search(self):
        self.step = "analyse"
        if not self.app._bug_ctx_text:
            self.app.start_bug_search()

    def _analyse(self):
        self.step = "result"
        if not self.error:
            self.app._result = ""
            engine, review = self.how.get(self.todo[self.pos].id, (self.engine, self.review))
            self.app.analyse_bug(engine, review=review)

    def _result(self):
        c, got = self.todo[self.pos], self.app._result
        if self.error or not got:                            # nichts gespeichert, der Entwurf ist wie vorher
            self.failed.append(c.id)
            self.row += 1
            self.list.set(c.id, "result", "✗ " + tr(self.error or "keine Antwort").splitlines()[0][:160])
            if QUOTA.search(self.error) or self.row >= 2:
                self.stop = True                             # bei den übrigen ginge es genauso schief
        else:
            self.done[c.id], self.row = got, 0
            if QUOTA.search(self.app._ai_note):              # Claude kann nicht mehr prüfen, die Analyse selbst ist gespeichert
                self.stop = True
            self.list.set(c.id, "result", tr(got))
        self.bar.configure(value=self.pos + 1)
        self.step = "next"

    def _finish(self):
        self.over = True
        self.app.batch = None
        if self.model and self.model != self.model_before:   # oben rechts steht wieder das eigene
            self.app.cmb_model.set(self.model_before)
            self.app.cfg["ollama_model"] = self.model_before
            self.app.save_cfg()
        self.grab_release()
        self._give_back()
        rest = [c.id for c in self.todo if c.id not in self.done]
        for i in rest:
            if i not in self.failed:
                self.list.set(i, "result", tr("noch offen"))
        self.var_head.set(f"Fertig: {len(self.done)} von {len(self.todo)} analysiert." + (f" {len(rest)} sind noch übrig." if rest else ""))
        self.var_now.set("Die übrigen sind in „Meldungen“ markiert. Zum Weitermachen dort auf „Vorsortieren …“ klicken, die Wege sind gespeichert." if rest and self.how else
                         "Die übrigen sind in „Meldungen“ markiert. Zum Weitermachen dort noch einmal klicken." if rest else
                         "Was nicht belegt ist, ist in „Meldungen“ markiert." if self.engine == "ollama" else "")
        self.btn.configure(text="Schließen", state="normal")
        self.app.refresh_cases()
        self.app.var_info.set(self.var_head.get())
        self.finished(rest, [i for i, r in self.done.items() if r in ("unklar", "Belege fehlen")])

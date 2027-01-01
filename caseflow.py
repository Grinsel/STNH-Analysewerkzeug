"""
Kein getippter Text geht verloren, und nichts landet im falschen Fall.

  at         Ergebnis in den Fall schreiben, für den es gestartet wurde, auch wenn inzwischen ein anderer offen ist
  AutoSave   speichert den offenen Fall kurz nach der letzten Eingabe von selbst
"""
from __future__ import annotations

import json
import time
import tkinter as tk
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from tkinter import ttk

REPORT_STATE = ("_auto_mode", "_auto_start", "_hw_filled", "_idea", "_step", "auto", "unfolded")      # gehört zum Bericht, steht aber nicht im Fall


def _look(app) -> SimpleNamespace:
    """Der offene Fall samt allem, was nur auf dem Bildschirm steht: Schreibmarken, Reiter, Auswahl."""
    r, texts = app.report_page, app.case_texts()
    focus = app.focus_get_safe()
    return SimpleNamespace(
        case=app.case_id(create=False), data=app.case_data(), link=r.var_link.get(), terms=app._auto_terms, states=app._save_states,
        tab=app.bug_nb.index("current"), step=app.bug_step, hits=app.bug_tree.selection(), read_at=app._read_at, chosen=app.cmb_cases.get(), events=app.beginner._events,
        report={k: getattr(r, k) for k in REPORT_STATE if hasattr(r, k)},
        texts=[(t, t.index("insert"), t.yview()[0], [str(x) for x in t.tag_ranges("sel")]) for t in texts],
        entry=(focus, focus.index("insert")) if isinstance(focus, (tk.Entry, ttk.Entry)) else None, base=app.autosave.base)


def _back(app, k: SimpleNamespace) -> None:
    r = app.report_page
    app.show_case(k.data, k.case)
    for name, value in k.data["bugreport"]["vars"].items():     # auch geleerte Felder, die ein Spielstand sonst neu füllt
        r.vars[name].set(value)
    for name, value in k.report.items():
        setattr(r, name, value)
    r._show_cells(fresh=True)
    r._update_step_label()
    r.var_link.set(k.link)
    app._auto_terms, app._save_states, app.beginner._events = k.terms, k.states, k.events
    app.bug_tree.selection_set([i for i in k.hits if app.bug_tree.exists(i)])
    if app.bug_tree.selection():                                # gleich zeigen, sonst merkt er sich die Stelle im einzelnen Treffer statt die im ganzen Text
        app.show_bug_hit()
        app._read_at = k.read_at or app._read_at
    app.bug_nb.select(k.tab)
    app.see_step(k.step)
    app.refresh_cases()
    for t, mark, top, sel in k.texts:
        t.mark_set("insert", mark)
        if sel:
            t.tag_add("sel", *sel)
        t.yview_moveto(top)
    if k.entry:
        k.entry[0].icursor(k.entry[1])
    app.autosave.base = k.base                                  # noch nicht Gespeichertes bleibt als solches bekannt


@contextmanager
def at(app, case: str):
    """Kurz in den Fall wechseln, zu dem ein Ergebnis gehört, danach steht der offene wieder da wie vorher.
    Ergebnis: other = Titel des Falls, wenn gewechselt wurde; gone = den Fall gibt es nicht mehr; archived = er liegt im Archiv und bleibt dort."""
    if not case or case == app.case_id(create=False):
        yield SimpleNamespace(other="", gone=False, archived=False)
        return
    f, stored = app.CASES / f"{case}.json", app.CASES / "_archiv" / f"{case}.json"
    archived = not f.is_file() and stored.is_file()
    try:
        data = json.loads((stored if archived else f).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        yield SimpleNamespace(other="", gone=True, archived=False)
        return
    kept = _look(app)
    app.activity.note("Fall", f"Ergebnis für {case}, offen ist {kept.case or 'keiner'}: kurz gewechselt und zurück")
    try:
        app.show_case(data, case)
        yield SimpleNamespace(other=app.report_page.vars["title"].get().strip() or data.get("title", case), gone=False, archived=archived)
        app.save_case()
        if archived:                                            # bleibt im Archiv, sonst gäbe es ihn doppelt
            f.replace(stored)
    finally:
        info = app.var_info.get()
        _back(app, kept)
        app.var_info.set(info)


class AutoSave:
    """Vergleicht regelmäßig, was in den Feldern steht. So zählt jede Art der Eingabe: Tippen, Diktieren, Einfügen, Auswählen."""
    EVERY, LATEST = 700, 8.0                                    # Millisekunden zwischen zwei Blicken; spätestens nach so vielen Sekunden

    def __init__(self, app):
        self.app, self.last, self.since, self.failed = app, None, 0.0, 0.0
        self.base = self.fields()

    def fields(self) -> tuple:
        """Alles, was man eintragen kann. Von selbst Vorbelegtes zählt nicht."""
        app, r = self.app, self.app.report_page
        text = lambda t: t.get("1.0", "end").strip()
        terms = app.var_terms.get().strip()
        return (text(app.txt_desc), "" if terms == app._auto_terms else terms, app.var_task.get(), app.var_complex.get(), app.var_new_game.get(),
                tuple(map(str, app.images)), tuple(sorted(r.typed().items())), tuple(text(t) for t in r.txt.values()),
                tuple(map(str, r.saves + r.shots + r.files)), r.var_tested.get(), r.var_no_crash.get(), r.hw_own, r.kind, tuple(r.tags or ()), app.beginner._typed() if app.mode == "anfaenger" else ())

    def mark(self) -> None:
        """Der jetzige Stand gilt als gespeichert."""
        self.base, self.last = self.fields(), None

    @property
    def dirty(self) -> bool:
        return self.fields() != self.base

    def flush(self) -> None:
        """Jetzt speichern, wenn es etwas zu speichern gibt. Ein leerer Fall entsteht dabei nicht."""
        app = self.app
        if not self.dirty:
            return
        if app.mode == "anfaenger":
            app.beginner.keep_typed()
        app.keep_case()

    def look(self) -> None:
        now = self.fields()
        if now == self.base:
            self.last = None
            return
        if self.last is None:
            self.since = time.monotonic()
        waited = time.monotonic() - self.since > self.LATEST    # auch wer ohne Pause schreibt, verliert höchstens ein paar Sekunden
        if (now == self.last or waited) and time.monotonic() >= self.failed:
            try:
                self.flush()
                self.since = time.monotonic()
            except OSError as exc:                              # Platte voll oder Datei gesperrt: später noch einmal
                self.failed = time.monotonic() + 30
                self.app.journal.error(self.app.case_id(create=False), f"Von selbst speichern: {exc}")
                self.app.var_info.set(f"Der Fall ließ sich nicht speichern: {exc}")
        self.last = now

    def run(self) -> None:
        try:
            if not (self.app.batch or self.app._loading):       # bei einer Reihe sichert batch.py selbst
                self.look()
        finally:
            self.app.after(self.EVERY, self.run)


def write(path: Path, data: dict) -> None:
    """Erst vollständig schreiben, dann ersetzen: Ein Absturz mittendrin lässt den alten Stand stehen."""
    text, new = json.dumps(data, ensure_ascii=False, indent=1), path.with_suffix(".tmp")
    new.write_text(text, encoding="utf-8")
    try:
        new.replace(path)
    except PermissionError:                                     # gerade von einem anderen Programm geöffnet
        path.write_text(text, encoding="utf-8")
        new.unlink(missing_ok=True)

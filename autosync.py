"""
Von selbst im Berichte-Repo nachsehen, beim Start und danach in Abständen. Nur lesend und nur die öffentliche Seite. In Fälle kommt davon nichts, das bleibt der Klick auf „🔄 Abgleichen“.

  due      ist es wieder so weit?
  Clock    die Uhr dazu. Während einer Analyse wartet sie, ohne Internet passiert nichts, und es geht nie ein Fenster auf
  Choice   die Einstellung: beim Start, und alle …
"""
from __future__ import annotations

import re
import time
import tkinter as tk
from tkinter import ttk

import reposync
from lang import tr

START, EVERY = "repo_start", "repo_every"        # Einstellungen. Bis 1.238 gab es nur „repo_at_start“, und das war aus
HALF, LEAST, MOST = 30, 5, 7 * 24 * 60           # Minuten: Vorgabe, wenigstens, höchstens
FIRST, LOOK = 4000, 60_000                       # Millisekunden bis zum ersten Mal und zwischen zwei Blicken auf die Uhr
TOLD = "Das Werkzeug liest beim Start und alle 30 Minuten die öffentliche Seite mit den Berichten, es schickt nichts. Abschalten geht unter ⚙ Einstellungen, „Meldungen“."
CHOICES = ((30, "30 Minuten"), (360, "6 Stunden"), (-1, "eigene Zahl"), (0, "nie"))


def every(cfg: dict) -> int:
    """Minuten, 0 = nie."""
    v = cfg.get(EVERY, HALF)
    return 0 if v == 0 and not isinstance(v, bool) else min(max(v, LEAST), MOST) if isinstance(v, int) and not isinstance(v, bool) else HALF


def due(cfg: dict, last: float, now: float) -> bool:
    return bool(m := every(cfg)) and now - last >= m * 60


class Clock:
    def __init__(self, app, read=None):
        self.app, self.last = app, time.monotonic()
        self.read = read or (lambda: (reposync.at_start(app), reposync.editions_known(app)))

    def start(self):
        self.app.after(FIRST, self.first)

    def first(self):
        if self.app.cfg.get(START, True) is True:
            self.look()
        self.app.after(LOOK, self.tick)

    def tick(self):
        if due(self.app.cfg, self.last, time.monotonic()):
            self.look()
        self.app.after(LOOK, self.tick)

    def visit(self):
        """„Meldungen“ wurde geöffnet: Was andere geändert haben, soll dort stehen. Höchstens alle fünf Minuten, und nie, wenn das Nachsehen aus ist."""
        if every(self.app.cfg) and time.monotonic() - self.last >= LEAST * 60:
            self.look()

    def look(self) -> bool:
        """False: Gerade läuft etwas, beim nächsten Blick auf die Uhr noch einmal."""
        app = self.app
        if app._busy or app.batch or app._beside or app.cfg.get("choose_level"):
            self.last = float("-inf") if every(app.cfg) else self.last      # nicht 0: Die Uhr zählt ab dem Hochfahren des PCs
            return False
        self.last = time.monotonic()
        if not app.cfg.get("repo_told"):                     # einmal sagen, was da von selbst geschieht
            app.set_option("repo_told", True)
            app.var_info.set(TOLD)
        app.activity.note("Start", "sieht im Berichte-Repo nach")
        self.read()
        return True


class Choice(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.box = ttk.Combobox(self, state="readonly", width=14, values=[tr(n) for _, n in CHOICES])
        self.box.pack(side="left")
        self.own = ttk.Frame(self)
        self.var = tk.StringVar(self)
        self.ent = ttk.Entry(self.own, textvariable=self.var, width=6)
        self.ent.log_name = "Abstand in Minuten"
        self.ent.pack(side="left", padx=(8, 4))
        ttk.Label(self.own, text="Minuten").pack(side="left")
        self.box.bind("<<ComboboxSelected>>", lambda e: self.chosen())
        for ev in ("<Return>", "<FocusOut>"):
            self.ent.bind(ev, lambda e: self.typed())
        self.show()

    def show(self, own: bool = False):
        now = every(self.app.cfg)
        n = next((i for i, (m, _) in enumerate(CHOICES) if m == now), 2)
        n = 2 if own else n
        self.box.current(n)
        self.var.set(str(now or HALF))
        self.own.pack(side="left") if n == 2 else self.own.pack_forget()

    def chosen(self):
        m = CHOICES[self.box.current()][0]
        if m >= 0:
            self.app.set_option(EVERY, m)
        self.show(own=m < 0)
        if m < 0:
            self.ent.focus_set()

    def typed(self):
        if re.fullmatch(r"\s*\d{1,6}\s*", self.var.get()):
            self.app.set_option(EVERY, min(max(int(self.var.get()), LEAST), MOST))
        self.show(own=True)

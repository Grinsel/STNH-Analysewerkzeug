"""
KI-Kosten: Rückfrage vor jeder Anfrage, die Kontingent kostet, und eine verständliche Meldung, wenn es aufgebraucht ist.

  PAID       Dienste, die Kontingent kosten. Eine weitere KI dieser Art kommt nur hier dazu
  Question   Fenster mit „Nicht mehr fragen“, umkehrbar unter ⚙ Einstellungen (OPTIONS)
  used_up    erkennt an der Meldung von Claude Code, dass das Kontingent leer ist, samt Uhrzeit, wenn sie dabeisteht
"""
from __future__ import annotations

import re
import threading
import time
import tkinter as tk
from tkinter import ttk

PAID = {"claude": "Claude", "chatgpt": "ChatGPT", "gemini": "Gemini"}
OPTION = "ask_costs"
OPTIONS = {"claude": OPTION, "chatgpt": "ask_costs_chatgpt", "gemini": "ask_costs_gemini"}      # je KI eine eigene: „Nicht mehr fragen“ gilt nie für eine andere


class UsedUp(RuntimeError):
    """Das Kontingent ist aufgebraucht. Der Text ist fertig für die Anzeige."""
    wait = 0.0                                   # Sekunden, nach denen es laut Anbieter weitergeht, 0 = nicht genannt
    span = ""                                    # „Minute“ oder „Tag“, leer = nicht zu erkennen


# Wortlaut: https://code.claude.com/docs/en/errors. Drosselung und Überlastung (429, 529, „not your usage limit“) sind etwas anderes.
EMPTY = re.compile(r"you've hit your .{0,60}(?:limit|budget)|(?:usage|session|weekly|spend|opus|sonnet) limit reached|credit balance (?:is )?too low"
                   r"|out of usage credits|usage credits ran out", re.I)
RESETS = re.compile(r"\bresets?(?: at| on)?\s+(?:(?P<day>mon|tue|wed|thu|fri|sat|sun)[a-z]*\s+|(?P<month>jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+"
                    r"(?P<date>\d{1,2})(?:,?\s*(?:at\s+)?)?)?(?:(?P<h>\d{1,2})(?::(?P<m>\d\d))?\s*(?P<ap>am|pm))?(?P<zone>\s*\([\w/+\- ]+\))?", re.I)
DAYS = dict(zip(("mon", "tue", "wed", "thu", "fri", "sat", "sun"), ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")))
MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")


def used_up(message: str) -> str:
    """Text für die Anzeige, leer bei allen anderen Fehlern. Nennt Claude Code keine Uhrzeit, wird keine geschätzt."""
    message = (message or "").replace("’", "'")
    if not EMPTY.search(message):
        return ""
    when = "Wann es weitergeht, sagt Claude Code nicht."
    if m := re.search(r"\|(\d{10})\b", message):                             # ältere Fassungen: Zeitstempel
        t = time.localtime(int(m.group(1)))
        when = f"Weiter geht es ab {time.strftime('%d.%m.', t)} um {time.strftime('%H:%M', t)} Uhr."
    elif (m := RESETS.search(message)) and (m["h"] or m["day"] or m["month"]):
        day = DAYS.get((m["day"] or "").lower()[:3], "")
        if m["month"]:
            day = f"{int(m['date'])}.{MONTHS.index(m['month'].lower()[:3]) + 1}."
        clock = f"{int(m['h']) % 12 + (12 if m['ap'].lower() == 'pm' else 0):02d}:{m['m'] or '00'}" if m["h"] else ""
        zone = (m["zone"] or "").strip()
        when = (f"Weiter geht es ab {day} um {clock} Uhr." if day and clock else f"Weiter geht es ab {clock} Uhr." if clock else f"Weiter geht es ab {day}")
        when += f" {zone}" if zone else ""
    said = re.sub(r"\|\d{10}\b", "", message.strip().splitlines()[0])[:200]
    return f"Das Kontingent bei Claude ist aufgebraucht.\n{when}\nClaude Code meldet: „{said}“"


CLOCK = re.compile(r"Weiter geht es ab (?:(?P<date>\d{1,2})\.(?P<month>\d{1,2})\. ?|(?P<day>[A-Z][a-z]+tag|Mittwoch) ?)?(?:(?:um )?(?P<h>\d\d):(?P<m>\d\d) Uhr)?")


def resume_at(message: str, now: float | None = None) -> float | None:
    """Zeitpunkt aus dem Text von used_up. None, wenn Claude Code keine Uhrzeit nennt: Geschätzt wird nichts.
    Claude Code nennt die Uhrzeit des PCs, die Zeitzone dahinter wird darum nicht umgerechnet."""
    m = CLOCK.search(message or "")
    if not m or not m["h"]:
        return None
    now = time.time() if now is None else now
    t = time.localtime(now)
    at = lambda year, month, day: time.mktime((year, month, day, int(m["h"]), int(m["m"]), 0, 0, 0, -1))
    if m["date"]:
        got = at(t.tm_year, int(m["month"]), int(m["date"]))
        return got if got > now - 180 * 86400 else at(t.tm_year + 1, int(m["month"]), int(m["date"]))
    days = (list(DAYS.values()).index(m["day"]) - t.tm_wday) % 7 if m["day"] in DAYS.values() else 0
    got = at(t.tm_year, t.tm_mon, t.tm_mday + days)
    if got > now - 300:                                      # eben erst vorbei: gleich
        return got
    return at(t.tm_year, t.tm_mon, t.tm_mday + (7 if m["day"] else 1))


def waiting(n: int, message: str) -> str:
    """Eine Zeile: wie viele warten, und ab wann es weitergeht."""
    head = "1 Entwurf wartet auf Claude" if n == 1 else f"{n} Entwürfe warten auf Claude"
    m = CLOCK.search(message or "")
    when = m.group(0).removeprefix("Weiter geht es ").strip().rstrip(".") if m else ""
    if m and m["date"] and not m["h"]:
        when += "."                                          # „ab 1.12.“
    return f"{head}, weiter {when}" if when else f"{head}. Wann es weitergeht, sagt Claude Code nicht"


def text(n: int, parts: str = "", who: str = "claude") -> str:
    name = PAID[who]
    price = "Das kostet Kontingent." if who == "claude" else "Das zählt auf das Kontingent deines ChatGPT-Kontos. Ausschnitte der Mod gehen dabei an OpenAI." if who == "chatgpt" else "Das zählt auf deine Grenze bei Google und kann Geld kosten. Ausschnitte der Mod gehen dabei an Google."
    return (f"Diese Anfrage geht an {name}. {price}" if n == 1 else f"Dabei gehen höchstens {n} Anfragen an {name}. {price}") + (f"\n\n{parts}" if parts else "")


class Question(tk.Toplevel):
    """Ja oder Nein, mit „Nicht mehr fragen“. done(antwort) wird genau einmal aufgerufen."""

    def __init__(self, app, message: str, done, who: str = "claude"):
        focus = app.focus_get_safe()
        parent = focus.winfo_toplevel() if focus is not None else app
        super().__init__(parent)
        self.app, self.done, self.who = app, done, who
        self.title(f"{PAID[who]} fragen?")
        self.resizable(False, False)
        if parent.winfo_viewable():
            self.transient(parent)
        f = ttk.Frame(self, padding=18)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=message, wraplength=int(460 * app.scale), justify="left").pack(anchor="w")
        self.var_never = tk.BooleanVar(self, value=False)
        ttk.Checkbutton(f, text="Nicht mehr fragen (ändern unter ⚙ Einstellungen)", variable=self.var_never).pack(anchor="w", pady=(14, 0))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(16, 0))
        self.btn_no = ttk.Button(row, text="Nein", command=lambda: self.answer(False))
        self.btn_no.pack(side="right")
        self.btn_yes = ttk.Button(row, text=f"Ja, {PAID[who]} fragen", style="Accent.TButton", command=lambda: self.answer(True))
        self.btn_yes.pack(side="right", padx=8)
        self.protocol("WM_DELETE_WINDOW", lambda: self.answer(False))
        self.bind("<Escape>", lambda e: self.answer(False))
        app.apply_theme()
        x, y = parent.winfo_rootx() + parent.winfo_width() // 2 - int(250 * app.scale), parent.winfo_rooty() + int(180 * app.scale)
        self.geometry(f"+{x}+{y}")
        self.btn_no.focus_set()                              # Enter soll nichts kosten
        self._job = self.after(50, self._grab)

    def _grab(self):
        try:
            if self.winfo_exists():
                self.lift()
                self.grab_set()
        except tk.TclError:                                  # noch nicht zu sehen
            self._job = self.after(100, self._grab)

    def answer(self, yes: bool):
        done, self.done = self.done, None
        if done is None:
            return
        if yes and self.var_never.get():                     # nur zusammen mit Ja, sonst hieße „nie fragen“ ungewollt „immer ja“
            self.app.set_option(OPTIONS[self.who], False)
        self.after_cancel(self._job)
        self.grab_release()
        self.destroy()
        done(yes)


def allowed(app, message: str, who: str = "claude") -> bool:
    """Aus der Oberfläche: fragt und wartet auf die Antwort."""
    if not app.cfg.get(OPTIONS[who], True):
        return True
    got = []
    win = Question(app, message, got.append, who)
    app.wait_window(win)
    return bool(got and got[0])


def allowed_from_thread(app, message: str, stopped, who: str = "claude") -> bool:
    """Aus dem Hintergrund, wenn sich erst mitten in einer Analyse zeigt, dass diese KI gebraucht wird."""
    if not app.cfg.get(OPTIONS[who], True):
        return True
    got, ready, win = [], threading.Event(), []

    def answered(yes: bool):
        got.append(yes)
        ready.set()
    app.q.put(("callback", lambda: win.append(Question(app, message, answered, who))))
    while not ready.wait(.2):
        if stopped():
            app.q.put(("callback", lambda: win and win[0].winfo_exists() and win[0].answer(False)))
            return False
    return got[0]

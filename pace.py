"""
Wie schnell und wie sparsam ist das Werkzeug? Steht im Debug-Verlauf und im Problembericht.

  Pace.turn    eine Seite geht auf. Gemessen wird vom Klick, bis alles gezeichnet ist. Ab SLOW steht es im Verlauf
  Pace.opened  dasselbe für ein Fenster
  Pace.dragged Ruckeln beim Ziehen von Fenstern und Trennlinien: die längste Pause, bis alles nachgezogen ist
  Pace.pages   Seite -> (wie oft, längste Zeit in ms, Summe)
  Pace.tell    alle EVERY Minuten eine Zeile mit Arbeitsspeicher und Prozessorzeit, beim Beenden eine Zusammenfassung
  Pace.moved   Fenster auf einen anderen Bildschirm oder in eine andere Größe gebracht
  Pace.still   seit wann niemand etwas bedient hat. Danach richtet sich, wie oft nachgesehen wird und wann der Index der Mod aus dem Speicher geht

Das Messen kostet zwei Rückrufe je Wechsel und alle paar Minuten eine Frage an Windows.
"""
from __future__ import annotations

import sys
import time
import tkinter as tk

import lang
import winhelp
from lang import num

SLOW = 150                                       # ms, ab hier merkt man einen Wechsel
JERKY = 60                                       # ms je Bewegung, ab hier ruckelt es
EVERY = 5                                        # Minuten zwischen zwei Zeilen zur Leistung
REST, PLAYING = 15 * 60, 2 * 60                  # Sekunden ohne Bedienung, bis der Index der Mod aus dem Speicher geht, und wenn Stellaris läuft


def memory() -> float:
    """Was das Werkzeug gerade belegt, in MB. 0 = nicht festzustellen."""
    if sys.platform != "win32":
        return 0.0
    import ctypes
    from ctypes import wintypes as w

    class Counters(ctypes.Structure):
        _fields_ = [("cb", w.DWORD), ("faults", w.DWORD), *((n, ctypes.c_size_t) for n in ("peak", "set", "a", "b", "c", "d", "page", "page_peak", "private"))]
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = w.HANDLE
    k.K32GetProcessMemoryInfo.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD]
    c = Counters(cb=ctypes.sizeof(Counters))
    return c.private / 2 ** 20 if k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(c), c.cb) else 0.0


class Pace:
    def __init__(self, app):
        self.app, self.pages, self._from, self._run = app, {}, 0.0, 0
        self.touched, self.most, self._clicked = time.monotonic(), 0.0, 0.0
        self._began = self._told = time.monotonic()
        self._used = time.process_time()
        self._where, self._job = "", None
        for seq in ("<KeyPress>", "<ButtonPress>", "<MouseWheel>"):
            app.bind_all(seq, self.touch, add="+")
        app.bind("<Configure>", self._shifted, add="+")
        app.bind_class("Toplevel", "<Map>", self.opened, add="+")
        app.bind_class("Toplevel", "<Configure>", lambda e: self.dragged(e.widget), add="+")
        app.bind_class("TPanedwindow", "<B1-Motion>", lambda e: self.dragged(e.widget, "Trennlinie"), add="+")
        self._seen: set[str] = set()                         # Fenster, die schon einmal aufgingen
        self._drag: list | None = None                       # [was, längste Pause in s, wie oft, Aufgabe für das Ende]
        app.after(EVERY * 60_000, self._regular)

    # ---------- Ruhe ----------
    def touch(self, e=None) -> None:
        self.touched = time.monotonic()
        if e is not None and str(e.type) in ("4", "ButtonPress", "2", "KeyPress"):
            self._clicked = time.perf_counter()

    def still(self) -> float:
        """Sekunden ohne Bedienung."""
        return time.monotonic() - self.touched

    # ---------- Leistung ----------
    def _regular(self) -> None:
        self.tell()
        self.app.after(EVERY * 60_000, self._regular)

    def tell(self) -> None:
        now, used, mb = time.monotonic(), time.process_time(), memory()
        self.most = max(self.most, mb)
        past, spent = max(1, now - self._told), used - self._used
        self._told, self._used = now, used
        self.app.activity.note("Leistung", f"Speicher {mb:.0f} MB (höchstens {self.most:.0f}), Prozessorzeit {num(spent)} s in {past / 60:.0f} Minuten ({num(100 * spent / past)} %)")

    def summary(self) -> str:
        """Für das Ende des Protokolls und für den Problembericht."""
        self.most = max(self.most, memory())
        worst = sorted(((most, n, total / n, page) for page, (n, most, total) in self.pages.items()), reverse=True)[:5]
        return "\n".join([f"Laufzeit {(time.monotonic() - self._began) / 60:.0f} Minuten, Prozessorzeit {num(time.process_time())} s, Speicher höchstens {self.most:.0f} MB",
                          *(f"{page}: höchstens {most} ms, im Mittel {mean:.0f} ms, {n}-mal geöffnet" for most, n, mean, page in worst)])

    def end(self) -> None:
        for line in self.summary().split("\n"):
            self.app.activity.note("Leistung", line)

    # ---------- Bildschirm ----------
    def place(self) -> str:
        """Auf welchem Bildschirm steht das Fenster, und wie groß?"""
        a = self.app
        x, y, w, h = a.winfo_rootx(), a.winfo_rooty(), a.winfo_width(), a.winfo_height()
        seen = lambda m: max(0, min(x + w, m[2]) - max(x, m[0])) * max(0, min(y + h, m[3]) - max(y, m[1]))
        all_ = winhelp.monitors()
        n = max(range(len(all_)), key=lambda i: seen(all_[i])) if all_ else -1
        return f"Fenster {w} × {h}" + (f" auf Monitor {n + 1} ({all_[n][2] - all_[n][0]} × {all_[n][3] - all_[n][1]})" if n >= 0 else "") + f", Vergrößerung {a.scale:.2f}"

    def _shifted(self, e) -> None:
        if e.widget is self.app:
            self.dragged(e.widget)
            if self._job:
                self.app.after_cancel(self._job)
            self._job = self.app.after(1500, self.moved)     # erst, wenn es steht

    def moved(self) -> None:
        self._job = None
        now = self.place()
        if now != self._where:
            if self._where:                                  # beim Start steht es schon im Protokoll
                self.app.activity.note("Leistung", now)
            self._where = now


    # ---------- Wechsel ----------
    def pressed(self) -> None:
        """Der Klick, der gleich eine Seite öffnet."""
        self._from = time.perf_counter()

    def turn(self, page: str) -> None:
        now = time.perf_counter()
        start = self._from if now - self._from < 1 else now
        self._from, self._run = 0.0, self._run + 1
        run = self._run
        self._when_drawn(lambda: self._done(page, start, run))

    def _when_drawn(self, then) -> None:
        # erst kommt alles an die Reihe, was die Seite noch ordnet und malt. Ein zweites Mal, weil Ordnen neues Malen auslöst
        self.app.after_idle(lambda: self.app.after(1, lambda: self.app.after_idle(then)))

    def _done(self, page: str, start: float, run: int) -> None:
        if run != self._run:                                 # inzwischen ging schon die nächste auf
            return
        took = round((time.perf_counter() - start) * 1000)
        n, most, total = self.pages.get(page, (0, 0, 0))
        self.pages[page] = n + 1, max(most, took), total + took
        if took >= SLOW:
            self.app.activity.note("Wechsel", f"{page}: {took} ms")

    # ---------- Fenster ----------
    def opened(self, e) -> None:
        """Ein Fenster steht zum ersten Mal da. Nicht beim Zurückholen aus der Taskleiste."""
        name = str(e.widget)
        if name in self._seen or not isinstance(e.widget, tk.Toplevel) or e.widget.overrideredirect():
            return
        self._seen.add(name)
        now = time.perf_counter()
        start = self._clicked if now - self._clicked < 3 else now      # vom Klick an
        self._clicked = 0.0
        title = lang._titles.get(e.widget) or e.widget.title()
        self._when_drawn(lambda: self._tell_opened(title, start))

    def _tell_opened(self, title: str, start: float) -> None:
        took = round((time.perf_counter() - start) * 1000)
        if took >= SLOW:
            self.app.activity.note("Wechsel", f"Fenster „{title}“: {took} ms")

    def dragged(self, w, what: str = "Fenster") -> None:
        """Jede Bewegung: Wie lange dauert es, bis alles nachgezogen ist? Ein Fenster, das nur aufgeht, zählt nicht."""
        now = time.perf_counter()
        if self._drag is None:
            self._drag = [what, 0.0, 0, None]
        d = self._drag
        d[2] += 1
        if d[3]:
            self.app.after_cancel(d[3])
        d[3] = self.app.after(700, self._tell_dragged)
        self.app.after_idle(lambda: d.__setitem__(1, max(d[1], time.perf_counter() - now)))

    def _tell_dragged(self) -> None:
        (what, most, n, _), self._drag = self._drag, None
        if n >= 5 and most >= JERKY / 1000:
            self.app.activity.note("Leistung", f"{what} gezogen: {n} Schritte, der langsamste {most * 1000:.0f} ms")

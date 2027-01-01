"""
Wie schnell ist das Werkzeug? Misst Wechsel der Seiten und steht im Debug-Verlauf.

  Pace.turn   eine Seite geht auf. Gemessen wird vom Klick, bis alles gezeichnet ist. Ab SLOW steht es im Verlauf
  Pace.pages  Seite -> (wie oft, längste Zeit in ms, Summe)

Das Messen kostet zwei Rückrufe je Wechsel und sonst nichts.
"""
from __future__ import annotations

import time

SLOW = 150                                       # ms, ab hier merkt man einen Wechsel


class Pace:
    def __init__(self, app):
        self.app, self.pages, self._from, self._page, self._run = app, {}, 0.0, "", 0

    def pressed(self) -> None:
        """Der Klick, der gleich eine Seite öffnet."""
        self._from = time.perf_counter()

    def turn(self, page: str) -> None:
        now = time.perf_counter()
        start = self._from if now - self._from < 1 else now
        self._from, self._run = 0.0, self._run + 1
        run = self._run
        # erst kommt alles an die Reihe, was die Seite noch ordnet und malt. Ein zweites Mal, weil Ordnen neues Malen auslöst
        self.app.after_idle(lambda: self.app.after(1, lambda: self.app.after_idle(lambda: self._done(page, start, run))))

    def _done(self, page: str, start: float, run: int) -> None:
        if run != self._run:                                 # inzwischen ging schon die nächste auf
            return
        took = round((time.perf_counter() - start) * 1000)
        n, most, total = self.pages.get(page, (0, 0, 0))
        self.pages[page] = n + 1, max(most, took), total + took
        if took >= SLOW:
            self.app.activity.note("Wechsel", f"{page}: {took} ms")

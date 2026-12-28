"""Nummerierte Schritte der Fehlersuche: Welcher kommt als Nächstes? Nur Beschriftung, gesperrt oder verschoben wird nichts."""
from __future__ import annotations

from tkinter import ttk

HEADS = {1: "1. Beschreiben", 2: "2. Bilder und Spielstände (optional)", 3: "3. Im Mod suchen", 4: "4. Analysieren (optional)",
         5: "5. Bugreport (Reiter oben)", 6: "6. Antwort der Entwickler"}
PLAIN = {5: "4. Bugreport (Reiter oben)", 6: "5. Antwort der Entwickler"}      # ohne KI fällt Schritt 4 weg
MARK = "← als Nächstes"


def next_step(described: bool, searched: bool, analysed: bool, complex_topic: bool = False, reported: bool = False, ai: bool = True) -> int:
    """Nächster sinnvoller Schritt. Ist der Fall gemeldet, geht es nur noch um die Antwort der Entwickler. Schritt 2 ist freiwillig und wird nie verlangt, ein komplexes Thema geht ohne Suche zu Claude. ai: Gibt es die Analyse in dieser Stufe?"""
    if not described:
        return 1
    if reported:
        return 6
    if analysed or searched and not ai:
        return 5
    if not ai:
        return 3
    return 4 if searched or complex_topic else 3


class Heads:
    """Die Überschriften. show() hebt den nächsten Schritt hervor."""

    def __init__(self, heads: dict[int, str] | None = None):
        self.heads = heads or HEADS
        self.labels: dict[int, tuple[ttk.Label, ttk.Label]] = {}
        self.now = 0

    def add(self, parent, step: int) -> ttk.Frame:
        row = ttk.Frame(parent)
        head = ttk.Label(row, text=self.heads[step], style="Step.TLabel")
        head.pack(side="left")
        mark = ttk.Label(row, text=MARK, style="Muted.TLabel")
        self.labels[step] = (head, mark)
        return row

    def relabel(self, other: dict[int, str]):
        for n, (head, _) in self.labels.items():
            if head.cget("text") != (name := other.get(n, self.heads[n])):
                head.configure(text=name)

    def show(self, step: int):
        if step == self.now:
            return
        self.now = step
        for n, (head, mark) in self.labels.items():
            head.configure(style="NextStep.TLabel" if n == step else "Step.TLabel")
            if n == step:
                mark.pack(side="left", padx=8)
            else:
                mark.pack_forget()

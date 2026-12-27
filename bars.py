"""
Senkrechter Rollbalken neben einer Tabelle, einer Liste oder einem Textfeld. Der eine Ort dafür: Der Balken bekommt seinen Platz zuerst.
Tk verteilt den Platz der Reihe nach. Käme die Tabelle zuerst, bliebe für den Balken nur, was breite Spalten übrig lassen, oft gar nichts.
"""
from __future__ import annotations

from tkinter import ttk

WIDE = 14                                        # Pixel bei Vergrößerung 1


def upright(w) -> ttk.Scrollbar:
    """w füllt seinen Rahmen, rechts steht der Balken."""
    bar = ttk.Scrollbar(w.master, orient="vertical", command=w.yview)
    w.configure(yscrollcommand=bar.set)
    bar.pack(side="right", fill="y")
    w.pack(side="left", fill="both", expand=True)
    return bar

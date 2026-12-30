"""
Einen Beitrag in Discord öffnen: in der App oder im Browser. Der eigentliche Weg steht in pages.ReportPage.show_post.

  both_ways   Rechtsklick auf einen Knopf, der einen Beitrag öffnet: beide Wege zur Wahl
"""
from __future__ import annotations

import tkinter as tk

import cases as cs
from lang import tr


def menu(app, link) -> tk.Menu | None:
    """link: Funktion, die den Link liefert. None, wenn es keiner zu Discord ist."""
    if not cs.DISCORD_LINK.fullmatch(link()):
        return None
    m = tk.Menu(app, tearoff=False)
    m.add_command(label=tr("↗ In der Discord-App öffnen"), command=lambda: app.report_page.show_post(link(), False))
    m.add_command(label=tr("↗ Im Browser öffnen"), command=lambda: app.report_page.show_post(link(), True))
    return m


def both_ways(app, button, link) -> None:
    def show(e):
        if m := menu(app, link):
            button.ways = m                                  # sonst räumt Python es weg, solange es offen ist
            m.tk_popup(e.x_root, e.y_root)
    button.bind("<Button-3>", show, add="+")

"""
Beiträge und Berichte öffnen. Discord: in der App oder im Browser, der Weg steht in pages.ReportPage.show_post.
Berichte und Testpläne zum Ansehen: auf der Webseite. Zum Schreiben, zum Anhängen und gleich nach dem Anlegen bleibt es GitHub.

  report      einen Bericht zeigen. Kennt die Webseite die Nummer noch nicht, auf GitHub
  both_ways   Rechtsklick auf einen Knopf: beide Wege zur Wahl
"""
from __future__ import annotations

import re
import tkinter as tk
import webbrowser

import cases as cs
import online
import pullcase
import seenmark
from lang import tr


def page(app, no: int, github: bool = False) -> str:
    """Adresse zum Ansehen. Die Webseite entsteht erst ein paar Minuten nach einer Änderung neu, darum zählt nur, was in der Liste stand."""
    return f"{online.HOST}/stnh-reports/report/{int(no)}.html" if int(no) in app.repo.listed and not github else f"{pullcase.REPO}/issues/{int(no)}"


def report(app, no: int, github: bool = False) -> None:
    webbrowser.open(page(app, no, github))
    seenmark.opened(app, int(no))


def number(link: str) -> int:
    """Nummer aus dem Link zu einem Bericht, 0 = es ist keiner."""
    return int(re.search(r"/(\d+)/?$", link)[1]) if cs.REPORT_LINK.fullmatch(link) else 0


def menu(app, link) -> tk.Menu | None:
    """link: Funktion, die den Link liefert. None, wenn er weder zu Discord noch zu einem Bericht führt."""
    m = tk.Menu(app, tearoff=False)
    if cs.DISCORD_LINK.fullmatch(link()):
        m.add_command(label=tr("↗ In der Discord-App öffnen"), command=lambda: app.report_page.show_post(link(), False))
        m.add_command(label=tr("↗ Im Browser öffnen"), command=lambda: app.report_page.show_post(link(), True))
    elif no := number(link()):
        for text, github in (("↗ Bericht ansehen", False), ("↗ Auf GitHub öffnen", True)):
            m.add_command(label=tr(text), command=lambda github=github: report(app, no, github))
    else:
        return None
    return m


def both_ways(app, button, link) -> None:
    def show(e):
        if m := menu(app, link):
            button.ways = m                                  # sonst räumt Python es weg, solange es offen ist
            m.tk_popup(e.x_root, e.y_root)
    button.bind("<Button-3>", show, add="+")

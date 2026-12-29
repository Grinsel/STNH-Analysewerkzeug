"""
„❓ Anleitung“: öffnet die Webseite in der eingestellten Sprache und Stufe (gebaut von guidesite.py).

  Ist sie nicht da, weil sie noch nicht eingeschaltet ist oder gerade nicht antwortet, geht es zur .md-Datei auf GitHub. Dort stehen dieselben Texte.
  Nachgesehen wird erst mit dem Klick, an einer festen Adresse und nur lesend.
"""
from __future__ import annotations

import json
import threading
import webbrowser
from pathlib import Path

import lang
import online

SITE = online.HOST + "/STNH-Analysewerkzeug/"
FILES = "https://github.com/Spock55000/STNH-Analysewerkzeug/blob/master/anleitung/"
FOLDER = Path(__file__).resolve().parent / "anleitung"
WAIT = 4000                                      # Millisekunden, danach geht es auch ohne Antwort weiter


def language() -> str:
    """Klingonisch hat keine eigene Anleitung."""
    return "en" if lang.current == lang.EGG else lang.current


def file(code: str, level: str) -> str:
    """Weg im Ordner anleitung: in dieser Sprache, sonst englisch, sonst deutsch."""
    return next((f"{c}/{level}.md" for c in (code, "en") if c != "de" and (FOLDER / c / f"{level}.md").is_file()), f"{level}.md") if code != "de" else f"{level}.md"


def there(read=online.read) -> bool:
    try:
        d = json.loads(read(SITE + "stand.json", 10_000))
        return isinstance(d, dict) and d.get("guide") == 1
    except (online.NotThere, ValueError):
        return False


def show(app, level: str, read=online.read) -> None:
    code, done = language(), []

    def go(site: bool):
        if not done:
            done.append(True)
            webbrowser.open(f"{SITE}{code}/{level}.html" if site else FILES + file(code, level))
    if getattr(app, "guide_there", False):
        go(True)
        return

    def work():
        app.guide_there = there(read)
        app.q.put(("callback", lambda: go(app.guide_there)))
    threading.Thread(target=work, daemon=True).start()
    app.after(WAIT, lambda: go(False))

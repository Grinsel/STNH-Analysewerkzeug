"""
Einschalten des kleinen Zugangs für Claude Code und Codex (mcpserver.py) und der fertige Eintrag zum Kopieren. Die Einstellungen der KI ändert das Werkzeug nie selbst.
"""
from __future__ import annotations

import json
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import places
from tips import tip

FILE = Path(__file__).resolve().parent / "mcpserver.py"


def python() -> str:
    """Ohne eigenes Fenster (pythonw) gäbe es keine Ausgabe, über die beide sprechen."""
    exe = Path(sys.executable)
    plain = exe.with_name(exe.name.lower().replace("pythonw", "python"))
    return str(plain if plain.is_file() else exe)


def claude() -> str:
    """Eine Zeile für die Eingabeaufforderung oder das Terminal der IDE."""
    return f'claude mcp add argus -- "{python()}" "{FILE}"'


def codex() -> str:
    """Für die Datei config.toml im Ordner .codex. In einfachen Anführungszeichen bleiben Rückstriche, wie sie sind."""
    quote = lambda s: f"'{s}'" if "'" not in s else json.dumps(s)
    return f"[mcp_servers.argus]\ncommand = {quote(python())}\nargs = [{quote(str(FILE))}]"


class Window(tk.Toplevel):
    def __init__(self, app, parent=None):
        super().__init__(parent or app)
        self.app, s = app, app.scale
        self.title("Zugang für Claude Code und Codex")
        self.transient(parent or app)
        places.remember(app, self, "mcp", (int(760 * s), int(520 * s)))
        self.minsize(int(520 * s), int(420 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Damit kann deine KI sieben Dinge nachsehen: einen Fall, Berichte, einen Schlüssel oder ein Event, den Unterschied zweier Fassungen, Funde aus MIDAS, was auf dich wartet und das letzte Protokoll. Sie kann nichts ändern, löschen oder senden. "
                                       "Was sie nachsieht, geht an ihren Anbieter. Der Entwicklungsstand, Spielstände und Namen sind gesperrt.")).pack(fill="x", pady=(0, 10))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.boxes = {}
        for key, head, text, lines in (("claude", "Claude Code: im Terminal eingeben", claude(), 3), ("codex", "Codex: in die Datei config.toml im Ordner .codex einfügen", codex(), 5)):
            row = ttk.Frame(f)
            row.pack(fill="x", pady=(4, 2))
            ttk.Label(row, text=head, style="Head.TLabel").pack(side="left")
            tip(ttk.Button(row, text="📋 Kopieren", command=lambda t=text: app.copy_str(t)), "Legt den Eintrag in die Zwischenablage. Einfügen musst du ihn selbst.").pack(side="right")
            box = self.boxes[key] = app._textbox(f, height=lines)
            box.master.pack(fill="both", expand=True, pady=(0, 6))
            app._set_text(box, text)
            box.bind("<Destroy>", lambda e, t=box: t in app.texts and app.texts.remove(t))
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Danach die KI neu starten und zum Beispiel fragen: „Lies meinen neuesten Fall in argus.“ Ausschalten geht jederzeit mit dem Schalter in den Einstellungen, es wirkt sofort.")).pack(fill="x", pady=(4, 0))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()

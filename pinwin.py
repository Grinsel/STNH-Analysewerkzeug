"""
Anheften an die Taskleiste, Schritt für Schritt. Den letzten Klick macht der Mensch: Windows erlaubt ihn keinem Programm, und nachgeahmte Klicks oder Einträge in der Registry gibt es hier nicht.

Das Fenster bleibt über dem Explorer stehen. Beim Öffnen legt es die Verknüpfung an (brand.pin) und liest nach, ob die Kennung wirklich darin steht: Ohne sie nimmt Windows das Zeichen von Python.
"""
from __future__ import annotations

import subprocess
import threading
import tkinter as tk
from tkinter import ttk

import brand
import followup
import places

BUTTON = "📌 Zum Anheften vorbereiten …"
STEPS = ("Steht in der Taskleiste noch ein altes Zeichen, zum Beispiel von Python? Rechtsklick darauf, dann „Von Taskleiste lösen“.",
         "Unten auf „📂 Ordner zeigen“ klicken. Der Explorer geht auf, „ARGUS (STNH)“ ist schon markiert.",
         "Rechtsklick auf „ARGUS (STNH)“, dann „An Taskleiste anheften“. In Windows 11 steht es vielleicht erst unter „Weitere Optionen anzeigen“.",
         "A.R.G.U.S. schließen und über das neue Zeichen in der Taskleiste starten.")


class Window(tk.Toplevel):
    def __init__(self, app, parent):
        super().__init__(parent)
        self.app, self.link, s = app, None, app.scale
        self.title("An die Taskleiste anheften")
        places.remember(app, self, "pin", (int(560 * s), int(380 * s)))
        self.minsize(int(460 * s), int(300 * s))
        self.attributes("-topmost", True)                    # sonst läge es hinter dem Explorer, und niemand sähe die Schritte
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="📂 Ordner zeigen", style="Accent.TButton", command=self.show, state="disabled")
        self.btn.pack(side="right")
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right", padx=8)
        self.lbl = app._wrapped(ttk.Label(f, text="Verknüpfung wird angelegt …", style="Muted.TLabel"))
        self.lbl.pack(side="bottom", fill="x", pady=(10, 0))
        for n, text in enumerate(STEPS, 1):
            row = ttk.Frame(f)
            row.pack(fill="x", pady=(0, 8))
            ttk.Label(row, text=f"{n}.", style="Head.TLabel", width=3).pack(side="left", anchor="n")
            app._wrapped(ttk.Label(row, text=text)).pack(side="left", fill="x", expand=True)
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        which = brand.chosen(app.cfg)

        def work():
            try:
                link, why = brand.pin(which), ""
                has = brand.carried(link)
            except (OSError, AttributeError, subprocess.SubprocessError) as exc:
                link, has, why = None, "", str(exc)
            app.q.put(("callback", lambda: self.ready(link, has, why)))
        threading.Thread(target=work, daemon=True).start()

    def ready(self, link, has: str, why: str):
        """Ins Protokoll kommt das Ergebnis, nie der Pfad."""
        self.app.activity.note("Anheften", "Verknüpfung ließ sich nicht anlegen" if link is None else f"Verknüpfung angelegt, Kennung {'stimmt' if has == brand.APP_ID else 'steht nicht darin'}, Zeichen {brand.chosen(self.app.cfg)}")
        if not self.winfo_exists():
            return
        self.link = link
        self.btn.configure(state="normal" if link else "disabled")
        self.lbl.configure(text=f"Die Verknüpfung ließ sich nicht anlegen: {why}" if link is None else "✓ Die Verknüpfung ist fertig und trägt das Zeichen von A.R.G.U.S." if has == brand.APP_ID else
                           "⚠ Die Verknüpfung ist da, aber Windows hat die Kennung nicht gespeichert. Das Zeichen kann das von Python werden, bitte über „Problem mit A.R.G.U.S. melden“ weitergeben.")

    def show(self):
        def work():
            try:
                shown = brand.reveal(self.link)
            except (OSError, AttributeError):
                shown = False
            self.app.q.put(("callback", lambda: self.shown(shown)))
        threading.Thread(target=work, daemon=True).start()

    def shown(self, ok: bool):
        self.app.activity.note("Anheften", "Ordner im Explorer gezeigt" if ok else "Der Explorer ließ sich nicht öffnen")
        if self.winfo_exists():
            self.lbl.configure(text="Weiter mit Schritt 3 im Explorer. Dieses Fenster bleibt davor stehen." if ok else followup.join("Der Explorer ließ sich nicht öffnen.", f"Die Verknüpfung liegt hier: {self.link}"))

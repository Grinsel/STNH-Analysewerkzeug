"""
Protokoll und Debug-Verlauf in eigenen Fenstern, zum Beispiel am Rand des zweiten Bildschirms.

  Messages  die Statusmeldungen, wie sie oben links erscheinen
  Trace     was gerade im Hintergrund passiert: dasselbe, was in debug/_laeufe steht (activity.py), mit Filter

Beide zeigen nur. Neues kommt unten dazu. Wer hochgerollt hat, liest in Ruhe weiter.
Waren sie beim Beenden offen, gehen sie beim nächsten Start wieder auf (cfg["log_windows"]).
"""
from __future__ import annotations

import os
import sys
import tkinter as tk
from tkinter import ttk

import places
from cases import private
from lang import tr
from tips import tip

# Auswahl -> Arten im Protokoll. Unter „Fehler“ stehen dazu die Einzelheiten aus debug/fehler.log. Fehler und der Start stehen bei „alles“, Fehler außerdem in jeder Auswahl.
KINDS = {"alles": (), "Fehler": ("FEHLER",), "Bedienung": ("Knopf", "Haken", "Auswahl", "Zeilen", "Taste", "Reiter", "Eingabe", "Schritt"),
         "Fenster und Rückfragen": ("Fenster", "Antwort"), "Fall": ("Fall", "Testplan"), "KI": ("KI",), "Listen": ("Liste",),
         "Meldungen": ("Meldung",), "Spiel": ("Spiel",), "Leistung": ("Leistung", "Wechsel")}
ERROR = "FEHLER"
NOTHING = "In diesem Lauf ist im Werkzeug nichts schiefgegangen."


def _details(lines: list[str], entries: list[tuple[str, str]]) -> str:
    """Unter jeder Zeile mit FEHLER, was in debug/fehler.log dazu steht. Beide haben nur die Uhrzeit gemeinsam. Was zu keiner Zeile passt, kommt ans Ende."""
    def seconds(clock: str) -> int:
        h, m, s = (int(x) for x in clock.split(":"))
        return h * 3600 + m * 60 + s
    left, out = list(entries), []
    for line in lines:
        out.append(line)
        got = next((e for e in left if abs(seconds(e[0][11:]) - seconds(line[:8])) <= 1), None)
        if got:
            left.remove(got)
            out += [f"    {x}" for x in got[1].splitlines()] + [""]
    return "\n".join([*out, *(x for _, text in left for x in (*text.splitlines(), ""))]).rstrip("\n")


def wanted(choice: str, kind: str) -> bool:
    kinds = KINDS.get(choice, ())
    return not kinds or kind in kinds or kind == ERROR


class Window(tk.Toplevel):
    """Nicht an das Hauptfenster gebunden: Es bleibt stehen, wenn das Werkzeug verkleinert ist."""
    EVERY, KEY, TITLE, SIZE = 300, "", "", (700, 420)

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        s = app.scale
        self.title(self.TITLE)
        self.minsize(int(320 * s), int(160 * s))
        f = ttk.Frame(self, padding=8)
        f.pack(fill="both", expand=True)
        self.row = ttk.Frame(f)
        self.row.pack(side="bottom", fill="x", pady=(8, 0))
        self.txt = app._textbox(f)
        self.txt.configure(state="disabled", undo=False)
        self.txt.master.pack(fill="both", expand=True)
        self.end, self.high = True, 0                        # steht die Ansicht am Ende? Und bei welcher Höhe zuletzt
        bar = self.txt.cget("yscrollcommand")
        self.txt.configure(yscrollcommand=lambda lo, hi: (self.tk.call(bar, lo, hi), self._rolled(float(hi))))
        self.txt.bind("<Configure>", self._sized, add="+")
        ttk.Button(self.row, text="Schließen", command=self.close).pack(side="right")
        ttk.Button(self.row, text="📋 Kopieren", command=lambda: app.copy_text(self.txt)).pack(side="right", padx=8)
        self.build()
        places.remember(app, self, self.KEY, (int(self.SIZE[0] * s), int(self.SIZE[1] * s)))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        self.follow()

    def build(self):
        pass

    def close(self):
        """Von Hand geschlossen: beim nächsten Start bleibt es zu. Endet das Werkzeug, läuft das hier nicht."""
        _remember(self.app, self.KEY, False)
        self.destroy()

    def _rolled(self, low: float):
        if self.txt.winfo_height() == self.high:             # sonst hat sich nur die Größe geändert, gerollt hat niemand
            self.end = low >= 0.999

    def _sized(self, e):
        """Erst angeordnet weiß das Feld, wie viele Zeilen hineinpassen. Wer am Ende war, bleibt am Ende."""
        self.high = e.height
        if self.end:
            self.txt.see("end")

    def follow(self):
        if self.winfo_exists():
            self.update_text()
            self.after(self.EVERY, self.follow)

    def update_text(self):
        pass

    def write(self, new: str, start: str = "end-1c", cut: int = 0):
        """Ab start ersetzen, cut Zeilen oben weglassen. Unten bleibt unten."""
        t = self.txt
        low = t.yview()[1] >= 0.999 if t.winfo_height() == self.high else self.end
        t.configure(state="normal")
        t.delete(start, "end")
        t.insert("end", new)
        if cut > 0:
            t.delete("1.0", f"{cut + 1}.0")
        t.configure(state="disabled")
        self.end = low
        if low:
            t.see("end")


class Messages(Window):
    KEY, TITLE = "log", "Protokoll"

    def update_text(self):
        new, old = self.app.txt_log.get("1.0", "end-1c"), self.txt.get("1.0", "end-1c")
        if new == old:
            return
        same = 0                                             # die letzte Zeile zählt oft hoch („Lese … 200/3069“)
        rows = new.split("\n")
        for x, y in zip(rows, old.split("\n")):
            if x != y:
                break
            same += 1
        rest = "".join("\n" + x for x in rows[same:])
        self.write(rest if same else rest[1:], f"{same}.end" if same else "1.0")


class Trace(Window):
    KEY, TITLE, SIZE, KEEP = "trace", "Debug-Verlauf", (900, 460), 5000

    def build(self):
        app = self.app
        ttk.Label(self.row, text="Zeigen:").pack(side="left")
        self.cmb = ttk.Combobox(self.row, state="readonly", width=24, values=[tr(x) for x in KINDS])
        self.cmb.current(0)
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.refill())
        self.cmb.pack(side="left", padx=6)
        tip(ttk.Button(self.row, text="📂 Ordner öffnen", command=self.open_folder), "Hier liegt ein Protokoll je Programmlauf.").pack(side="right", padx=6)
        self.btn_crash = tip(ttk.Button(self.row, text="🛠 Problem melden …", command=app.show_trouble), "Für Fehler im Werkzeug selbst, nicht in der Mod.")
        self.btn_crash.pack(side="right")
        self.txt.tag_configure("bad", foreground=app.pal["bad"])
        self.seen, self._again, self.bad = 0, False, []

    def errors(self):
        """Gleich zu den Fehlern."""
        self.cmb.current(list(KINDS).index("Fehler"))
        self.refill()

    def _errors(self, new: list[str]):
        """Nur Fehler, mit Einzelheiten und geschwärzt wie beim Melden. Der Eintrag in fehler.log entsteht einen Augenblick nach der Zeile, darum danach noch einmal."""
        import crash
        import trouble
        import troublewin
        if not new and not self._again:
            return
        self.bad += new
        self._again = bool(new)
        said = trouble.scrub(_details(self.bad, crash.since(self.app.journal.base / "fehler.log", self.app.activity.began)), **troublewin.own(self.app)) or tr(NOTHING)
        if said != self.txt.get("1.0", "end-1c"):
            self.write(said, "1.0")
        self.txt.tag_configure("bad", foreground=self.app.pal["bad"])
        for n, line in enumerate(said.split("\n"), 1):
            if line[14:].startswith(ERROR):
                self.txt.tag_add("bad", f"{n}.0", f"{n}.end")

    def refill(self):
        self.seen, self._again, self.bad = 0, True, []
        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.configure(state="disabled")
        self.update_text()
        self.txt.see("end")

    def update_text(self):
        self.btn_crash.configure(style="Accent.TButton" if self.app.tool_failed else "TButton")
        choice = list(KINDS)[max(0, self.cmb.current())]
        got, self.seen = self.app.activity.since(self.seen)
        if choice == "Fehler":
            self._errors([line.rstrip("\n") for kind, line in got if kind == ERROR])
            return
        rows = [private(line).rstrip("\n") for kind, line in got if wanted(choice, kind)]
        if not rows:
            return
        empty = self.txt.compare("end-1c", "==", "1.0")
        have = 0 if empty else int(self.txt.index("end-1c").split(".")[0])
        self.write(("" if empty else "\n") + "\n".join(rows), cut=have + len(rows) - self.KEEP)
        self.txt.tag_configure("bad", foreground=self.app.pal["bad"])
        for n, line in enumerate(rows, int(self.txt.index("end-1c").split(".")[0]) - len(rows) + 1):
            if line[14:].startswith(ERROR):
                self.txt.tag_add("bad", f"{n}.0", f"{n}.end")

    def open_folder(self):
        folder = self.app.activity.file.parent
        folder.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(str(folder))
        self.app.var_info.set(f"Debug-Ordner: {folder}")


WINDOWS = {w.KEY: w for w in (Messages, Trace)}


def _listed(app) -> list[str]:
    got = app.cfg.get("log_windows")
    return [k for k in got if k in WINDOWS] if isinstance(got, list) else []


def _remember(app, key: str, on: bool):
    app.cfg["log_windows"] = [k for k in WINDOWS if (on if k == key else k in _listed(app))]
    app.save_cfg()


def trace(app) -> Window:
    """Der Debug-Verlauf. Ist etwas schiefgegangen, gleich die Fehler."""
    win = show(app, "trace")
    if app.tool_failed:
        win.errors()
    return win


def show(app, key: str) -> Window:
    """Fenster öffnen oder das offene nach vorn holen."""
    win = app.log_windows.get(key)
    if win and win.winfo_exists():
        if win.state() == "iconic":
            win.deiconify()
        win.lift()
        return win
    win = app.log_windows[key] = WINDOWS[key](app)
    _remember(app, key, True)
    return win


def reopen(app) -> None:
    """Beim Start: was zuletzt offen war."""
    for key in _listed(app):
        show(app, key)

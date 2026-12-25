"""
Debug-Ordner aufräumen: Zu jedem Fall legt das Werkzeug unter debug/ einen Ordner mit Protokoll an, auch zu Testfällen und verworfenen.

  folders   alle Fall-Ordner mit Titel, Datum, Größe und der Angabe, ob es den Fall noch gibt
  remove    ausgewählte in den Papierkorb, nie endgültig
  Window    Liste zum Auswählen

fehler.log, die übrigen Dateien in debug/ und der Ordner des offenen Falls werden nie angefasst.
"""
from __future__ import annotations

import re
import threading
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, ttk

import lang
import tables
import places
import winhelp
from lang import tr

NAME = re.compile(r"(\d{4})-(\d{2})-(\d{2})_\d{6}")          # so beginnt jede Fall-ID


@dataclass
class Folder:
    path: Path
    title: str
    day: str                # 24.12.2026
    size: int = 0           # Bytes
    known: bool = False     # Fall ist noch gespeichert, auch im Archiv
    open: bool = False      # gerade geöffnet


def _belongs(name: str, case_id: str) -> bool:
    return name == case_id or name.startswith(case_id + "_")


def _size(d: Path) -> int:
    total = 0
    for p in d.rglob("*"):
        try:
            total += p.stat().st_size if p.is_file() else 0
        except OSError:
            pass
    return total


def folders(base: Path, titles: dict[str, str], open_id: str = "") -> list[Folder]:
    """Fall-Ordner, neueste zuerst. titles: Fall-ID -> Titel aller gespeicherten Fälle."""
    out = []
    for d in Path(base).iterdir() if Path(base).is_dir() else ():
        m = NAME.match(d.name)
        if not m or not d.is_dir() or d.is_symlink() or d.is_junction():        # Verknüpfungen zeigen woandershin
            continue
        cid = max((c for c in titles if _belongs(d.name, c)), key=len, default="")
        rest = d.name[len(cid) if cid else m.end():].strip("_").replace("_", " ")
        out.append(Folder(d, titles.get(cid) or rest or tr("ohne Titel"), f"{m[3]}.{m[2]}.{m[1]}", _size(d), bool(cid),
                          bool(open_id) and _belongs(d.name, open_id)))
    return sorted(out, key=lambda f: f.path.name, reverse=True)


def remove(chosen: list[Folder], base: Path, open_id: str = "") -> list[Folder]:
    """In den Papierkorb legen. Der offene Fall wird hier noch einmal ausgenommen, er kann inzwischen gewechselt haben."""
    return [f for f in chosen if f.path.parent == Path(base) and NAME.match(f.path.name) and not (open_id and _belongs(f.path.name, open_id))
            and winhelp.recycle([f.path])]


def readable(size: int) -> str:
    if size >= 104_858:
        return f"{size / 1_048_576:.1f} MB".replace(".", "." if lang.current == "en" else ",")
    return f"{max(1, round(size / 1024))} KB" if size else "0 KB"


def question(chosen: list[Folder], limit: int = 10) -> str:
    lines = ["Diese Debug-Ordner in den Papierkorb legen?", ""] + [f"• {f.day} – {f.title[:70]}  ({readable(f.size)})" for f in chosen[:limit]]
    lines += [f"… und {len(chosen) - limit} weitere Ordner"] if len(chosen) > limit else []
    return "\n".join(lines + ["", f"Zusammen {readable(sum(f.size for f in chosen))}. Die Fälle selbst bleiben."])


class Window(tk.Toplevel):
    COLUMNS = (("title", "Titel", 380, True), ("day", "Datum", 100, False), ("size", "Größe", 90, False), ("case", "Fall", 190, False))

    def __init__(self, app):
        super().__init__(app)
        self.app, self.rows = app, []
        self.title("Debug-Ordner aufräumen")
        places.remember(app, self, "debugclean", (int(860 * app.scale), int(560 * app.scale)))
        self.minsize(int(640 * app.scale), int(360 * app.scale))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Zu jedem Fall liegt hier ein Protokoll, auch zu Testfällen und verworfenen. Mehrere auswählen: Strg "
                               "oder Umschalt + Klick. Gelöscht wird nur in den Papierkorb, die Fälle selbst bleiben.")).pack(fill="x", pady=(0, 8))
        row = ttk.Frame(f)
        row.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(row, text="🗑 In den Papierkorb", style="Accent.TButton", command=self.delete, state="disabled")
        self.btn.pack(side="left")
        ttk.Button(row, text="Alle ohne Fall auswählen", command=self.pick_orphans).pack(side="left", padx=8)
        ttk.Button(row, text="Schließen", command=self.destroy).pack(side="right")
        self.lbl = ttk.Label(f, style="Muted.TLabel", text="Lese Ordner …")
        self.lbl.pack(side="bottom", anchor="w", pady=(6, 0))
        self.tree = app._tree(f, self.COLUMNS)
        self.tree.table.own = self.sort_by
        self.tree.table.home = ("day", True)
        self.tree.table.show(self.tree.table.home)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.count())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.load()

    def load(self):
        app = self.app
        app.refresh_cases()
        base, titles, open_id = app.journal.base, {c.id: c.title for c in app.known_cases}, app.case_id(create=False)

        def work():
            rows = folders(base, titles, open_id)
            app.q.put(("callback", lambda: self.winfo_exists() and self.fill(rows)))
        threading.Thread(target=work, daemon=True).start()

    def fill(self, rows: list[Folder] | None = None):
        self.rows = self.rows if rows is None else rows
        key = {"title": lambda f: f.title.lower(), "day": lambda f: f.path.name, "size": lambda f: f.size,
               "case": lambda f: (f.open, f.known)}
        for col, down in reversed(self.tree.table.keys):
            self.rows.sort(key=key[col], reverse=down)
        self.tree.delete(*self.tree.get_children())
        for i, f in enumerate(self.rows):
            mark = "◀ " + tr("aktuell") if f.open else tr("gespeichert") if f.known else "⚠ " + tr("kein Fall mehr")
            self.tree.insert("", "end", iid=str(i), values=(f.title, f.day, readable(f.size), mark))
        self.count()

    def sort_by(self, col: str, more: bool = False):
        chosen = [self.rows[int(i)] for i in self.tree.selection()]
        self.tree.table.step(col, more)
        self.fill()
        self.tree.selection_set([str(i) for i, f in enumerate(self.rows) if f in chosen])

    def chosen(self) -> list[Folder]:
        return [f for i in self.tree.selection() if not (f := self.rows[int(i)]).open]

    def pick_orphans(self):
        self.tree.selection_set([str(i) for i, f in enumerate(self.rows) if not f.known and not f.open])

    def count(self):
        got = self.chosen()
        self.btn.configure(state="normal" if got else "disabled")
        self.lbl.configure(text=f"{len(got)} ausgewählt, {readable(sum(f.size for f in got))}" if got else
                           "Der Ordner des offenen Falls bleibt immer." if self.tree.selection() else
                           f"{len(self.rows)} Ordner, zusammen {readable(sum(f.size for f in self.rows))}")

    def delete(self):
        got = self.chosen()
        if not got or not messagebox.askyesno("Debug-Ordner aufräumen", question(got), parent=self, icon="warning", default="no"):
            return
        gone = remove(got, self.app.journal.base, self.app.case_id(create=False))
        self.app.var_info.set(f"{len(gone)} Debug-Ordner in den Papierkorb gelegt."
                              + (f" {len(got) - len(gone)} ließen sich nicht löschen." if len(gone) < len(got) else ""))
        self.load()

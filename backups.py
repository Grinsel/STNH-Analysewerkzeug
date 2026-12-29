"""
Alte Sicherungen aufräumen: Jede neue Version, die newversion.py einspielt, legt vorher den alten Stand in einen Ordner _sicherung_….

  folders   alle Sicherungen mit Version, Datum und Größe, die neueste zuerst
  remove    ausgewählte in den Papierkorb, nie die neueste und nie endgültig
  Window    Liste zum Auswählen

Gelöscht wird nie von selbst. Ordner, die nur ähnlich heißen, gehören dem Tester und stehen nicht in der Liste.
"""
from __future__ import annotations

import re
import threading
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, ttk

import newversion
import places
import winhelp
from debugclean import _size, readable
from lang import tr

NAME = re.compile(re.escape(newversion.KEPT) + r"([\d.]*)_(\d{4})-(\d{2})-(\d{2})_(\d{2})(\d{2})\d{2}")      # so nennt sie newversion.put


@dataclass
class Backup:
    path: Path
    version: str
    day: str                                     # 29.12.2026 14:05
    size: int = 0
    newest: bool = False


def folders(base: Path) -> list[Backup]:
    found = [(m[2] + m[3] + m[4] + d.name[-6:], d, m) for d in (Path(base).iterdir() if Path(base).is_dir() else ()) if (m := NAME.fullmatch(d.name)) and d.is_dir() and not d.is_symlink() and not d.is_junction()]
    return [Backup(d, m[1] or "?", f"{m[4]}.{m[3]}.{m[2]} {m[5]}:{m[6]}", _size(d), n == 0) for n, (_, d, m) in enumerate(sorted(found, key=lambda x: x[0], reverse=True))]


def remove(chosen: list[Backup], base: Path) -> list[Backup]:
    """Welche die neueste ist, wird hier noch einmal nachgesehen."""
    free = {b.path for b in folders(base) if not b.newest}
    return [b for b in chosen if b.path in free and winhelp.recycle([b.path])]


class Window(tk.Toplevel):
    COLUMNS = (("day", "Datum", 150, False), ("version", "Alte Version", 120, False), ("size", "Größe", 100, False), ("note", "Hinweis", 220, True))

    def __init__(self, app, base: Path = newversion.HERE):
        super().__init__(app)
        self.app, self.base, self.rows = app, base, []
        self.title("Alte Sicherungen aufräumen")
        places.remember(app, self, "backups", (int(720 * app.scale), int(420 * app.scale)))
        self.minsize(int(560 * app.scale), int(300 * app.scale))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Vor jeder neuen Version sichert A.R.G.U.S. den alten Stand samt Fällen und Einstellungen. Die neueste Sicherung bleibt immer. Gelöscht wird nur, was du auswählst, und nur in den Papierkorb.")).pack(fill="x", pady=(0, 8))
        row = ttk.Frame(f)
        row.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(row, text="🗑 In den Papierkorb", style="Accent.TButton", command=self.delete, state="disabled")
        self.btn.pack(side="left")
        ttk.Button(row, text="Alle außer der neuesten auswählen", command=self.pick_old).pack(side="left", padx=8)
        ttk.Button(row, text="Schließen", command=self.destroy).pack(side="right")
        self.lbl = ttk.Label(f, style="Muted.TLabel", text="Lese Ordner …")
        self.lbl.pack(side="bottom", anchor="w", pady=(6, 0))
        self.tree = app._tree(f, self.COLUMNS)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.count())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.load()

    def load(self):
        def work():
            rows = folders(self.base)
            self.app.q.put(("callback", lambda: self.winfo_exists() and self.fill(rows)))
        threading.Thread(target=work, daemon=True).start()

    def fill(self, rows: list[Backup]):
        self.rows = rows
        self.tree.delete(*self.tree.get_children())
        for i, b in enumerate(rows):
            self.tree.insert("", "end", iid=str(i), values=(b.day, b.version, readable(b.size), tr("die neueste, sie bleibt") if b.newest else ""))
        self.count()

    def chosen(self) -> list[Backup]:
        return [b for i in self.tree.selection() if not (b := self.rows[int(i)]).newest]

    def pick_old(self):
        self.tree.selection_set([str(i) for i, b in enumerate(self.rows) if not b.newest])

    def count(self):
        got = self.chosen()
        self.btn.configure(state="normal" if got else "disabled")
        self.lbl.configure(text=f"{len(got)} ausgewählt, {readable(sum(b.size for b in got))}" if got else "Die neueste Sicherung bleibt immer." if self.tree.selection() else
                           f"{len(self.rows)} Sicherungen, zusammen {readable(sum(b.size for b in self.rows))}" if self.rows else "Es gibt keine Sicherungen.")

    def delete(self):
        got = self.chosen()
        if not got or not messagebox.askyesno("Alte Sicherungen aufräumen", "\n".join(["Diese Sicherungen in den Papierkorb legen?", "", *(f"• {b.day}, Version {b.version}  ({readable(b.size)})" for b in got[:10]), *([f"… und {len(got) - 10} weitere"] if len(got) > 10 else []), "",
                                                                                              "Deine heutigen Fälle und Einstellungen bleiben."]), parent=self, icon="warning", default="no"):
            return
        gone = remove(got, self.base)
        self.app.var_info.set(f"{len(gone)} Sicherungen in den Papierkorb gelegt." + (f" {len(got) - len(gone)} ließen sich nicht löschen." if len(gone) < len(got) else ""))
        self.load()

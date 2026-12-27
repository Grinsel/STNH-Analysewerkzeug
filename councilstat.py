"""
Haben die Ratsmitglieder in einem Spielstand eine Unterklasse? Ab Stufe 4 müsste jedes eine haben. Nur lesen, nur auf Klick, ohne KI.

  read     zählt je Reich, wer im Rat sitzt, mindestens Stufe 4 hat und keine Unterklasse
  fitting  Spielstände, die zur installierten Fassung passen: richtige Mod, und gespeichert, seit es diese Fassung auf dem PC gibt
  Window   Auswahl und Tabelle. Die Zahl ist sicher, ob es ein Fehler ist, entscheidet das Team
"""
from __future__ import annotations

import re
import threading
import tkinter as tk
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from tkinter import ttk

import guard
import ingame
import locate
import places
import report as rp
from lang import tr
from savediff import _shown_name, _top

LEVEL = 4                                        # LEADER_… in common/defines: Ab hier gibt es eine Unterklasse
SEAT = re.compile(r"\n\t\t(\d+)=\n\t\t\{([^{}]*)\}")
LEADER = re.compile(r"\n\t(\d+)=\n\t\{\n")
MOST = 20                                        # so viele Spielstände stehen zur Auswahl


@dataclass
class Row:
    empire: str
    old: int = 0                                 # Ratsmitglieder ab Stufe 4
    bare: int = 0                                # davon ohne Unterklasse
    classes: dict[str, int] = field(default_factory=dict)      # Klasse -> ohne Unterklasse

    @property
    def share(self) -> str:
        return f"{100 * self.bare / self.old:.0f} %" if self.old else "–"


def read(path: Path) -> list[Row]:
    """Je Reich eine Zeile, die auffälligsten zuerst. ValueError, wenn sich nichts zählen lässt."""
    try:
        with zipfile.ZipFile(path) as z:
            g = guard.member(z, "gamestate").decode("utf-8", "replace")
    except (OSError, KeyError, zipfile.BadZipFile):
        raise ValueError("Der Spielstand lässt sich nicht lesen.") from None
    seats = []
    for m in SEAT.finditer(_top(g, "council_positions")):
        val = dict(re.findall(r"(country|leader)=(\d+)", m[2]))
        if "country" in val and "leader" in val:
            seats.append((val["country"], val["leader"]))
    if not seats:
        raise ValueError("In diesem Spielstand steht kein Rat.")
    wanted, text = {x for _, x in seats}, _top(g, "leaders")
    at = [(m[1], m.end()) for m in LEADER.finditer(text)]
    leaders = {}
    for n, (i, a) in enumerate(at):
        if i in wanted:
            b = text[a:at[n + 1][1] if n + 1 < len(at) else len(text)]
            level, cls = re.search(r"^\t\tlevel=(\d+)", b, re.M), re.search(r'^\t\tclass="(\w+)"', b, re.M)
            leaders[i] = int(level[1]) if level else 0, cls[1] if cls else "?", re.search(r'^\t\ttraits="subclass_', b, re.M) is not None
    out: dict[str, Row] = {}
    countries = "\n" + _top(g, "country")
    for land, i in seats:
        level, cls, sub = leaders.get(i, (0, "?", False))
        if level < LEVEL:
            continue
        if land not in out:
            a = countries.find(f"\n\t{land}=\n\t{{")
            out[land] = Row((_shown_name(countries[a:a + 6000], 2) if a >= 0 else "") or f"Reich {land}")
        r = out[land]
        r.old += 1
        if not sub:
            r.bare += 1
            r.classes[cls] = r.classes.get(cls, 0) + 1
    return sorted(out.values(), key=lambda r: (-r.bare, -r.old, r.empire))


def fitting(app) -> list[Path]:
    """Neueste zuerst. Im Spielstand steht nur der Name der Mod, darum zählt auch, seit wann die Dateien der Mod so sind."""
    mod = Path(app.cfg["mod_root"])
    other = next((p for ed, p in app.editions().items() if ed != app.edition), "")
    names = lambda p: ingame.mod_names(Path(p), locate.mods_dir(mod)) if p else set()
    mine = ingame.belongs(names(mod), names(other), app.played())
    try:
        since = (mod / "interface" / "frontend.gui").stat().st_mtime      # darin steht die Mod-Version
    except OSError:
        return []
    out = []
    for p in rp.newest_saves(app.save_root, 200):
        try:
            when = p.stat().st_mtime
            if when >= since and mine(set(rp.read_save(p).mods), when):
                out.append(p)
        except OSError:
            continue
        if len(out) == MOST:
            break
    return out


def told(rows: list[Row], date: str, version: str) -> str:
    """Englischer Text zum Weitergeben."""
    bad = [r for r in rows if r.bare]
    lines = [f"Council members of level {LEVEL} or higher without a subclass, counted in a save game" + (f" from {date}" if date else "") + (f" (mod version {version})" if version else "") + ":"]
    lines += [f"- {r.empire}: {r.bare} of {r.old} (" + ", ".join(f"{n} {c}" for c, n in sorted(r.classes.items())) + ")" for r in bad]
    good = [r for r in rows if not r.bare]
    return "\n".join(lines + [f"- all other empires ({len(good)}): 0 of {sum(r.old for r in good)}"] * bool(good))


class Window(tk.Toplevel):
    def __init__(self, app, parent):
        super().__init__(parent)
        self.app, self.rows, self.busy = app, [], False
        self.title("Rat im Spielstand")
        s = app.scale
        places.remember(app, self, "councilstat", (int(820 * s), int(520 * s)))
        self.minsize(int(620 * s), int(360 * s))
        self.transient(parent)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Ab Stufe 4 müsste jeder Anführer eine Unterklasse haben. Hier steht, wie viele Ratsmitglieder eines Reichs keine haben. Die Zahl stimmt, ob es ein Fehler ist, entscheidet das Team.")).pack(fill="x")
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(8, 6))
        ttk.Label(row, text="Spielstand:").pack(side="left")
        self.saves = fitting(app)
        self.cmb = ttk.Combobox(row, state="readonly", width=46, values=[self.name(p) for p in self.saves])
        self.cmb.pack(side="left", padx=6)
        self.btn = ttk.Button(row, text="▶ Zählen", style="Accent.TButton", command=self.count, state="normal" if self.saves else "disabled")
        self.btn.pack(side="left")
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.btn_copy = ttk.Button(low, text="📋 Als Text kopieren", command=self.copy, state="disabled")
        self.btn_copy.pack(side="right", padx=6)
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.tree = app._tree(f, (("empire", "Reich", 280, True), ("old", "Im Rat ab Stufe 4", 130, False), ("bare", "ohne Unterklasse", 130, False), ("share", "Anteil", 80, False), ("cls", "Klassen", 180, True)), name="councilstat")
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        if self.saves:
            self.cmb.current(0)
        else:
            self.lbl.configure(text="Kein Spielstand passt zur installierten Fassung. Er muss mit dieser Mod gespeichert sein, seit du sie zuletzt aktualisiert hast.")

    @staticmethod
    def name(p: Path) -> str:
        return f"{p.parent.name} · {p.name}"

    def count(self):
        if self.busy or self.cmb.current() < 0:
            return
        self.busy, p = True, self.saves[self.cmb.current()]
        self.btn.configure(state="disabled")
        self.lbl.configure(text="Lese den Spielstand …")

        def done(rows, date: str, why: str):
            if self.winfo_exists():
                self.busy, self.rows, self.date = False, rows, date
                self.btn.configure(state="normal")
                self.show(why)

        def work():
            try:
                rows, date, why = read(p), rp.read_save(p).date, ""
            except (ValueError, OSError) as exc:
                rows, date, why = [], "", str(exc)
            self.app.q.put(("callback", lambda: done(rows, date, why)))
        threading.Thread(target=work, daemon=True).start()

    def show(self, why: str = ""):
        t = self.tree
        t.delete(*t.get_children())
        for n, r in enumerate(self.rows):
            t.insert("", "end", iid=str(n), values=(r.empire, r.old, r.bare, r.share, ", ".join(f"{n} {tr(c)}" for c, n in sorted(r.classes.items()))))
        bare, old = sum(r.bare for r in self.rows), sum(r.old for r in self.rows)
        self.btn_copy.configure(state="normal" if self.rows else "disabled")
        self.lbl.configure(text=why or (f"{bare} von {old} Ratsmitgliedern ab Stufe 4 haben keine Unterklasse, in {sum(bool(r.bare) for r in self.rows)} von {len(self.rows)} Reichen." if self.rows else "Kein Ratsmitglied hat schon Stufe 4."))

    def copy(self):
        self.app.copy_str(told(self.rows, self.date, rp.mod_hash(self.app.version)))

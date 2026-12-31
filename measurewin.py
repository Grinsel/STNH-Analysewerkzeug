"""Fenster „Messlauf“: führt Schritt für Schritt durch den Vergleich zweier Fassungen (measure.py). Es wartet nur auf gesicherte Logs, das Spiel startet der Mensch."""
from __future__ import annotations

import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import flow
import gamelogs
import measure as ms
import places
import playlog
import report as rp
import sides
from lang import num, tr
from tips import tip

KEY, EVERY = "measure", 5000                     # Einstellung mit dem laufenden Messlauf; Millisekunden zwischen zwei Blicken
SHORT = "Der letzte Lauf zählt nicht: Er deckt kein ganzes Jahr ab, oder zwischendurch wurde ein Spielstand geladen."


class Window(tk.Toplevel):
    def __init__(self, app, parent=None):
        super().__init__(parent or app)
        self.app, self.store = app, gamelogs.Store(app.app_dir / gamelogs.FOLDER)
        self.book = ms.Book(self.store.folder)
        got = app.cfg.get(KEY) if isinstance(app.cfg.get(KEY), dict) else {}
        self.sides = {k: str((got.get("sides") or {}).get(k) or "") if isinstance(got.get("sides"), dict) else "" for k in (ms.A, ms.B)}
        self.since = got.get("since") if isinstance(got.get("since"), (int, float)) else 0.0
        self.save, self.runs = str(got.get("save") or ""), ms.load(got.get("runs"))
        self.done = {str(x) for x in got.get("done") or []} if isinstance(got.get("done"), list) else set()
        self.why = ""
        s = app.scale
        self.title("Messlauf: Ist eine Fassung langsamer?")
        places.remember(app, self, "measure", (int(820 * s), int(720 * s)))
        self.minsize(int(600 * s), int(520 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Vergleicht zwei Fassungen der Mod mit demselben Spielstand. Gemessen wird aus dem Log, abwechselnd und je Fassung zwei- bis dreimal.", style="Muted.TLabel")).pack(fill="x", pady=(0, 8))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(0, 8))
        self.boxes = {}
        for k in (ms.A, ms.B):
            ttk.Label(row, text=k, style="Title.TLabel").pack(side="left")
            box = self.boxes[k] = tip(ttk.Combobox(row, width=16), "Mod-Version dieser Seite. Sie steht im Launcher, und das Werkzeug kennt die aus deinen Ordnern.")
            box.log_name, box.log_value = f"Fassung {k}", lambda: "gewählt"
            box.set(self.sides[k])
            box.pack(side="left", padx=(4, 14))
        self.btn = tip(ttk.Button(row, text="▶ Neu beginnen", style="Accent.TButton", command=self.begin), "Verwirft die Läufe unten und wartet ab jetzt auf neue.")
        self.btn.pack(side="left")
        flow.Wrap(row, s)
        self.lbl_next = app._wrapped(ttk.Label(f, style="Head.TLabel"))
        self.lbl_next.pack(fill="x")
        self.lbl_why = app._wrapped(ttk.Label(f, foreground=app.pal["warn"]))
        self.lbl_why.pack(fill="x")
        for n, text in enumerate(ms.STEPS, 1):
            line = ttk.Frame(f)
            line.pack(fill="x", pady=1)
            ttk.Label(line, text=f"{n}.").pack(side="left", anchor="n", padx=(0, 6))
            app._wrapped(ttk.Label(line, text=text)).pack(side="left", fill="x", expand=True)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.btn_copy = tip(ttk.Button(low, text="📋 Kurz auf Englisch", command=self.copy), "Kopiert das Ergebnis für die Entwickler, ohne Namen.")
        self.btn_copy.pack(side="left")
        self.btn_out = tip(ttk.Button(low, text="Letzten Lauf verwerfen", command=self.drop), "Nimmt den letzten Lauf heraus, zum Beispiel wenn du pausiert hast. Das Log bleibt gesichert.")
        self.btn_out.pack(side="left", padx=6)
        self.lbl_far = app._wrapped(ttk.Label(f, foreground=app.pal["warn"]))
        self.lbl_far.pack(side="bottom", fill="x", pady=(6, 0))
        app._wrapped(ttk.Label(f, text=ms.HOW, style="Muted.TLabel")).pack(side="bottom", fill="x", pady=(8, 0))
        self.lbl = app._wrapped(ttk.Label(f, style="Head.TLabel"))
        self.lbl.pack(side="bottom", fill="x", pady=(8, 0))
        self.tree = app._tree(f, (("n", "Lauf", 60, False), ("side", "Fassung", 150, False), ("date", "Ab Spieldatum", 120, False), ("month", "Sekunden je Monat", 150, False), ("year", "Am 1. Januar", 120, False), ("first", "An Monatsersten", 140, False)), name="measure", sort=False)
        self.tree.configure(height=5)
        if far := ms.foreign(Path(app.cfg.get("game_root") or "")):
            self.lbl_far.configure(text=f"Im Spielordner liegt etwas, das nicht zu Stellaris gehört: {', '.join(far)}. Es kann das Spiel beschleunigen und verfälscht die Messung, wenn es nicht bei allen Läufen gleich ist.")
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.show()
        self.versions()
        self.after(300, self.look)

    # ---------- Fassungen ----------
    def versions(self):
        app = self.app
        now = rp.mod_hash(app.version)

        def work():
            got = [s.fact.version for s in sides.look(sides.found(app.cfg)) if s.key != sides.DEV and s.fact and s.fact.version]
            app.q.put(("callback", lambda: self.winfo_exists() and self.offer(list(dict.fromkeys([now, *got])))))
        threading.Thread(target=work, daemon=True).start()

    def offer(self, names: list[str]):
        names = [n for n in names if n]
        for n, box in enumerate(self.boxes.values()):
            box.configure(values=names)
            if not box.get() and len(names) > n:
                box.set(names[len(names) - 1 - n] if len(names) > 1 else names[0])

    def begin(self):
        self.sides = {k: b.get().strip() for k, b in self.boxes.items()}
        if not all(self.sides.values()) or self.sides[ms.A] == self.sides[ms.B]:
            self.why = "Wähle für A und B zwei verschiedene Fassungen."
            self.show()
            return
        self.since, self.runs, self.done, self.save, self.why = time.time(), [], set(), "", ""
        self.remember()
        self.show()

    def remember(self):
        self.app.set_option(KEY, {"sides": self.sides, "since": self.since, "save": self.save, "runs": ms.dump(self.runs), "done": sorted(self.done)})

    # ---------- Läufe ----------
    def look(self):
        """Ist ein neues Log da? Nur, solange noch Läufe fehlen."""
        if not self.winfo_exists():
            return
        if self.since and ms.plan(self.runs):
            for s in reversed(self.store.sessions()):
                if s.kind == "game" and s.start >= self.since - 120 and s.file.name not in self.done:
                    self.take(s)
        self.after(EVERY, self.look)

    def take(self, s: gamelogs.Session):
        self.done.add(s.file.name)
        side = next((k for k, v in self.sides.items() if s.mod and s.mod == v), "")
        if not side:
            self.why = f"Der letzte Lauf zählt nicht: Eingestellt war {s.mod or '?'}, weder A noch B. Stell dieselbe Fassung auch im Werkzeug ein, unter ⚙ Einstellungen, „Ordner“."
        elif not (r := self._read(s, side)):
            self.why = SHORT
        else:
            self.runs.append(r)
            self.save = self.save or s.game
            self.why = "Die Läufe beginnen an verschiedenen Spieldaten. War es derselbe Spielstand?" if ms.odd(self.runs) else ""
            if ms.verdict(self.runs):
                self.book.keep(self.save, self.sides, self.runs)
        self.remember()
        self.show()

    @staticmethod
    def _read(s: gamelogs.Session, side: str) -> ms.Run | None:
        try:
            return ms.read(s, side)
        except (OSError, EOFError):
            return None

    def drop(self):
        if self.runs:
            self.runs.pop()
            self.why = ""
            self.remember()
            self.show()

    # ---------- Zeigen ----------
    def show(self):
        side = ms.plan(self.runs) if self.since else ""
        self.lbl_next.configure(text="Wähle A und B, dann „▶ Neu beginnen“." if not self.since else f"Als Nächstes: {side}, Fassung {self.sides[side]}. Lauf {len(self.runs) + 1} von {2 * ms.WANT}." if side else "Alle Läufe sind da.")
        self.lbl_why.configure(text=self.why)
        t = self.tree
        t.delete(*t.get_children())
        for n, r in enumerate(self.runs, 1):
            t.insert("", "end", iid=str(n), values=(n, f"{r.side} · {self.sides[r.side]}", playlog.date(r.start), num(r.month), num(r.newyear), num(r.first)))
        self.lbl.configure(text=self.result())
        self.btn_copy.configure(state="normal" if ms.verdict(self.runs) else "disabled")
        self.btn_out.configure(state="normal" if self.runs else "disabled")

    def result(self) -> str:
        v = ms.verdict(self.runs)
        if not v:
            return tr("Für ein Ergebnis braucht es je Fassung wenigstens zwei Läufe.") if self.runs else ""
        k = round(abs(v.factor - 1) * 100)
        out = [tr("Kein Unterschied außerhalb der Schwankung.") if not v.sure else tr(f"B braucht {k} % länger je Jahr.") if v.factor > 1 else tr(f"B braucht {k} % weniger Zeit je Jahr."), tr(f"Schwankung zwischen den Läufen: {round(v.noise * 100)} %.")]
        if (old := self.book.before(self.save, self.sides[ms.B])) and old["mod"] != self.sides[ms.A]:
            now = next((r for r in self.book.rows if (r["save"], r["mod"]) == (self.save, self.sides[ms.B])), None)
            if now and now["month"] > old["month"] * (1 + max(ms.SMALL, v.noise)):
                out.append(tr(f"Achtung: Auch gegen {old['mod']} vom {old['date']} ist B langsamer, um {round((now['month'] / old['month'] - 1) * 100)} %."))
        return " ".join(out)

    def copy(self):
        v = ms.verdict(self.runs)
        if not v:
            return
        rows = "\n".join(f"- {r.side} ({self.sides[r.side]}): {r.month:.1f} s per month, 1 January {r.newyear:.0f} s, other months' first day {r.first:.0f} s" for r in self.runs)
        far = ms.foreign(Path(self.app.cfg.get("game_root") or ""))
        said = f"B takes {abs(v.factor - 1) * 100:.0f} % {'longer' if v.factor > 1 else 'less time'} per year" if v.sure else "No difference beyond the noise"
        self.app.copy_str(f"**Performance: {self.sides[ms.A]} (A) vs {self.sides[ms.B]} (B)**\n{said}. Same save, runs in turns, fastest speed. Noise between runs: {v.noise * 100:.0f} %\n{rows}" + (f"\nThird-party files in the game folder: {', '.join(far)}" if far else ""))
        self.lbl_why.configure(text="Kopiert.")

"""
Zum Vergleich zweier Fassungen der Mod: Was zuerst testen, wann zuletzt geändert, wo fehlt ein Text?

  level    1 zuerst, 2 danach, 3 zuletzt: Events, Karten und alles mit einem Bericht vor Skripten, Texte am Schluss
  gaps     neue Objekte ohne englischen oder deutschen Text
  touched  der letzte Commit, der eine Datei geändert hat
  point    eine Änderung als Punkt für den Testplan
  reports  Doppelklick und Rechtsklick auf eine Zeile öffnen den Bericht dazu
  Take     Fenster: vorher ansehen und auswählen

Aus dem Entwicklungsstand kommt nichts in den Testplan: Auch der ist eine Datei.
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

import modnews
import places
import planlists
import postlink
import pullcase
import scanner
from lang import tr

FIRST, THEN, LAST = 1, 2, 3
LEVELS = {FIRST: "1 zuerst", THEN: "2 danach", LAST: "3 zuletzt"}
QUIET = "nur Kommentare/Leerzeichen"
DEPTH = 200                                      # so viele Commits zurück sieht touched nach
MOST = 30                                        # so viele sind im Fenster höchstens von selbst markiert
WHY = "Aus einem Vergleich mit dem Entwicklungsstand geht nichts in den Testplan. Er ist nicht öffentlich, und auch der Testplan ist eine Datei."
LANGS = (("english", "Englisch"), ("german", "Deutsch"))


def level(c: modnews.Change) -> int:
    if c.state == QUIET:
        return LAST
    return FIRST if c.hint or c.kind in ("Event", "Karte") else LAST if c.kind.startswith("Text") or c.kind == "Datei" else THEN


def order(c: modnews.Change) -> tuple:
    return level(c), not c.hint, not c.need, c.kind, c.file


# --------------------------------------------------------------------------
# Fehlende Texte
# --------------------------------------------------------------------------

def _keys(side, lang: str) -> set[str]:
    """Alle Schlüssel dieser Sprache auf einer Seite des Vergleichs, klein geschrieben."""
    out = set()
    for path, blob in side.files().items():
        if path.startswith(f"localisation/{lang}/") and path.endswith(".yml"):
            out |= {m[1].lower() for m in map(modnews.LOC.match, side.text(path, blob).splitlines()) if m}
    return out


def wanted(c: modnews.Change) -> dict[str, str]:
    """Schlüssel, die dieses Objekt für seinen Namen und seine Texte braucht -> anderer Name, unter dem das Spiel sie auch findet. Beschreibungen zählen nicht, die fehlen auch im Grundspiel oft."""
    parts = c.file.split("/")
    if c.kind not in ("Event", "Skript") or len(parts) < 2:
        return {}
    folder = parts[1] if parts[0] == "common" else parts[0]
    if folder in scanner.SKIP_FOLDERS:
        return {}
    refs: list[scanner.Reference] = []
    scanner.scan_text(c.new, c.file, folder, refs)
    return {r.key: r.alt for r in refs if not r.kategorie.endswith("(Beschreibung)") and not r.kategorie.startswith("Modifier")}


def gaps(changes: list[modnews.Change], new, game=lambda lang: set()) -> None:
    """Trägt in jedes neue Objekt ein, was fehlt: c.gap = {Sprache: [Schlüssel]}. new: die neue Seite. game(Sprache): Schlüssel des Grundspiels, nur wenn sie gebraucht werden."""
    todo = [(c, want) for c in changes if c.state == "neu" and (want := wanted(c))]
    if not todo:
        return
    for lang, _ in LANGS:
        have, vanilla = _keys(new, lang), None
        for c, want in todo:
            miss = [k for k, alt in want.items() if k.lower() not in have and (not alt or alt.lower() not in have)]
            if miss and vanilla is None:
                vanilla = game(lang)
            if miss := [k for k in miss if k.lower() not in vanilla]:
                c.gap[lang] = miss


def gap_word(c: modnews.Change) -> str:
    return ", ".join(tr(name) for lang, name in LANGS if lang in c.gap)


# --------------------------------------------------------------------------
# Zuletzt geändert
# --------------------------------------------------------------------------

def _blob(repo: modnews.Repo, sha: str, path: str) -> str:
    folder, _, name = path.rpartition("/")
    at = repo.root(sha)
    at = repo.sub(at, folder) if folder else at
    return repo.tree(at).get(name, (False, ""))[1] if at else ""


def touched(repo: modnews.Repo, sha: str, path: str, depth: int = DEPTH) -> tuple[str, float] | None:
    """(Betreff, Zeit) des letzten Commits, der diese Datei geändert hat. None: so weit zurück reicht der Verlauf hier nicht."""
    log = repo.history(sha, depth + 1)
    before = None
    for n, (commit, _, _) in enumerate(log):
        blob = _blob(repo, commit, path)
        if before is not None and blob != before:
            return log[n - 1][1], log[n - 1][2]
        before = blob
    if log and before and not repo.commit(log[-1][0])["parents"]:      # von Anfang an dabei
        return log[-1][1], log[-1][2]
    return None


# --------------------------------------------------------------------------
# In den Testplan
# --------------------------------------------------------------------------

def about(c: modnews.Change) -> str:
    """Spalte „Betrifft“. Jeder Teil für sich übersetzt, zusammen kennt sie keine Sprache."""
    return " · ".join(tr(x) for x in c.hint.split(" · ")) if c.hint else ""


def address(no: int) -> str:
    return f"{pullcase.REPO}/issues/{int(no)}"


def reports(app, tree, of, compare: bool = False) -> None:
    """of(Zeile): die Änderung dazu. compare: auch zum Vergleich der Fassungen führen"""
    def double(e):
        row = tree.identify_row(e.y)
        if row and tree.identify_region(e.x, e.y) in ("cell", "tree") and (got := of(row).reports):
            postlink.report(app, next(iter(got)))

    def extra(m, row):
        got = of(row).reports
        for no, title in got.items():
            m.add_command(label=tr(f"↗ Bericht #{no} öffnen"), command=lambda no=no: postlink.report(app, no))
            m.add_command(label=tr(f"↗ Bericht #{no} auf GitHub öffnen"), command=lambda no=no: postlink.report(app, no, True))
            if compare and (names := next((v.get("names") for v in app.repo.links.values() if v["no"] == no), ())):
                m.add_command(label=tr(app.COMPARE), command=lambda no=no, title=title, names=names: app.compare_at(f"#{no} {title or ''}".strip(), names))
        if got:
            m.add_separator()
    tree.bind("<Double-1>", double, add="+")
    tree.table.extra = extra


def point(c: modnews.Change, old: str, new: str) -> dict:
    name = re.sub(r" \(\d+\)$", "", c.name)
    lines = [tr(f"Von {old} zu {new}: {tr(c.state)}."), f"{tr('Datei')}: {c.file}", about(c), *(address(no) for no in c.reports), f"⚠ {tr(c.need)} ({tr(c.why)})" if c.need else "", f"{tr('Text fehlt')}: {gap_word(c)}" if c.gap else ""]
    return {"title": f"{name} ({tr(c.kind)}, {tr(c.state)})", "steps": "\n".join(x for x in lines if x), "head": f"{old} → {new}"}


class Take(tk.Toplevel):
    """Markiert ist, was übernommen wird."""

    def __init__(self, app, changes: list[modnews.Change], marked: list[modnews.Change], old: str, new: str):
        super().__init__(app)
        self.app, self.old, self.new = app, old, new
        self.rows = sorted((c for c in changes if c.state != QUIET), key=order)[:2000]
        self.title("In den Testplan übernehmen")
        s = app.scale
        places.remember(app, self, "take", (int(860 * s), int(600 * s)))
        self.minsize(int(560 * s), int(420 * s))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Markiert ist, was übernommen wird (Strg oder Umschalt + Klick ändert die Auswahl). Oben steht, was zuerst zu testen ist.")).pack(fill="x", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Abbrechen", style="Stop.TButton", command=self.destroy).pack(side="right")
        self.btn = ttk.Button(low, style="Accent.TButton", command=self.save)
        self.btn.pack(side="right", padx=8)
        self.txt = app._textbox(f, height=6, mono=False)
        self.txt.master.pack(side="bottom", fill="x", pady=(8, 0))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.tree = app._tree(f, (("first", "Testen", 90, False), ("hint", "Betrifft", 280, True), ("name", "Name", 280, True), ("kind", "Art", 80, False), ("state", "Änderung", 100, False)), sort=False, name="take", count=True)
        for i, c in enumerate(self.rows):
            self.tree.insert("", "end", iid=str(i), values=(tr(LEVELS[level(c)]), about(c), c.name, tr(c.kind), tr(c.state)))
        reports(app, self.tree, lambda row: self.rows[int(row)])
        want = marked or [c for c in self.rows if level(c) == FIRST][:MOST]
        self.tree.selection_set([str(i) for i, c in enumerate(self.rows) if any(c is x for x in want)])
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.look()

    def chosen(self) -> list[modnews.Change]:
        return [self.rows[int(i)] for i in self.tree.selection()]

    def look(self):
        got = self.chosen()
        self.btn.configure(text="1 Punkt übernehmen" if len(got) == 1 else f"{len(got)} Punkte übernehmen", state="normal" if got else "disabled")
        x = point(got[-1], self.old, self.new) if got else None
        self.app._set_text(self.txt, f"{x['title']}\n\n{x['steps']}" if x else "")

    def save(self):
        app = self.app
        got = [point(c, self.old, self.new) for c in self.chosen()]
        app.show_testplan()
        win = app._testplan
        have = {(p["title"], p["head"]) for p in win.plan.points}
        new = [x for x in got if (x["title"], x["head"]) not in have]
        first, home = "", win.plan.make(planlists.NEWS, f"{self.old} → {self.new}", f"{self.old} → {self.new}") if new else {}
        for x in new:
            p = win.plan.add(list=home["id"], **x)
            first = first or p["id"]
        if new and win.save():
            win.fill(first)
        said = "1 Punkt übernommen." if len(new) == 1 else f"{len(new)} Punkte übernommen."
        win.var_info.set(said if len(new) == len(got) else f"{tr(said)} {tr(f'Schon da: {len(got) - len(new)}.')}")
        self.destroy()

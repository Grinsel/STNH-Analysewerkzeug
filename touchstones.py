"""
Prüfsteine: Findet MIDAS die bekannten Fehler wieder? Ohne KI, nur lesen.

  STONES   je Regel: was gefunden werden muss, was nicht gefunden werden darf, und woran man am Code sieht, dass ein Fehler überhaupt noch da ist
  measure  vergleicht sie mit dem, was die Regel gerade findet. Ist ein Fehler in dieser Fassung behoben, heißt es „hier behoben“ und nicht „übersehen“
  Window   die Tabelle
Die Prüfsteine gelten für den Stand f97c0bb9 und sind zugleich die Vorlagen der Regeln: Alles wiederzufinden beweist wenig. Wichtiger sind falsche Treffer
und ob eine Regel etwas findet, das noch niemand kannte. Hier stehen nur Namen von Einträgen, keine Texte aus Fällen.
"""
from __future__ import annotations

import re
import threading
import tkinter as tk
from dataclasses import dataclass, field
from pathlib import Path
from tkinter import ttk

import buildings
import cards
import costmods
import jobnames
import places
import realmfit
import verdicts
from lang import tr

STAND = "f97c0bb9"
SAVES = "Verlauf (G203)"                          # braucht Spielstände, die nur der Tester hat. Dafür gibt es hier nur eine Zeile, keine Prüfung


@dataclass(frozen=True)
class Must:
    key: str
    there: str                                   # so sieht der Fehler im Eintrag aus (regulärer Ausdruck)
    gone: str = ""                               # und das steht dort, sobald er behoben ist
    file: str = ""                               # nötig, wenn derselbe Eintrag in mehreren Dateien steht


@dataclass(frozen=True)
class Stone:
    rule: str
    area: str                                    # siehe sweep.AREAS
    kinds: tuple
    must: tuple
    never: tuple = ()                            # Einträge oder Modifikatoren, die keinen Fund auslösen dürfen
    cause: str = ""                              # nur Funde, deren Ursache so beginnt


NORMAL, ALL = r"trait_is_gestalt_check\s*=\s*no", r"trait_is_gestalt_check\s*=\s*yes"
_two = lambda *names: tuple(x for n in names for x in (f"leader_trait_{n}", f"leader_trait_{n}_2"))
_mining, _research = r"shipclass_mining_station_build_cost_mult", r"shipclass_research_station_build_cost_mult"
STONES = (
    Stone("R10, Gebäude (G200)", "buildings", (realmfit.REICH,), tuple(Must(f"undine_building_hydroponics_farm_{n}", r"pop_farmer_bonus_workforce_mult") for n in range(1, 5)),
          ("building_hydroponics_farm_2", "building_hydroponics_farm_3", "building_hydroponics_farm_4", "pop_slave_bonus_workforce_mult", "pop_cat_worker_bonus_workforce_mult", "job_soldier_stability_add")),
    Stone("R11, Heimatwelt (G198)", "traits", (realmfit.REICH,), tuple(Must(k, NORMAL, ALL) for k in _two("homesteader", "entrepreneur", "scrapper")), _two("capitalist", "private_mines", "venerated"), "heimat"),
    Stone("R12, Kosten (G201)", "costs", (costmods.STATION,),
          (Must("tech_engineering_private_568", _mining), Must("prospectorium_1_overlord_modifier", _mining), Must("tech_physics_computing_67", _research),
           *(Must(f"specialist_prospectorium_{x}_modifier", _mining, file=f"common/static_modifiers/{n}_static_modifiers_overlord.txt") for n in (15, 16) for x in ("overlord", "subject"))),
          ("station_gatherers_cost_mult",)),
    Stone("Namen der Stellen (G202)", "jobs", jobnames.KINDS, (Must("farmer_undine", r"food\s*="), Must("zone_industrial", r"job_artisan_drone_effect_desc")), ("priest", "ambassador", "politician", "administrator")),
)


@dataclass
class Result:
    stone: Stone
    hit: list[str] = field(default_factory=list)
    missed: list[str] = field(default_factory=list)
    fixed: list[str] = field(default_factory=list)           # den Fehler gibt es in dieser Fassung nicht (mehr)
    false: list[str] = field(default_factory=list)           # darf kein Fund sein, oder jemand hat ihn widerlegt
    new: list[str] = field(default_factory=list)             # kein Prüfstein, aber bestätigt: Das kannte noch niemand
    open: list[str] = field(default_factory=list)            # kein Prüfstein, noch ohne Urteil


def entry(lines: dict[str, list[str]], key: str, file: str = "") -> str:
    """Der Eintrag als Text, ohne Kommentare. Leer, wenn es ihn nicht gibt."""
    head = re.compile(rf"\s*{re.escape(key)}\s*=\s*\{{")
    for rel, text in ({file: lines.get(file, [])} if file else lines).items():
        if not rel.startswith("common/"):
            continue
        for n, line in enumerate(text, 1):
            if key in line and head.match(line):
                return "\n".join(x.split("#", 1)[0] for x in text[n - 1:cards._end(text, n)])
    return ""


def still(m: Must, lines: dict[str, list[str]]) -> bool:
    """Steht der Fehler in dieser Fassung noch so da?"""
    text = entry(lines, m.key, m.file)
    return bool(re.search(m.there, text)) and not (m.gone and re.search(m.gone, text))


def measure(stone: Stone, lines: dict[str, list[str]], found: list, said=lambda f: "") -> Result:
    """found: sweepbase.Finding aus diesem Bereich. said(Fund) -> Urteil aus dem Buch, leer = keines."""
    out = Result(stone)
    mine = [f for f in found if f.kind in stone.kinds and f.cause.startswith(stone.cause)]
    file = lambda f: f.place.rpartition(":")[0]
    known = lambda f: any(f.key == m.key and (not m.file or file(f) == m.file) for m in stone.must)
    name = lambda m: m.key + (f" ({m.file.rpartition('/')[2]})" if m.file else "")
    for m in stone.must:
        there = any(f.key == m.key and (not m.file or file(f) == m.file) for f in mine)
        (out.hit if there else out.missed if still(m, lines) else out.fixed).append(name(m))
    for f in mine:
        words, says = {f.key, *f.cause.split()}, said(f)
        if words & set(stone.never) or says == verdicts.NO:
            out.false.append(f.key)
        elif not known(f):
            (out.new if says == verdicts.YES else out.open).append(f.key)
    for x in (out.false, out.new, out.open):
        x[:] = list(dict.fromkeys(x))
    return out


def report(results: list[Result], version: str) -> str:
    """Zum Weitergeben."""
    out = [f"Prüfsteine, Mod-Version {version or '?'} (gebaut an {STAND})"]
    for r in results:
        out.append(f"\n{r.stone.rule}: wiedergefunden {len(r.hit)} von {len(r.stone.must) - len(r.fixed)}")
        out += [f"  {what}: {', '.join(got)}" for what, got in (("übersehen", r.missed), ("hier behoben", r.fixed), ("falsche Treffer", r.false), ("neu und bestätigt", r.new), ("noch ohne Urteil", r.open)) if got]
    return "\n".join(out)


class Window(tk.Toplevel):
    def __init__(self, win):
        """win: das Fenster von MIDAS"""
        super().__init__(win)
        self.win, self.app, self.results = win, win.app, []
        app, s = win.app, win.app.scale
        self.title("Prüfsteine")
        places.remember(app, self, "touchstones", (int(980 * s), int(560 * s)))
        self.minsize(int(700 * s), int(400 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Findet MIDAS die bekannten Fehler wieder? Ohne KI, dauert wenige Sekunden.")).pack(fill="x")
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Diese Fehler waren auch die Vorlagen der Regeln. Alle wiederzufinden beweist deshalb wenig. Wichtiger ist, wie viele Treffer falsch sind und ob eine Regel etwas findet, das noch niemand kannte.")).pack(fill="x", pady=(2, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="▶ Nachsehen", style="Accent.TButton", command=self.run)
        self.btn.pack(side="left")
        self.btn_copy = ttk.Button(low, text="📋 Kopieren", command=lambda: app.copy_str(report(self.results, self.version)), state="disabled")
        self.btn_copy.pack(side="left", padx=6)
        self.lbl = app._wrapped(ttk.Label(low, style="Muted.TLabel"))
        self.lbl.pack(side="left", fill="x", expand=True, padx=8)
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.txt = app._textbox(f, height=9)
        self.txt.master.pack(side="bottom", fill="x", pady=(8, 0))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.tree = app._tree(f, (("rule", "Regel", 210, True), ("hit", "wiedergefunden", 120, False), ("missed", "übersehen", 90, False), ("fixed", "hier behoben", 100, False), ("false", "falsche Treffer", 110, False), ("new", "neu und bestätigt", 130, False), ("open", "noch ohne Urteil", 120, False)), sort=False, name="touchstones")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look())
        self.version = ""
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.fill()

    def fill(self):
        self.tree.delete(*self.tree.get_children())
        for n, stone in enumerate(STONES):
            r = next((r for r in self.results if r.stone is stone), None)
            self.tree.insert("", "end", iid=str(n), values=(tr(stone.rule), *((tr(f"{len(r.hit)} von {len(stone.must) - len(r.fixed)}"), len(r.missed), len(r.fixed), len(r.false), len(r.new), len(r.open)) if r else ("–",) * 6)))

        self.tree.insert("", "end", iid="saves", values=(tr(SAVES), tr("nur von Hand"), *("–",) * 5))

    def look(self):
        got = self.tree.selection()
        if got == ("saves",):
            self.app._set_text(self.txt, tr("Dafür braucht es die Spielstände. In MIDAS den Bereich „Verlauf im Spielstand“ wählen und die Spielstände von 2152 und 2162 auswerten: Die schlafenden Riesen (origin_sleeping_giant) müssen mit „Bankrott“ dastehen, die übrigen Reiche nicht."))
            return
        r = next((r for r in self.results if got and r.stone is STONES[int(got[0])]), None)
        self.app._set_text(self.txt, "" if r is None else "\n".join(f"{tr(what)}: {', '.join(xs)}" for what, xs in (("wiedergefunden", r.hit), ("übersehen", r.missed), ("hier behoben", r.fixed), ("falsche Treffer", r.false), ("neu und bestätigt", r.new), ("noch ohne Urteil", r.open)) if xs))

    def run(self):
        import sweep
        app, win = self.app, self.win
        if app._busy:
            self.lbl.configure(text=app.why_busy())
            return
        mod, game = app._paths()
        if game is None:
            self.lbl.configure(text="Dafür muss unter ⚙ Einstellungen der Stellaris-Ordner stimmen.")
            return
        self.btn.configure(state="disabled")
        self.lbl.configure(text="Lese die Mod …")
        app.side_start("MIDAS liest gerade die Mod. Danach geht es wieder.", "Prüfsteine: Lese die Mod …")
        mine, book, edition, version = app._beside, win.book, win.edition, app.version

        def work():
            try:
                app._ensure_index(mod, game)
                results, worlds = [], {}
                for stone in STONES:
                    area = sweep.AREAS[stone.area]
                    if stone.area not in worlds:
                        w = area.build(app.deps_page.index(), app.index, Path(game))
                        worlds[stone.area] = w, area.sure(w)
                    w, found = worlds[stone.area]

                    def said(f, w=w, area=area, name=stone.area) -> str:
                        got = book.of(verdicts.Find(edition, name, f.kind, f.cause, sweep.State.mark(area, w, w.item(f.key))))
                        return got["says"] if got else ""
                    results.append(measure(stone, w.lines, found, said))
                why = ""
            except Exception as exc:  # noqa: BLE001
                results, why = [], str(exc)
            app.q.put(("callback", lambda: self._done(mine, results, version, why)))
        threading.Thread(target=work, daemon=True).start()

    def _done(self, mine, results: list[Result], version: str, why: str):
        import report as rp
        if self.app._beside is mine:
            self.app.side_end()
            self.app._set_busy(False, "Prüfsteine: fertig." if not why else f"Prüfung fehlgeschlagen: {why}")
        if not self.winfo_exists():
            return
        self.results, self.version = results, rp.mod_hash(version)
        self.btn.configure(state="normal")
        self.btn_copy.configure(state="normal" if results else "disabled")
        self.lbl.configure(text=f"Prüfung fehlgeschlagen: {why}" if why else f"Gebaut an {STAND}, geprüft an {self.version or '?'}.")
        self.fill()
        self.tree.selection_set("0")
        self.look()

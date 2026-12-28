"""
Bereich „Gebäude und Stellen“ der Großprüfung (sweep.py): Gebäude, Distrikte und Zonen der Mod, ohne KI.

  BONUS   R10  Ein Bonus auf Stellen, die keine der Reichsarten hat, die es bauen dürfen. Dürfen es mehrere und eine davon hat die Stelle, ist es kein Fund
  EMPTY   Das Umgekehrte bei Zonen: Sie geben einer Reichsart Stellen, die dort niemand besetzen darf. Im Spielstand prüfbar: Stellen da, über Jahre niemand darin
Welche Reichsart welche Stelle hat, rechnet realmjobs.py aus, dieselbe Prüfung wie bei den Anführereigenschaften. Immer nur ein Verdacht.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import realmjobs
import sweepbase
from realmfit import REICH, vacant
from sweepbase import MAYBE, Finding, Item, parse, variables

NAME, ENGLISH = "Gebäude und Stellen", "Building"
EMPTY = "Stellen ohne Bewohner"
KINDS = (REICH, EMPTY)
CHECKS: dict = {}                                # nichts zu fragen: Bedingungen rechnet das Werkzeug genauer aus
CONTEXT = """Es geht um Gebäude, Distrikte und Zonen. job_X_add gibt Stellen, pop_X_bonus_workforce_mult einen Bonus auf eine Stelle. X ist ein Eintrag in common/pop_jobs, manchmal aber auch eine Gruppe (slave, cat_worker).
Wer etwas bauen darf, steht in potential und allow. destroy_trigger reißt es wieder ab, auch wenn potential es erlaubt. Wer eine Stelle besetzen darf, steht in possible und possible_precalc.
Kollektive (is_gestalt) sind Undine, Borg, Schwärme und Maschinenreiche. In der Mod haben Undine und Borg eigene Regierungsformen."""


@dataclass
class World(sweepbase.World):
    jobs: realmjobs.Jobs | None = None


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex."""
    items: dict[str, Item] = {}
    for rel in sorted(ix.lines):
        if rel.startswith(realmjobs.GIVERS) and rel.endswith(".txt") and rel not in ix.vanilla:
            for key, body, a, b in parse("\n".join(ix.lines[rel])):
                if isinstance(body, list):
                    items.setdefault(key, Item(key, rel, a, b, body, key))
    return World(items, index.entries, ix.lines, variables(ix.lines), jobs=realmjobs.Jobs(ix.lines))


def _family(key: str) -> str:
    """Stufen eines Gebäudes sind dieselbe Ursache: farm_1 bis farm_4."""
    stem, _, n = key.rpartition("_")
    return stem if stem and n.isdigit() else key


def sure(w: World) -> list[Finding]:
    out = []
    for t in w.items.values():
        body = w.jobs.full(t.body)
        who = [r for r in realmjobs.REALMS if w.jobs.open_to(body, r)]
        lost = {r: got for r in who if (got := vacant(w.jobs, body, r))}
        if who and len(lost) == len(who):                    # nur, wenn wirklich keiner etwas davon hat, der es bauen darf
            names = list(dict.fromkeys(x for got in lost.values() for x in got))
            out.append(Finding(REICH, t.key, f"stelle {_family(t.key)} {' '.join(names)}", f"Gibt einen Bonus auf Stellen, die es dort nicht gibt: {', '.join(names)}. Bauen dürfen es nur: {', '.join(r.name for r in who)}",
                               f"gives a bonus to jobs its builders do not have (`{'`, `'.join(names)}`). Only for: {', '.join(r.english for r in who)}", level=MAYBE, clear=True))
        if not t.file.startswith("common/zones/"):
            continue
        idle: dict[str, list[realmjobs.Realm]] = {}
        for r in who:
            for k, _ in w.jobs.reaching(body, r, surely=True):
                if (m := realmjobs.GIVES.fullmatch(k)) and m[1] in w.jobs.jobs and not w.jobs.fills(m[1], r) and r not in idle.setdefault(m[1], []):
                    idle[m[1]].append(r)
        for job, realms in idle.items():
            if realms:
                out.append(Finding(EMPTY, t.key, f"leer {job}", f"Gibt Stellen ({job}), die dort niemand besetzen darf: {', '.join(r.name for r in realms)}. Ob diese Reiche die Zone wirklich bekommen, zeigt erst das Spiel. Nachzählen: Stellen vorhanden, über Jahre 0 besetzt",
                                   f"adds `{job}` jobs that nobody there can fill: {', '.join(r.english for r in realms)}", level=MAYBE, clear=True))
    return out


def said(w: World, lang: str, key: str) -> str:
    return sweepbase.said(w, lang, key)


def tell(w: World, t: Item) -> str:
    return f"Eintrag: {t.key} ({t.file})\n" + sweepbase.short(t.body)[:2000]


def excused(w, item, letter: str) -> bool:
    return False

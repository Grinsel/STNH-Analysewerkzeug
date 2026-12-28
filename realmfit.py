"""
Passt es zum Reich? Boni, von denen eine Reichsart nichts hat. Ohne KI, und immer nur ein Verdacht.

  home   R11  Eine Eigenschaft gibt dem Heimatplaneten des Anführers etwas (triggered_background_planet_modifier), aber nur gewöhnlichen Reichen.
              Kollektive bekommen die Eigenschaft auch und gehen leer aus
  jobs   R10  Eine Eigenschaft gibt Boni auf Stellen, die es für eine Reichsart nicht gibt, und nichts Passendes daneben. Welche Reichsart welche Stelle hat, weiß realmjobs.py
Kollektive (is_gestalt) sind Undine, Borg, Schwärme und Maschinenreiche. Was erst beim Spielen feststeht, zählt nie als Fund.
"""
from __future__ import annotations

import re

import realmjobs
from levelup import holds
from sweepbase import MAYBE, Finding, Item

REICH = "Passt nicht zum Reich"
HOME = "triggered_background_planet_modifier"
# Womit eine Eigenschaft nach der Reichsart fragt. Ein Zweig für Schwärme und einer für Maschinen decken zusammen alle Kollektive ab
COMMON = {"trait_is_gestalt_check": "no", "trait_is_hive_check": "no", "trait_is_machine_check": "no", "is_gestalt": "no", "is_hive_empire": "no", "is_machine_empire": "no"}
HIVE = COMMON | {"trait_is_gestalt_check": "yes", "trait_is_hive_check": "yes", "is_gestalt": "yes", "is_hive_empire": "yes"}
MACHINE = COMMON | {"trait_is_gestalt_check": "yes", "trait_is_machine_check": "yes", "is_gestalt": "yes", "is_machine_empire": "yes"}
WHO = {(True, True): ("Kollektive (Undine, Borg, Schwärme, Maschinenreiche)", "gestalt empires (Undine, Borg, hive minds, machine empires)"),
       (True, False): ("Undine, Borg und Schwärme", "Undine, Borg and hive minds"), (False, True): ("Maschinenreiche", "machine empires")}
HINT = ("Vorsicht beim Nachprüfen: Der Effekt gilt auf dem Heimatplaneten des Anführers, sobald er im Reich ist, auch ohne Posten oder auf einem Schiff. Ein Vergleich vor und nach dem Ernennen zeigt deshalb nichts. "
        "Nachzählen im Spielstand: background_planet des Anführers, auf diesem Planeten max_workforce der Stelle, davon die Stellen aus Distrikten und Gebäuden abziehen.")


def gives(branch: list) -> list[str]:
    """Was ein Zweig bringt, ohne seine Bedingung."""
    return [k for k, v in branch if k not in ("potential", "mult") and isinstance(v, str)]


def reaches(branch: list, facts: dict[str, str]) -> bool:
    """Könnte der Zweig für dieses Reich gelten? Im Zweifel ja."""
    return all(holds(v, facts, set(), set()) is not False for k, v in branch if k == "potential" and isinstance(v, list))


def left_out(t: Item | None) -> tuple[bool, bool]:
    """(gehen Schwärme leer aus, gehen Maschinen leer aus). Beides falsch, wenn kein Zweig nach der Reichsart fragt oder die Eigenschaft für sie ohnehin gesperrt ist."""
    branches = [b for b in t.get(HOME) if isinstance(b, list) and gives(b)] if t else []
    if not any(reaches(b, COMMON) for b in branches):
        return False, False
    asked = [b for b in t.get("leader_potential_add") if isinstance(b, list)]
    return tuple(not any(reaches(b, facts) for b in branches) and all(holds(b, facts, set(), set()) is not False for b in asked) for facts in (HIVE, MACHINE))


def _line(w, t: Item) -> int:
    """Zeile des ersten solchen Blocks."""
    lines = w.lines.get(t.file, [])
    return next((n for n in range(t.line, min(t.end, len(lines)) + 1) if re.match(rf"\s*{HOME}\b", lines[n - 1])), t.line)


def home(w, old: dict[str, Item]) -> list[Finding]:
    out = []
    for t in w.items.values():
        lost = left_out(t)
        if not any(lost):
            continue
        was = old.get(t.key)
        if left_out(was) == lost:                            # im Grundspiel genauso
            continue
        de, en = WHO[lost]
        have = ", ".join(dict.fromkeys(x for b in t.get(HOME) if isinstance(b, list) and reaches(b, COMMON) for x in gives(b)))
        there = list(dict.fromkeys(x for b in (was.get(HOME) if was else ()) if isinstance(b, list) and any(reaches(b, f) for f, no in zip((HIVE, MACHINE), lost) if no) for x in gives(b)))
        out.append(Finding(REICH, t.key, f"heimat {t.base}", f"Auf dem Heimatplaneten bekommen nur gewöhnliche Reiche etwas ({have}). {de} gehen leer aus, können die Eigenschaft aber haben. "
                           + (f"Im Grundspiel gibt es an dieser Stelle einen Zweig für sie: {', '.join(there)}. " if there else "Auch im Grundspiel gibt es an dieser Stelle keinen Zweig für sie. " if was else "Im Grundspiel gibt es die Eigenschaft nicht. ") + HINT,
                           f"`{HOME}` has no branch for {en}, they get nothing on the home planet of the leader (others get `{have}`)" + (f". The base game has a branch for them here: {', '.join(f'`{x}`' for x in there)}" if there else ""),
                           f"{t.file}:{_line(w, t)}", MAYBE, clear=True))
    return out


def vacant(j: realmjobs.Jobs, body: list, realm: realmjobs.Realm) -> list[str]:
    """Boni auf Stellen, die diese Reichsart nicht hat. Leer, sobald auch nur einer passen könnte. Hängt ein Bonus an etwas, das erst im Spiel feststeht, zählt er nicht."""
    meant = lambda surely: {k: got for k, _ in j.reaching(body, realm, surely) if (got := j.meant(k))}
    return [] if any(j.has(x, realm) for got in meant(False).values() for x in got) else list(meant(True))


def jobs(w, old: dict[str, Item]) -> list[Finding]:
    """w.jobs: realmjobs.Jobs, oder None, wenn es niemand gebaut hat."""
    out = []
    for t in w.items.values() if w.jobs else ():
        may = [v for v in t.get("leader_potential_add") if isinstance(v, list)]
        body = w.jobs.full([(k, v) for k, v in t.body if k != "leader_potential_add"])
        lost = {r: got for r in realmjobs.REALMS if not any(w.jobs.judges[r.name].holds(v) is False for v in may) and (got := vacant(w.jobs, body, r))}
        names = list(dict.fromkeys(x for got in lost.values() for x in got))
        if not lost or t.key in old and all(vacant(w.jobs, old[t.key].body, r) for r in lost):      # im Grundspiel gehen dieselben leer aus
            continue
        out.append(Finding(REICH, t.key, f"stelle {t.base}", f"Gibt einen Bonus auf Stellen, die es dort nicht gibt: {', '.join(names)}. Davon haben nichts: {', '.join(r.name for r in lost)}. Einen passenden Bonus daneben gibt es nicht",
                           f"gives a bonus to jobs that do not exist there (`{'`, `'.join(names)}`). No use for: {', '.join(r.english for r in lost)}", level=MAYBE, clear=True))
    return out

"""
Welche Reichsart hat welche Stelle? Eine Prüfung für alles, was Boni auf Stellen gibt: Anführereigenschaften (realmfit.jobs), Gebäude, Distrikte und Zonen. Ohne KI.

  Realm   eine Reichsart und was für sie feststeht
  Judge   rechnet Bedingungen für eine Reichsart aus, auch über Skriptauslöser (common/scripted_triggers): wahr, falsch oder unbekannt
  Jobs    welche Stellen eine Reichsart haben kann: Ein Gebäude, Distrikt oder eine Zone, die sie bauen darf, gibt sie, und ihre Bewohner dürfen sie besetzen
Unbekanntes zählt immer zugunsten der Mod: Kann die Reichsart die Stelle vielleicht doch haben, gibt es keinen Fund.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from sweepbase import parse

GIVERS = ("common/buildings/", "common/districts/", "common/zones/")
# Geben ebenfalls Stellen. Nur damit kein Fund entsteht, wo eine Stelle auf einem anderen Weg dazukommt
OTHERS = ("common/deposits/", "common/situations/", "common/ideologies/", "common/pop_jobs/", "common/traditions/", "common/governments/", "common/colony_types/", "common/ascension_perks/", "common/technology/", "common/edicts/", "common/planet_classes/")
GIVES = re.compile(r"job_(\w+)_add")
BONUS = re.compile(r"pop_(\w+)_bonus_workforce_mult")
GROUP = re.compile(r"(\w+)_jobs_bonus_workforce_mult")
SCOPES = {"owner", "from", "root", "this", "prev", "hidden_trigger", "custom_tooltip", "planet"}
WHEN = ("potential", "trigger", "limit", "allow")
DEEP = 12


@dataclass(frozen=True)
class Realm:
    name: str
    english: str
    facts: tuple                                 # ((Auslöser, yes oder no), …)
    authority: str = ""                          # leer: irgendeine der gewöhnlichen
    flags: tuple = ()                            # die erste gehört nur zu dieser Reichsart


GESTALT = "sth_gestalt_country"                  # merkt sich die Mod an jedem Kollektiv


def _realm(name: str, english: str, authority: str = "", flag: str = "", **more) -> Realm:
    facts = {"is_gestalt": "no", "is_undine_empire": "no", "is_borg_empire": "no", "is_assimilator": "no", "is_machine_empire": "no", "is_hive_empire": "no", "is_scope_valid": "yes"} | more
    facts["trait_is_gestalt_check"], facts["trait_is_hive_check"], facts["trait_is_machine_check"] = facts["is_gestalt"], facts["is_hive_empire"], facts["is_machine_empire"]
    facts["is_gestalt_country"] = facts["is_gestalt"]
    return Realm(name, english, tuple(facts.items()), authority, (flag,) * bool(flag) + (GESTALT,) * (facts["is_gestalt"] == "yes"))


UNDINE = _realm("Undine", "Undine", "auth_psionic_consensus", "undine_vanguard", is_gestalt="yes", is_undine_empire="yes", has_any_drone_authority="yes", has_synthetic_drone_authority="yes")
BORG = _realm("Borg", "Borg", "auth_cybernetic_consciousness", "the_borg_collective", is_gestalt="yes", is_borg_empire="yes", is_assimilator="yes", has_any_drone_authority="yes", has_synthetic_drone_authority="yes")
HIVE = _realm("Schwärme", "hive minds", "auth_hive_mind", is_gestalt="yes", is_hive_empire="yes", has_any_drone_authority="yes")
MACHINE = _realm("Maschinenreiche", "machine empires", "auth_machine_intelligence", is_gestalt="yes", is_machine_empire="yes", has_any_drone_authority="yes", has_synthetic_drone_authority="yes")
NORMAL = _realm("gewöhnliche Reiche", "regular empires", has_any_drone_authority="no", has_synthetic_drone_authority="no", has_organic_drone_authority="no")
REALMS = (NORMAL, UNDINE, BORG, HIVE, MACHINE)
OWN = {r.authority for r in REALMS if r.authority}


class Judge:
    """Bedingungen für eine Reichsart."""

    def __init__(self, realm: Realm, triggers: dict[str, list]):
        """triggers: Name -> alle Fassungen seines Inhalts. Sind sie sich nicht einig, bleibt es unbekannt."""
        self.realm, self.facts, self.triggers, self.known = realm, dict(realm.facts), triggers, {}

    def named(self, name: str, depth: int) -> bool | None:
        if name in self.facts:
            return self.facts[name] == "yes"
        if name not in self.triggers or depth > DEEP:
            return None
        if name not in self.known:
            self.known[name] = None                          # ruft er sich selbst auf, bleibt es dabei
            got = {self.holds(b, depth + 1) for b in self.triggers[name]}
            self.known[name] = got.pop() if len(got) == 1 else None
        return self.known[name]

    def one(self, k: str, v, depth: int) -> bool | None:
        low = k.lower()
        if isinstance(v, list):
            if low in ("and", "or", "not", "nor", "nand"):
                return self.holds(v, depth, low)
            if low in SCOPES:
                return self.holds(v, depth)
            return True if low == "text" else None           # if/else, Zählungen, andere Orte
        if low == "always":
            return v == "yes"
        if low == "exists":
            return True if v.lower() == "owner" else None
        if low == "has_authority":
            return v == self.realm.authority if self.realm.authority else False if v in OWN else None
        if low == "has_country_flag":
            return True if v in self.realm.flags else False if v in {f for r in REALMS for f in r.flags} else None
        if low == "text":                                    # Tooltip in einer Bedingung
            return True
        if v in ("yes", "no") and (got := self.named(low, depth)) is not None:
            return got == (v == "yes")
        return None

    def holds(self, body: list, depth: int = 0, how: str = "and") -> bool | None:
        got = {self.one(k, v, depth) for k, v in body if not (how in ("or", "nor") and k.lower() == "text")}
        if how in ("and", "nand"):
            out = False if False in got else None if None in got else True
        else:
            out = True if True in got else None if None in got else False
        return out if out is None or how in ("and", "or") else not out


class Jobs:
    def __init__(self, lines: dict[str, list[str]]):
        """lines: alle Skripte, wie das Spiel sie lädt (deps.Index)."""
        self.lines, self.inline = lines, {}
        self.triggers: dict[str, list] = {}
        self.jobs: dict[str, list] = {}
        for rel, text in lines.items():
            if rel.startswith("common/scripted_triggers/"):
                for k, v, *_ in parse("\n".join(text)):
                    if isinstance(v, list):
                        self.triggers.setdefault(k.lower(), []).append(v)
            elif rel.startswith("common/game_rules/"):       # wer eine Stelle besetzen darf: can_fill_worker_job und Verwandte
                for k, v, *_ in parse("\n".join(text)):
                    if isinstance(v, list) and k.startswith("can_fill_"):
                        self.triggers.setdefault(k.lower(), []).append(v)
            elif rel.startswith("common/pop_jobs/"):
                for k, v, *_ in parse("\n".join(text)):
                    if isinstance(v, list):
                        self.jobs.setdefault(k, v)
        self.judges = {r.name: Judge(r, self.triggers) for r in REALMS}
        self.kin: dict[str, set[str]] = {}                   # Wirtschaftskategorie -> Stellen
        for name, body in self.jobs.items():
            self.kin.setdefault(self.category(body), set()).add(name)
        self.given = self._supply()
        self._can: dict[tuple[str, str], bool] = {}

    @staticmethod
    def category(body: list) -> str:
        return next((x for k, v in body if k == "resources" and isinstance(v, list) for a, x in v if a == "category" and isinstance(x, str)), "")

    # ---------- Bausteine ----------
    def full(self, body: list, depth: int = 0) -> list:
        """Mit eingesetzten Bausteinen (inline_script)."""
        out = []
        for k, v in body:
            if k == "inline_script" and depth < 5:
                said = {"script": v} if isinstance(v, str) else {a: x for a, x in v if isinstance(x, str)}
                out += self.full(self._inline(said), depth + 1)
            else:
                out.append((k, self.full(v, depth) if isinstance(v, list) else v))
        return out

    def _inline(self, said: dict[str, str]) -> list:
        key = tuple(sorted(said.items()))
        if key not in self.inline:
            text = "\n".join(self.lines.get(f"common/inline_scripts/{said.get('script', '')}.txt", ()))
            for name, x in said.items():
                text = text.replace(f"${name}$", x)
            self.inline[key] = [(k, v) for k, v, *_ in parse(text)]
        return self.inline[key]

    # ---------- Wer hat welche Stelle? ----------
    def open_to(self, body: list, realm: Realm) -> bool:
        """Kann diese Reichsart es bauen und behalten? Im Zweifel ja."""
        j = self.judges[realm.name]
        return not any(k in ("potential", "allow") and isinstance(v, list) and j.holds(v) is False or k == "destroy_trigger" and isinstance(v, list) and v and j.holds(v) is True for k, v in body)


    def reaching(self, body: list, realm: Realm, surely: bool = False) -> list[tuple[str, object]]:
        """Alle einfachen Angaben darin, die für diese Reichsart gelten können. surely: nur, was sicher gilt."""
        j, out, todo = self.judges[realm.name], [], [body]
        while todo:
            now = todo.pop()
            if any(k in ("potential", "trigger") and isinstance(v, list) and now is not body and ((said := j.holds(v)) is False or surely and said is None) for k, v in now):
                continue                                     # ob das Ganze gebaut werden darf, sagt open_to
            for k, v in now:
                if not isinstance(v, list):
                    out.append((k, v))
                elif k not in WHEN and k not in ("destroy_trigger", "ai_weight", "triggered_desc", "possible", "weight", "ai_resource_production"):
                    todo.append(v)
        return out

    def _supply(self) -> dict[str, set[str]]:
        out: dict[str, set[str]] = {r.name: set() for r in REALMS}
        for rel, text in self.lines.items():
            sure = rel.startswith(GIVERS)
            if not (sure or rel.startswith(OTHERS)) or not any("job_" in x or "inline_script" in x for x in text):
                continue
            for _, body, *_ in parse("\n".join(text)):
                if not isinstance(body, list):
                    continue
                body = self.full(body)
                for r in REALMS:
                    if self.open_to(body, r):
                        out[r.name] |= {m[1] for k, _ in self.reaching(body, r) if (m := GIVES.fullmatch(k)) and m[1] in self.jobs}
        return out

    def fills(self, job: str, realm: Realm) -> bool:
        """Dürfen die Bewohner dieser Reichsart sie besetzen? Im Zweifel ja."""
        key = job, realm.name
        if key not in self._can:
            j, ok = self.judges[realm.name], True
            for k, v in self.jobs.get(job, ()):
                if k == "possible" and isinstance(v, list) and j.holds(v) is False:
                    ok = False
                elif k == "possible_precalc" and isinstance(v, str) and any(j.named(x, 0) is False for x in (v, f"{v}_old", f"{v}_trigger_old")):
                    ok = False                               # die Mod merkt sich das Ergebnis in einer Flagge, die eigentliche Bedingung steht in …_old
                elif k == "weight" and isinstance(v, list):
                    if any(a == "modifier" and isinstance(x, list) and ("factor", "0") in x and j.holds([y for y in x if y[0] != "factor"]) is True for a, x in v):
                        ok = False
            self._can[key] = ok
        return self._can[key]

    def has(self, job: str, realm: Realm) -> bool:
        return job in self.given[realm.name] and self.fills(job, realm)

    # ---------- Modifikatoren ----------
    def meant(self, name: str) -> set[str]:
        """Stellen, die ein Modifikator meint. Leer: Es ist keiner für Stellen, oder er lässt sich nicht auflösen."""
        if m := GROUP.fullmatch(name):                       # „technician_jobs“: alle mit derselben Wirtschaftskategorie wie der Techniker
            cat = self.category(self.jobs.get(m[1], []))
            return set(self.kin[cat]) if cat else set()
        m = GIVES.fullmatch(name) or BONUS.fullmatch(name)
        return {m[1]} if m and m[1] in self.jobs else set()  # sonst eine Gruppe (slave, cat_worker) oder ein eigener Modifikator (job_soldier_stability_add)

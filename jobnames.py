"""
Bereich „Namen der Stellen“ der Großprüfung (sweep.py): Passt der Name einer Stelle zu dem, was sie herstellt?

  NAMED   Name oder Beschreibung nennt einen Rohstoff, den die Stelle nicht herstellt. Manche Reichsarten nennen Rohstoffe anders: „Biomasse“ sind bei den Undine die Versorgungsgüter.
          Ob ein Spieler danach wirklich etwas anderes erwartet, fragt eine Karte die lokale KI
  NO_JOB  Ein Gebäude, Distrikt oder eine Zone beschreibt eine Stelle, die es nicht gibt
Nennt ein Name gar keinen Rohstoff (Priester, Botschafter), ist er nie ein Fund. Immer nur ein Verdacht.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import cards
import realmjobs
import sweepbase
from sweepbase import MAYBE, Finding, Item, parse, short, variables

NAME, ENGLISH = "Namen der Stellen", "Job"
NAMED, NO_JOB = KINDS = ("Name passt nicht zum Rohstoff", "Stelle gibt es nicht")
CHECKS: dict = {}
CONTEXT = """Es geht um Stellen (common/pop_jobs) und ihre Texte. produces ist, was eine Stelle herstellt, upkeep, was sie verbraucht. Manche Reichsarten haben eigene Namen für Rohstoffe, sie stehen in den Texten als <Rohstoff>_<localization_postfix der Regierungsform>."""
ASK = "Erwartet ein Spieler nach diesem Namen oder dieser Beschreibung einen anderen Rohstoff, als die Stelle herstellt?"
NOT_ONE = {"time", "sr_new_horizons", "menace", "integrity", "trade", "influence"}      # Namen, die auch gewöhnliche Wörter sind, oder nichts, was eine Stelle herstellt
PARTS = (("", "Name"), ("_plural", "Mehrzahl"), ("_desc", "Beschreibung"))
SHOWN = re.compile(r"\[(\w+)\.Get(?:Icon|Name|NamePlural)\]")
OFTEN = 5                                        # in mehr Stellen gilt ein Name als gewöhnliches Wort
EFFECT = re.compile(r"job_(\w+?)_effect_desc")
TAGS = re.compile(r"\[[^\[\]]*\]|\$[^$]*\$")


@dataclass
class World(sweepbase.World):
    jobs: realmjobs.Jobs | None = None
    called: dict = field(default_factory=dict)               # (Reichsart, Sprache) -> Name, klein -> Rohstoffe
    own: dict = field(default_factory=dict)                  # Rohstoff -> {Reichsart: Text} für umbenannte
    givers: list = field(default_factory=list)               # Item: Gebäude, Distrikte und Zonen der Mod


def build(ix, index, game_root: Path) -> World:
    """ix: deps.Index, index: scanner.LocIndex."""
    w = World({}, index.entries, ix.lines, variables(ix.lines), jobs=realmjobs.Jobs(ix.lines))
    resources, postfix = [], {}
    for rel in sorted(ix.lines):
        own = rel not in ix.vanilla
        if not rel.endswith(".txt") or not rel.startswith(("common/pop_jobs/", "common/strategic_resources/", "common/governments/authorities/", *realmjobs.GIVERS)):
            continue
        for key, body, a, b in parse("\n".join(ix.lines[rel])):
            if not isinstance(body, list):
                continue
            if rel.startswith("common/pop_jobs/") and own:
                w.items.setdefault(key, Item(key, rel, a, b, body, key))
            elif rel.startswith("common/strategic_resources/"):
                resources.append(key)
            elif rel.startswith("common/governments/"):
                postfix[key] = next((v for k, v in body if k == "localization_postfix" and isinstance(v, str)), "")
            elif rel.startswith(realmjobs.GIVERS) and own:
                w.givers.append(Item(key, rel, a, b, body, key))
    for r in realmjobs.REALMS:
        for lang in ("english", "german"):
            names = w.called[r.name, lang] = {}
            for x in resources:
                mine = sweepbase.said(w, lang, f"{x}_{postfix[r.authority]}") if postfix.get(r.authority) else ""
                text = mine or sweepbase.said(w, lang, x)
                if text and x not in NOT_ONE:
                    names.setdefault(text.lower(), set()).add(x)
                if mine and mine != sweepbase.said(w, lang, x):
                    w.own.setdefault(x, {})[r.name, lang] = mine
    return w


def makes(body: list, what: str = "produces") -> set[str]:
    """Rohstoffe, die eine Stelle herstellt (oder mit what = upkeep verbraucht), unter jeder Bedingung."""
    return {k for a, v in body if a in ("resources", "overlord_resources") and isinstance(v, list) for b, x in v if b == what and isinstance(x, list) for k, y in x if isinstance(y, str)}


def named(text: str, names: dict[str, set[str]]) -> dict[str, set[str]]:
    """Rohstoffe, die ein Text beim Namen nennt."""
    text = TAGS.sub(" ", text).lower()
    return {n: xs for n, xs in names.items() if n in text and re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text)}


def sure(w: World) -> list[Finding]:
    return _names(w) + _gone(w)


def _wrong(w: World, t: Item, realms: list) -> dict[str, tuple[str, list[str]]]:
    """Gemeinte Rohstoffe -> (genannter Name, wo er steht). Nur, was bei jeder Reichsart mit dieser Stelle danebenliegt."""
    made = makes(t.body) | makes(t.body, "upkeep")
    out: dict[str, tuple[str, list[str]]] = {}
    for lang, code in (("english", "EN"), ("german", "DE")):
        for end, what in PARTS:
            text = w.text(lang, f"job_{t.key}{end}") or ""
            got = [{n: xs for n, xs in named(text, w.called[r.name, lang]).items()} for r in realms] if text else []
            for n in set.intersection(*map(set, got)) if got else ():
                if not any(g[n] & made for g in got):
                    meant = ", ".join(sorted(set.union(*(g[n] for g in got))))
                    out.setdefault(meant, (n, []))[1].append(f"{what} {code}")
    return out


def _names(w: World) -> list[Finding]:
    got = {}
    for t in w.items.values():
        realms = [r for r in realmjobs.REALMS if w.jobs.has(t.key, r)]
        if makes(t.body) and realms and (wrong := _wrong(w, t, realms)):
            got[t.key] = realms, wrong
    often = Counter(meant for _, wrong in got.values() for meant in wrong)      # „Drohnen“ heißen bei Kollektiven auch die Offiziere: Was in vielen Namen steht, ist ein gewöhnliches Wort
    out = []
    for key, (realms, wrong) in got.items():
        wrong = {meant: x for meant, x in wrong.items() if often[meant] <= OFTEN}
        if not wrong:
            continue
        t, made = w.items[key], makes(w.items[key].body)
        meant, (n, where) = max(wrong.items(), key=lambda x: (any(p.startswith("Name") for p in x[1][1]), len(x[1][1])))
        renamed = [(r.name, x) for r in realms for x in meant.split(", ") if any((r.name, lang) in w.own.get(x, {}) for lang in ("english", "german"))]
        texts = "\n".join(f"{what} {s}: {x}" for lang, s in (("english", "EN"), ("german", "DE")) for end, what in PARTS if (x := w.text(lang, f"job_{key}{end}")))
        res = "\n".join(short([(k, v)]) for k, v in t.body if k == "resources")
        word = lambda r, lang, x: next((k for k, v in w.called[r.name, lang].items() if x in v), x)
        called = "\n".join(f"{r.name}: " + ", ".join(f"{x} heißt „{word(r, 'english', x)}“ (EN), „{word(r, 'german', x)}“ (DE)" for x in sorted(made | set(meant.split(", ")))) for r in realms)
        out.append(Finding(NAMED, key, f"name {key}", f"Nennt „{n}“ ({', '.join(where)}), stellt aber {', '.join(sorted(made))} her" + "".join(f". Bei {who} heißt so {x}" for who, x in renamed),
                           f"the text of this job mentions \"{n}\", but it produces {', '.join(f'`{x}`' for x in sorted(made))}" + "".join(f". That is the name of `{x}` there" for _, x in renamed[:1]), level=MAYBE, ask=ASK,
                           spots=[(f"localisation, job_{key}", texts, False), (f"{t.file}:{t.line}", res[:cards.CHARS], False), ("Namen der Rohstoffe", called[:cards.CHARS], False)]))
    return out


def _texts(body: list, path: tuple = ()):
    """(Textschlüssel, Bedingungen darüber)"""
    when = [v for k, v in body if k in ("trigger", "potential") and isinstance(v, list)]
    for k, v in body:
        if isinstance(v, list):
            if k not in ("trigger", "potential"):
                yield from _texts(v, (*path, *when))
        elif k in ("text", "custom_tooltip"):
            yield v, (*path, *when)


def _gone(w: World) -> list[Finding]:
    out, seen = [], set()
    for t in w.givers:
        for key, when in _texts(w.jobs.full(t.body)):
            text = w.text("english", key) or ""
            asked = set(SHOWN.findall(text)) | ({m[1]} if (m := EFFECT.fullmatch(key)) and text else set())
            for job in sorted(asked):
                # Nur, was wie eine Stelle heißt: Ohne eigenen Namen in den Texten ist es etwas anderes, zum Beispiel [Root.GetName]
                if job in w.jobs.jobs or w.text("english", f"job_{job}") is None or (t.key, job) in seen:
                    continue
                who = [r for r in realmjobs.REALMS if w.jobs.open_to(t.body, r) and not any(w.jobs.judges[r.name].holds(x) is False for x in when)]
                if not who:
                    continue
                seen.add((t.key, job))
                w.ghosts.setdefault(t.key, t)
                name = sweepbase.said(w, "english", f"job_{job}") or job
                place = next((n for n in range(t.line, t.end + 1) if key in w.lines[t.file][n - 1]), t.line)
                out.append(Finding(NO_JOB, t.key, f"stelle fehlt {job}", f"Der Tooltip beschreibt die Stelle {job} („{name}“), die es nicht gibt. Zu sehen für: {', '.join(r.name for r in who)}",
                                   f"the tooltip describes the job `{job}` (\"{name}\"), which does not exist. Shown to: {', '.join(r.english for r in who)}", f"{t.file}:{place}", MAYBE, clear=True))
    return out


def said(w: World, lang: str, key: str) -> str:
    return sweepbase.said(w, lang, f"job_{key}") or sweepbase.said(w, lang, key)


def tell(w: World, t: Item) -> str:
    texts = [f"{what} {s}: {x[:400]}" for lang, s in (("english", "EN"), ("german", "DE")) for end, what in PARTS if (x := w.text(lang, f"job_{t.key}{end}"))]
    return "\n".join([f"Eintrag: {t.key} ({t.file})", *texts, short([(k, v) for k, v in t.body if k in ("resources", "triggered_desc", "potential")])[:1500]])


def excused(w, item, letter: str) -> bool:
    return False

"""
Spielstand-Vergleich: Was hat sich beim eigenen Reich zwischen zwei .sav-Dateien geändert? (nur lesen, ohne KI)

Verglichen werden Technologien, Traditionen, Aufstiegsvorteile, Relikte, Politik, Edikte, Modifikatoren, Flags,
Variablen, Ressourcen, Kennzahlen, Regierung, ausgelöste Events, offene Events, globale Flags und die Liste der Reiche.
"""
from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[{}=]|[^\s{}="]+')


def parse(text: str) -> list:
    """Paradox-Text -> Liste aus (schlüssel, wert) bzw. Einzelwerten; wert ist str oder Liste."""
    root: list = []
    stack = [root]
    key = None
    toks = TOKEN.findall(text)
    i, n = 0, len(toks)
    while i < n:
        t = toks[i]
        if t == "{":
            new: list = []
            stack[-1].append((key, new) if key is not None else new)
            key = None
            stack.append(new)
        elif t == "}":
            key = None
            if len(stack) > 1:
                stack.pop()
        elif t == "=":
            pass
        elif i + 1 < n and toks[i + 1] == "=":
            key = t.strip('"')
        else:
            v = t.strip('"')
            stack[-1].append((key, v) if key is not None else v)
            key = None
        i += 1
    return root


def _get(node, *path):
    for p in path:
        node = next((x[1] for x in node if isinstance(x, tuple) and x[0] == p), None) if isinstance(node, list) else None
        if node is None:
            return None
    return node


def _names(node) -> set[str]:
    return {x for x in node if isinstance(x, str)} if isinstance(node, list) else set()


def _pairs(node) -> list[tuple]:
    return [x for x in node if isinstance(x, tuple)] if isinstance(node, list) else []


def _top(g: str, key: str) -> str:
    """Text eines Blocks der obersten Ebene (ohne Klammern)."""
    i = g.find(f"\n{key}=\n{{")
    if i < 0:
        return ""
    s = i + len(key) + 4
    e = g.find("\n}", s)
    return g[s:e] if e > 0 else ""


@dataclass
class State:
    path: Path
    date: str = ""
    version: str = ""
    country: str = "0"
    techs: dict[str, str] = field(default_factory=dict)
    sets: dict[str, set] = field(default_factory=dict)        # Bereich -> Namen
    values: dict[str, dict] = field(default_factory=dict)     # Bereich -> Name -> Wert
    countries: dict[str, str] = field(default_factory=dict)   # id -> Name ("" = zerstört)
    open_events: list[str] = field(default_factory=list)


SCALARS = {"military_power": "Militärstärke", "economy_power": "Wirtschaftsstärke", "tech_power": "Technologiestärke",
           "fleet_size": "Flottengröße", "used_naval_capacity": "Genutzte Flottenkapazität",
           "empire_size": "Reichsgröße", "num_sapient_pops": "Bewohner", "starbase_capacity": "Sternenbasis-Kapazität",
           "starbase_capacity_used": "Sternenbasen", "victory_rank": "Rang", "personality": "Persönlichkeit",
           "capital": "Hauptstadt (ID)", "ruler": "Herrscher (ID)"}
WANTED = {"tech_status", "traditions", "ascension_perks", "relics", "policy_flags", "active_policies", "edicts",
          "timed_modifier", "flags", "variables", "government", "ethos", "owned_planets", "events", "modules"}


def load(path: Path) -> State:
    path = Path(path)
    with zipfile.ZipFile(path) as z:
        meta = z.read("meta").decode("utf-8", "replace")
        g = z.read("gamestate").decode("utf-8", "replace")
    st = State(path)
    m = re.search(r'^date="([^"]+)"', meta, re.M)
    st.date = m.group(1) if m else ""
    m = re.search(r'^version="([^"]+)"', meta, re.M)
    st.version = m.group(1) if m else ""
    m = re.search(r"country=(\d+)", _top(g, "player"))
    st.country = m.group(1) if m else "0"

    c0 = g.find("\ncountry=\n{")
    c1 = g.find("\n}\n", c0)
    if c0 < 0 or c1 < 0:
        raise ValueError("Länderliste im Spielstand nicht gefunden")
    for m in re.finditer(r"\n\t(\d+)=(none|\n\t\{)", g[c0:c1]):
        if m.group(2) == "none":
            st.countries[m.group(1)] = ""
            continue
        head = g[c0 + m.end():c0 + m.end() + 6000]
        n = re.search(r'\n\t\tname=\n\t\t\{(.*?)\n\t\t\}', head, re.S)
        keys = [k for k in re.findall(r'key="([^"]+)"', n.group(1)) if "%" not in k] if n else []
        # bei zusammengesetzten Namen stehen Platzhalternummern dazwischen – längsten Teil nehmen
        name = max(keys, key=len) if keys else f"Reich {m.group(1)}"
        st.countries[m.group(1)] = name[5:].replace("_", " ").title() if name.startswith("NAME_") else name

    b0 = g.find(f"\n\t{st.country}=\n\t{{", c0, c1)
    if b0 < 0:
        raise ValueError(f"Reich {st.country} im Spielstand nicht gefunden")
    b1 = g.find("\n\t}\n", b0)
    block = g[b0:b1 if b1 > 0 else c1]
    marks = [(m.group(1), m.start()) for m in re.finditer(r"^\t\t([A-Za-z_]\w*)=", block, re.M)]
    sec: dict[str, list] = {}
    scal: dict[str, str] = {}
    for n, (k, s) in enumerate(marks):
        e = marks[n + 1][1] if n + 1 < len(marks) else len(block)
        if k in WANTED and k not in sec:
            sec[k] = _get(parse(block[s:e]), k) or []
        elif k in SCALARS:
            scal[SCALARS[k]] = block[s:e].split("=", 1)[1].strip().strip('"')
    st.values["Kennzahlen"] = scal

    last = None
    for k, v in _pairs(sec.get("tech_status")):
        if k == "technology" and isinstance(v, str):
            last = v
            st.techs[v] = "1"
        elif k == "level" and last:
            st.techs[last] = v
            last = None
    st.sets["Traditionen"] = _names(sec.get("traditions"))
    st.sets["Aufstiegsvorteile"] = _names(sec.get("ascension_perks"))
    st.sets["Relikte"] = _names(sec.get("relics"))
    st.sets["Edikte"] = {v for e in sec.get("edicts") or [] if isinstance(e, list)
                         for k, v in _pairs(e) if k == "edict"}
    st.sets["Flags"] = {k for k, _ in _pairs(sec.get("flags"))}
    st.sets["Kolonien (IDs)"] = _names(sec.get("owned_planets"))
    st.sets["Modifikatoren"] = {v for e in _get(sec.get("timed_modifier"), "items") or [] if isinstance(e, list)
                                for k, v in _pairs(e) if k == "modifier"}
    ev = sec.get("events") or []
    st.sets["Spezialprojekte"] = {v for k, p in _pairs(ev) if k == "special_project" and isinstance(p, list)
                                  for kk, v in _pairs(p) if kk == "special_project" and isinstance(v, str)}
    st.sets["Ethiken und Staatsprinzipien"] = _names(_get(sec.get("ethos"), "ethics")) | \
        _names(_get(sec.get("government"), "civics"))
    st.sets["Verzögerte Events"] = {v for k, p in _pairs(_get(sec.get("modules"), "standard_event_module"))
                                    if k == "delayed_event" and isinstance(p, list)
                                    for kk, v in _pairs(p) if kk == "event" and isinstance(v, str)}
    st.values["Regierung"] = {k: v for k, v in _pairs(sec.get("government"))
                              if k in ("type", "authority", "origin") and isinstance(v, str)}
    st.values["Politik"] = {dict(_pairs(p)).get("policy", "?"): dict(_pairs(p)).get("selected", "")
                            for p in sec.get("active_policies") or [] if isinstance(p, list)}
    st.values["Variablen"] = {k: v for k, v in _pairs(sec.get("variables")) if isinstance(v, str)}
    res = _get(sec.get("modules"), "standard_economy_module", "resources")
    st.values["Ressourcen"] = {k: v for k, v in _pairs(res) if isinstance(v, str)}

    st.sets["Globale Flags"] = {k for k, _ in _pairs(parse(_top(g, "flags")))}
    st.sets["Ausgelöste Events"] = set(re.findall(r'"([^"]+)"', _top(g, "fired_event_ids")))
    for m in re.finditer(r'\nplayer_event=\n\{\n\tid=\d+\n\tevent="([^"]+)"', g):
        st.open_events.append(m.group(1))
    return st


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _fmt(v: float) -> str:
    return f"{v:,.0f}".replace(",", ".") if abs(v) >= 100 else f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def _listing(items, limit: int) -> str:
    items = sorted(items)
    return ", ".join(items[:limit]) + (f" … (+{len(items) - limit} weitere)" if len(items) > limit else "")


def compare(a: State, b: State, limit: int = 60) -> str:
    """Bericht als Text. a = vorher, b = nachher."""
    out = [f"## Spielstand-Vergleich (aus den Dateien gelesen, kein KI-Ergebnis)",
           f"Vorher:  {a.path.name} – {a.date} – {a.version}",
           f"Nachher: {b.path.name} – {b.date} – {b.version}",
           f"Reich: {b.countries.get(b.country) or b.country} (ID {b.country})"]
    if a.path.parent != b.path.parent:
        out.append("Hinweis: Die Spielstände liegen in verschiedenen Ordnern – gehören sie zur selben Kampagne?")
    if a.country != b.country:
        out.append("ACHTUNG: In den Spielständen spielt der Spieler verschiedene Reiche.")
    same: list[str] = []

    def changed(title: str, lines: list[str]):
        if lines:
            out.append(f"\n### {title}")
            out.extend(lines)
        else:
            same.append(title)

    new = set(b.techs) - set(a.techs)
    gone = set(a.techs) - set(b.techs)
    lvl = [f"{t} (Stufe {a.techs[t]} → {b.techs[t]})" for t in set(a.techs) & set(b.techs) if a.techs[t] != b.techs[t]]
    lines = ([f"+ {_listing(new, limit)}"] if new else []) + ([f"- {_listing(gone, limit)}"] if gone else []) + \
        ([f"~ {_listing(lvl, limit)}"] if lvl else [])
    changed(f"Technologien ({len(a.techs)} → {len(b.techs)})", lines)
    for name in b.sets:
        x, y = a.sets.get(name, set()), b.sets[name]
        lines = ([f"+ {_listing(y - x, limit)}"] if y - x else []) + ([f"- {_listing(x - y, limit)}"] if x - y else [])
        changed(name, lines)
    for name in b.values:
        x, y = a.values.get(name, {}), b.values[name]
        lines = []
        for k in sorted(set(x) | set(y)):
            va, vb = x.get(k), y.get(k)
            if va == vb:
                continue
            fa, fb = _num(va), _num(vb)
            if name == "Ressourcen":
                fa, fb = fa or 0.0, fb or 0.0
            if fa is not None and fb is not None:
                if abs(fb - fa) >= 0.005:
                    lines.append(f"{k}: {_fmt(fa)} → {_fmt(fb)} ({'+' if fb > fa else ''}{_fmt(fb - fa)})")
            else:
                lines.append(f"{k}: {va if va is not None else '–'} → {vb if vb is not None else '–'}")
        changed(name, lines[:limit] + ([f"… (+{len(lines) - limit} weitere)"] if len(lines) > limit else []))
    dead = [n for i, n in a.countries.items() if n and not b.countries.get(i)]
    born = [n for i, n in b.countries.items() if n and not a.countries.get(i)]
    changed("Reiche", ([f"+ {_listing(born, limit)}"] if born else []) +
            ([f"- zerstört/verschwunden: {_listing(dead, limit)}"] if dead else []))
    if a.open_events or b.open_events:
        out.append(f"\n### Offene Events beim Spieler\nvorher: {', '.join(a.open_events) or 'keine'}\n"
                   f"nachher: {', '.join(b.open_events) or 'keine'}")
    if same:
        out.append("\nUnverändert: " + ", ".join(same))
    return "\n".join(out)


REWARDS = (("Technologie", re.compile(r'give_technology\s*=\s*\{[^{}]*?\btech\s*=\s*"?(\w+)')),
           ("Modifikator", re.compile(r'add_modifier\s*=\s*\{[^{}]*?\bmodifier\s*=\s*"?(\w+)')),
           ("Relikt", re.compile(r'add_relic\s*=\s*"?(\w+)')),
           ("Flag", re.compile(r'set_(?:timed_)?country_flag\s*=\s*(?:\{[^{}]*?\bflag\s*=\s*)?"?([A-Za-z_]\w*)')))


def event_facts(ctx: str, a: State, b: State) -> list[str]:
    """Abgleich: Was soll das gefundene Event vergeben, und ist es im Spielstand angekommen?"""
    facts: list[str] = []
    parts = re.split(r"(?m)^(?=#{2,3} )", ctx)
    for part in parts:
        m = re.match(r"#{2,3} Event ([\w.]+)", part)
        if not m:
            continue
        # nur der Block des Events selbst, nicht seine Auslöser
        code = part.split("```")[1] if part.count("```") >= 2 else ""
        code = "\n".join(re.sub(r"^\s*\d+\s", "", l).split("#", 1)[0] for l in code.splitlines())
        for kind, rx in REWARDS:
            names = list(dict.fromkeys(rx.findall(code)))
            if not names:
                continue
            where = {"Technologie": (set(a.techs), set(b.techs)),
                     "Modifikator": (a.sets["Modifikatoren"], b.sets["Modifikatoren"]),
                     "Relikt": (a.sets["Relikte"], b.sets["Relikte"]),
                     "Flag": (a.sets["Flags"], b.sets["Flags"])}[kind]
            before = [n for n in names if n in where[0]]
            after = [n for n in names if n in where[1]]
            got = [n for n in after if n not in before]
            facts.append(f"{m.group(1)} kann {len(names)} × {kind} vergeben ({', '.join(names[:8])}). "
                         f"Beim Reich des Spielers vorher vorhanden: {', '.join(before) or 'keins'}; "
                         f"nachher: {', '.join(after) or 'keins'}; neu dazugekommen: {', '.join(got) or 'nichts'}.")
        if m.group(1) in a.open_events and m.group(1) not in b.open_events:
            facts.append(f"{m.group(1)} war im ersten Spielstand offen und ist im zweiten beantwortet.")
    return facts


if __name__ == "__main__":
    import sys
    s1, s2 = load(Path(sys.argv[1])), load(Path(sys.argv[2]))
    print(compare(s1, s2))

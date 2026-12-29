"""
Spielstände auswerten (nur lesen, ohne KI).

  describe      ein Spielstand: Zustand des eigenen Reichs (Ursprung, Staatsprinzipien, Bestand und Einnahmen …)
  compare       zwei Spielstände: Was hat sich beim eigenen Reich geändert?
  planet_facts  ein Planet, dessen ID im Fall steht: Klasse, Besitzer, Station, Lagerstätten und ihre Rohstoffe
  report        alles zusammen, so wie es das Werkzeug anzeigt und an die KI gibt

Verglichen werden Technologien, Traditionen, Aufstiegsvorteile, Relikte, Politik, Edikte, Modifikatoren, Flags,
Variablen, Ressourcen, Einnahmen, Kennzahlen, Regierung, ausgelöste und offene Events, globale Flags und die Reiche.
"""
from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import guard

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


def _shown_name(block: str, tabs: int) -> str:
    """Name aus einem name={…}-Block. Bei zusammengesetzten Namen den längsten Teil nehmen, dazwischen stehen Platzhalter."""
    t = "\t" * tabs
    m = re.search(rf"\n{t}name=\n{t}\{{(.*?)\n{t}\}}", block, re.S)
    keys = [k for k in re.findall(r'key="([^"]+)"', m.group(1)) if "%" not in k] if m else []
    name = max(keys, key=len) if keys else ""
    return name[5:].replace("_", " ").title() if name.startswith("NAME_") else name


def _planet_name(block: str) -> str:
    """Planetennamen sind meist zusammengesetzt (PLANET_NAME_FORMAT: Stern + Nummer), dann zählen die eingesetzten Werte."""
    m = re.search(r"\n\t\t\tname=\n\t\t\t\{(.*?)\n\t\t\t\}", block, re.S)
    parts = re.findall(r'value=\s*\{\s*key="([^"%]+)"', m.group(1)) if m else []
    parts = [p[5:].replace("_", " ") if p.startswith("NAME_") else p for p in parts if not p.endswith("_FORMAT")]
    return " ".join(parts) or _shown_name(block, 3)


@dataclass
class Planet:
    name: str = ""
    cls: str = ""
    size: str = ""
    owner: str = ""             # Reich-ID, nur bei besiedelten Planeten
    controller: str = ""        # Reich-ID, auch bei Planeten mit Station
    station: str = ""           # z. B. shipclass_mining_station
    deposits: list[str] = field(default_factory=list)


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
    planets: dict[str, Planet] = field(default_factory=dict)
    species_class: str = ""                                   # der Spezies, die das Reich gegründet hat
    species_traits: list[str] = field(default_factory=list)
    budget: dict[str, tuple] = field(default_factory=dict)    # Rohstoff -> (Einnahmen, Ausgaben, Markt und Verträge)


SCALARS = {"military_power": "Militärstärke", "economy_power": "Wirtschaftsstärke", "tech_power": "Technologiestärke",
           "fleet_size": "Flottengröße", "used_naval_capacity": "Genutzte Flottenkapazität",
           "empire_size": "Reichsgröße", "num_sapient_pops": "Bewohner", "starbase_capacity": "Sternenbasis-Kapazität",
           "starbase_capacity_used": "Sternenbasen", "victory_rank": "Rang", "personality": "Persönlichkeit",
           "capital": "Hauptstadt (ID)", "ruler": "Herrscher (ID)"}
WANTED = {"tech_status", "traditions", "ascension_perks", "relics", "policy_flags", "active_policies", "edicts",
          "timed_modifier", "flags", "variables", "government", "ethos", "owned_planets", "events", "modules", "budget"}


NO_TYPE = "ohne Typ im Spielstand"


def _load_planets(g: str) -> dict[str, Planet]:
    kinds = dict(re.findall(r'\n\t(\d+)=\n\t\{\n\t\ttype="([^"]+)"', _top(g, "deposit")))
    classes, fleet = {}, ""
    # ältere Spielstände nennen die Art der Station nur im Namen (shipclass_mining_station_name)
    for m in re.finditer(r'\n\t(\d+)=\n\t\{|\n\t\tship_class="?(\w+)|\n\t\t\tkey="(shipclass_\w+)_name"', _top(g, "fleet")):
        if m.group(1):
            fleet = m.group(1)
        else:
            classes[fleet] = m.group(2) or m.group(3)
    out = {}
    for m in re.finditer(r"\n\t\t(\d+)=\n\t\t\{(.*?)\n\t\t\}", _top(g, "planets"), re.S):
        block = m.group(2)
        val = dict(re.findall(r'\n\t\t\t(planet_class|planet_size|owner|controller|shipclass_orbital_station)="?([^\s"]+)',
                              block))
        dep = re.search(r"\n\t\t\tdeposits=\s*\{([^{}]*)\}", block)
        station = val.get("shipclass_orbital_station", "")
        out[m.group(1)] = Planet(_planet_name(block), val.get("planet_class", ""), val.get("planet_size", ""),
                                 val.get("owner", ""), val.get("controller", ""),
                                 classes.get(station, station and "Art unbekannt"),
                                 [kinds.get(d, f"{NO_TYPE} (Nr. {d})") for d in dep.group(1).split()] if dep else [])
    return out


def _load_budget(node) -> dict[str, tuple]:
    """Einnahmen und Ausgaben je Rohstoff im letzten vollen Monat."""
    month = _get(node, "last_month") or _get(node, "current_month")
    sums: dict[str, list[float]] = {}
    for col, part, sign in ((0, "income", 1), (1, "expenses", 1), (2, "trade_income", 1), (2, "trade_expenses", -1)):
        for _, entry in _pairs(_get(month, part)):
            for res, v in _pairs(entry):
                if (x := _num(v)) is not None:
                    sums.setdefault(res, [0.0, 0.0, 0.0])[col] += sign * x
    return {k: tuple(v) for k, v in sums.items()}


def load(path: Path) -> State:
    path = Path(path)
    with zipfile.ZipFile(path) as z:
        meta = guard.member(z, "meta", guard.SMALL).decode("utf-8", "replace")
        g = guard.member(z, "gamestate").decode("utf-8", "replace")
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
        st.countries[m.group(1)] = _shown_name(head, 2) or f"Reich {m.group(1)}"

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
    if (m := re.search(r"^\t\tfounder_species_ref=(\d+)", block, re.M)) and (m := re.search(rf"\n\t{m[1]}=\n\t\{{(.*?)\n\t\}}", _top(g, "species_db"), re.S)):
        st.species_class = (re.search(r'\n\t\tclass="(\w+)"', m[1]) or ("", ""))[1]
        st.species_traits = re.findall(r'\n\t\t\ttrait="(\w+)"', m[1])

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
    st.sets["Ethiken und Staatsprinzipien"] = _names(_get(sec.get("ethos"), "ethics")) | {v for k, v in _pairs(sec.get("ethos")) if k == "ethic" and isinstance(v, str)} | \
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
    st.budget = _load_budget(sec.get("budget"))
    st.values["Nettoeinnahmen im letzten Monat"] = {k: str(round(i - o + t, 5)) for k, (i, o, t) in st.budget.items()}

    st.sets["Globale Flags"] = {k for k, _ in _pairs(parse(_top(g, "flags")))}
    st.sets["Ausgelöste Events"] = set(re.findall(r'"([^"]+)"', _top(g, "fired_event_ids")))
    for m in re.finditer(r'\nplayer_event=\n\{\n\tid=\d+\n\tevent="([^"]+)"', g):
        st.open_events.append(m.group(1))
    st.planets = _load_planets(g)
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


def _empire_lines(st: State) -> list[str]:
    gov = st.values.get("Regierung", {})
    return [f"Reich: {st.countries.get(st.country) or st.country} (ID {st.country})",
            f"Ursprung: {gov.get('origin', 'unbekannt')} · Regierung: {gov.get('type', '–')}, {gov.get('authority', '–')}",
            f"Ethiken und Staatsprinzipien: {_listing(st.sets.get('Ethiken und Staatsprinzipien', ()), 30) or '–'}"]


def describe(st: State, limit: int = 60) -> str:
    """Zustand des eigenen Reichs in einem einzelnen Spielstand."""
    out = ["## Spielstand (aus der Datei gelesen, kein KI-Ergebnis)",
           f"Spielstand: {st.path.name} – {st.date} – {st.version}", *_empire_lines(st)]
    stock = st.values.get("Ressourcen", {})
    out.append("\n### Ressourcen (Bestand; Einnahmen und Ausgaben im letzten Monat)")
    for k in list(stock) + sorted(set(st.budget) - set(stock)):
        i, o, t = st.budget.get(k, (0.0, 0.0, 0.0))
        out.append(f"{k}: Bestand {_fmt(_num(stock.get(k)) or 0.0)}; +{_fmt(i)} −{_fmt(o)}"
                   + (f", Markt und Verträge {'+' if t > 0 else ''}{_fmt(t)}" if t else "")
                   + f" = {'+' if i - o + t > 0 else ''}{_fmt(i - o + t)}")
    for name in ("Kennzahlen", "Politik", "Variablen"):
        if v := st.values.get(name):
            out += [f"\n### {name}"] + [f"{k}: {x}" for k, x in list(v.items())[:limit]]
            if len(v) > limit:
                out.append(f"… (+{len(v) - limit} weitere)")
    if st.open_events:
        out.append(f"\n### Offene Events beim Spieler\n{', '.join(st.open_events)}")
    for name, v in st.sets.items():
        if v and name != "Ethiken und Staatsprinzipien":
            out.append(f"\n### {name} ({len(v)})\n{_listing(v, limit)}")
    out.append(f"\n### Technologien ({len(st.techs)})\n{_listing(st.techs, limit)}")
    return "\n".join(out)


def compare(a: State, b: State, limit: int = 60) -> str:
    """Bericht als Text. a = vorher, b = nachher."""
    out = [f"## Spielstand-Vergleich (aus den Dateien gelesen, kein KI-Ergebnis)",
           f"Vorher:  {a.path.name} – {a.date} – {a.version}",
           f"Nachher: {b.path.name} – {b.date} – {b.version}",
           *_empire_lines(b)]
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
            if name in ("Ressourcen", "Nettoeinnahmen im letzten Monat"):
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


def event_facts(ctx: str, a: State, b: State | None = None) -> list[str]:
    """Abgleich: Was soll das gefundene Event vergeben, und ist es im Spielstand angekommen? Ohne b: nur ein Spielstand."""
    single, b = b is None, b or a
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
            if single:
                facts.append(f"{m.group(1)} kann {len(names)} × {kind} vergeben ({', '.join(names[:8])}). "
                             f"Beim Reich des Spielers im Spielstand vorhanden: {', '.join(after) or 'keins'}.")
                continue
            facts.append(f"{m.group(1)} kann {len(names)} × {kind} vergeben ({', '.join(names[:8])}). "
                         f"Beim Reich des Spielers vorher vorhanden: {', '.join(before) or 'keins'}; "
                         f"nachher: {', '.join(after) or 'keins'}; neu dazugekommen: {', '.join(got) or 'nichts'}.")
        if m.group(1) in a.open_events and m.group(1) not in b.open_events:
            facts.append(f"{m.group(1)} war im ersten Spielstand offen und ist im zweiten beantwortet.")
        elif single and m.group(1) in a.open_events:
            facts.append(f"{m.group(1)} ist im Spielstand offen (noch nicht beantwortet).")
    return facts


# --------------------------------------------------------------------------
# Planet per ID aus dem Debug-Tooltip: Lagerstätten und ihre Rohstoffe
# --------------------------------------------------------------------------

PLANET_ID = re.compile(r"(?<![\w-])ID\s*:?\s*#\s*(\d+)|\bPlanet(?:en)?-?\s?ID\s*:?\s*#?\s*(\d+)", re.I)
DEF_LINE = re.compile(r"^\s*([A-Za-z_][\w.\-]*)\s*=\s*\{")
NOISE = ("drop_weight", "ai_weight", "ai_wants", "terraforming_swap_types", "blocker_swap_types")    # hier ohne Belang


def planet_ids(text: str) -> list[str]:
    """IDs aus dem Debug-Tooltip ([ID: #8258]) oder „Planet-ID 8258“."""
    return list(dict.fromkeys(a or b for a, b in PLANET_ID.findall(text)))[:5]


@dataclass
class Definition:
    source: str                 # "Mod" oder "Vanilla"
    file: str
    line: int
    lines: list[str]

    @property
    def where(self) -> str:
        return f"{'Vanilla: ' if self.source == 'Vanilla' else ''}{self.file}:{self.line}"

    def tree(self) -> list:
        """Inhalt des Blocks als Liste, ohne Kommentare."""
        return next((v for _, v in _pairs(parse("\n".join(l.split("#", 1)[0] for l in self.lines)))
                     if isinstance(v, list)), [])

    def text(self, limit: int = 40) -> str:
        """Block mit Zeilennummern, ohne Gewichtungen."""
        out, depth, skip = [], 0, False
        for no, line in enumerate(self.lines, self.line):
            code = line.split("#", 1)[0]
            m = DEF_LINE.match(code)
            if depth == 1 and m and m.group(1) in NOISE:
                skip = True
            if not skip and code.strip():
                out.append(f"{no:>6}  {line.rstrip()}")
            depth += code.count("{") - code.count("}")
            skip = skip and depth > 1
        return "\n".join(out[:limit] + (["        …"] if len(out) > limit else []))


def definitions(sub: str, names, mod_root, game_root=None) -> dict[str, list[Definition]]:
    """Definitionen aus common/<sub>, erst Mod, dann Vanilla. Eine Mod-Datei ersetzt die gleichnamige Vanilla-Datei."""
    names, found, replaced = set(names), {}, set()
    for source, root in (("Mod", mod_root), ("Vanilla", game_root)):
        if not root or not names:
            continue
        for f in sorted((Path(root) / "common" / sub).glob("*.txt")):
            if source == "Vanilla" and f.name.lower() in replaced:
                continue
            replaced.add(f.name.lower())
            try:
                lines = f.read_text(encoding="utf-8-sig", errors="replace").splitlines()
            except OSError:
                continue
            depth, start, name = 0, 0, ""
            for no, line in enumerate(lines, 1):
                code = line.split("#", 1)[0]
                if depth == 0 and (m := DEF_LINE.match(code)):
                    start, name = no, m.group(1)
                depth = max(0, depth + code.count("{") - code.count("}"))
                if depth == 0 and name:
                    if name in names:
                        found.setdefault(name, []).append(
                            Definition(source, f"common/{sub}/{f.name}", start, lines[start - 1:no]))
                    name = ""
    return found


def _holds(st: State, key: str, value) -> bool | None:
    """Einfache Bedingung am eigenen Reich prüfen; None = vom Werkzeug nicht prüfbar."""
    if not isinstance(value, str):
        return None
    gov, sets = st.values.get("Regierung", {}), st.sets
    if key == "always":
        return value == "yes"
    if key in ("has_origin", "has_authority"):
        return gov.get(key[4:]) == value
    if key in ("has_civic", "has_valid_civic", "has_ethic"):
        return value in sets.get("Ethiken und Staatsprinzipien", ())
    if key in ("has_technology", "has_ascension_perk", "has_tradition", "has_country_flag"):
        return value in {"has_technology": st.techs, "has_ascension_perk": sets.get("Aufstiegsvorteile", ()),
                         "has_tradition": sets.get("Traditionen", ()), "has_country_flag": sets.get("Flags", ())}[key]
    return None


def check_trigger(st: State, block: list, matched: list[str]) -> bool | None:
    """Bedingungsblock (Verknüpfung UND) auswerten. None = hängt von etwas ab, das nicht prüfbar ist.
    matched sammelt die Einzelbedingungen, die beim Reich zutreffen."""
    res: list[bool | None] = []
    for x in block:
        if not isinstance(x, tuple):                    # Vergleich wie „num_pops > 3“
            res.append(None)
            continue
        key, value = x
        op = key.upper()
        if op in ("AND", "OR", "NOT", "NOR", "NAND") and isinstance(value, list):
            if op in ("OR", "NOR", "NOT"):
                parts = [check_trigger(st, [y], matched) for y in value]
                r = True if True in parts else None if None in parts else False
            else:
                r = check_trigger(st, value, matched)
            res.append(r if op in ("AND", "OR") or r is None else not r)
        else:
            r = _holds(st, key, value)
            if r and key != "always":
                matched.append(f"{key} = {value}")
            res.append(r)
    return False if False in res else None if None in res else True


def _flat(node) -> str:
    """Block wieder als eine Zeile Skript."""
    return " ".join(x if isinstance(x, str) else f"{x[0]} = {x[1]}" if isinstance(x, tuple) and isinstance(x[1], str)
                    else f"{x[0]} = {{ {_flat(x[1])} }}" if isinstance(x, tuple) else f"{{ {_flat(x)} }}" for x in node)


def _resource_fact(st: State, res: str, found: list[Definition]) -> str:
    """Ist der Rohstoff für das eigene Reich sichtbar? Leer = ja."""
    if not found:
        return f"Der Rohstoff {res} ist in common/strategic_resources nicht definiert."
    d = found[0]
    cond = _get(d.tree(), "visibility_prerequisite")
    if not isinstance(cond, list):
        return ""
    matched: list[str] = []
    ok = check_trigger(st, cond, matched)
    if ok:
        return ""
    rule = f"visibility_prerequisite = {{ {_flat(cond)} }} ({d.where})"
    if ok is None:
        return f"Ob der Rohstoff {res} für das eigene Reich sichtbar ist, hängt ab von {rule}. Das kann das Werkzeug nicht prüfen."
    i, o, t = st.budget.get(res, (0.0, 0.0, 0.0))
    return (f"Der Rohstoff {res} ist für das eigene Reich ausgeblendet: {rule} ist nicht erfüllt"
            + (f", denn beim Reich gilt {' und '.join(dict.fromkeys(matched))}" if matched else "")
            + f". Bestand {_fmt(_num(st.values.get('Ressourcen', {}).get(res)) or 0.0)}, netto im letzten Monat "
              f"{_fmt(i - o + t)}.")


def _planet_line(st: State, pid: str) -> str:
    def realm(i: str) -> str:
        return (st.countries.get(i) or "?") + f" (ID {i}{', eigenes Reich' if i == st.country else ''})"
    p = st.planets[pid]
    owner = f"Besitzer {realm(p.owner)}" if p.owner else "nicht besiedelt" + (
        f", unter Kontrolle von {realm(p.controller)}" if p.controller else ", von keinem Reich kontrolliert")
    return (f"Planet {pid} („{p.name or 'ohne Namen'}“): Klasse {p.cls}, Größe {p.size}, {owner}, "
            f"Station: {p.station or 'keine'}, Lagerstätten: {', '.join(p.deposits) or 'keine'}")


def planet_facts(ids: list[str], states: list[State], mod_root, game_root=None) -> tuple[list[str], str]:
    """Planeten nachschlagen, deren ID im Fall steht. Ergebnis: gesicherte Befunde und ein Abschnitt mit den Definitionen.
    Bei zwei Spielständen gilt der spätere; Unterschiede zum früheren werden genannt."""
    st, facts, parts = states[-1], [], []
    here = [i for i in ids if i in st.planets]
    facts += [f"Einen Planeten mit der ID {i} gibt es im Spielstand {st.path.name} nicht. Vielleicht "
              f"gehört die ID zu etwas anderem (System, Flotte)." for i in ids if i not in here]
    kinds = list(dict.fromkeys(d for i in here for d in st.planets[i].deposits))
    deps = definitions("deposits", kinds, mod_root, game_root)
    makes = {k: [(r, v) for name, b in _pairs(deps[k][0].tree()) if name == "resources"
                 for r, v in _pairs(_get(b, "produces")) if isinstance(v, str)] for k in deps}
    resources = definitions("strategic_resources", {r for v in makes.values() for r, _ in v}, mod_root, game_root)
    for i in here:
        p = st.planets[i]
        facts.append(_planet_line(st, i) + ".")
        if len(states) > 1 and i in states[0].planets and states[0].planets[i] != p:
            facts.append(f"Im früheren Spielstand war es anders: {_planet_line(states[0], i)}.")
        for k in dict.fromkeys(p.deposits):
            if k.startswith(NO_TYPE):
                continue
            if k not in deps:
                facts.append(f"Die Lagerstätte {k} ist in common/deposits nicht definiert.")
                continue
            notes = []
            need = _get(deps[k][0].tree(), "station")
            if isinstance(need, str) and need != p.station:
                notes.append(f"Zum Abbauen braucht sie {need}, vorhanden: {p.station or 'keine Station'}.")
            notes += [f for r, _ in makes[k] if (f := _resource_fact(st, r, resources.get(r, [])))]
            if notes:
                gives = ", ".join(f"{v} {r}" for r, v in makes[k])
                facts.append(f"Lagerstätte {k} ({deps[k][0].where})" + (f" liefert {gives}" if gives else "")
                             + ". " + " ".join(notes))
    for title, found in (("Lagerstätte", deps), ("Rohstoff", resources)):
        for k, ds in found.items():
            parts.append(f"\n### {title} {k} – {ds[0].where}\n```\n{ds[0].text()}\n```" + (
                f"\nAuch definiert in: {', '.join(d.where for d in ds[1:])}. Welche Fassung im Spiel gilt, ist nicht geprüft."
                if len(ds) > 1 else ""))
    return facts, ("## Planet aus dem Fall: Definitionen (ohne Gewichtungen)" + "\n".join(parts) if parts else "")


TECH_WORD = re.compile(r"\b[A-Za-z]\w*_\w+\b")
QUOTED = re.compile(r'[„“”"«»]([^„“”"«»\n]{3,80})[„“”"«»]')


def tech_names(case_text: str, mod_root, game_root=None, index=None) -> dict[str, str]:
    """Technologien, die der Fall nennt: Schlüssel -> Anzeigename. Erkannt am Schlüssel oder am Namen in Anführungszeichen."""
    words = set(TECH_WORD.findall(case_text))
    said = {q.strip().lower() for q in QUOTED.findall(case_text)}
    titles: dict[str, str] = {}
    for texts in (getattr(index, "entries", None) or {}).values():
        for key, e in texts.items() if said else ():
            if e.text.strip().lower() in said:
                titles.setdefault(key, e.text.strip())
    found = definitions("technology", words | set(titles), mod_root, game_root) if words or titles else {}
    return {k: titles.get(k, "") for k in sorted(found)}


def tech_facts(techs: dict[str, str], states: list[State]) -> list[str]:
    """Hat das eigene Reich die genannten Technologien erforscht?"""
    out = []
    for k, title in list(techs.items())[:12]:
        have = [f"erforscht (Stufe {s.techs[k]})" if k in s.techs else "nicht erforscht" for s in states]
        name = f"Technologie {k}" + (f" („{title}“)" if title else "")
        if len(states) == 2 and have[0] != have[1]:
            out.append(f"{name}: beim Reich des Spielers im früheren Spielstand {have[0]}, im späteren {have[1]}.")
        else:
            out.append(f"{name}: beim Reich des Spielers im Spielstand {states[-1].path.name} ({states[-1].date}) {have[-1]}.")
    return out


def in_order(states: list[State]) -> list[State]:
    return sorted(states, key=lambda s: tuple(int(x) for x in s.date.split(".") if x.isdigit()))


def report(states: list[State], case_text: str, ctx: str, mod_root, game_root=None, index=None) -> tuple[str, list[str]]:
    """Text für den Reiter „Spielstände“ und gesicherte Befunde. Ein Spielstand = Zustand, zwei = Vergleich."""
    states = in_order(states)
    facts, planet = planet_facts(planet_ids(case_text), states, mod_root, game_root)
    facts += tech_facts(tech_names(case_text, mod_root, game_root, index), states)
    text = compare(*states) if len(states) == 2 else describe(states[0])
    head, sep, rest = text.partition("\n\n")            # Definitionen nach dem Kopf: Der Text für die KI wird hinten gekürzt
    return (f"{head}\n\n{planet}{sep}{rest}" if planet else text), facts + event_facts(ctx, *states)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Aufruf: savediff.py MOD-ORDNER SPIELSTAND.sav [SPIELSTAND2.sav] [#PLANET-ID]")
    else:
        t, fs = report([load(Path(x)) for x in sys.argv[2:] if not x.startswith("#")],
                       " ".join("ID: " + x for x in sys.argv[2:] if x.startswith("#")), "", Path(sys.argv[1]))
        print("\n".join(f"- {x}" for x in fs) + "\n\n" + t)

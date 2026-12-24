"""
Auslösekette, Skriptprüfung und Behauptungsprüfung (alles ohne KI).

  resolve_keys   Schlüssel aus Beschreibung/Auftrag erkennen, Groß-/Kleinschreibung egal
                 (Planet_Killer_Super_Bio_Infest_0 -> PLANET_KILLER_SUPER_BIO_INFEST_0)
  search_chain   Schlüssel -> On-Action / Trigger mit diesem Schlüssel im Namen -> Event -> Folge-Events und Effekte
  script_hints   Auffälligkeiten im Skriptblock (leerer Zweig in random_list, spawn_planet mit festem Ort …)
  check_claims   prüft eine KI-Antwort: genannte Dateien, Events, Zeilen müssen in den Belegen stehen
"""
from __future__ import annotations

import re

KEY_TOKEN = re.compile(r"(?<![\w.])[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+){2,}(?![\w.])")
TOP_DEF = re.compile(r"^\s*([A-Za-z_][\w.\-]*)\s*=\s*\{")
KEY_LINE = re.compile(r"^\s*key\s*=\s*\"?([\w.\-]+)\"?")
EVENT_LINE = re.compile(r"^\s*id\s*=\s*\"?([A-Za-z]\w*\.\d+)\"?")
EVENT_CALL = re.compile(r"\bid\s*=\s*\"?([A-Za-z]\w*\.\d+)\b(?!\.)")
EVENT_BARE = re.compile(r"^\s*(?:\d+\s*=\s*)?([A-Za-z]\w*\.\d+)\s*$")
CHAIN_HEAD = "## AUSLÖSEKETTE"


def _code(line: str) -> str:
    return line.split("#", 1)[0]


def _index(s) -> None:
    """Zusätzliche Verzeichnisse zur ModSearch: alle Definitionen, key-Einträge, Events."""
    if getattr(s, "_chain_ready", False):
        return
    s._load_files()
    s.tops, s.keyed, s.event_defs = [], {}, {}
    for rel, lines in s._files:
        depths = s.depths[rel]
        is_event = rel.startswith("events/")
        for no, line in enumerate(lines, 1):
            d = depths[no - 1]
            if d > 1:
                continue
            code = _code(line)
            if d == 0:
                m = TOP_DEF.match(code)
                if m:
                    s.tops.append((m.group(1), rel, no))
            elif is_event:
                m = EVENT_LINE.match(code)
                if m:
                    s.event_defs.setdefault(m.group(1), (rel, no))
            else:
                m = KEY_LINE.match(code)
                if m:
                    s.keyed.setdefault(m.group(1), (rel, no))
    s._canon = {}
    for name in list(s.defs) + list(s.keyed):
        s._canon.setdefault(name.lower(), name)
    s._chain_ready = True


def resolve_keys(s, text: str) -> list[str]:
    """Im Text genannte Objektschlüssel in der Schreibweise der Mod."""
    _index(s)
    out: list[str] = []
    for tok in KEY_TOKEN.findall(text):
        canon = s._canon.get(tok.lower())
        if canon and canon not in out:
            out.append(canon)
    return out[:6]


def _end(s, rel: str, start: int) -> int:
    """Letzte Zeile (1-basiert) des obersten Blocks, der in Zeile start beginnt."""
    depths = s.depths[rel]
    for i in range(start, len(depths)):
        if depths[i] == 0:
            return i
    return len(depths)


def _start(s, rel: str, line: int) -> int:
    depths, lines = s.depths[rel], s.lines[rel]
    i = line - 1
    while i > 0 and not (depths[i] == 0 and "{" in _code(lines[i])):
        i -= 1
    return i + 1


def _called_events(s, rel: str, a: int, b: int, bare: bool, own: str = "") -> list[str]:
    out = []
    for line in s.lines[rel][a - 1:b]:
        code = _code(line)
        found = EVENT_CALL.findall(code)
        if bare:
            found += EVENT_BARE.findall(code)
        out += [e for e in found if e != own and e in s.event_defs and e not in out]
    return out


def _called_effects(s, rel: str, a: int, b: int) -> list[str]:
    out = []
    for line in s.lines[rel][a - 1:b]:
        for name in re.findall(r"\b([a-z]\w{5,})\s*=\s*(?:yes|\{)", _code(line)):
            if name not in out and s.defs.get(name, ("",))[0].startswith("common/scripted_effects/"):
                out.append(name)
    return out


def search_chain(s, keys: list[str], budget: int = 27000):
    """Ergebnis: (Treffer, Kontextabschnitt, gesicherte Befunde, Event-IDs der Kette)."""
    from bugsearch import Hit
    if not keys:
        return [], "", [], []
    _index(s)
    hits, parts, facts, overview = [], [], [], []
    used = 0
    events: list[str] = []

    def add(title: str, rel: str, line: int, max_lines: int, art: str, key: str, why: str) -> None:
        nonlocal used
        block = s.block_at(rel, line, max_lines=max_lines)
        hits.append(Hit(art, key, why, rel, line, 95))
        if used + len(block) > budget:
            parts.append(f"- {title}: {rel} (Zeile {line}) – aus Platzgründen nicht gezeigt")
            return
        used += len(block)
        parts.append(f"\n### {title} – {rel} (Zeile {line})\n```\n{block}\n```")

    for key in keys:
        rx = re.compile(r"_" + re.escape(key) + r"$", re.I)
        linked = [(n, r, no) for n, r, no in s.tops if rx.search(n) and not n.startswith("uses_components_")]
        linked.sort(key=lambda x: not x[1].startswith("common/on_actions/"))
        for name, rel, no in linked[:6]:
            end = _end(s, rel, no)
            if not "".join(_code(l) for l in s.lines[rel][no - 1:end]).split("{", 1)[-1].strip(" \t}"):
                continue                                        # leerer Block  X = {}
            on_action = rel.startswith("common/on_actions/")
            add(f"{'On-Action' if on_action else 'Skript'} {name}", rel, no, 40, "Skript", name,
                "Name enthält den Schlüssel")
            called = _called_events(s, rel, no, end, bare=on_action)
            overview.append(f"{key} -> {name} ({rel}:{no})" + (f" -> Event {', '.join(called)}" if called else ""))
            events += [e for e in called if e not in events]
        own = s.defs.get(key) or s.keyed.get(key)
        if own:
            a = _start(s, *own)
            called = _called_events(s, own[0], a, _end(s, own[0], a), bare=False)
            if called:
                overview.append(f"{key} ({own[0]}:{own[1]}) -> Event {', '.join(called)}")
            events += [e for e in called if e not in events]

    first = events[:4]
    second: list[str] = []
    effects: list[str] = []
    for eid in first:
        rel, no = s.event_defs[eid]
        a = _start(s, rel, no)
        b = _end(s, rel, a)
        add(f"Event {eid}", rel, no, 320, "Event", eid, "wird vom gesuchten Objekt ausgelöst")
        facts += [f"{eid} ({rel}): {h}" for h in script_hints(s, rel, a, b)]
        second += [e for e in _called_events(s, rel, a, b, bare=False, own=eid) if e not in first + second]
        effects += [e for e in _called_effects(s, rel, a, b) if e not in effects]
    for name in effects[:6]:
        rel, no = s.defs[name]
        add(f"Aufgerufener Effekt {name}", rel, no, 45, "Skript", name, "vom Event aufgerufener Effekt")
        facts += [f"{name} ({rel}): {h}" for h in script_hints(s, rel, no, _end(s, rel, no))]
    for eid in second[:3]:
        rel, no = s.event_defs[eid]
        add(f"Folge-Event {eid}", rel, no, 80, "Event", eid, "Folge-Event")
    if not parts:
        return hits, "", facts, events
    text = (f"\n{CHAIN_HEAD} (vom Programm verfolgt: Objekt -> Auslöser -> Event -> Effekte)\n"
            + "\n".join(f"- {o}" for o in overview) + "\n" + "\n".join(parts))
    return hits, text, facts, first + second[:3]


# --------------------------------------------------------------------------
# Auffälligkeiten im Skript
# --------------------------------------------------------------------------

TOKENS = re.compile(r"([\w:.@\-]+)\s*=\s*\{|(\{)|(\})|([\w:.@\-]+)\s*=\s*(\"[^\"]*\"|[^\s{}]+)")
NO_SCOPE = {"if", "else", "else_if", "while", "random_list", "hidden_effect", "tooltip", "custom_tooltip", "immediate",
            "option", "after", "limit", "effect", "init_effect", "switch", "modifier", "", "and", "or", "not", "nor"}


def script_hints(s, rel: str, first: int, last: int) -> list[str]:
    """Nur Muster, die sich eindeutig aus dem Text des Skripts ergeben."""
    out: list[str] = []
    stack: list[dict] = []

    def scope_of(nodes):
        """Index des innersten Blocks, der den Scope wechselt (Zahlen und if/else/… wechseln ihn nicht)."""
        for i in range(len(nodes) - 1, -1, -1):
            n = nodes[i]["name"]
            if n.lower() not in NO_SCOPE and not re.fullmatch(r"[\d.]+", n):
                return i
        return -1

    def close(node, no):
        parent = stack[-1] if stack else None
        if node["name"] == "random_list":
            w = node["weights"]
            total, empty = sum(x[0] for x in w), sum(x[0] for x in w if x[1])
            if total and empty:
                node["empty"] = 100 * empty / total
                line = next(x[2] for x in w if x[1])
                out.append(f"Zeile {line}: random_list hat einen leeren Zweig – in {node['empty']:.0f} % der Fälle "
                           f"passiert an dieser Stelle nichts.")
        if re.fullmatch(r"[\d.]+", node["name"]) and parent and parent["name"] == "random_list":
            parent["weights"].append((float(node["name"]), not node["attrs"] and not node["kids"], node["no"]))
        if node["name"] == "spawn_planet":
            node["spawn"] = True
            at = node["attrs"]
            i = scope_of(stack)
            loops = [n for n in stack[:max(i, 0)] if n["name"].startswith("every_")]
            fixed = [f"{k} = {at[k]}" for k in ("orbit_angle_offset", "orbit_distance_offset")
                     if re.fullmatch(r"-?[\d.]+", at.get(k, ""))]
            if at.get("location", "").lower() == "this" and i >= 0 and stack[i]["name"] == "solar_system" \
                    and loops and len(fixed) == 2:
                out.append(f"Zeile {node['no']}: spawn_planet steht in der Schleife {loops[-1]['name']} (Zeile "
                           f"{loops[-1]['no']}), aber location = this meint hier das System (solar_system ab Zeile "
                           f"{stack[i]['no']}), nicht den gerade bearbeiteten Planeten. {' und '.join(fixed)} sind fest "
                           f"eingetragen. Alle so erzeugten Planeten haben also dieselben Positionsangaben.")
        if node.get("empty") and node.get("spawn"):
            node["maybe"] = node["empty"]
        if node.get("maybe") and node["attrs"].get("remove_planet") == "yes":
            out.append(f"Zeile {node['attr_no']['remove_planet']}: remove_planet = yes steht außerhalb der random_list und "
                       f"läuft immer. In {node['maybe']:.0f} % der Fälle wird der Planet entfernt, ohne dass ein neuer entsteht.")
            node["maybe"] = None
        if parent is not None:
            parent["kids"] += 1
            for k in ("spawn", "maybe"):
                if node.get(k):
                    parent[k] = node[k]

    for no in range(first, last + 1):
        for m in TOKENS.finditer(_code(s.lines[rel][no - 1])):
            if m.group(1) or m.group(2):
                stack.append({"name": m.group(1) or "", "no": no, "attrs": {}, "attr_no": {}, "kids": 0, "weights": []})
            elif m.group(3):
                if stack:
                    node = stack.pop()
                    close(node, no)
            elif stack:
                stack[-1]["attrs"][m.group(4)] = m.group(5)
                stack[-1]["attr_no"][m.group(4)] = no
    return out[:8]


# --------------------------------------------------------------------------
# Thema und Behauptungen
# --------------------------------------------------------------------------

TEXT_WORDS = re.compile(r"\b(texte?s?|names?|namens?|titel|tooltips?|übersetz\w*|unübersetzt\w*|lokalisier\w*|beschriftung\w*|"
                        r"beschreibung(?:stext)?|leere?[rsnm]?|angezeigt|anzeige\w*|platzhalter|unidentifiziert\w*|"
                        r"labels?|translat\w*|untranslated|displayed|typo|wording|teksti\w*|nimi|nimen|nimeä|otsikko\w*|käännö\w*|"
                        r"deutsche?[rsnm]?|englische?[rsnm]?|schreibfehler|tippfehler|grammatik|wort|wörter)\b", re.I)


def is_text_issue(description: str, task: str = "", context: str = "") -> bool:
    """Geht es um einen Anzeigetext? Nur dann bekommt die KI die Regeln zu Namen und Textbefehlen."""
    if "erscheint im Spiel" in context:                         # Befund aus dem Abgleich Screenshot <-> Text
        return True
    own = re.sub(r"^(?:— Aus Screenshot gelesen —|(?:TITEL|TEXT|EVENT-ID|SCHLÜSSEL|BEDIENELEMENTE):.*)$", " ",
                 description, flags=re.M)
    if task.strip():                                            # der Tester sagt selbst, worum es geht
        own = re.sub(r"^AUFFÄLLIG:.*$", " ", own, flags=re.M)   # dann zählt die Vermutung der Bild-KI nicht
    return bool(TEXT_WORDS.search(own + "\n" + task))


def has_script_evidence(context: str) -> bool:
    """Enthält der Suchkontext eine gezielt gefundene Stelle (Event, Auslösekette)?"""
    return CHAIN_HEAD in context or bool(re.search(r"^## Event \S+ –", context, re.M))


FILE_REF = re.compile(r"\b((?:common|events|interface|localisation)/[\w./\-]+?\.(?:txt|gui|gfx|yml|asset))\b")


NO_LINE = "Die Ursache nennt keine einzige Zeilennummer als Beleg."


_DONE = r"(?:gesetzt|gespeichert|definiert|angelegt|vergeben|ausgelöst|aufgerufen|benutzt|verwendet|geprüft|eingetragen|erwähnt)"
MISSING = re.compile(r"\b(?:fehlt|fehlen|fehlend\w*|gefehlt|nirgend(?:s|wo\w*)|kein(?!\w*\s+(?:\w*fehler|problem|bug)\b)\w*|(?:existier|gib)\w*\s+(?:es\s+)?nicht|"
                     r"nicht\s+(?:vorhanden|definiert|gesetzt|gespeichert|enthalten|eingetragen|angelegt)|nie(?:mals)?\s+(?:\w+\s+){0,3}" + _DONE +
                     r"|(?:komm|tauch)\w*\s[^.;]{0,80}?\bnicht\s+(?:vor|auf)|nicht\s+(?:vorkomm|auftauch)\w*|missing|absent|nowhere|"
                     r"(?:not|never)\s+(?:\w+\s+)?(?:defined|set|present|saved|fired|triggered|called|found|used|assigned)|(?:does\s+not|doesn't)\s+exist)\b", re.I)
NAME = re.compile(r"(?<![\w/.])[A-Za-z]\w*_[\w.]*\w(?![\w/]|\.(?:txt|gui|gfx|yml|asset))")


def _cause(analysis: str) -> str:
    m = re.search(r"^#+\s*Ursache\s*$(.*?)(?=^#+\s|\Z)", analysis, re.S | re.M)
    return m.group(1) if m else analysis


def unsearched(cause: str, searched: list[str], evidence: str) -> list[str]:
    """Behauptet die KI „x fehlt“, ohne nach x gesucht zu haben? searched = ihre Suchaufrufe. Was das Suchprogramm selbst als fehlend
    gemeldet hat, ist belegt. Sätze ohne Schlüssel bleiben außen vor, dort lässt sich nichts nachprüfen."""
    calls, out = "\n".join(searched).lower(), []
    for sentence in re.split(r"\n|(?<=[.!?;])\s+", cause):
        names = list(dict.fromkeys(NAME.findall(sentence)))
        if not names or not MISSING.search(sentence) or any(n.lower() in calls for n in names):
            continue
        if not any(MISSING.search(line) and any(n in line for n in names) for line in evidence.splitlines()):
            out.append(f"Die KI behauptet, dass etwas fehlt, hat aber nicht danach gesucht: {', '.join(names[:3])}")
    return list(dict.fromkeys(out))


def check_claims(s, analysis: str, evidence: str, searched: list[str] | None = None) -> list[str]:
    """Behauptungen der KI, die sich ohne KI widerlegen lassen. evidence = alles, was die KI gesehen hat
    (Fundstellen, Beschreibung, Auftrag) – ohne regeln.md, sonst zählen Beispiele daraus als Beleg.
    searched: Suchaufrufe der KI, None = sie konnte nicht suchen."""
    cause = _cause(analysis)
    out = []
    for f in dict.fromkeys(FILE_REF.findall(analysis.replace("\\", "/"))):
        if f in evidence:
            continue
        if s is not None and f.startswith(("common/", "events/")) and f.endswith(".txt") \
                and f not in (getattr(s, "lines", None) or {}):
            out.append(f"Die Datei {f} gibt es in der Mod nicht.")
        else:
            out.append(f"Die Datei {f} kommt in den Belegen nicht vor – geraten.")
    defs = getattr(s, "event_defs", None) or {}
    for e in dict.fromkeys(re.findall(r"\b([A-Za-z]\w*_\w*\.\d+)\b", analysis)):
        if e not in evidence:
            out.append(f"Das Event {e} " + ("kommt in den Belegen nicht vor." if e in defs or not defs
                                            else "gibt es in der Mod nicht."))
    for name in dict.fromkeys(re.findall(r"\bsave_(?:global_)?event_target_as\b|\bevent_target:\w+|\bon_[a-z]\w+", cause)):
        if name not in evidence:
            out.append(f"Die Ursache stützt sich auf „{name}“, das steht in keiner der gezeigten Skriptstellen.")
    if not re.search(r"\b(?:Zeilen?|Z\.|lines?|riv\w*)\s*\d+|\.\w{3}:\d+", cause):
        out.append(NO_LINE)
    if searched is not None:
        out += unsearched(cause, searched, evidence)
    return out[:10]

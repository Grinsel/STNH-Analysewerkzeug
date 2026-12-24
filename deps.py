"""
Abhängigkeiten eines Events, vorwärts und rückwärts – ohne KI, jede Angabe mit Datei und Zeile.

  Ausgelöst von   wer startet das Event (Events, On-Actions, Effekte)
  Braucht         Bedingungen im Event  -> Stellen, die sie erfüllen (Flag gesetzt, Ziel gespeichert …)
  Setzt           was das Event ändert  -> Stellen, die das abfragen
  Löst aus        gestartete Events und aufgerufene Effekte

Gesucht werden nur Schlüsselwörter, die eine echte Abhängigkeit bilden. Eine Suche nach allen Wörtern eines Events
trifft Hunderttausende Zeilen. „Keine Stelle gefunden“ heißt nicht „Fehler“: Manches setzt das Spiel selbst.
"""
from __future__ import annotations

import bisect
import csv
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import chain

GROUPS = ("Ausgelöst von", "Braucht", "Setzt", "Löst aus")
MAX_PARTNERS = 40

_FLAG = re.compile(r"\b(has|set_timed|set|remove|change)_([a-z][a-z_]*?)_flag\s*=\s*(?:\"?([A-Za-z_][\w.:@]*)|(\{))")
_FLAGLIST = re.compile(r"(?<!\w)(policy_)?flags\s*=\s*\{")
_VAR = re.compile(r"\b(set|change|check|multiply|divide|subtract|round|clamp|modulo)_variable\s*=\s*\{|"
                  r"\b(clear_variable|is_variable_set|has_variable)\s*=\s*\"?([A-Za-z_]\w*)")
_SAVE = re.compile(r"\b(save_(?:global_)?event_target_as)\s*=\s*\"?([\w.@:]+)")
_USE = re.compile(r"\bevent_target:([A-Za-z_]\w*)")
_ONE = re.compile(r"\b(has_technology|add_research_option|has_modifier|remove_modifier|is_country_type|set_country_type|"
                  r"has_valid_civic|has_civic|has_origin|has_ascension_perk|has_relic|add_relic|remove_relic|host_has_dlc|"
                  r"has_policy_flag)\s*=\s*\"?([A-Za-z_][\w .:'\-]*)")
_BLOCK = re.compile(r"\b(give_technology|add_tech_progress|add_modifier|create_country)\s*=\s*\{")
_BLOCK_KEY = {"give_technology": "tech", "add_tech_progress": "tech", "add_modifier": "modifier", "create_country": "type"}
_EVENT = re.compile(r"(?<![\w.:])([A-Za-z]\w*\.\d+)(?![\w.])")
_HINT = re.compile(r"flag|_variable|event_target|technology|_modifier|country_type|research_option|civic|_origin|"
                   r"ascension_perk|relic|_dlc|create_country|tech_progress|\.\d")

KIND = {"has_technology": "Technologie", "add_research_option": "Technologie", "give_technology": "Technologie",
        "add_tech_progress": "Technologie", "has_modifier": "Modifikator", "add_modifier": "Modifikator",
        "remove_modifier": "Modifikator", "is_country_type": "Landestyp", "set_country_type": "Landestyp",
        "create_country": "Landestyp", "has_valid_civic": "Staatsprinzip", "has_civic": "Staatsprinzip",
        "has_origin": "Ursprung", "has_ascension_perk": "Aufstiegsvorteil", "has_relic": "Relikt", "add_relic": "Relikt",
        "remove_relic": "Relikt", "host_has_dlc": "DLC"}
READS = {"has", "check", "is_variable_set", "has_variable", "event_target", "has_technology", "has_modifier",
         "is_country_type", "has_valid_civic", "has_civic", "has_origin", "has_ascension_perk", "has_relic", "host_has_dlc"}
# Dafür gibt es im Skript keinen Setzer: Der Spieler wählt es, oder es ist gekauft
NO_SETTER = {"Staatsprinzip", "Ursprung", "Aufstiegsvorteil", "DLC", "Technologie"}


@dataclass
class Ref:
    """Eine Fundstelle."""
    kind: str
    name: str
    verb: str
    rel: str
    line: int
    vanilla: bool = False

    @property
    def reads(self) -> bool:
        return self.verb in READS


@dataclass
class Row:
    """Eine Zeile in der Anzeige. key != "" -> lässt sich weiter aufklappen."""
    group: str
    kind: str
    name: str
    rel: str = ""
    line: int = 0
    code: str = ""
    where: str = ""            # Auslösebedingung, Option 2 …
    negated: bool = False
    note: str = ""
    owner: str = ""            # Event oder Objekt, in dem die Stelle liegt
    vanilla: bool = False
    key: tuple = field(default_factory=tuple)


@dataclass
class Node:
    key: str
    value: str = ""
    kids: list = field(default_factory=list)
    line: int = 0
    block: bool = False


def _flag_kind(scope: str) -> str:
    # Seit Stellaris 4 sprechen planet_flag und carrier_flag dieselben Objekte an
    scope = {"carrier": "planet"}.get(scope, scope)
    return f"Flag ({scope})"


def _find_in_block(lines: list[str], no: int, start: int, key: str, reach: int = 8) -> str:
    """Wert von key im Block, der in Zeile no (1-basiert) an Spalte start beginnt."""
    rx = re.compile(r"\b" + key + r"\s*=\s*\"?([A-Za-z_][\w.:@]*)")
    text, depth = lines[no - 1].split("#", 1)[0][start:], 1
    for i in range(reach):
        for m in re.finditer(r"[{}]|" + rx.pattern, text):
            if m.group(0) == "{":
                depth += 1
            elif m.group(0) == "}":
                depth -= 1
                if depth <= 0:
                    return ""
            elif depth == 1:
                return m.group(1)
        if no + i >= len(lines):
            break
        text = lines[no + i].split("#", 1)[0]
    return ""


def scan_line(lines: list[str], no: int, code: str) -> list[tuple[str, str, str]]:
    """(Art, Name, Befehl) aller Abhängigkeiten, die in dieser Zeile beginnen."""
    out = []
    if "_flag" in code:
        for m in _FLAG.finditer(code):
            verb = "set" if m.group(1) == "set_timed" else m.group(1)
            name = m.group(3) or _find_in_block(lines, no, m.end(), "flag")
            if name:
                out.append((_flag_kind(m.group(2)), name.split("@")[0], verb))
    if "flags" in code:
        for m in _FLAGLIST.finditer(code):              # flags = { a b } in Ländern/Systemen, policy_flags in Politiken
            text = code[m.end():]
            for i in range(30):
                for w in re.findall(r"[A-Za-z_]\w*", text.split("}", 1)[0]):
                    out.append((_flag_kind("policy") if m.group(1) else "Flag (*)", w, "set"))
                if "}" in text or no + i >= len(lines):
                    break
                text = lines[no + i].split("#", 1)[0]
    if "variable" in code:
        for m in _VAR.finditer(code):
            if m.group(1):
                name = _find_in_block(lines, no, m.end(), "which")
                if name:
                    out.append(("Variable", name, m.group(1)))
            else:
                out.append(("Variable", m.group(3), m.group(2)))
    if "event_target" in code:
        out += [("Ziel (event_target)", n.split("@")[0], v) for v, n in _SAVE.findall(code)]
        out += [("Ziel (event_target)", n, "event_target") for n in _USE.findall(code)]
    for verb, name in _ONE.findall(code):
        if verb != "has_policy_flag":
            out.append((KIND[verb], name.strip(), verb))
    for m in _BLOCK.finditer(code):
        name = _find_in_block(lines, no, m.end(), _BLOCK_KEY[m.group(1)], 14)
        if name:
            out.append((KIND[m.group(1)], name, m.group(1)))
    return out


class Index:
    """Verzeichnis aller Abhängigkeiten in Mod und Vanilla. Aufbau einmal je Mod-Version, danach nur Nachschlagen."""

    def __init__(self, search, game_root: Path | None, progress=None):
        chain._index(search)
        self.s = search
        self.lines: dict[str, list[str]] = dict(search.lines)
        self.vanilla: set[str] = set()
        self.refs: dict[tuple[str, str], list[Ref]] = defaultdict(list)
        self.calls: dict[str, list[Ref]] = defaultdict(list)
        self._owners: dict[str, tuple[list[int], list[str]]] = {}
        self._depths: dict[str, list[int]] = dict(search.depths)
        self._load(search.mod_root, ("prescripted_countries", "map"), False)      # Karten setzen auch Flags
        if game_root and Path(game_root).is_dir():
            if progress:
                progress("Lese Vanilla-Skripte für die Abhängigkeiten …")
            self._load(Path(game_root), ("common", "events", "prescripted_countries", "map"), True)
        self.event_defs = dict(search.event_defs)
        for rel in self.vanilla:
            if rel.startswith("events/"):
                for no, line in enumerate(self.lines[rel], 1):
                    m = chain.EVENT_LINE.match(line.split("#", 1)[0])
                    if m:
                        self.event_defs.setdefault(m.group(1), (rel, no))
        if progress:
            progress("Baue Verzeichnis der Abhängigkeiten …")
        for rel, lines in self.lines.items():
            if rel.startswith(("interface/", "common/name_lists/", "common/random_names/")):
                continue
            van = rel in self.vanilla
            for no, line in enumerate(lines, 1):
                if not _HINT.search(line):
                    continue
                code = line.split("#", 1)[0]
                if not code.strip():
                    continue
                for kind, name, verb in scan_line(lines, no, code):
                    self.refs[(kind, name)].append(Ref(kind, name, verb, rel, no, van))
                if "." in code:
                    for e in _EVENT.findall(code):
                        if e in self.event_defs and self.event_defs[e] != (rel, no):
                            self.calls[e].append(Ref("Event", e, "event", rel, no, van))

    def _load(self, root: Path, subs: tuple, vanilla: bool) -> None:
        for sub in subs:
            for p in sorted((root / sub).rglob("*.txt")):
                rel = p.relative_to(root).as_posix()
                if rel in self.lines:                  # gleiche Datei in der Mod ersetzt die von Vanilla
                    continue
                try:
                    self.lines[rel] = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
                except OSError:
                    continue
                if vanilla:
                    self.vanilla.add(rel)

    # ---------- Wem gehört eine Zeile? ----------
    def _file_owners(self, rel: str) -> tuple[list[int], list[str]]:
        if rel not in self._owners:
            starts, names, depth = [], [], 0
            for no, line in enumerate(self.lines[rel], 1):
                code = line.split("#", 1)[0]
                if depth == 0:
                    m = chain.TOP_DEF.match(code)
                    if m:
                        starts.append(no)
                        names.append(m.group(1))
                elif depth == 1 and names:
                    m = chain.EVENT_LINE.match(code) if rel.startswith("events/") else chain.KEY_LINE.match(code)
                    if m:
                        names[-1] = m.group(1)
                depth = max(0, depth + code.count("{") - code.count("}"))
            self._owners[rel] = (starts, names)
        return self._owners[rel]

    def owner(self, rel: str, line: int) -> tuple[str, int]:
        """(Name des Events/Objekts, Anfangszeile)"""
        starts, names = self._file_owners(rel)
        i = bisect.bisect_right(starts, line) - 1
        return (names[i], starts[i]) if i >= 0 else ("", 1)

    def block(self, rel: str, start: int) -> tuple[int, int]:
        """Erste und letzte Zeile des obersten Blocks ab start."""
        depth, lines = 0, self.lines[rel]
        for no in range(start, len(lines) + 1):
            code = lines[no - 1].split("#", 1)[0]
            depth += code.count("{") - code.count("}")
            if depth <= 0 and "}" in code:
                return start, no
        return start, len(lines)

    def text_at(self, rel: str, line: int, around: int = 6) -> str:
        lines = self.lines.get(rel, [])
        a = max(1, line - around)
        return "\n".join(f"{'►' if n == line else ' '}{n:>6}  {lines[n - 1]}" for n in range(a, min(len(lines), line + around) + 1))

    # ---------- Zeilen bauen ----------
    def _partner(self, group: str, r: Ref, inside: tuple[str, int, int] | None = None) -> Row:
        name, start = self.owner(r.rel, r.line)
        is_event = r.rel.startswith("events/") and name in self.event_defs
        same = bool(inside and r.rel == inside[0] and inside[1] <= r.line <= inside[2])
        key = ("event", name) if is_event and not same else \
              ("called", name) if r.rel.startswith("common/scripted_") and not same else ()
        kind = "Event" if is_event else "On-Action" if "/on_actions/" in r.rel else \
               "Effekt" if "/scripted_effects/" in r.rel else "Trigger" if "/scripted_triggers/" in r.rel else \
               r.rel.split("/")[1] if r.rel.count("/") > 1 else r.rel.split("/")[0]
        return Row(group, kind, name, r.rel, r.line, self.lines[r.rel][r.line - 1].strip()[:200], owner=name,
                   note=" · ".join(x for x in ("entfernt" if r.verb.startswith("remove") else "", "im selben Event" if same else "") if x),
                   vanilla=r.vanilla, key=key)

    def partners(self, kind: str, name: str, readers: bool, inside=None) -> list[Row]:
        """Gegenstellen: wer setzt (readers=False) bzw. fragt ab (readers=True)."""
        refs = list(self.refs.get((kind, name), []))
        if kind.startswith("Flag (") and kind != "Flag (policy)":
            refs += self.refs.get(("Flag (*)", name), [])
        group = "abgefragt in" if readers else "gesetzt in"
        return [self._partner(group, r, inside) for r in refs if r.reads == readers]

    def callers(self, eid: str) -> list[Row]:
        rel, no = self.event_defs.get(eid, ("", 0))
        inside = (rel, *self.block(rel, self.owner(rel, no)[1])) if rel else None
        return [self._partner(GROUPS[0], r, inside) for r in self.calls.get(eid, [])]

    def called_by(self, name: str) -> list[Row]:
        """Wer ruft einen scripted_effect / scripted_trigger auf? (erst beim Aufklappen gesucht)"""
        rx = re.compile(r"(?<![\w.:])" + re.escape(name) + r"\s*=\s*(?:yes|no|\{)")
        out = []
        for rel, lines in self.lines.items():
            for no, line in enumerate(lines, 1):
                if name in line and rx.search(line.split("#", 1)[0]) and self.owner(rel, no)[0] != name:
                    out.append(self._partner("aufgerufen von", Ref("", name, "", rel, no, rel in self.vanilla)))
        return out

    # ---------- Ein Event ----------
    def _tree(self, rel: str, a: int, b: int) -> list[Node]:
        root = Node("")
        stack, prev, op = [root], None, False
        for no in range(a, b + 1):
            for tok in re.findall(r'"[^"]*"|[{}]|[<>!]=?|=|[^\s{}=<>!"]+', self.lines[rel][no - 1].split("#", 1)[0]):
                if tok == "{":
                    n = prev if op and prev else Node("", line=no)
                    if n is not prev:
                        stack[-1].kids.append(n)
                    n.block = True
                    stack.append(n)
                    prev, op = None, False
                elif tok == "}":
                    if len(stack) > 1:
                        stack.pop()
                    prev, op = None, False
                elif tok in ("=", "<", ">", "<=", ">=", "!="):
                    op = True
                elif op and prev:
                    prev.value, prev, op = tok.strip('"'), None, False
                else:
                    prev, op = Node(tok.strip('"'), line=no), False
                    stack[-1].kids.append(prev)
        return root.kids

    def analyse(self, eid: str) -> list[Row]:
        """Erste Ebene: alle vier Gruppen eines Events."""
        if eid not in self.event_defs:
            return []
        rel, no = self.event_defs[eid]
        start = self.owner(rel, no)[1]
        a, b = self.block(rel, start)
        top = self._tree(rel, a, b)
        body = top[0].kids if top else []
        rows = self.callers(eid)
        flat = {n.key: n for n in body if not n.block}
        if not (flat.get("is_triggered_only") and flat["is_triggered_only"].value == "yes"):
            m = next((n for n in body if n.key == "mean_time_to_happen"), None)
            n = m or (top[0] if top else Node("", line=a))
            rows.append(Row(GROUPS[0], "von selbst", "mean_time_to_happen" if m else "ohne is_triggered_only", rel, n.line,
                            self.lines[rel][n.line - 1].strip()[:200], note="Das Spiel prüft die Bedingungen regelmäßig"))
        elif not rows:
            rows.append(Row(GROUPS[0], "Hinweis", "keine Stelle gefunden", rel, no,
                            note="Vielleicht startet das Spiel das Event selbst, oder es wird nicht mehr benutzt"))
        rows += self._walk(rel, body, a, b)
        rows.sort(key=lambda r: (GROUPS.index(r.group), r.where not in ("", "Auslösebedingung"), r.line if r.where else 0))
        return rows

    def count(self, row: Row) -> int | None:
        """Zahl der Gegenstellen; None, wenn es dafür keine sinnvolle Zahl gibt."""
        if not row.key or row.key[0] not in ("set", "read") or row.kind in NO_SETTER:
            return None
        return len(self.partners(row.key[1], row.key[2], readers=row.key[0] == "read"))

    @staticmethod
    def minor(row: Row) -> bool:
        """Nebensächlich: in der Standardansicht ausgeblendet. Auslösebedingungen sind nie nebensächlich."""
        return row.kind in ("Trigger", "Landestyp", "Effekt", "Staatsprinzip", "Ursprung", "Aufstiegsvorteil", "DLC", "Relikt") \
            and row.where != "Auslösebedingung" and row.group != GROUPS[0]

    def _walk(self, rel: str, nodes: list[Node], a: int, b: int) -> list[Row]:
        """Bedingungen und Wirkungen eines Blocks, mit Ort (Option, Sofort-Effekt …) und Verneinung."""
        found: dict[tuple, Row] = {}
        lines = self.lines[rel]
        names = {"trigger": "Auslösebedingung", "pre_triggers": "Auslösebedingung", "immediate": "Sofort-Effekt",
                 "after": "Danach", "mean_time_to_happen": "Wartezeit"}
        options = 0

        def add(group, kind, name, line, where, neg, key, note=""):
            k = (group, kind, name, neg)
            if k in found:
                if line != found[k].line and str(line) not in found[k].note.replace(",", " ").split():
                    found[k].note = (found[k].note + "," if found[k].note else "auch Zeile") + f" {line}"
                return
            found[k] = Row(group, kind, name, rel, line, lines[line - 1].strip()[:200], where, neg, note, key=key)

        def visit(n: Node, where: str, neg: bool):
            inner = neg != (n.key.upper() in ("NOT", "NOR", "NAND"))
            if not n.block:
                neg = neg != (n.value == "no")
            code = lines[n.line - 1].split("#", 1)[0]
            m = re.search(r"(?<!\w)" + re.escape(n.key) + r"\s*=", code)
            piece = code[m.start():] if m else code
            if n.block or n.value:
                head = re.match(re.escape(n.key) + r"\s*=\s*(?:\{|\"[^\"]*\"?|[^\s{}]+)", piece)
                text = head.group(0) if head else ""
                if text and _HINT.search(text):
                    cut = lines[n.line - 1].find(text)
                    # Block kann Name erst in den nächsten Zeilen haben: ab hier mit Restzeile suchen
                    tmp = [text + code[cut + len(text):] if n.block else text] + lines[n.line:n.line + 16]
                    for kind, name, verb in scan_line(tmp, 1, tmp[0])[:1 if n.block else None]:
                        if kind == "Flag (*)":
                            continue
                        read = verb in READS
                        add(GROUPS[1] if read else GROUPS[2], kind, name, n.line, where, neg and read,
                            ("set" if read else "read", kind, name), "" if read else {"remove": "entfernt"}.get(verb, ""))
                if text and re.fullmatch(r"has_[a-z_]+_dlc", n.key):
                    add(GROUPS[1], "DLC", n.key, n.line, where, neg, ())
            target = re.match(r"event_target:(\w+)$", n.key)
            if target and n.block:
                add(GROUPS[1], "Ziel (event_target)", target.group(1), n.line, where, False,
                    ("set", "Ziel (event_target)", target.group(1)))
            if n.key.endswith("_event") and (n.block or n.value):
                eid = n.value or next((k.value for k in n.kids if k.key == "id"), "")
                days = next((k.value for k in n.kids if k.key == "days"), "")
                if eid in self.event_defs:
                    add(GROUPS[3], "Event", eid, n.line, where, False, ("event", eid), f"nach {days} Tagen" if days else "")
            d = self.s.defs.get(n.key, ("", 0))[0]
            if d.startswith("common/scripted_effects/"):
                add(GROUPS[3], "Effekt", n.key, n.line, where, False, ("body", n.key))
            elif d.startswith("common/scripted_triggers/"):
                add(GROUPS[1], "Trigger", n.key, n.line, where, neg, ("body", n.key))
            for k in n.kids:
                visit(k, where, inner)

        for n in nodes:
            where = names.get(n.key, "")
            if n.key == "option":
                options += 1
                where = f"Option {options}"
            elif n.key in ("desc", "title", "picture"):
                where = "Text/Bild-Auswahl"
            visit(n, where, False)
        for r in found.values():
            r.vanilla = rel in self.vanilla
        return list(found.values())

    # ---------- Aufklappen ----------
    def expand(self, row: Row, inside=None) -> list[Row]:
        """Nächste Ebene zu einer Zeile (wird erst beim Aufklappen berechnet)."""
        if not row.key:
            return []
        what = row.key[0]
        if what in ("set", "read"):
            _, kind, name = row.key
            out = self.partners(kind, name, readers=what == "read", inside=inside)
            if kind == "Technologie" and name in self.s.defs:
                rel, no = self.s.defs[name]
                out.append(Row("Definition", "Technologie", name, rel, no, self.lines[rel][no - 1].strip(),
                               note="kann erforscht werden, wenn dort Bedingungen und Gewicht passen"))
            if not out:
                note = "" if what == "read" else \
                    "Wählt der Spieler oder bringt das Spiel mit" if kind in NO_SETTER else \
                    "Kann das Spiel selbst setzen, ein Rest aus alten Versionen oder ein Tippfehler sein"
                out = [Row("Hinweis", "Hinweis", "keine Stelle gefunden", note=note)]
        elif what == "event":                          # weiter rückwärts: wer startet es, und was braucht es dafür
            out = [r for r in self.analyse(row.key[1]) if r.group == GROUPS[0]
                   or (r.group == GROUPS[1] and r.where == "Auslösebedingung")]
        elif what == "body":
            rel, no = self.s.defs[row.key[1]]
            a, b = self.block(rel, no)
            top = self._tree(rel, a, b)
            out = self._walk(rel, top[0].kids if top else [], a, b)
        else:
            out = self.called_by(row.key[1])
        n = len(out)
        if n > MAX_PARTNERS:
            out = out[:MAX_PARTNERS] + [Row("Hinweis", "Hinweis", f"… und {n - MAX_PARTNERS} weitere Stellen (vollständig in der CSV)")]
        return out

    def inside(self, eid: str) -> tuple[str, int, int] | None:
        if eid not in self.event_defs:
            return None
        rel, no = self.event_defs[eid]
        return (rel, *self.block(rel, self.owner(rel, no)[1]))


# --------------------------------------------------------------------------
# Ausgabe
# --------------------------------------------------------------------------

CSV_HEAD = ["Event", "Ebene", "Gruppe", "Art", "Name", "Verneint", "Ort im Event", "Bezug", "Datei", "Zeile", "Quelle",
            "Code", "Bemerkung"]


def write_csv(ix: Index, eid: str, path: Path) -> int:
    """Alle Funde bis zur zweiten Ebene. Trennzeichen ; und BOM, damit Excel die Datei direkt richtig öffnet."""
    rows = []

    def put(r: Row, level: int, ref: str):
        if r.name.startswith("… und "):
            return
        rows.append([eid, level, r.group, r.kind, r.name, "ja" if r.negated else "", r.where, ref, r.rel, r.line or "",
                     "Vanilla" if r.vanilla else "Mod" if r.rel else "", r.code, r.note])
    inside = ix.inside(eid)
    global MAX_PARTNERS
    keep, MAX_PARTNERS = MAX_PARTNERS, 100000
    try:
        for r in ix.analyse(eid):
            put(r, 1, "")
            if r.key and r.key[0] in ("set", "read", "event", "body"):
                for c in ix.expand(r, inside):
                    put(c, 2, f"{r.kind} {r.name}")
    finally:
        MAX_PARTNERS = keep
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(CSV_HEAD)
        w.writerows(rows)
    return len(rows)


def summary(ix: Index, eid: str, limit: int = 3000) -> str:
    """Kurzfassung für die KI: je Abhängigkeit eine Zeile mit höchstens zwei Gegenstellen."""
    inside = ix.inside(eid)
    out = [f"\n## ABHÄNGIGKEITEN von {eid} (vom Programm gesucht, kein KI-Ergebnis)"]
    used = len(out[0])
    for r in ix.analyse(eid):
        if r.kind in ("DLC", "Trigger", "Effekt") or (r.group == GROUPS[2] and r.kind.startswith("Ziel")):
            continue
        line = f"- {r.group}: {'NICHT ' if r.negated else ''}{r.kind} {r.name} ({r.rel}:{r.line}" \
               f"{', ' + r.where if r.where else ''})"
        if r.key and r.key[0] in ("set", "read"):
            p = ix.expand(r, inside)
            line += " -> " + "; ".join(f"{x.owner} ({x.rel}:{x.line})" if x.rel else x.name for x in p[:2]) \
                    + (f" und {len(p) - 2} weitere" if len(p) > 2 else "")
        if used + len(line) > limit:
            out.append("- … (gekürzt)")
            break
        used += len(line)
        out.append(line)
    out.append("„keine Stelle gefunden“ ist ein Hinweis, kein Beweis für einen Fehler.")
    return "\n".join(out) if len(out) > 2 else ""

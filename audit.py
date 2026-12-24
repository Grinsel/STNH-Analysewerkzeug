"""
Events, Flags und Ziele der ganzen Mod prüfen (ohne KI, nur lesen).

  Event fehlt         ein Effekt oder eine On-Action startet ein Event, das es weder in der Mod noch in Vanilla gibt
  Event doppelt       dieselbe Event-ID steht mehrfach in der Mod
  Nie ausgelöst       is_triggered_only = yes, aber keine Stelle in Mod oder Vanilla nennt das Event
  Flag nie gesetzt    ein Flag wird abgefragt, aber nirgends gesetzt
  Ziel nie gespeichert   event_target:x wird benutzt, aber nirgends gespeichert
  Bild fehlt          kommt aus pictures.py

„sicher“ heißt: steht so in den Dateien. „bitte prüfen“ heißt: Es gibt Wege, die das Werkzeug nicht sieht, z. B. Namen, die
erst im Spiel zusammengesetzt werden, oder Dinge, die das Spiel selbst setzt. Lässt sich so ein Weg erkennen, erscheint kein Befund.
Reste aus Vanilla (Issue.leftover) sind extra gekennzeichnet: Die Mod ersetzt viele Vanilla-Dateien und schaltet dabei Teile ab.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import chain
import deps

MISSING, DOUBLE, UNUSED, FLAG, TARGET, PICTURE = KINDS = ("Event fehlt", "Event doppelt", "Nie ausgelöst", "Flag nie gesetzt",
                                                         "Ziel nie gespeichert", "Bild fehlt")
SURE, CHECK = "sicher", "bitte prüfen"
ENGLISH = dict(zip(KINDS, ("Event does not exist", "Event ID defined twice", "Event is never fired", "Flag is never set",
                           "Event target is never saved", "Image or icon is missing")))

# „irgendein_event = { id = x.1“ bzw. „irgendein_event = x.1“; Zahl davor in On-Actions: „10 = x.1“
FIRE = re.compile(r"\b([a-z_]*event)\s*=\s*(?:\{\s*id\s*=\s*)?\"?([A-Za-z]\w*\.\d+)\b(?![\w.$|])")
FIRE_OPEN = re.compile(r"\b[a-z_]*event\s*=\s*\{\s*$")
ID_LINE = re.compile(r"^\s*id\s*=\s*\"?([A-Za-z]\w*\.\d+)\b(?![\w.$|])")
LISTED = re.compile(r"^\s*(?:\d+\s*=\s*)?\"?([A-Za-z]\w*\.\d+)\"?\s*$")
PARAM = re.compile(r"[\w.:@$|]*\$[\w.:@$|]*")            # zusammengesetzter Name wie STH_x.$NR$ oder flag_$ART$
WORD = re.compile(r"[A-Za-z_]\w*")
NAME = re.compile(r"[A-Za-z_]\w*(?:\.\d+)?")
SPOKEN = re.compile(r"\b(?:has|remove|set|set_timed|change)_[a-z_]*flag\b|event_target:")   # Zeilen, die ix.refs schon kennt
# Flags, die das Spiel kennt. Andere set_…_flag sind Hilfseffekte der Mod: Was sie setzen, ist nicht zu erkennen
SCOPES = set("""country planet carrier star fleet ship leader pop pop_group species global situation army ambient_object megastructure
starbase deposit astral_rift federation first_contact spy_network espionage_operation espionage_asset war storm cosmic_storm
archaeology pop_faction sector relation policy debris design agreement colony""".split())


@dataclass
class Issue:
    kind: str
    level: str
    name: str
    file: str
    line: int
    note: str
    places: int = 1             # so viele Stellen sind betroffen
    leftover: bool = False      # der Name kommt aus Vanilla


def _code(line: str) -> str:
    return line.split("#", 1)[0]


def _script(ix: deps.Index):
    """Alle Skriptdateien, in denen Effekte und Bedingungen stehen können."""
    for rel, lines in ix.lines.items():
        if rel.endswith(".txt") and not rel.startswith(("common/name_lists/", "common/random_names/")):
            yield rel, lines, rel in ix.vanilla


def _patterns(ix: deps.Index) -> list[re.Pattern]:
    """Zusammengesetzte Namen mit festem Teil als Muster: flag_$ART$ -> flag_\\w+. Reine Parameter ($FLAG$) sagen nichts aus."""
    seen = set()
    for _, lines, _ in _script(ix):
        for line in lines:
            if "$" in line:
                for tok in PARAM.findall(_code(line)):
                    seen.add(tok.split(":")[-1].split("@")[0])
    out = []
    for tok in seen:
        fixed = re.sub(r"\$[^$]*\$", "\0", tok)
        if "$" not in fixed and len(re.sub(r"[\0_.]", "", fixed)) >= 3:
            out.append(re.compile("".join(r"[\w.]+" if p == "\0" else re.escape(p) for p in re.split("(\0)", fixed)), re.I))
    return out


def _event_lines(ix: deps.Index) -> dict[str, list[tuple[str, int, bool]]]:
    """Alle Definitionen je Event-ID: (Datei, Zeile, Vanilla)."""
    out: dict[str, list[tuple[str, int, bool]]] = {}
    for rel, lines, vanilla in _script(ix):
        if not rel.startswith("events/"):
            continue
        depth = 0
        for no, line in enumerate(lines, 1):
            code = _code(line)
            if depth == 1 and (m := chain.EVENT_LINE.match(code)):
                out.setdefault(m.group(1).lower(), []).append((rel, no, vanilla))
            depth = max(0, depth + code.count("{") - code.count("}"))
    return out


def _missing(ix: deps.Index, known: dict) -> list[Issue]:
    found: dict[str, list[tuple[str, int]]] = {}
    for rel, lines, vanilla in _script(ix):
        if vanilla:
            continue                                        # Vanilla ruft auch Events auf, die die Mod entfernt hat
        on_action = "/on_actions/" in rel
        open_block = False
        for no, line in enumerate(lines, 1):
            if "." not in line and "event" not in line:
                open_block = open_block and not line.strip()
                continue
            code = _code(line)
            hits = [m.group(2) for m in FIRE.finditer(code)]
            if open_block and (m := ID_LINE.match(code)):
                hits.append(m.group(1))
            if on_action and (m := LISTED.match(code)):
                hits.append(m.group(1))
            open_block = bool(FIRE_OPEN.search(code)) or (open_block and not code.strip())
            for e in hits:
                if e.lower() not in known:
                    found.setdefault(e, []).append((rel, no))
    return [Issue(MISSING, SURE, e, *at[0], "wird gestartet, aber das Event gibt es weder in der Mod noch in Vanilla", len(at))
            for e, at in found.items()]


def _double(known: dict) -> list[Issue]:
    out = []
    for places in known.values():
        own = [(rel, no) for rel, no, vanilla in places if not vanilla]
        if len(own) > 1:
            out.append(Issue(DOUBLE, SURE, "", *own[1], "steht schon in " + ", ".join(f"{r}:{n}" for r, n in own if (r, n) != own[1]), len(own)))
    return out


def _unused(ix: deps.Index, composed: list[re.Pattern]) -> list[Issue]:
    out: dict[str, Issue] = {}
    blocks: dict[str, tuple[str, int, int]] = {}
    for eid, (rel, no) in ix.event_defs.items():
        if rel in ix.vanilla or "test" in rel.lower():      # Test-Events startet man mit der Konsole
            continue
        a, b = ix.block(rel, ix.owner(rel, no)[1])
        itself = bool(ix.calls.get(eid))
        if any(not (r.rel == rel and a <= r.line <= b) for r in ix.calls.get(eid, ())):
            continue
        body = "\n".join(_code(l) for l in ix.lines[rel][a - 1:b])
        if not re.search(r"\bis_triggered_only\s*=\s*yes", body) or re.search(r"\balways\s*=\s*no\b", body):
            continue                                        # startet von selbst, oder ist absichtlich abgeschaltet
        if any(p.fullmatch(eid) for p in composed):
            continue
        out[eid.lower()] = Issue(UNUSED, CHECK, eid, rel, no, "startet nur sich selbst" if itself and FIRE.search(body) and any(
            m.group(2).lower() == eid.lower() for m in FIRE.finditer(body)) else "hat is_triggered_only = yes, aber keine Stelle startet es")
        blocks[eid.lower()] = (rel, a, b)
    for rel, lines, _ in _script(ix):                       # Gegenprobe ohne Rücksicht auf Groß- und Kleinschreibung
        if not out.keys() & {e.lower() for e in deps._EVENT.findall("\n".join(lines))}:
            continue
        for no, line in enumerate(lines, 1):
            if "." not in line:
                continue
            code, _, comment = line.partition("#")
            for part in (code, comment):
                for e in deps._EVENT.findall(part) if "." in part else ():
                    own = blocks.get(e.lower())
                    if not own or (own[0] == rel and own[1] <= no <= own[2]):
                        continue
                    if part is code:
                        out.pop(e.lower(), None)
                    elif e.lower() in out and "Kommentar" not in out[e.lower()].note:
                        out[e.lower()].note = f"wird nur noch in einem Kommentar genannt ({rel}:{no})"
    return list(out.values())


def _unset(ix: deps.Index, composed: list[re.Pattern], progress=None) -> list[Issue]:
    """Abgefragt, aber nie gesetzt. Bleibt nur stehen, wenn der Name auch sonst nirgends im Skript vorkommt."""
    reads: dict[tuple[str, str], list[deps.Ref]] = {}
    writes: dict[str, set[str]] = {}                        # Name -> Bereiche, in denen er gesetzt wird
    for (kind, name), refs in ix.refs.items():
        if not kind.startswith(("Flag (", "Ziel (")) or kind == "Flag (policy)":
            continue
        low = name.lower()
        if any(not r.reads and r.verb != "remove" for r in refs):
            writes.setdefault(low, set()).add(kind)
        if any(r.reads for r in refs):
            reads.setdefault((kind, low), []).extend(r for r in refs if r.reads)
    cand = {}
    for (kind, low), refs in reads.items():
        done = writes.get(low, set())
        if kind in done or (kind.startswith("Flag") and any(k[6:-1] not in SCOPES for k in done if k.startswith("Flag"))):
            continue                                        # „Flag (*)“ (flags = { … }) und Hilfseffekte zählen für jeden Bereich
        if any(r.vanilla for r in refs):
            continue                                        # fragt Vanilla auch ab: setzt vermutlich das Spiel selbst
        cut = [r for r in refs if re.search(re.escape(r.name) + r"[$|]", ix.lines[r.rel][r.line - 1])]
        refs = [r for r in refs if r not in cut]            # Anfang eines zusammengesetzten Namens
        if refs and not any(p.fullmatch(low) for p in composed):
            cand[kind, low] = refs
    if progress:
        progress("Prüfe, wo die Namen sonst noch vorkommen …")
    names = {low for _, low in cand}
    skip = {(r.rel, r.line) for refs in cand.values() for r in refs}
    elsewhere: set[str] = set()
    for rel, lines, _ in _script(ix):
        text = "\n".join(lines)
        if not names.intersection(w.lower() for w in set(WORD.findall(text))):
            continue
        for no, line in enumerate(lines, 1):
            if (rel, no) not in skip:
                code = _code(line)
                if not SPOKEN.search(code):
                    elsewhere |= names.intersection(w.lower() for w in WORD.findall(code))
    out = []
    for (kind, low), refs in cand.items():
        other = [k for k in writes.get(low, ()) if k.startswith("Flag")]
        if low in elsewhere:
            continue                                        # z. B. als Parameter übergeben: FLAG = name
        r = refs[0]
        if kind.startswith("Ziel"):
            out.append(Issue(TARGET, CHECK, r.name, r.rel, r.line, "wird benutzt, aber nirgends gespeichert (save_event_target_as)", len(refs)))
        else:
            scope = kind[6:-1]
            note = f"wird als {scope}_flag abgefragt, aber nirgends gesetzt"
            if other:
                note = f"wird als {scope}_flag abgefragt, aber nur als " + ", ".join(sorted(k[6:-1] + "_flag" for k in other)) + " gesetzt"
            out.append(Issue(FLAG, CHECK, r.name, r.rel, r.line, note, len(refs)))
    return out


def _mark_leftovers(ix: deps.Index, issues: list[Issue], game_root) -> None:
    """Kommt der Name in den Vanilla-Skripten vor – auch in denen, die die Mod ersetzt?"""
    names = {i.name.lower() for i in issues}
    found: set[str] = set()
    for rel, lines, vanilla in _script(ix):
        if vanilla:
            text = "\n".join(lines)
        else:
            try:
                text = (Path(game_root) / rel).read_text(encoding="utf-8-sig", errors="replace") if game_root else ""
            except OSError:
                continue
        found |= names.intersection(w.lower() for w in set(NAME.findall(text)))
    for i in issues:
        i.leftover = i.name.lower() in found


def audit(ix: deps.Index, game_root=None, progress=None) -> list[Issue]:
    say = progress or (lambda m: None)
    say("Prüfe Events …")
    known, composed = _event_lines(ix), _patterns(ix)
    out = _missing(ix, known)
    if not ix.vanilla:                                      # ohne Spielordner kann ein „fehlendes“ Event aus Vanilla kommen
        for i in out:
            i.level = CHECK
    spelled = {e.lower(): e for e in ix.event_defs}
    double = _double(known)
    for i in double:
        i.name = next((m.group(1) for m in [chain.EVENT_LINE.match(_code(ix.lines[i.file][i.line - 1]))] if m), "")
        i.name = i.name or spelled.get(i.name.lower(), "")
    out += double + _unused(ix, composed)
    say("Prüfe Flags und Ziele …")
    out += _unset(ix, composed, progress)
    _mark_leftovers(ix, out, game_root)
    return sorted(out, key=lambda i: (KINDS.index(i.kind), i.file, i.line))

"""
Vorprüfung ohne KI: Was sich sicher nachschlagen lässt, steht schon vor der Analyse in den Fundstellen. Es zählt nicht als Aufruf der KI.

  commands     [Get…] in den Texten des Falls: Gibt es den Befehl noch, oder hat die Mod seine Datei ersetzt?
  conditions   eigene Trigger in potential, allow …: was wirklich dahintersteht, über mehrere Stufen

Jeder Teil darf nur begrenzt Platz brauchen. Bei vielen Treffern stehen die Anzahl und einige Beispiele da.
"""
from __future__ import annotations

import re
from pathlib import Path

import scanner

HEAD = "## VORPRÜFUNG (ohne KI nachgeschlagen, verlässlich)"
NOTHING = "Nichts Auffälliges gefunden."
KEY = re.compile(r"[A-Za-z][\w.\-]*_[\w.\-]*\w")
COMMAND = re.compile(r"\[([^\[\]]+)\]")
NAMED = re.compile(r"\bname\s*=\s*\"?(\w+)")
GATES = {"potential", "possible", "allow", "destroy_trigger", "leader_potential_add", "playable", "show_tech_unlock_if", "is_valid"}
ASKED = re.compile(r"([A-Za-z_]\w*)\s*=\s*(?:yes|no)\b")
DEEP = 5                                         # so vielen eigenen Triggern wird nachgegangen
ROOM = 9000                                      # Zeichen für den ganzen Abschnitt


def _code(line: str) -> str:
    return line.split("#", 1)[0]


def text_keys(index, said: str, keys: list[str], limit: int = 12) -> list[str]:
    """Textschlüssel des Falls: genannte und die der gefundenen Texte."""
    low: dict[str, str] = {}
    for lang in ("german", "english"):
        low |= index.lower.get(lang, {})
    named = [low[k.lower()] for k in KEY.findall(said) if k.lower() in low]
    named += [low[f"{k.lower()}{tail}"] for k in KEY.findall(said) for tail in ("_desc", "_tooltip") if f"{k.lower()}{tail}" in low]
    return list(dict.fromkeys(named + [low.get(k.lower(), k) for k in keys]))[:limit]


# --------------------------------------------------------------------------
# a) Textbefehle
# --------------------------------------------------------------------------

def _loc_names(folder: Path) -> dict[str, dict[str, tuple[str, int]]]:
    """Datei -> {Befehl klein: (Schreibweise, Zeile)}"""
    out = {}
    for p in sorted(folder.glob("*.txt")):
        try:
            lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        except OSError:
            continue
        out[p.name] = {m.group(1).lower(): (m.group(1), no) for no, line in enumerate(lines, 1) if (m := NAMED.search(_code(line)))}
    return out


class Commands:
    """Alle Textbefehle aus common/scripted_loc. Gleichnamige Dateien der Mod ersetzen die des Grundspiels."""

    def __init__(self, mod: Path, game: Path | None):
        sub = Path("common") / "scripted_loc"
        self.known: dict[str, str] = {}
        self.lost: dict[str, tuple[str, int]] = {}           # gab es nur in einer Datei, die die Mod ersetzt
        self.engine: set[str] = set()                        # benutzt das Grundspiel, ohne sie zu definieren: Das Spiel kennt sie selbst
        self.sure = bool(game and (Path(game) / sub).is_dir())
        own, old = _loc_names(Path(mod) / sub), _loc_names(Path(game) / sub) if game else {}
        for file, names in own.items():
            self.known |= {n: file for n in names}
        for file, names in old.items():
            if file not in own:
                self.known |= {n: file for n in names}
        for file, names in old.items():
            for n, (_, no) in names.items() if file in own else ():
                if n not in self.known:
                    self.lost.setdefault(n, (f"common/scripted_loc/{file}", no))
        defined = {n for names in old.values() for n in names}
        for p in (Path(game) / "localisation" / "english").rglob("*.yml") if game else ():
            try:
                text = p.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            self.engine |= {c.lower() for c in _commands(text)} - defined

    def missing(self, name: str) -> str:
        """Warum die Stelle leer bleibt, oder leer."""
        low = name.lower()
        if not self.sure or low in self.known:
            return ""
        if low in self.lost:
            file, no = self.lost[low]
            return f"Definiert ist der Befehl nur im Grundspiel ({file}:{no}). Diese Datei ersetzt die Mod durch eine gleichnamige, in der er fehlt. Im Spiel bleibt die Stelle leer"
        return "" if low in self.engine else "Der Befehl ist weder in der Mod noch im Grundspiel definiert (common/scripted_loc), und kein englischer Text des Grundspiels benutzt ihn. Tippfehler? Im Spiel bleibt die Stelle vermutlich leer"


def _commands(text: str) -> list[str]:
    """Namen der Befehle: „[Root.GetX|U]“ -> GetX. Begriffe und Bedingungen in Klammern zählen nicht."""
    out = [m.group(1).split("|")[0].strip().split(".")[-1] for m in COMMAND.finditer(text)]
    return [c for c in dict.fromkeys(out) if re.fullmatch(r"Get\w+", c)]


def unfold(index, lang: str, key: str, limit: int = 40) -> list[tuple[str, list[str]]]:
    """Dieser Text und alle, die er über $SCHLÜSSEL$ einbindet: (Text, Weg dorthin)."""
    store, low = index.entries.get(lang, {}), index.lower.get(lang, {})
    out, todo, seen = [], [(key, [key])], set()
    while todo and len(out) < limit:
        k, way = todo.pop(0)
        real = k if k in store else low.get(k.lower())
        if not real or real in seen:
            continue
        seen.add(real)
        text = store[real].text
        out.append((text, way))
        todo += [(n, way + [n]) for n in scanner.VAR_REF.findall(text)]
    return out


def commands(index, known: Commands, keys: list[str]) -> list[str]:
    """Gesicherte Befunde zu Textbefehlen, die es nicht (mehr) gibt."""
    found: dict[str, tuple[str, list[str], list[str]]] = {}
    for lang, short in (("english", "EN"), ("german", "DE")):
        for key in keys:
            for text, way in unfold(index, lang, key):
                for c in _commands(text):
                    if why := known.missing(c):
                        _, ways, langs = found.setdefault(c, (why, [], []))
                        path = " → ".join(way)
                        ways.append(path) if path not in ways else None
                        langs.append(short) if short not in langs else None
    return [f"Textbefehl [{c}] in {', '.join(ways[:3])}" + (f" und {len(ways) - 3} weiteren" if len(ways) > 3 else "") + f" ({'/'.join(langs)}): {why}."
            for c, (why, ways, langs) in found.items()][:8]


# --------------------------------------------------------------------------
# e) Bedingungen
# --------------------------------------------------------------------------

def _end(lines: list[str], start: int) -> int:
    """Letzte Zeile (1-basiert) des Blocks, der in Zeile start beginnt."""
    depth, opened = 0, False
    for no in range(start, len(lines) + 1):
        code = _code(lines[no - 1])
        depth += code.count("{") - code.count("}")
        opened = opened or "{" in code
        if opened and depth <= 0:
            return no
    return len(lines)


def _flat(lines: list[str], a: int, b: int, limit: int = 500) -> str:
    text = " ".join(" ".join(_code(x).split()) for x in lines[a - 1:b] if _code(x).strip())
    return text if len(text) <= limit else text[:limit].rstrip() + " …"


def _gates(lines: list[str], a: int, b: int) -> list[tuple[str, int, int]]:
    """Blöcke mit Bedingungen im Objekt: (Name, erste, letzte Zeile)."""
    out, no = [], a + 1
    while no <= b:
        m = re.match(r"\s*(\w+)\s*=\s*\{", _code(lines[no - 1]))
        if m and m.group(1) in GATES:
            end = min(b, _end(lines, no))
            out.append((m.group(1), no, end))
            no = end
        no += 1
    return out


def conditions(s, keys: list[str], room: int = 4500) -> str:
    """s: bugsearch.ModSearch. Für jedes Objekt des Falls die eigenen Trigger in seinen Bedingungen und deren Inhalt."""
    trigger = lambda name: s.defs.get(name, ("",))[0].startswith("common/scripted_triggers/")
    out, told = [], set()
    for key in keys:
        at = s.defs.get(key) or getattr(s, "keyed", {}).get(key)
        if not at or at[0].startswith("common/scripted_triggers/"):
            continue
        rel, no = at
        lines = s.lines[rel]
        first: dict[str, list[str]] = {}
        for gate, a, b in _gates(lines, no, _end(lines, no)):
            for x in range(a, b + 1):
                for name in ASKED.findall(_code(lines[x - 1])):
                    if trigger(name) and f"{gate} (Zeile {x})" not in first.setdefault(name, []):
                        first[name].append(f"{gate} (Zeile {x})")
        for name, places in first.items():
            if len(places) and name not in told:
                block = [f"- {key} ({rel}) fragt in {', '.join(places[:3])} nach {name}. Dahinter steht:"]
                todo = [(name, 1)]
                while todo:
                    n, level = todo.pop(0)
                    if n in told:
                        continue
                    told.add(n)
                    file, line = s.defs[n]
                    body = s.lines[file]
                    end = _end(body, line)
                    block.append(f"{'  ' * level}{n} ({file}:{line}): {_flat(body, line, end)}")
                    if level < DEEP:
                        inner = [m for x in range(line, end + 1) for m in ASKED.findall(_code(body[x - 1])) if m != n and trigger(m)]
                        todo[:0] = [(m, level + 1) for m in dict.fromkeys(inner)][:6]
                text = "\n".join(block)
                if sum(map(len, out)) + len(text) > room:
                    text = f"- {key}: {name} ({s.defs[name][0]}:{s.defs[name][1]}) ist ein eigener Trigger, aus Platzgründen nicht ausgeschrieben."
                out.append(text)
    return "\n".join(out[:12])


# --------------------------------------------------------------------------
# Alles zusammen
# --------------------------------------------------------------------------

def run(s, index, objects: list[str], own: list[str], loose: list[str], said: str, text_issue: bool, game: Path | None, say=lambda m: None) -> tuple[list[str], str]:
    """(gesicherte Befunde, Abschnitt für die Fundstellen). objects: Objekte des Falls, own: Schlüssel ihrer Texte und Events,
    loose: Texte, die nur ähnlich klingen, said: Beschreibung und Auftrag."""
    say("Vorprüfung ohne KI: Textbefehle und Bedingungen …")
    if getattr(s, "_commands", None) is None:
        s._commands = Commands(s.mod_root, game)
    named = text_keys(index, said, own + [k + tail for k in objects for tail in ("", "_desc")])
    facts = commands(index, s._commands, named)
    aside = [x for x in commands(index, s._commands, [k for k in loose if k not in named][:12]) if x not in facts]
    if not text_issue:                                       # sonst hielte die KI das für die Ursache eines ganz anderen Fehlers
        facts, aside = [], facts + aside
    parts = []
    if text := conditions(s, objects):
        parts.append("### Eigene Trigger in den Bedingungen\n" + text)
    if aside:
        parts.append("### Nebenbei: leere Textbefehle, die mit dem gemeldeten Fehler nichts zu tun haben müssen\n" + "\n".join(f"- {x}" for x in aside[:5]))
    return facts, _fit(parts, "Siehe GESICHERTER BEFUND." if facts else NOTHING)


def _fit(parts: list[str], nothing: str = NOTHING) -> str:
    """Das Wichtigste steht vorn, gekürzt wird hinten."""
    out, room = [HEAD], ROOM
    for p in parts:
        if len(p) > room:
            p = p[:max(0, room)].rsplit("\n", 1)[0] + "\n(aus Platzgründen gekürzt)" if room > 300 else ""
        if p:
            out.append(p)
            room -= len(p)
    return "\n\n".join(out if len(out) > 1 else [HEAD, nothing])

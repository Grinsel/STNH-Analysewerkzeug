"""
Vorprüfung ohne KI: Was sich sicher nachschlagen lässt, steht schon vor der Analyse in den Fundstellen. Es zählt nicht als Aufruf der KI.

  asked        welche Objekte gemeint sind: Namen aus dem Spiel im Titel und in Anführungszeichen, Varianten (tradition_swap)
  commands     [Get…] in den Texten des Falls: Gibt es den Befehl noch, oder hat die Mod seine Datei ersetzt?
  definitions  der verlorene Befehl, wie er im Grundspiel steht, und ob es seine Texte in der Mod noch gibt
  hidden       Modifikatoren, die der Spieler nicht sieht, weil ein leerer custom_tooltip ihre Liste ersetzt
  conditions   eigene Trigger in potential, allow …: was wirklich dahintersteht, über mehrere Stufen
  languages    die Texte des Falls in allen Sprachen, wo noch der englische steht, und schon übersetzte Muster
  repeated     derselbe Satz in anderen Texten, dazu die Skripte, die sie benutzen
  effects      wo Forschungen, Traditionen und Staatselemente abgefragt werden und was sie dort bewirken

Jeder Teil darf nur begrenzt Platz brauchen. Bei vielen Treffern stehen die Anzahl und einige Beispiele da.
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from pathlib import Path

import chain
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
    named += [low[f"{k.lower()}{tail}"] for k in KEY.findall(said) for tail in ("_desc", "_delayed", "_tooltip") if f"{k.lower()}{tail}" in low]
    return list(dict.fromkeys(named + [low[k.lower()] for k in keys if k.lower() in low]))[:limit]


# --------------------------------------------------------------------------
# Welche Objekte gemeint sind
# --------------------------------------------------------------------------

QUOTED = re.compile(r"„([^“”\"\n]+)[“”\"]|“([^”\n]+)”|\"([^\"\n]+)\"|»([^«\n]+)«")
SPLIT = re.compile(r"\s[-–—]\s|[,;:()/]|[.!?](?:\s|$)")
NO_OBJECT = ("common/scripted_", "common/inline_scripts/", "common/on_actions/", "common/defines/", "common/game_rules/", "common/game_concepts/")
SWAPS = ("common/traditions/", "common/ascension_perks/")
FEW = 3                                          # so viele Objekte gleichen Namens werden alle untersucht, sonst nur genannt


@dataclass
class Asked:
    objects: list[str] = field(default_factory=list)      # Objekte, die neben den genannten Schlüsseln untersucht werden
    keys: list[str] = field(default_factory=list)         # Schlüssel, deren Texte gemeint sind
    above: list[str] = field(default_factory=list)        # nur dabei, weil ihre Variante genannt ist
    swaps: list[str] = field(default_factory=list)        # genannte Varianten
    notes: list[str] = field(default_factory=list)        # „Name“ -> Schlüssel, für die Fundstellen


def _plain(text: str) -> str:
    return " ".join(re.sub(r"§.|£[^£ ]*£?|\\n", " ", text).split()).strip(" .").casefold()


def swaps(s) -> dict[str, list[tuple[str, int, int, str]]]:
    """Variante -> [(Datei, erste, letzte Zeile, Objekt darüber)]"""
    if getattr(s, "_swaps", None) is None:
        s._swaps = {}
        for rel, lines in s.lines.items():
            for no, line in enumerate(lines, 1) if rel.startswith(SWAPS) else ():
                if re.match(r"\s*tradition_swap\s*=", _code(line)):
                    end = _end(lines, no)
                    if name := next((v for k, v, _, _ in children(lines, no, end) if k == "name" and v), ""):
                        s._swaps.setdefault(name, []).append((rel, no, end, _owner(s, rel, no)))
    return s._swaps


def _place(s, key: str) -> tuple[str, int] | None:
    return s.defs.get(key) or getattr(s, "keyed", {}).get(key)


def _names(s, index) -> dict[str, list[str]]:
    """Name im Spiel -> Schlüssel der Objekte, die so heißen."""
    if getattr(s, "_named", None) is None:
        s._named = {}
        keys = [k for store in (s.defs, getattr(s, "keyed", {})) for k, (rel, _) in store.items() if rel.startswith("common/") and not rel.startswith(NO_OBJECT)]
        for lang in ("german", "english"):
            store = index.entries.get(lang, {})
            for k in dict.fromkeys([*keys, *swaps(s)]):
                if k not in store:
                    continue
                text = store[k].text
                if (m := re.fullmatch(r"\$([^$|]+)\$", text.strip())) and m.group(1) in store:
                    text = store[m.group(1)].text
                if len(text) <= 80 and len(name := _plain(text)) >= 4 and k not in s._named.setdefault(name, []):
                    s._named[name].append(k)
    return s._named


def _phrases(line: str) -> list[tuple[str, int, int]]:
    """Alle Wortfolgen einer Zeile, die längsten zuerst. Ein einzelnes Wort zählt nur, wenn es für sich steht oder einen Bindestrich hat."""
    out, start = [], 0
    for m in [*SPLIT.finditer(line), None]:
        a, b = start, m.start() if m else len(line)
        start = m.end() if m else b
        words = [(a + w.start(), a + w.end()) for w in re.finditer(r"\S+", line[a:b])]
        for i in range(len(words)):
            for j in range(i, min(len(words), i + 8)):
                text = line[words[i][0]:words[j][1]].strip("„“”\"»«'")
                if j > i or len(words) == 1 or "-" in text:
                    out.append((text, words[i][0], words[j][1]))
    return sorted(out, key=lambda x: x[1] - x[2])


def quoted(s, index, text: str, limit: int = 3) -> list[str]:
    """Schlüssel der Texte, in denen ein zitierter Satz wörtlich vorkommt. Kurze Zitate stünden in zu vielen."""
    wanted = [q for m in QUOTED.finditer(text) if len(q := _plain(next(x for x in m.groups() if x))) >= 20 and len(q.split()) >= 4][:4]
    out: list[str] = []
    for lang in ("german", "english") if wanted else ():
        hits: dict[str, list[str]] = {q: [] for q in wanted}
        rare = {q: max(q.split(), key=len) for q in wanted}  # erst das längste Wort suchen, das geht schnell
        for k, e in index.entries.get(lang, {}).items():
            text = e.text.casefold()
            for q in wanted:
                if rare[q] in text and q in _plain(e.text):
                    hits[q].append(k)
        out += [k for keys in hits.values() if len(keys) <= 12 for k in keys[:limit] if k not in out]
    return out[:limit * 2]


def asked(s, index, said: str, title: str = "") -> Asked:
    """said: Beschreibung, Suchbegriffe und Auftrag. title: der eingetragene Titel des Falls."""
    got, names, varied = Asked(), _names(s, index), swaps(s)
    low = {k.lower(): k for k in varied}

    def add(key: str):
        if key not in got.keys:
            got.keys.append(key)
        if key in varied:
            got.swaps += [key] if key not in got.swaps else []
            for *_, parent in varied[key][:2]:
                if parent and parent not in got.objects:
                    got.objects.append(parent)
                    got.above.append(parent)
        if _place(s, key):
            got.objects += [key] if key not in got.objects else []
            got.above = [k for k in got.above if k != key]

    for tok in dict.fromkeys(KEY.findall(said)):             # genannte Varianten: Sie sind kein eigenes Objekt
        if tok.lower() in low:
            add(low[tok.lower()])
    first = next((x for x in said.splitlines() if x.strip()), "")
    lines = [title, first, *re.findall(r"^TITEL:\s*(.+)$", said, re.M)]
    found: list[str] = []
    for line in dict.fromkeys(x.strip() for x in lines if x.strip()):
        taken: list[tuple[int, int]] = []
        for text, a, b in _phrases(line[:200]):
            if _plain(text) in names and not any(a < y and b > x for x, y in taken):
                taken.append((a, b))
                found.append(text)
    found += [q for m in QUOTED.finditer(f"{title}\n{said}") if _plain(q := next(x for x in m.groups() if x)) in names]
    told = set()
    for text in found:
        if _plain(text) in told or len(told) >= 4:
            continue
        told.add(_plain(text))
        keys = names[_plain(text)]
        where = lambda k: f"{k} ({':'.join(map(str, _place(s, k) or varied[k][0][:2]))})"
        if len(keys) == 1:
            got.notes.append(f"- „{text}“ ist {where(keys[0])}.")
        else:
            got.notes.append(f"- „{text}“ heißen {len(keys)} Objekte: " + ", ".join(map(where, keys[:6])) + (f" und {len(keys) - 6} weitere" if len(keys) > 6 else "")
                             + ". Welches gemeint ist, sagt der Fall nicht.")
        for k in keys if len(keys) <= FEW else ():
            add(k)
    got.keys += [k for k in quoted(s, index, f"{title}\n{said}") if k not in got.keys]
    return got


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


def definitions(index, known: Commands, mod: Path, game: Path, names: list[str], limit: int = 3) -> str:
    """Verlorene Befehle, wie das Grundspiel sie definiert. Sonst erfindet die KI den Inhalt."""
    out = []
    for name in names:
        if name.lower() not in known.lost or len(out) >= limit:
            continue
        file, no = known.lost[name.lower()]
        try:
            lines = (Path(game) / file).read_text(encoding="utf-8-sig", errors="replace").splitlines()
        except OSError:
            continue
        a = next((i for i in range(no, max(0, no - 6), -1) if "defined_text" in _code(lines[i - 1])), no)
        b = _end(lines, a)
        shown = [f"{i:>6}  {lines[i - 1]}" for i in range(a, min(b, a + 39) + 1)] + (["  … (gekürzt)"] if b > a + 39 else [])
        texts = []
        for key in dict.fromkeys(k for x in range(a, b + 1) for k in re.findall(r"\b(?:localization_key|default)\s*=\s*\"?([\w.\-]+)", _code(lines[x - 1]))):
            have = {lang: index.entries.get(lang, {}).get(key) for lang in ("english", "german")}
            own = [{"english": "EN", "german": "DE"}[x] for x, e in have.items() if e and e.source == "mod"]
            old = next((e for e in have.values() if e), None)
            texts.append(f"{key}: " + (f"in der Mod vorhanden ({'/'.join(own)})" if own else "FEHLT in der Mod und im Grundspiel" if not old else
                                       "FEHLT in der Mod. Das Grundspiel hat ihn in einer Datei, die die Mod ersetzt" if (Path(mod) / old.file).is_file() else "nur im Grundspiel, gilt aber weiter"))
        out.append(f"{name} ({file}:{a}):\n```\n" + "\n".join(shown) + "\n```\nTexte, auf die er verweist:\n" + "\n".join(f"- {t}" for t in texts[:12]))
    return "\n\n".join(out)


# --------------------------------------------------------------------------
# Kommentare der Entwickler
# --------------------------------------------------------------------------

COMMENTS = "### Kommentar der Entwickler direkt über dem Objekt (zeigt oft, was gemeint war, kann veraltet sein)"
SAID = re.compile(r"^- (\S+) \(([^()\n]+:\d+)\): „(.*)“$", re.M)
TRANSLATED = "  Übersetzt von der lokalen KI: "


def comments(s, objects: list[str]) -> str:
    out = []
    for key in objects:
        at = s.defs.get(key) or getattr(s, "keyed", {}).get(key)
        if at and (said := s.comment_above(*at)):
            out.append(f"- {key} ({at[0]}:{said[0][0]}): „{' '.join(t.strip('# ') for _, t in said)[:600]}“")
    return "\n".join(out)


def said(ctx: str) -> list[re.Match]:
    """Kommentare in den Fundstellen, die noch nicht übersetzt sind."""
    start = ctx.find(COMMENTS)
    if start < 0:
        return []
    end = ctx.find("\n\n", start)
    return [m for m in SAID.finditer(ctx, start, end if end > 0 else len(ctx)) if not ctx[m.end():].startswith("\n" + TRANSLATED)]


def translation_prompt(ctx: str, into: str) -> str:
    lines = "\n".join(f"{n}. {m.group(3)}" for n, m in enumerate(said(ctx), 1))
    return (f"Übersetze diese Kommentare aus dem Skript einer Stellaris-Mod {into}. Zahlen, Schlüssel und Befehle bleiben unverändert. Ergänze und erkläre nichts.\n"
            f"Antworte nur mit denselben nummerierten Zeilen.\n\n{lines}")


def translated(ctx: str, answer: str) -> str:
    """Fundstellen mit den Übersetzungen unter dem jeweiligen Original."""
    got = {int(n): t.strip().strip("„“\"") for n, t in re.findall(r"^\W*(\d+)[.):]\s*(\S.*)$", answer, re.M)}
    for n, m in reversed(list(enumerate(said(ctx), 1))):     # von hinten, sonst verschieben sich die Stellen
        if got.get(n):
            ctx = ctx[:m.end()] + "\n" + TRANSLATED + got[n] + ctx[m.end():]
    return ctx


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


def children(lines: list[str], a: int, b: int) -> list[tuple[str, str, int, list[str]]]:
    """Einträge direkt im Block der Zeilen a bis b: (Name, Wert, Zeile, Inhalt). Ein Block hat keinen Wert, ein Wert keinen Inhalt."""
    toks, nos = scanner.tokenize("\n".join(lines[a - 1:b]))
    out, depth, i = [], 0, 0
    while i < len(toks):
        if depth == 1 and i + 2 < len(toks) and toks[i + 1] == "=" and toks[i] not in "{}":
            if toks[i + 2] != "{":
                out.append((toks[i], scanner.unquote(toks[i + 2]), a + nos[i] - 1, []))
                i += 3
                continue
            j, deep = i + 3, 1
            while j < len(toks) and deep:
                deep += (toks[j] == "{") - (toks[j] == "}")
                j += 1
            out.append((toks[i], "", a + nos[i] - 1, toks[i + 3:j - 1]))
            i = j
            continue
        depth += (toks[i] == "{") - (toks[i] == "}")
        i += 1
    return out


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
# Varianten und verdeckte Effekte
# --------------------------------------------------------------------------

def _below(s, key: str) -> list[tuple[str, str, int, int]]:
    """Varianten eines Objekts: (Name, Datei, erste, letzte Zeile)."""
    return [(name, rel, a, b) for name, places in swaps(s).items() for rel, a, b, parent in places if parent == key]


def _when(lines: list[str], a: int, b: int) -> str:
    inner = next((c for k, _, _, c in children(lines, a, b) if k == "trigger"), None)
    return f"gilt, wenn {' '.join(inner)[:160]}" if inner else "ohne eigene Bedingung"


def variants(s, index, got: Asked, objects: list[str]) -> str:
    """Traditionen und Aufstiegsvorteile: Was gehört zusammen, und wie heißt der Text der Beschreibung?"""
    have = lambda key: "/".join(short for lang, short in (("english", "EN"), ("german", "DE")) if key.lower() in index.lower.get(lang, {}))
    out = []

    def described(key: str, rel: str):
        tail = "_delayed" if rel.startswith("common/traditions/") else "_desc"
        langs = have(key + tail)
        out.append(f"  Ihre Beschreibung ist der Text {key}{tail} ({'vorhanden: ' + langs if langs else 'FEHLT'})."
                   + (f" Einen Text {key}_desc zeigt das Spiel nur, wo ein custom_tooltip darauf verweist." if tail == "_delayed" else ""))
    for name in got.swaps[:4]:
        for rel, a, b, parent in swaps(s)[name][:2]:
            out.append(f"- {name} ist eine Variante (tradition_swap) von {parent} ({rel}:{a}), {_when(s.lines[rel], a, b)}. Inhalt: {_flat(s.lines[rel], a, b, 600)}")
        described(name, rel)
    for key in [k for k in objects if k not in got.above][:4]:
        at = _place(s, key)
        if not at or not at[0].startswith(SWAPS):
            continue
        below = _below(s, key)
        out.append(f"- {key} ({at[0]}:{at[1]})" + (f" hat {len(below)} {'Variante' if len(below) == 1 else 'Varianten'} (tradition_swap), die sein Aussehen und seine Wirkung ersetzen können: "
                   + "; ".join(f"{n} (Zeile {a}, {_when(s.lines[rel], a, b)})" for n, rel, a, b in below[:8]) if below else " hat keine Varianten (tradition_swap)") + ".")
        described(key, at[0])
    return "\n".join(out)


def hidden(s, index, got: Asked, objects: list[str]) -> list[str]:
    """custom_tooltip ersetzt die Liste der Effekte. Ist sein Text leer, sieht der Spieler von den Modifikatoren nichts."""
    spots = [(n, *place[:3]) for n in got.swaps for place in swaps(s)[n]]
    for key in objects:
        if key not in got.above and (at := _place(s, key)) and at[0].startswith(SWAPS):
            spots += [(key, at[0], at[1], _end(s.lines[at[0]], at[1])), *_below(s, key)]
    out = []
    for name, rel, a, b in dict.fromkeys(spots):
        inside = children(s.lines[rel], a, b)
        tip = next(((v, no) for k, v, no, _ in inside if k == "custom_tooltip" and v), None)
        mods = [f"{c[i]} = {c[i + 2]}" for k, _, _, c in inside if k == "modifier" for i in range(len(c) - 2) if c[i + 1] == "=" and c[i + 2] not in "{}"]
        if not tip or not mods:
            continue
        texts = [e.text for lang in ("english", "german") if (e := index.entries.get(lang, {}).get(tip[0]))]
        if texts and all(not re.sub(r"\\[nt]|§.|\s", "", t) for t in texts):
            out.append(f"{name} ({rel}:{a}): Diese Modifikatoren zeigt das Spiel nicht an: {', '.join(mods[:6])}" + (f" und {len(mods) - 6} weitere" if len(mods) > 6 else "")
                       + f". In Zeile {tip[1]} ersetzt custom_tooltip = {tip[0]} die automatische Liste der Effekte (so beschreibt es 99_README_TRADITIONS.txt im Grundspiel), und dieser Text ist leer. "
                         "custom_tooltip_with_modifiers ergänzte die Liste, statt sie zu ersetzen. Ob es Absicht ist, ist nicht geprüft.")
    return out[:6]


# --------------------------------------------------------------------------
# c) Alle Sprachen
# --------------------------------------------------------------------------

MARKUP = re.compile(r"\$[^$]*\$|\[[^\]]*\]|§.|£[^£\s]*£?|\\n|\\t|[+\-−]?\d+(?:[.,]\d+)?\s*%?")


def pieces(text: str) -> list[str]:
    """Reiner Wortlaut zwischen Farben, Symbolen, Zahlen und Verweisen."""
    return [p for x in re.split(r"[.!?:;()\n]", MARKUP.sub("\n", text)) if (p := " ".join(x.split()).strip(" ,–-„“\"")) and re.search(r"[^\W\d_]{2}", p)]


class Languages:
    """Liest einzelne Einträge aller Sprachen. Ganze Sprachen einzulesen dauerte zu lange."""

    def __init__(self, mod: Path, game: Path | None):
        self.roots = [Path(mod)] + ([Path(game)] if game else [])
        self.names = sorted(d.name for d in (Path(mod) / "localisation").glob("*") if d.is_dir())
        self._raw: dict[Path, str] = {}

    def _read(self, p: Path) -> str:
        if p not in self._raw:
            try:
                self._raw[p] = p.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                self._raw[p] = ""
        return self._raw[p]

    def find(self, lang: str, key: str, like: str = "") -> tuple[str, str, int] | None:
        """(Text, Datei, Zeile). like: Datei mit dem englischen Eintrag, meist heißt die gesuchte genauso."""
        want = re.compile(rf"^[ \t]*{re.escape(key)}:\d*[ \t]*\"(.*)\"", re.M | re.I)
        for root in self.roots:
            folder = root / "localisation" / lang
            guess = root / like.replace("/english/", f"/{lang}/").replace("_l_english", f"_l_{lang}") if like else None
            files = ([guess] if guess and guess.is_file() else []) + (sorted(folder.rglob("*.yml")) if folder.is_dir() else [])
            for p in dict.fromkeys(files):
                text = self._read(p) if p == guess or p in self._raw else ""
                if not text:                                 # nur behalten, was gebraucht wird
                    try:
                        if key.lower().encode() not in p.read_bytes().lower():
                            continue
                    except OSError:
                        continue
                    text = self._read(p)
                if m := want.search(text):
                    return m.group(1), p.relative_to(root).as_posix(), text.count("\n", 0, m.start(1)) + 1
        return None


def _patterns(index, key: str, limit: int = 8) -> list[str]:
    """Andere Schlüssel, deren englischer Text denselben Wortlaut hat, die ähnlichsten zuerst."""
    en = index.entries.get("english", {})
    words = pieces(en[key].text) if key in en else []
    if not words:
        return []
    main = max(words, key=len)
    hits = [k for k, e in en.items() if k != key and main in e.text and len(e.text) < len(en[key].text) * 3 + 40]
    return sorted(hits, key=lambda k: -difflib.SequenceMatcher(None, k, key).ratio())[:limit] if len(hits) < 3000 else []


def languages(index, langs: Languages, keys: list[str], limit: int = 4) -> str:
    """Je Schlüssel: Wo steht noch Englisch, wo fehlt er, und wie heißt ein schon übersetztes Gegenstück?"""
    en, out = index.entries.get("english", {}), []
    for key in keys:
        if key not in en or len(out) >= limit:
            continue
        e = en[key]
        same_is_fine = scanner._is_trivial(key, e.file, e.text)
        texts, todo = [], []
        for lang in langs.names:
            if lang == "english":
                continue
            got = langs.find(lang, key, e.file)
            if got is None:
                texts.append(f"  - {lang}: FEHLT")
                todo.append(lang)
            elif got[0] == e.text and not same_is_fine:
                texts.append(f"  - {lang}: noch der englische Text ({got[1]}:{got[2]})")
                todo.append(lang)
            else:
                texts.append(f"  - {lang}: „{got[0][:110]}“ ({got[1]}:{got[2]})")
        block = [f"- {key}, englisch: „{e.text[:200]}“ ({e.file}:{e.line})", *texts]
        similar = _patterns(index, key) if todo else []
        for lang in todo:
            for k in similar:
                got = langs.find(lang, k, en[k].file)
                if got and got[0] != en[k].text:
                    block.append(f"  Muster {lang}: {k} = „{got[0][:120]}“ (englisch „{en[k].text[:80]}“)")
                    break
        out.append("\n".join(block))
    return "\n".join(out)


# --------------------------------------------------------------------------
# b) Derselbe Satz an anderen Stellen
# --------------------------------------------------------------------------

def _joined(s) -> dict[str, str]:
    if getattr(s, "_joined", None) is None:
        s._joined = {rel: "\n".join(lines) for rel, lines in s.lines.items() if rel.startswith(("common/", "events/"))}
    return s._joined


def users(s, keys: list[str]) -> dict[str, list[tuple[str, str, int]]]:
    """Schlüssel -> Objekte, die ihn im Skript nennen: (Objekt, Datei, Zeile)."""
    low = {k.lower(): k for k in keys}
    rx = re.compile(r"(?<![\w.])(" + "|".join(map(re.escape, sorted(low, key=len, reverse=True))) + r")(?![\w.])", re.I) if low else None
    out: dict[str, list[tuple[str, str, int]]] = {}
    for rel, text in _joined(s).items() if rx else ():
        if not any(k in text for k in keys):
            continue
        for no, line in enumerate(s.lines[rel], 1):
            for m in rx.finditer(_code(line)):
                name = _owner(s, rel, no)
                here = out.setdefault(low[m.group(1).lower()], [])
                if (name, rel) not in [(n, f) for n, f, _ in here]:
                    here.append((name, rel, no))
    return out


def _owner(s, rel: str, no: int) -> str:
    """Oberstes Objekt, in dem die Zeile steht."""
    depths, lines = s.depths[rel], s.lines[rel]
    for i in range(no - 1, -1, -1):
        if depths[i] == 0 and (m := re.match(r"\s*([A-Za-z_][\w.\-]*)\s*=", _code(lines[i]))):
            return m.group(1)
    return ""


def repeated(s, index, keys: list[str], limit: int = 3) -> str:
    """Sätze aus den Texten des Falls, die wortgleich in weiteren Texten stehen."""
    out, told = [], set()
    for lang in ("german", "english"):
        store = index.entries.get(lang, {})
        for key in keys:
            for piece in sorted(pieces(store[key].text), key=len, reverse=True)[:3] if key in store else ():
                if len(piece.split()) < 4 or len(piece) < 20 or piece in told or len(out) >= limit:
                    continue
                told.add(piece)
                same = [k for k, e in store.items() if piece in e.text]
                if len(same) < 2:
                    continue
                used = users(s, same[:60])
                objects = list(dict.fromkeys(name for k in same for name, _, _ in used.get(k, [])))
                block = [f"- „{piece}“ ({lang}) steht in {len(same)} Texten: " + ", ".join(same[:12]) + (f" und {len(same) - 12} weiteren" if len(same) > 12 else "")]
                if objects:
                    block.append(f"  Benutzt von {len(objects)} Objekten im Skript: " + ", ".join(objects[:12]) + (f" und {len(objects) - 12} weiteren" if len(objects) > 12 else ""))
                block.append("  Ob dort auch die Wirkung abweicht, ist nicht geprüft.")
                out.append("\n".join(block))
        if out:                                              # derselbe Satz auf Englisch brächte nichts Neues
            break
    return "\n".join(out)


# --------------------------------------------------------------------------
# d) Wo etwas wirkt
# --------------------------------------------------------------------------

ACTS = ("common/technology/", "common/traditions/", "common/governments/civics/", "common/ascension_perks/")
VALUE = re.compile(r"\b([a-z]\w*_(?:add|mult|max|min|speed|reduction))\s*=\s*(-?[\d.]+|@\w+)")


def _modifiers(lines: list[str], no: int, top: int) -> tuple[list[str], int]:
    """Modifikatoren im kleinsten Block um die Zeile, der welche enthält: (Name = Wert, Anfang des Blocks)."""
    a = no
    for _ in range(6):
        depth, a = 0, a - 1 if a < no else no                # nach oben bis zur nächsten offenen Klammer
        while a >= top:
            code = _code(lines[a - 1])
            depth += code.count("}") - code.count("{") if a != no else 0
            if a != no and depth < 0:
                break
            a -= 1
        if a <= top:
            return [], top                                   # nur noch das ganze Objekt: Das sagt nichts über diese Abfrage
        end = _end(lines, a)
        if end - a > 60:
            return [], a
        if found := [f"{n} = {v}" for x in range(a, end + 1) for n, v in VALUE.findall(_code(lines[x - 1]))]:
            return list(dict.fromkeys(found)), a
    return [], a


def effects(s, keys: list[str], limit: int = 4) -> str:
    out = []
    for key in keys:
        at = s.defs.get(key) or getattr(s, "keyed", {}).get(key)
        if not at or not at[0].startswith(ACTS) or len(out) >= limit:
            continue
        rx = re.compile(rf"\b(has_\w+)\s*=\s*\"?(?:{re.escape(key)}|\w*has_{re.escape(key)})\b")
        acts, asks = {}, []
        for rel, text in _joined(s).items():
            if key not in text or not rel.startswith("common/"):
                continue
            lines = s.lines[rel]
            for no, line in enumerate(lines, 1):
                if key in line and rx.search(_code(line)) and (name := _owner(s, rel, no)) != key:
                    inline = rel.startswith("common/inline_scripts/")      # dort steht der Modifikator selbst ganz oben
                    name = rel.removeprefix("common/").removesuffix(".txt") if inline else name
                    top = 0 if inline else next((i + 1 for i in range(no - 1, -1, -1) if s.depths[rel][i] == 0 and "{" in _code(lines[i])), 1)
                    found, _ = _modifiers(lines, no, top)
                    if found:
                        acts.setdefault("; ".join(found[:6]), []).append(f"{name} ({rel}:{no})")
                    else:
                        asks.append(f"{name} ({rel}:{no})")
        own_a = at[1]
        own = [f"{n} = {v}" for x in range(own_a, _end(s.lines[at[0]], own_a) + 1) for n, v in VALUE.findall(_code(s.lines[at[0]][x - 1]))]
        block = [f"- {key} ({at[0]}:{at[1]}), Modifikatoren direkt beim Objekt: " + (", ".join(dict.fromkeys(own[:8])) or "keine")]
        many = lambda places: ", ".join(places[:4]) + (f" und {len(places) - 4} weitere" if len(places) > 4 else "")
        for what, places in sorted(acts.items(), key=lambda x: -len(x[1]))[:8]:
            block.append(f"  Bewirkt an {len(places)} {'Stelle' if len(places) == 1 else 'Stellen'}: {what} in {many(places)}")
        if asks:
            block.append(f"  Außerdem abgefragt an {len(asks)} {'Stelle' if len(asks) == 1 else 'Stellen'}, ohne Modifikator im selben Block: {many(asks)}")
        if not acts and not asks:
            block.append("  In ganz common fragt sie sonst niemand ab, weder direkt noch über ein Flag …has_" + key + ".")
        out.append("\n".join(block))
    return "\n".join(out)


# --------------------------------------------------------------------------
# Alles zusammen
# --------------------------------------------------------------------------

def languages_of(s, game: Path | None) -> Languages:
    if getattr(s, "_languages", None) is None:
        s._languages = Languages(s.mod_root, game)
    return s._languages


def run(s, index, objects: list[str], own: list[str], got: Asked, said: str, text_issue: bool, game: Path | None, say=lambda m: None, more: bool = True) -> tuple[list[str], str]:
    """(gesicherte Befunde, Abschnitt für die Fundstellen). objects: Objekte des Falls, own: Schlüssel ihrer Texte und Events,
    got: siehe asked, said: Beschreibung und Auftrag. Texte, die nur ähnlich klingen, bleiben draußen: Sie führen in die Irre."""
    say("Vorprüfung ohne KI: Textbefehle und Bedingungen …")
    if getattr(s, "_commands", None) is None:
        s._commands = Commands(s.mod_root, game)
    meant = list(dict.fromkeys(got.keys + [k for k in objects if k not in got.above]))
    named = text_keys(index, said, [k + tail for k in meant for tail in ("", "_desc", "_delayed")] + own)
    facts, aside = commands(index, s._commands, named), []
    lost = definitions(index, s._commands, s.mod_root, game, re.findall(r"^Textbefehl \[(\w+)\]", "\n".join(facts), re.M)) if game else ""
    facts += hidden(s, index, got, objects)
    if not text_issue:                                       # sonst hielte die KI das für die Ursache eines ganz anderen Fehlers
        facts, aside = [], facts
    parts = []
    if got.notes:
        parts.append("### Namen aus dem Fall\n" + "\n".join(got.notes))
    if more and not text_issue:
        import lookup                                        # erst hier: lookup braucht savediff
        if text := lookup.table(s, objects, said):
            parts.append(text)
    if lost and text_issue:
        parts.append("### Verlorene Textbefehle, so stehen sie im Grundspiel\nDamit einer wieder geht, muss sein Block in einer Datei der Mod unter common/scripted_loc stehen.\n" + lost)
    if text := variants(s, index, got, objects):
        parts.append("### Traditionen und Aufstiegsvorteile\n" + text)
    if text := comments(s, objects):
        parts.append(COMMENTS + "\n" + text)
    if text := conditions(s, objects):
        parts.append("### Eigene Trigger in den Bedingungen\n" + text)
    if text := effects(s, objects):
        parts.append("### Wo es wirkt: Abfragen in common\n" + text)
    if text_issue:
        say("Vorprüfung ohne KI: Sprachen und gleiche Sätze …")
        import langgaps                                      # erst hier: langgaps braucht dieses Modul
        gaps = langgaps.collect(s, index, languages_of(s, game), said, got)
        if text := langgaps.overview(gaps):
            facts.append(langgaps.finding(gaps))
            parts.append(text)
        if text := languages(index, s._languages, named):
            parts.append("### Die Texte in allen Sprachen\n" + text)
        if text := repeated(s, index, named):
            parts.append("### Derselbe Satz an anderen Stellen\n" + text)
    if aside:
        parts.append("### Nebenbei: Auffälligkeiten in Texten, die mit dem gemeldeten Fehler nichts zu tun haben müssen\n" + "\n".join(f"- {x}" for x in aside[:5]))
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

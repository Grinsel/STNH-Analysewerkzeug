"""
Vorprüfung ohne KI: Was sich sicher nachschlagen lässt, steht schon vor der Analyse in den Fundstellen. Es zählt nicht als Aufruf der KI.

  commands     [Get…] in den Texten des Falls: Gibt es den Befehl noch, oder hat die Mod seine Datei ersetzt?
  conditions   eigene Trigger in potential, allow …: was wirklich dahintersteht, über mehrere Stufen
  languages    die Texte des Falls in allen Sprachen, wo noch der englische steht, und schon übersetzte Muster
  repeated     derselbe Satz in anderen Texten, dazu die Skripte, die sie benutzen
  effects      wo Forschungen, Traditionen und Staatselemente abgefragt werden und was sie dort bewirken

Jeder Teil darf nur begrenzt Platz brauchen. Bei vielen Treffern stehen die Anzahl und einige Beispiele da.
"""
from __future__ import annotations

import difflib
import re
from collections import Counter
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
    if text := comments(s, objects):
        parts.append(COMMENTS + "\n" + text)
    if text := conditions(s, objects):
        parts.append("### Eigene Trigger in den Bedingungen\n" + text)
    if text := effects(s, objects):
        parts.append("### Wo es wirkt: Abfragen in common\n" + text)
    if text_issue:
        say("Vorprüfung ohne KI: Sprachen und gleiche Sätze …")
        if getattr(s, "_languages", None) is None:
            s._languages = Languages(s.mod_root, game)
        about = named or loose[:2]
        if text := languages(index, s._languages, about):
            parts.append("### Die Texte in allen Sprachen\n" + text)
        if text := repeated(s, index, named + loose[:4]):
            parts.append("### Derselbe Satz an anderen Stellen\n" + text)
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

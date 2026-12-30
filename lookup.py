"""
Nachgeschlagen, bevor die KI fragt, und nachgeprüft, was sie behauptet. Ohne KI, nur lesend.

  player    gesicherte Befunde zum Reich des Spielers: Spezies-Klasse mit Archetyp, Ethiken, Regierung, Prinzipien
  table     „Prüfe alle …“: Stufen, Vorgehensweisen und andere gleichartige Teile eines Objekts vollständig ausgezählt, je Zeile Auswirkungen und Bedingungen
  Vanilla   Schreibt das Grundspiel es genauso? Dann ist „falsch verschachtelt“ oder „falsch geschrieben“ widerlegt
  strip     nimmt widerlegte Sätze aus der Ursache und nennt sie eigens
  lengths   wie lang die Dateien sind, aus denen die Fundstellen nur Ausschnitte zeigen

Abschaltbar unter ⚙ Einstellungen, „KI“ (look_more). Damit lässt sich in den Benchmarks messen, ob es hilft.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from pathlib import Path

import savediff
from classfit import tree

# --------------------------------------------------------------------------
# Reich des Spielers
# --------------------------------------------------------------------------


def player(st: "savediff.State", mod: Path, game: Path | None) -> list[str]:
    gov, out = st.values.get("Regierung", {}), []
    if cls := st.species_class:
        found = savediff.definitions("species_classes", [cls], mod, game).get(cls)
        kind = next((v for k, v, _ in _body(found[0]) if k == "archetype" and isinstance(v, str)), "") if found else ""
        where = f"{found[0].where}" if found else "keine Definition gefunden"
        traits = f" Eigenschaften der Spezies: {', '.join(st.species_traits)}." if st.species_traits else ""
        out.append(f"Reich des Spielers im Spielstand {st.path.name} ({st.date}): Spezies-Klasse {cls}, " + (f"Archetyp {kind} ({where})." if kind else f"Archetyp nicht lesbar ({where}).") + traits)
    ethics = sorted(x for x in st.sets.get("Ethiken und Staatsprinzipien", ()) if x.startswith("ethic_"))
    civics = sorted(x for x in st.sets.get("Ethiken und Staatsprinzipien", ()) if not x.startswith("ethic_"))
    parts = [f"Ethiken {', '.join(ethics)}" if ethics else "", f"Herrschaftsform {gov['authority']}" if gov.get("authority") else "", f"Regierung {gov['type']}" if gov.get("type") else "",
             f"Ursprung {gov['origin']}" if gov.get("origin") else "", f"Staatsprinzipien {', '.join(civics)}" if civics else ""]
    if any(parts):
        out.append("Reich des Spielers: " + ", ".join(x for x in parts if x) + ".")
    return out


def _body(d: "savediff.Definition") -> list:
    return next((v for _, v, _ in tree(d.lines) if isinstance(v, list)), [])


# --------------------------------------------------------------------------
# Auszählen
# --------------------------------------------------------------------------

ALL = re.compile(r"\b(?:alle[nrsm]?|jede[nrsm]?|sämtliche[nr]?|all|every|each)\b", re.I)
GATE = {"potential", "possible", "allow", "trigger", "limit", "is_valid", "playable", "destroy_trigger", "abort_trigger", "exclusive_trigger"}
SHOWN = {"icon", "icon_background", "icon_frame", "picture", "name", "desc", "title", "custom_tooltip", "custom_tooltip_with_modifiers", "tooltip", "sound", "default", "response_text", "category", "ai_weight", "ai_chance", "complete_icon", "complete_icon_frame"}
FROM_TO = {"start", "end", "min", "max", "days", "value"}
KINDS = {"stages": "Stufen", "approach": "Vorgehensweisen", "option": "Auswahlmöglichkeiten"}
ROWS, TABLES, WIDE, ROOM = 14, 4, 420, 5200


def flat(body, limit: int = 0) -> str:
    """Block wieder als eine Zeile Skript."""
    if not isinstance(body, list):
        return str(body)
    text = " ".join((f"{k} = " if k else "") + (f"{{ {flat(v)} }}" if isinstance(v, list) else str(v)) for k, v, _ in body)
    return text if not limit or len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + " … (gekürzt)"


def _row(name: str, body: list, line: int, off: int) -> str:
    between = ", ".join(f"{k} = {v}" for k, v, _ in body if k in FROM_TO and not isinstance(v, list))
    gates = "; ".join(f"{k}: {flat(v, 200)}" for k, v, _ in body if k in GATE)
    acts = []
    for k, v, no in body:
        if not k or k in GATE | SHOWN | FROM_TO:
            continue
        own = [f"{g}: {flat(c, 160)}" for g, c, _ in v if g in GATE] if isinstance(v, list) else []      # eigene Bedingung, z. B. in triggered_modifier
        rest = [x for x in v if x[0] not in GATE | SHOWN] if isinstance(v, list) else v
        if rest == [] and v:                                 # nur ein Hinweistext, keine Wirkung
            continue
        if isinstance(rest, list) and len(rest) == 1 and rest[0][0] == "modifier" and isinstance(rest[0][1], list):
            rest = rest[0][1]
        acts.append(f"{k} (Zeile {off + no}): {flat(rest, WIDE)}" + (f" [nur wenn {'; '.join(own)}]" if own else ""))
    cells = (f"{name} (Zeile {line})", between or "–", " // ".join(acts) or "keine", gates or "–")
    return "| " + " | ".join(c.replace("|", "/") for c in cells) + " |"


def _groups(body: list) -> list[tuple[str, list[tuple[str, list, int]]]]:
    """Gleichartige Teile direkt in einem Objekt: die Einträge von stages, und Blöcke, die unter demselben Namen mehrmals vorkommen."""
    out = [(k, [(n, v, no) for n, v, no in part if n and isinstance(v, list)]) for k, part, _ in body if k == "stages" and isinstance(part, list)]
    same = defaultdict(list)
    for k, v, no in body:
        if k and isinstance(v, list) and k not in GATE:
            same[k].append((next((str(x) for n, x, _ in v if n in ("name", "key", "id") and not isinstance(x, list)), f"{k} {len(same[k]) + 1}"), v, no))
    return [g for g in out if g[1]] + [(k, rows) for k, rows in same.items() if len(rows) > 1]


HEAD = "### Ausgezählt:"


def table(s, objects: list[str], said: str) -> str:
    """s: bugsearch.ModSearch. Situationen immer, andere Objekte nur, wenn der Tester nach allen fragt."""
    out, room = [], ROOM
    for key in objects:
        at = s.defs.get(key)
        if not at or not (at[0].startswith("common/situations/") or ALL.search(said)):
            continue
        rel, first = at
        lines = s.lines[rel]
        got = tree(lines[first - 1:_last(lines, first)])
        body = next((v for k, v, _ in got if k == key and isinstance(v, list)), [])
        for kind, rows in _groups(body):
            if len(out) >= TABLES:
                break
            named = KINDS.get(kind, kind)
            text = [_row(name, part, first + no - 1, first - 1) for name, part, no in rows]
            empty = sum(r.split(" | ")[2] == "keine" for r in text)
            head = f"{HEAD} {key}, {named} ({rel})\n{len(rows)} insgesamt" + (f", davon {empty} ohne jede Auswirkung im Skript" if empty else "") + \
                   ". Die Tabelle ist vollständig und ohne KI erstellt. Bewerte jede Zeile, statt selbst zu zählen.\n| Teil | Grenzen | Auswirkungen | Bedingungen |\n|---|---|---|---|"
            show = text[:ROWS]
            while show and len(head) + sum(map(len, show)) > room:
                show.pop()
            if not show:
                continue
            if len(show) < len(text):
                head = head.replace("Die Tabelle ist vollständig und", f"Aus Platzgründen stehen hier nur die ersten {len(show)}, die übrigen bitte selbst nachlesen. Die Tabelle ist")
            block = "\n".join([head, *show])
            room -= len(block)
            out.append(block)
    return "\n\n".join(out)


def _last(lines: list[str], start: int) -> int:
    """Letzte Zeile (1-basiert) des Blocks, der in Zeile start beginnt."""
    depth, opened = 0, False
    for no in range(start, len(lines) + 1):
        code = re.sub(r'"[^"]*"', "", lines[no - 1]).split("#", 1)[0]
        depth += code.count("{") - code.count("}")
        opened = opened or "{" in code
        if opened and depth <= 0:
            return no
    return len(lines)


# --------------------------------------------------------------------------
# Behauptungen über Schreibweise und Verschachtelung
# --------------------------------------------------------------------------

NEST = re.compile(r"(?:falsch|fehlerhaft|nicht richtig|unzulässig|ungültig)\w*[^.\n]{0,40}(?:verschachtel|geschachtel|platzier|einger[üu]ck|angeordnet)|falsche[nrms]?\s+(?:Ebene|Stelle|Block|Verschachtelung)|Verschachtelung[^\n]{0,160}(?:falsch|fehlerhaft|ungültig)|"
                  r"(?:gehört|muss|müsste|sollte|darf)\b[^.\n]{0,60}\b(?:direkt (?:in|unter)|außerhalb|innerhalb|eine Ebene|nicht (?:in|unter|innerhalb)|nicht verschachtel)|(?:wrong|incorrect|improper)(?:ly)?[^.\n]{0,20}(?:nest|level|block|place)|"
                  r"(?:must|should) (?:not )?be (?:placed|nested|directly|inside|outside)", re.I)
SPELL = re.compile(r"falsch(?:e[nrs]?)? (?:geschrieben|Schreibweise)|Schreibfehler|Tippfehler|(?:kennt|unterstützt) (?:das Spiel|Stellaris|die Engine) nicht|(?:ungültig|unbekannt|unzulässig)\w* (?:Syntax|Befehl|Modifikator|Schlüssel|Anweisung|Feld|Block)|"
                   r"(?:kein|keine) gültige[rsn]? (?:Befehl|Modifikator|Schlüssel|Syntax|Feld|Block)|ungültige Syntax|misspel|(?:invalid|unknown) (?:syntax|modifier|key|command|field)|not a valid", re.I)
FINE = re.compile(r"\bnicht (?:falsch|fehlerhaft|ungültig)|\bkein(?:e|en)? (?:falsche|Fehler)|\bkorrekt|\brichtig verschachtelt|not (?:wrong|incorrect)", re.I)      # sagt gerade, dass es stimmt
NAME = re.compile(r"[`„\"“]\s*([A-Za-z_]\w{3,})\s*(?:=\s*(?:\{[^`“”\"\n]*|[\w@.\-]+))?\s*[`“”\"]")
PLACE = re.compile(r"((?:common|events|interface)/[\w./\- ]+?\.(?:txt|gui|gfx))(?:[^\n]{0,30}?(?:Zeilen?|Z\.|lines?|:)\s*(\d+))?")
SENTENCE = re.compile(r"(?<=[.!?])(?<!z\.)(?<!B\.)(?<!u\.)(?<!a\.)(?<!d\.)(?<!h\.)(?<!Z\.)\s+(?=[A-ZÄÖÜ`„*])")
NEAR = 25                                        # so weit darf die genannte Zeile danebenliegen


def chains(lines: list[str]) -> list[tuple[tuple[str, ...], int]]:
    """Jeder Eintrag mit allen Namen darüber, von außen nach innen, und seine Zeile."""
    out, todo = [], [((), tree(lines))]
    while todo:
        above, body = todo.pop()
        for k, v, no in body:
            if k:
                out.append(((*above, k), no))
            if isinstance(v, list):
                todo.append(((*above, k), v))
    return out


class Vanilla:
    """Das Grundspiel als Vergleich, je Ordner erst gelesen, wenn eine Behauptung danach fragt."""

    def __init__(self, game: Path | None):
        self.game = Path(game) if game and Path(game).is_dir() else None
        self.known: dict[str, list] = {}
        self.words: dict[str, str] = {}

    def folder(self, sub: str) -> list[tuple[str, tuple[str, ...], int]]:
        """[(Datei, Kette, Zeile)] für common/situations und andere"""
        if sub not in self.known:
            out = []
            for f in sorted((self.game / sub).glob("*.txt")) if self.game and (self.game / sub).is_dir() else ():
                try:
                    out += [(f"{sub}/{f.name}", c, no) for c, no in chains(f.read_text(encoding="utf-8-sig", errors="replace").splitlines())]
                except OSError:
                    continue
            self.known[sub] = out
        return self.known[sub]

    def same(self, sub: str, chain: tuple[str, ...]) -> str:
        """Stelle im Grundspiel, die genauso aufgebaut ist. Namen, die sich ein Autor ausdenkt, dürfen anders sein: das Objekt selbst und Einträge unter einem Block wie stages."""
        rows = self.folder(sub)
        if not rows or not chain:
            return ""
        below: dict[str, Counter] = defaultdict(Counter)     # Block -> was direkt darin steht
        for _, c, _ in rows:
            if len(c) > 1:
                below[c[-2]][c[-1]] += 1
        inside = Counter(c[-1] for _, c, _ in rows if len(c) > 1)
        free = {k for k, v in below.items() if k == "stages" or len(v) >= 4 and sum(inside[x] == n for x, n in v.items()) > len(v) * .8 and all(re.search(r"[_\d]", x) for x in v)}
        for file, c, no in rows:
            if len(c) == len(chain) and c[-1] == chain[-1] and all(i == 0 or a == b or chain[i - 1] in free and c[i - 1] in free for i, (a, b) in enumerate(zip(c[:-1], chain[:-1]))):
                return f"stellaris/{file}:{no}"
        return ""

    def word(self, name: str) -> str:
        """Erste Stelle, an der das Grundspiel diesen Namen als Anweisung benutzt."""
        if name not in self.words:
            self.words[name] = ""
            rx = re.compile(rb"^[^#\n]*?(?<![\w.:@])" + re.escape(name).encode() + rb"\s*[=<>]", re.M)
            for sub in ("common", "events") if self.game else ():
                for f in sorted((self.game / sub).rglob("*.txt")):
                    try:
                        data = f.read_bytes()
                    except OSError:
                        continue
                    if name.encode() in data and (m := rx.search(data)):
                        self.words[name] = f"stellaris/{f.relative_to(self.game).as_posix()}:{data.count(10, 0, m.end()) + 1}"
                        return self.words[name]
        return self.words[name]


def _sentences(text: str) -> list[str]:
    return [x for line in text.split("\n") for x in SENTENCE.split(line) if x.strip()]


def _cause(analysis: str) -> str:
    m = re.search(r"^#+\s*\**\s*Ursache\b[^\n]*\n(.*?)(?=^#+\s|\Z)", analysis, re.M | re.S)
    return m[1] if m else ""


def refuted(s, vanilla: Vanilla, analysis: str) -> list[tuple[str, str]]:
    """[(Satz, warum er nicht stimmt)] für Sätze der Ursache, die eine Schreibweise falsch nennen, die im Grundspiel genauso steht."""
    out, place = [], ("", 0)
    lines = getattr(s, "lines", None) or {}
    for said in _sentences(_cause(analysis)):
        if m := PLACE.search(said.replace("\\", "/")):
            place = (m[1].strip(), int(m[2] or 0))
        nest, spell = NEST.search(said), SPELL.search(said)
        if not nest and not spell or FINE.search(said):
            continue
        for name in dict.fromkeys(NAME.findall(said)):
            rel, near = place
            if nest and rel in lines and rel.count("/") > 1:
                here = [(abs(no - near) if near else 0, c, no) for c, no in chains(lines[rel]) if c[-1] == name]
                here = [x for x in sorted(here) if x[0] <= NEAR][:1] if near else here      # die genannte Stelle, ohne Zeile zählen alle
                sub = rel.rsplit("/", 1)[0]
                same = [(c, no, at) for _, c, no in here if (at := vanilla.same(sub, c))]
                if same and len(same) == len(here):
                    found = same[0]
                    out.append((said, f"Widerlegt: „{name}“ steht in {rel}, Zeile {found[1]}, genauso verschachtelt wie im Grundspiel ({found[2]}): {' > '.join(found[0][1:])}."))
                    break
            if spell and not nest and (at := vanilla.word(name)):
                out.append((said, f"Widerlegt: „{name}“ schreibt das Grundspiel genauso ({at})."))
                break
    return out


GONE = "### Widerlegt (ohne KI geprüft)"


def strip(analysis: str, wrong: list[tuple[str, str]]) -> str:
    """Die Sätze stehen danach nicht mehr in der Ursache, sondern mit dem Grund in einem eigenen Abschnitt. Leer, wenn von der Ursache nichts übrig bleibt."""
    if not wrong:
        return analysis
    cause = _cause(analysis)
    left = cause
    for said, _ in wrong:
        left = left.replace(said, "")
    if len(re.sub(r"[\W_]+", "", left)) < 40:
        return ""
    left = re.sub(r"(?m)^[ \t]*(?:[-*]|\d+\.)?[ \t]*\n", "", left.strip("\n") + "\n")
    told = f"{GONE}\n" + "\n".join(f"- {' '.join(said.split()).lstrip('-* ')[:300]} → {why}" for said, why in wrong) + "\n"
    return analysis.replace(cause, left + "\n" + told + "\n", 1)


# --------------------------------------------------------------------------
# Lange Dateien
# --------------------------------------------------------------------------

LONG = 300


def lengths(s, ctx: str) -> str:
    lines = getattr(s, "lines", None) or {}
    shown = dict.fromkeys(re.findall(r"^#{2,3} [^\n]*?((?:common|events|interface)/[\w./\-]+\.\w{3}) \(Zeile", ctx, re.M))
    rows = [f"- {f}: {len(lines[f])} Zeilen" for f in shown if len(lines.get(f, ())) > LONG][:12]
    return "\n\n## Länge der Dateien (oben stehen daraus nur Ausschnitte)\n" + "\n".join(rows) + "\n" if rows else ""

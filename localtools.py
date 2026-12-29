"""
Werkzeuge für die lokale KI: Sie darf in Mod, Stellaris und Fallordner suchen und lesen. Mehr nicht.

  suche    Text in den Dateien finden (kein regulärer Ausdruck, sonst könnte ein Muster das Werkzeug aufhalten)
  lies     einen Ausschnitt einer Datei lesen
  ordner   Inhalt eines Ordners auflisten
  bloecke  Blöcke einer langen Datei mit erster und letzter Zeile, abschaltbar (look_more)

Es gibt keine Funktion, die schreibt, löscht oder etwas startet. Jeder Pfad wird aufgelöst, auch durch „..“ und Verknüpfungen
hindurch, und muss danach noch in einem der erlaubten Ordner liegen. Feste Grenzen gelten für Schritte, Zeit und Textmenge.
"""
from __future__ import annotations

import json
import os
import re
import time
from collections import Counter
from pathlib import Path

STEPS = 12                      # Aufrufe je Antwort
SECONDS = 480                   # danach muss sie antworten
RESULT = 6000                   # Zeichen je Ergebnis
TOTAL = 40000                   # Zeichen für alle Ergebnisse zusammen
HITS, LINES, ENTRIES = 30, 150, 120
SEARCH_SECONDS = 40             # eine einzelne Suche
TEXT = {".txt", ".gui", ".gfx", ".yml", ".asset", ".csv", ".log", ".md", ".mod", ".shader", ".json"}
MAX_FILE = 30_000_000
# Ohne Angabe eines Ordners wird nur gesucht, wo Ursachen stehen. Die übrigen Sprachen wären siebenmal derselbe Text.
USUAL = ("common", "events", "interface", "map", "localisation/english", "localisation/german")

SPEC = [{"type": "function", "function": {"name": name, "description": about, "parameters": {
    "type": "object", "properties": {k: {"type": t, "description": d} for k, (t, d) in args.items()}, "required": need}}}
    for name, about, args, need in (
        ("suche", "Sucht einen Text in den Dateien, Groß- und Kleinschreibung egal. Ergebnis: Datei, Zeile und Codezeile.",
         {"text": ("string", "genauer Text, z. B. ein Schlüssel wie pc_arid. Mehrere Möglichkeiten mit | trennen"),
          "ordner": ("string", "wo gesucht wird, z. B. mod, mod/common/terraform oder stellaris/common. Ohne Angabe: mod")}, ["text"]),
        ("lies", "Liest einen Ausschnitt einer Datei mit Zeilennummern.",
         {"datei": ("string", "Pfad aus einem Suchergebnis, z. B. mod/common/buildings/STH_buildings.txt"),
          "ab": ("integer", "erste Zeile, Vorgabe 1"), "zeilen": ("integer", f"wie viele Zeilen, höchstens {LINES}, Vorgabe 60")}, ["datei"]),
        ("ordner", "Listet Dateien und Unterordner auf.", {"pfad": ("string", "z. B. mod/common oder stellaris/common")}, ["pfad"]),
        ("bloecke", "Zeigt, welche Blöcke in einer Datei stehen, mit erster und letzter Zeile. Damit findest du in einer langen Datei die richtige Stelle und liest danach mit lies genau diesen Block.",
         {"datei": ("string", "Pfad der Datei"), "text": ("string", "nur Blöcke, deren Name das enthält. Ohne Angabe: alle"),
          "in": ("string", "Name eines Blocks: zeigt, was direkt darin steht, z. B. stages")}, ["datei"]))]
FEWER = SPEC[:3]                                # ohne look_more


class Denied(Exception):
    """Aufruf abgelehnt. Der Text geht an die KI."""


class Reader:
    """Führt die Aufrufe einer Antwort aus und zählt mit."""

    def __init__(self, roots: dict[str, Path | None], stopped=lambda: False, more: bool = True):
        self.roots = {k: Path(p).resolve() for k, p in roots.items() if p and Path(p).is_dir()}
        self.stopped, self.more = stopped, more
        self.spec = SPEC if more else FEWER
        self.read: dict[str, tuple[int, set[int]]] = {}  # Datei -> (Zeilen insgesamt, gelesene)
        self.start, self.chars = time.monotonic(), 0
        self.log: list[tuple[str, str]] = []            # (Aufruf, Ergebnis) für Protokoll und Gegenprüfung
        self._seen: set[str] = set()
        self.looks: list[tuple[str, str]] = []          # (Werkzeug, Aufruf), nur gelungenes suche und lies: So viel hat sie wirklich nachgesehen
        self.refused = False                            # Modell kann doch keine Werkzeuge benutzen

    # ---------- Grenzen ----------
    def used_up(self) -> str:
        """Grund, warum keine weiteren Aufrufe erlaubt sind, sonst leer."""
        return ("Schritte" if len(self.log) >= STEPS else "Zeit" if time.monotonic() - self.start > SECONDS else
                "Textmenge" if self.chars >= TOTAL else "")

    # ---------- Pfade ----------
    def path(self, text: str) -> Path:
        """„mod/common/x.txt“ -> echter Pfad. Alles, was außerhalb der erlaubten Ordner landet, wird abgelehnt."""
        parts = [p for p in str(text).strip().strip("`\"'").replace("\\", "/").split("/") if p not in ("", ".")]
        if str(text).strip().startswith(("/", "\\")) or any(p == ".." or ":" in p or "\0" in p or p.startswith("~") for p in parts):
            raise Denied("Abgelehnt: Erlaubt sind nur Pfade, die mit " + " oder ".join(f"{k}/" for k in self.roots) + " beginnen, ohne „..“.")
        if parts and parts[0].lower() not in self.roots and "mod" in self.roots:
            parts.insert(0, "mod")                      # in den Fundstellen stehen die Pfade ohne „mod/“
        if not parts:
            raise Denied("Kein Pfad angegeben.")
        root = self.roots[parts[0].lower()]
        try:
            p = root.joinpath(*parts[1:]).resolve()
        except (OSError, ValueError, RuntimeError):
            raise Denied("Abgelehnt: Diesen Pfad gibt es nicht.") from None
        if not p.is_relative_to(root):
            raise Denied("Abgelehnt: Der Pfad führt aus den erlaubten Ordnern hinaus.")
        return p

    def name(self, p: Path) -> str:
        for k, root in self.roots.items():
            if p.is_relative_to(root):
                return "/".join((k, *p.relative_to(root).parts))
        raise Denied("Abgelehnt.")

    def _files(self, top: Path):
        """Textdateien unter top, ohne Verknüpfungen und versteckte Ordner."""
        if top.is_file():
            yield top
            return
        for d, dirs, files in os.walk(top, followlinks=False):
            dirs[:] = sorted(x for x in dirs if not x.startswith(".") and not (q := Path(d, x)).is_symlink() and not q.is_junction())
            for f in sorted(files):
                p = Path(d, f)
                if p.suffix.lower() in TEXT and not p.is_symlink():
                    yield p

    # ---------- Werkzeuge ----------
    def suche(self, text: str = "", ordner: str = "mod") -> str:
        words = [w.strip().lower() for w in str(text).split("|") if len(w.strip()) >= 3][:5]
        if not words:
            raise Denied("Bitte einen Text mit mindestens drei Zeichen angeben.")
        top = self.path(ordner or "mod")
        if not top.exists():
            raise Denied(f"{ordner} gibt es nicht.")
        tops = [t for u in USUAL if (t := top / u).is_dir()] or [top] if top in self.roots.values() else [top]
        raw, end, found, files, cut = [w.encode() for w in words], time.monotonic() + SEARCH_SECONDS, [], Counter(), False
        for p in (f for t in tops for f in self._files(t)):
            if self.stopped():
                raise Denied("Abgebrochen.")
            if time.monotonic() > end:
                cut = True
                break
            try:
                data = p.read_bytes() if p.stat().st_size <= MAX_FILE else b""
            except OSError:
                continue
            low = data.lower()
            if not any(w in low for w in raw) and (data.isascii() or not any(w in data.decode("utf-8", "replace").lower() for w in words)):
                continue
            name = self.name(p)
            for no, line in enumerate(data.decode("utf-8-sig", "replace").splitlines(), 1):
                if any(w in line.lower() for w in words):
                    files[name] += 1
                    found.append((name, no, line.strip()[:200]))
        # je Datei zuerst wenige Treffer, damit nicht eine Datei alles füllt; Namenslisten ganz hinten
        n: Counter = Counter()
        order = []
        for hit in found:
            n[hit[0]] += 1
            order.append((("name_lists/" in hit[0]) * 100 + n[hit[0]] // 4, hit))
        show = sorted(h for _, h in sorted(order, key=lambda x: x[0])[:HITS])
        head = f"{len(found)} Treffer in {len(files)} Dateien" + (" (Suche nach Zeitgrenze beendet, es kann mehr geben)" if cut else "")
        rest = [f for f in files if f not in {h[0] for h in show}]
        return "\n".join([head] + [f"{a}:{b}: {c}" for a, b, c in show]
                         + ([f"… {len(found) - len(show)} weitere Treffer nicht gezeigt" + (", auch in: " + ", ".join(rest[:10]) if rest else "")
                             + ". Ordner enger wählen."] if len(found) > len(show) else []))

    def lies(self, datei: str = "", ab: int = 1, zeilen: int = 60) -> str:
        p = self.path(datei)
        if not p.is_file():
            raise Denied(f"{datei} gibt es nicht." if not p.is_dir() else f"{datei} ist ein Ordner, bitte ordner benutzen.")
        if p.suffix.lower() not in TEXT or p.stat().st_size > MAX_FILE:
            raise Denied("Das ist keine lesbare Textdatei.")
        lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        first = max(1, min(_number(ab, 1), max(1, len(lines))))
        part = lines[first - 1:first - 1 + max(1, min(_number(zeilen, 60), LINES))]
        last = first + len(part) - 1
        self.read.setdefault(self.name(p), (len(lines), set()))[1].update(range(first, last + 1))
        rest = f"\n(Das ist nicht die ganze Datei. Danach kommen noch {len(lines) - last} Zeilen, weiter mit ab={last + 1}. Mit bloecke siehst du, was wo steht.)" if self.more and last < len(lines) else ""
        return "\n".join([f"{self.name(p)}, Zeile {first} bis {last} von {len(lines)}"]
                         + [f"{first + i:>6}  {line[:400]}" for i, line in enumerate(part)]) + rest

    def bloecke(self, datei: str = "", text: str = "", **inner) -> str:
        p, into = self.path(datei), str(inner.get("in") or "").strip()
        if not p.is_file():
            raise Denied(f"{datei} gibt es nicht." if not p.is_dir() else f"{datei} ist ein Ordner, bitte ordner benutzen.")
        if p.suffix.lower() not in TEXT or p.stat().st_size > MAX_FILE:
            raise Denied("Das ist keine lesbare Textdatei.")
        lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        rows = blocks(lines)
        parents = [r for r in rows if r[0].lower() == into.lower()] if into else [("", 1, len(lines), -1)]
        if not parents:
            raise Denied(f"Einen Block {into} gibt es in dieser Datei nicht.")
        show = [r for r in rows if str(text).strip().lower() in r[0].lower() and any(a <= r[1] and r[2] <= b and r[3] == d + 1 for _, a, b, d in parents)]
        head = f"{self.name(p)}, {len(lines)} Zeilen, {len(show)} Blöcke" + (f" direkt in {into}" if into else " auf oberster Ebene") + (f" mit „{text}“" if str(text).strip() else "")
        return "\n".join([head] + [f"{a:>6}–{b}  {name}" for name, a, b, _ in show[:ENTRIES]] + ([f"… {len(show) - ENTRIES} weitere, bitte mit text eingrenzen"] if len(show) > ENTRIES else []))

    def seen(self) -> str:
        """Was sie aus langen Dateien gelesen hat, für sie selbst und für den Prüfer. Leer, wenn alles ganz gelesen ist."""
        rows = [f"{f}: Zeile {_spans(got)} von {n}" for f, (n, got) in self.read.items() if len(got) < n]
        return "Nur teilweise gelesen: " + "; ".join(rows) + ". Was in den übrigen Zeilen steht, weißt du nicht." if rows and self.more else ""

    def ordner(self, pfad: str = "mod") -> str:
        p = self.path(pfad or "mod")
        if not p.is_dir():
            raise Denied(f"{pfad} ist kein Ordner.")
        got = sorted(p.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))
        return "\n".join([f"{self.name(p)}: {len(got)} Einträge"] + [x.name + ("/" if x.is_dir() else "") for x in got[:ENTRIES]]
                         + ([f"… {len(got) - ENTRIES} weitere"] if len(got) > ENTRIES else []))

    # ---------- Aufruf ----------
    def call(self, name: str, args, room: int = RESULT) -> tuple[str, str]:
        """(kurze Beschreibung des Schritts, Ergebnis für die KI). Wirft nie, die KI soll Fehler lesen können."""
        broken = False
        if isinstance(args, str):                            # im Format von OpenAI kommen die Angaben als JSON-Text
            try:
                args = json.loads(args or "{}")
            except ValueError:
                broken = True
        broken = broken or not isinstance(args, dict) and args is not None
        args = {str(k): v for k, v in args.items() if isinstance(v, (str, int, float))} if isinstance(args, dict) else {}
        tool = {"suche": self.suche, "lies": self.lies, "ordner": self.ordner} | ({"bloecke": self.bloecke} if self.more else {})
        tool = tool.get(name)
        step = f"{name} " + ", ".join(str(v)[:120] for v in args.values())
        known = {"suche": ("text", "ordner"), "lies": ("datei", "ab", "zeilen"), "ordner": ("pfad",), "bloecke": ("datei", "text", "in")}.get(name, ())
        try:
            if broken:
                raise Denied("Die Angaben zu diesem Aufruf sind kein gültiges JSON-Objekt. Bitte noch einmal aufrufen.")
            if tool is None:
                raise Denied("Dieses Werkzeug gibt es nicht. Vorhanden: " + ", ".join(t["function"]["name"] for t in self.spec) + ".")
            if step in self._seen:
                raise Denied("Diesen Aufruf gab es schon, das Ergebnis steht oben.")
            self._seen.add(step)
            out = tool(**{k: v for k, v in args.items() if k in known})
            if name not in ("ordner", "bloecke"):       # eine Liste von Namen belegt nichts
                self.looks.append((name, step))
        except Denied as exc:
            out = str(exc)
        except (OSError, ValueError, TypeError) as exc:
            out = f"Fehler: {type(exc).__name__}"       # ohne Einzelheiten, darin könnten Pfade des Rechners stehen
        limit = max(200, min(RESULT, room, TOTAL - self.chars))
        if len(out) > limit:
            out = out[:limit].rsplit("\n", 1)[0] + "\n… (gekürzt, bitte enger suchen oder weniger Zeilen lesen)"
        self.chars += len(out)
        self.log.append((step, out))
        return step, out

    def transcript(self, limit: int = 0) -> str:
        text = "\n\n".join([*([self.seen()] if self.seen() else []), *(f"### {step}\n{out}" for step, out in self.log)])
        return text if not limit or len(text) <= limit else text[:limit].rsplit("\n", 1)[0] + "\n… (gekürzt)"


LOOKING = 6000                  # Token, die für Ergebnisse der Werkzeuge frei bleiben
STOP = ("Weitere Aufrufe sind nicht möglich ({why}). Schreibe jetzt die Antwort in der verlangten Form, nur mit dem, was du gesehen hast. "
        "Fehlt der Beleg, antworte mit ### Belege fehlen.")
PUSH = "Sieh zuerst mit den Werkzeugen suche und lies nach, was fehlt. Rufe sie jetzt auf. Antworte danach in der verlangten Form."
PUSH_CAUSE = ("Du nennst eine Ursache, hast aber kein einziges Mal nachgesehen. Prüfe sie jetzt mit den Werkzeugen suche und lies: Steht es "
              "wirklich so in den Dateien? Behauptest du, dass etwas fehlt, suche genau danach. Antworte danach in der verlangten Form.")
CALLS = 4                       # Aufrufe, die ein Modell auf einmal stellen darf


def converse(turn, prompt: str, context: int, reader: Reader | None = None, think: bool | None = None, tell=lambda text: None,
             enough=lambda answer: True, cut=lambda notes: None, who: str = "") -> str:
    """who: Name der KI für Meldungen, leer = die lokale über Ollama. Liefert turn ein „message“, geht genau das wieder zurück, und jedes Ergebnis nennt die Kennung seines Aufrufs (cloud.py).
    Gespräch mit der KI, bis die Antwort da ist. turn(Nachrichten, Werkzeuge, think) fragt das Modell einmal und gibt
    {"content", "thinking", "calls", "tokens"} zurück. think: None = Modell denkt nicht, sonst ob es diesmal nachdenken soll.
    cut(Liste): Was aus Platzgründen nicht mitging.
    enough(Antwort): Reicht sie, obwohl das Modell nicht nachgesehen hat? Sonst wird es einmal dazu aufgefordert."""
    keep = ANSWER + (THINKING if think else 0)
    prompt, notes = shorten(prompt, context - keep - (LOOKING if reader else 0))
    if notes:
        cut(notes)
    messages, used, tools, pushed = [{"role": "user", "content": prompt}], tokens(prompt), reader, False
    while True:
        if tools and (why := reader.used_up() or ("Platz" if context - keep - used < 500 else "")):
            messages.append({"role": "user", "content": STOP.format(why=why) + (f" {reader.seen()}" if reader.seen() else "")})
            tools = None
        try:
            got = turn(messages, reader.spec if tools else None, think)
        except RuntimeError as exc:                         # Ollama kennt das Modell besser als wir
            if tools and "support tools" in str(exc):
                tools, reader.refused = None, True
            elif think is not None and "thinking" in str(exc):
                think = None
            else:
                raise
            continue
        if len(messages) == 1 and 0 < got.get("read", 0) < len(prompt) / SWALLOWED:       # 0 = Ollama hat nichts gemeldet
            raise RuntimeError(f"{who or 'Die lokale KI'} hat vom Fall fast nichts gesehen: Geschickt wurden rund {tokens(prompt)} Token, {who or 'Ollama'} meldet nur {got['read']} gelesene. " +
                               ("Das Ergebnis wurde verworfen." if who else "Meist ist der Kontext in Ollama oder im Modell kleiner als eingestellt. Bitte ein anderes Modell oder Claude nehmen. Das Ergebnis wurde verworfen."))
        used = max(used, got["tokens"])
        if tools and not got["calls"] and "message" not in got and (calls := written_calls(got["content"])):
            got = got | {"calls": calls, "content": ""}     # als Text geschrieben, oft mit erfundenem Ergebnis dahinter: weg damit
        if tools and got["calls"]:
            messages.append(got.get("message") or {"role": "assistant", "content": got["content"], "tool_calls": got["calls"]}
                            | ({"thinking": got["thinking"]} if got["thinking"] else {}))
            for n, c in enumerate(got["calls"]):
                f = c.get("function") or {}
                if n >= CALLS or reader.used_up():
                    out = "Nicht ausgeführt, zu viele Aufrufe."
                else:
                    step, out = reader.call(str(f.get("name", "")), f.get("arguments"), int((context - keep - used) * CHARS_PER_TOKEN))
                    tell(f"\n🔍 {step}  →  {out.splitlines()[0][:160] if out else ''}\n")
                messages.append({"role": "tool", "content": out} | ({"tool_call_id": c.get("id")} if "message" in got else {"tool_name": str(f.get("name", ""))}))
                used += tokens(out)
            continue
        answer = without_thoughts(got["content"])
        if tools and wrote_call(answer):                    # als Text geschriebene Aufrufe führt niemand aus
            messages += [got.get("message") or {"role": "assistant", "content": answer}, {"role": "user", "content": STOP.format(why="Form")}]
            tools = None
            continue
        gave_up = "Belege fehlen" in answer
        if tools and not reader.looks and not pushed and (gave_up or not enough(answer)):       # aufgegeben oder behauptet, ohne nachzusehen
            tell("\n\n═══ Ohne nachzusehen → einmal zum Nachsehen aufgefordert ═══\n")
            messages += [got.get("message") or {"role": "assistant", "content": answer}, {"role": "user", "content": PUSH if gave_up else PUSH_CAUSE}]
            pushed = True
            continue
        if not answer and think:                            # nur nachgedacht, bis der Platz voll war
            messages.append({"role": "user", "content": STOP.format(why="Platz")})
            tools, think = None, False
            continue
        return answer


def blocks(lines: list[str]) -> list[tuple[str, int, int, int]]:
    """(Name, erste, letzte Zeile, Tiefe) jedes Blocks „name = {“, in der Reihenfolge der Datei."""
    out, stack = [], []
    for no, line in enumerate(lines, 1):
        code = re.sub(r'"[^"]*"', '""', line).split("#", 1)[0]
        for m in re.finditer(r"([\w.:@\-]+)\s*=\s*\{|([{}])", code):
            if m[1] or m[2] == "{":
                stack.append(len(out))
                out.append([m[1] or "", no, no, len(stack) - 1])
            elif stack:
                out[stack.pop()][2] = no
    for i in stack:                                          # nie geschlossen
        out[i][2] = len(lines)
    return [tuple(x) for x in out if x[0]]


def _spans(got: set[int]) -> str:
    """{1,2,3,7} -> „1–3, 7“"""
    out: list[list[int]] = []
    for n in sorted(got):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(f"{a}–{b}" if a != b else str(a) for a, b in out)


def _number(x, default: int) -> int:
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return default


# --------------------------------------------------------------------------
# Platz im Kontext und Gedankengang
# --------------------------------------------------------------------------

CHARS_PER_TOKEN = 2.2           # gemessen an Skript mit Einrückungen, eher zu vorsichtig
PROSE = 2.8                     # Zeichen je Token in deutschen Sätzen
SWALLOWED = 6                   # so viele Zeichen je gelesenem Token sind nicht möglich: Dann hat Ollama abgeschnitten
ANSWER, THINKING = 3500, 9000   # Token, die für Antwort und Nachdenken frei bleiben
CUT = "…[vom Suchprogramm gekürzt]"                         # steht so in den Regeln für die KI: kein Fehler im Spiel
_PLACE = r"((?:common|events|interface)/\S+) \(Zeile (\d+)[^\n]*\)\n```\n.*?\n```"
BLOCK = re.compile(r"\n### (?:\S+ – )?" + _PLACE, re.S)
CALLER = re.compile(r"\n### Auslöser von \S+ – " + _PLACE, re.S)
OTHER = re.compile(r"\n### (?!Event )(?:[^\n]* – )?" + _PLACE, re.S)
LATER = re.compile(r"\n### (?:[^\n]* – )?" + _PLACE, re.S)    # auch Events, die das gesuchte Objekt auslöst
LOOSE = re.compile(r"(?<=## Gefundene Anzeigetexte \(Lokalisierung\)\n)(?:- [^\n]*\n)+")
NEEDS = re.compile(r"(\n## ABHÄNGIGKEITEN von [^\n]*\n)(.*?)(?=\n„keine Stelle|\n\n|\n## |\Z)", re.S)
OWN_TEXTS = re.compile(r"(\n### Texte dieses Events)\n(.*?)(?=\n#{2,3} |\n\n|\nWichtige Hinweise|\Z)", re.S)
SPARE = re.compile(r"(\n### Weitere Texte mit diesem Anfang[^\n]*)\n(.*?)(?=\n#{2,3} |\n\n|\nWichtige Hinweise|\Z)", re.S)
LOC_ROW = re.compile(r'^(EN|DE) (\S+)  \((\S+):(\d+)\):\n   "(.*)"$', re.M)


def tokens(text: str) -> int:
    """Geschätzt, eher zu viel: Ein Satz braucht weniger als Skript, Schlüssel und Pfade."""
    prose = sum(len(line) + 1 for line in text.split("\n") if len(line) >= 60 and not re.search(r"[_=/§$\[{]", line))
    return int(prose / PROSE + (len(text) - prose) / CHARS_PER_TOKEN)


def _texts(part: str) -> list[tuple]:
    """(Sprache, Schlüssel, Datei, Zeile, Text), aus der ausführlichen und aus der knappen Form."""
    out, path = [], ""
    for m in re.finditer(r'^Datei (\S+):$|^(EN|DE) (\S+):(\d+) "(.*)"$', part, re.M):
        path = m[1] or path
        out += [(m[2], m[3], path, m[4], m[5])] if m[2] else []
    return out or LOC_ROW.findall(part)


def _keys_only(m: re.Match) -> str:
    keys = list(dict.fromkeys(key for _, key, *_ in _texts(m[2])))
    return f"{m[1]}\n{len(keys)} Schlüssel, ihre Texte stehen aus Platzgründen nicht hier: " + ", ".join(keys[:30]) + (" …" if len(keys) > 30 else "") if keys else m[0]


def _event_texts(prompt: str, limit: int, part: re.Pattern = OWN_TEXTS) -> str:
    """Texte des genannten Events knapper: Datei nur einmal, jeder Text höchstens limit Zeichen (0 = ganz)."""
    def shorter(m: re.Match) -> str:
        files: dict[str, list[str]] = {}
        for lang, key, path, no, text in _texts(m[2]):
            files.setdefault(path, []).append(f'{lang} {key}:{no} "{text[:limit].rstrip() + " " + CUT if limit and len(text) > limit + len(CUT) else text}"')
        return f"{m[1]}\n" + "\n".join(line for path, rows in files.items() for line in (f"Datei {path}:", *rows)) if files else m[0]
    return part.sub(shorter, prompt)


def shorten(prompt: str, max_tokens: int) -> tuple[str, list[str]]:
    """(Prompt, was fehlt). Beschreibung, Auftrag, Regeln, gesicherte Befunde und Vorprüfung bleiben ganz, die Texte des genannten Events immer drin.
    Zuerst fallen die Auslöser weg, dann die hintersten Fundstellen, zuletzt werden lange Texte kürzer."""
    lost = {"Auslöser": 0, "Fundstellen": 0, "ähnlich klingende Texte": 0}
    full = lambda: tokens(prompt) > max_tokens
    for rx, what in ((CALLER, "Auslöser"), (BLOCK, "Fundstellen"), (LOOSE, "ähnlich klingende Texte"), (OTHER, "Fundstellen"), (LATER, "Fundstellen")):
        found = list(rx.finditer(prompt)) if full() else []
        while found and full():
            m = found.pop()
            if rx is LOOSE:
                lost[what] += m[0].count("\n")
                prompt = prompt[:m.start()] + "(aus Platzgründen weggelassen)\n" + prompt[m.end():]
            else:
                lost[what] += 1
                prompt = prompt[:m.start()] + f"\n- ({'Auslöser' if rx is CALLER else 'weitere Fundstelle'}) {m[1]}:{m[2]}" + prompt[m.end():]
    notes = [f"{n} {what}" for what, n in lost.items() if n]
    if full():                                               # erst nur die Dateinamen, die sich wiederholen
        prompt = _event_texts(_event_texts(prompt, 0), 0, SPARE)
    whole = prompt
    for limit in (300, 120, 60, 0):
        if full() and SPARE.search(prompt):
            prompt = _event_texts(whole, limit, SPARE) if limit else SPARE.sub(_keys_only, whole)
            if prompt != whole and "unbenutzte Texte des Events" not in notes:
                notes.append("unbenutzte Texte des Events")
    if full():
        prompt = NEEDS.sub(lambda m: m[1] + (m[2] if len(m[2]) < 1200 else m[2][:1200].rsplit("\n", 1)[0] + "\n- … (gekürzt)"), prompt)
    whole = prompt
    for limit in (600, 300, 150, 80):
        if full():
            prompt = _event_texts(whole, limit)
            if prompt != whole and "lange Texte" not in notes and CUT in prompt[prompt.find("### Texte dieses Events"):]:
                notes.append("lange Texte")
    return prompt, notes


def fit(prompt: str, max_tokens: int) -> str:
    return shorten(prompt, max_tokens)[0]


def without_thoughts(answer: str) -> str:
    """Manche Modelle schreiben den Gedankengang als <think>…</think> mitten in die Antwort."""
    answer = re.sub(r"<think(?:ing)?>.*?</think(?:ing)?>", "", answer, flags=re.S | re.I)
    head, sep, tail = answer.rpartition("</think>")             # Anfang fehlt, weil das Modell ihn für selbstverständlich hält
    return (tail if sep else re.sub(r"<think(?:ing)?>.*\Z", "", answer, flags=re.S | re.I)).strip()


def wrote_call(answer: str) -> bool:
    """Hat das Modell den Aufruf als Text geschrieben, statt das Werkzeug zu benutzen?"""
    return bool(re.search(r"<function=|<tool_call>|\[TOOL_CALLS\]", answer))


NAMES = "|".join(t["function"]["name"] for t in SPEC)


def written_calls(answer: str) -> list[dict]:
    """Als Text geschriebene Aufrufe lesen: {"name": "suche", "arguments": {…}} oder <function=suche><parameter=text>…</parameter>."""
    out = []
    for m in re.finditer(r'\{\s*"name"\s*:\s*"(?:' + NAMES + r')"', answer):
        try:
            got, _ = json.JSONDecoder().raw_decode(answer, m.start())
        except ValueError:
            continue
        if isinstance(got.get("arguments"), dict):
            out.append({"function": {"name": got["name"], "arguments": got["arguments"]}})
    for m in re.finditer(r"<function=(" + NAMES + r")>(.*?)(?:</function>|\Z)", answer, re.S):
        args = dict(re.findall(r"<parameter=(\w+)>\s*(.*?)\s*</parameter>", m[2], re.S))
        out.append({"function": {"name": m[1], "arguments": args}})
    return out[:CALLS]

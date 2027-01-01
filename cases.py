"""
Überblick über die Fälle und Prüfung vor dem Melden (ohne KI, nur eigene Dateien).

  CaseIndex   liest faelle/*.json und das Archiv: Titel, Status, Link, Event-IDs und Schlüssel je Fall
  earlier     Schon gemeldet? Frühere Fälle mit derselben Event-ID oder demselben Schlüssel
  checklist   Ampel: Was fehlt dem Bericht noch?
  private     Benutzernamen in Pfaden und den Rechnernamen ersetzen, bevor etwas das Werkzeug verlässt
  still_named sieht zum Schluss nach, ob der Benutzername noch irgendwo im Paket steht
"""
from __future__ import annotations

import io
import json
import os
import platform
import re
import time
import zipfile
import zlib
from dataclasses import dataclass, field
from pathlib import Path

import bugsearch
import chain
import report as rp
from lang import tr

NO_EVIDENCE = "BELEGE FEHLEN"        # Urteil, wenn die lokale KI keine Ursache belegen kann
SOLO = "Claude"                          # von Claude oder einer anderen KI mit eigenem Programm analysiert, ohne Gegenprüfung. In den Fällen steht seit jeher dieses Wort
RESULTS = ("belegt", "unklar", "Belege fehlen", SOLO)


def result_of(analysis: str, verdict: str) -> str:
    """Kurzes Ergebnis einer Analyse für die Übersicht. KORRIGIERT ist Claudes eigene Fassung, die niemand mehr geprüft hat."""
    if verdict == NO_EVIDENCE:
        return "Belege fehlen"
    return "" if not analysis else {"BESTÄTIGT": "belegt", "KORRIGIERT": "Claude"}.get(verdict, "unklar")


STATUS = ("Entwurf", "bereit", "gemeldet", "angesehen", "bestätigt", "Rückfrage", "angenommen", "in Entwicklung behoben", "bitte nachtesten", "teilweise behoben", "Tester sagt: behoben", "so gewollt", "Bedienfehler", "behoben", "abgelehnt", "Duplikat")
SEEN, ASKS, TWIN = "angesehen", "Rückfrage", "Duplikat"      # seit 1.311. Ältere Fassungen kennen sie nicht und zeigen dann keinen Status
RETEST = "bitte nachtesten"              # im Forum „Pending Beta Testing“, steht in „Meldungen“ von selbst unter „Bitte nachtesten?“
PARTLY = "teilweise behoben"             # nachgetestet: mit derselben Beta auf einer Karte weg, auf einer anderen nicht. Zählt überall als offen, das Forum kennt ihn nicht
TESTED = "Tester sagt: behoben"          # nachgetestet und weg, das Team hat noch nicht abgeschlossen. „behoben“ setzt nur das Team
FORUM = {"gemeldet": "Open", "angenommen": "To be Fixed", "in Entwicklung behoben": "Fixed in Dev", RETEST: "Pending Beta Testing", TESTED: "Pending Beta Testing", "so gewollt": "Working as Intended", "Bedienfehler": "User Error",
         "behoben": "Closed", "abgelehnt": "Closed"}      # Name im Bug-Forum auf Discord
# Name im Berichte-Repo. Darauf hört es in einem Kommentar „Status: …“ (labels.json dort). Was hier fehlt, gibt es dort nicht
REPO = {"gemeldet": "Open", SEEN: "Seen", "bestätigt": "Confirmed", ASKS: "Question", "angenommen": "To be Fixed", "in Entwicklung behoben": "Fixed in Dev", RETEST: "Pending Beta Testing", PARTLY: "Partly Fixed", TESTED: "Tester Says Fixed",
        "behoben": "Fixed", "so gewollt": "Working as Intended", "Bedienfehler": "User Error", "abgelehnt": "Rejected", TWIN: "Duplicate"}
CLOSED = ("behoben", "so gewollt", "Bedienfehler", "abgelehnt", TWIN)      # damit ist ein Bericht abgeschlossen
UNSENT = ("", *STATUS[:2])               # noch nicht im Forum. bereit = der Bericht ist fertig und muss nur noch eingefügt werden
REPORT_LINK = re.compile(r"https://github\.com/Spock55000/stnh-reports/issues/\d+/?")      # Bericht im Berichte-Repo, siehe pullcase.py
DISCORD_POST = re.compile(r"/channels/(\d+)/(\d+)(?:/(\d+))?/?$")
DISCORD_LINK = re.compile(r"https://(?:ptb\.|canary\.)?discord(?:app)?\.com/channels/\d+/\d+(?:/\d+)?/?")


# --------------------------------------------------------------------------
# Privates
# --------------------------------------------------------------------------

HIDDEN = "<user>"
KEEP = {"public", "default", "all users", "default user", HIDDEN}
USER_DIR = re.compile(r"([\\/]Users[\\/]+)([^\\/:*?\"<>|\r\n]+)(?=[\\/])", re.I)
HOME_DIR = re.compile(r"((?<![\w.\-])[\\/]+home[\\/]+)([^\\/:*?\"<>|\s]+)(?=[\\/])", re.I)            # Linux, über Proton auch als Z:\home\…
FULL_PATH = re.compile(r"(?:(?<![A-Za-z0-9])[A-Za-z]:(?=[\\/])|(?<![\w.\-<>/\\])(?=/\w|\\{2,4}\w))(?:[^:*?\"<>|\r\n]|<user>)*")          # C:\…, /…, \\Rechner\…
TEXT_FILES = {".log", ".txt", ".md", ".csv", ".yml", ".json"}


def private(text: str, user: str | None = None, pc: str | None = None) -> str:
    """C:\\Users\\Max\\… -> C:\\Users\\<user>\\…, ebenso /home/max/… Der eigene Name auch als Ordner in jedem anderen vollen Pfad.
    Nur in Pfaden: Der Name allein könnte auch ein Wort aus der Mod sein."""
    user, pc = me() if user is None else user, computer() if pc is None else pc
    low = text.lower()
    mine = bool(user) and user.lower() not in KEEP and user.lower() in low
    if mine:
        own = re.compile(r"(?<=[\\/])" + re.escape(user) + r"(?=[\\/]|$)", re.I)
        text = FULL_PATH.sub(lambda m: own.sub(HIDDEN, m.group(0)), text)
    for one in (USER_DIR, HOME_DIR):
        text = one.sub(lambda m: m.group(0) if m.group(2).lower() in KEEP else m.group(1) + HIDDEN, text)
    if mine:                                                # erst jetzt, sonst bliebe von „Max Muster“ der Nachname stehen
        text = re.sub(r"([\\/]Users[\\/]+|(?<![\w.\-])[\\/]+home[\\/]+)" + re.escape(user) + r"(?![\w.\-])", lambda m: m.group(1) + HIDDEN, text, flags=re.I)     # Pfad endet mit dem Namen
    if pc and pc.lower() in low:
        # DESKTOP-AB12 ist eindeutig. Heißt der Rechner „Enterprise“, zählt nur die Freigabe im Netz: \\Enterprise\…
        odd = re.search(r"[\d_\-]", pc) and len(pc) > 3
        text = re.sub((r"(?<![\w\-])" if odd else r"(?<=\\\\)") + re.escape(pc) + r"(?![\w\-])", "<pc>", text, flags=re.I)
    return text


def me() -> str:
    return os.environ.get("USERNAME") or os.environ.get("USER") or Path.home().name


def computer() -> str:
    return os.environ.get("COMPUTERNAME") or platform.node()


def decoded(raw: bytes):
    """(Text, Funktion zurück zu Bytes). Auch was kein gültiger Text ist, übersteht den Weg hin und zurück."""
    enc, err = ("utf-16", "surrogatepass") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8", "surrogateescape")
    return raw.decode(enc, err), lambda text: text.encode(enc, err)


def clean_file(path: Path) -> bool:
    """Textdatei im Paket bereinigen (nie das Original). Alle übrigen Zeichen bleiben, wie sie sind."""
    if path.suffix.lower() not in TEXT_FILES:
        return False
    old, encode = decoded(path.read_bytes())
    new = private(old)
    if new == old:
        return False
    path.write_bytes(encode(new))
    return True


PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
PIECE = 1 << 22


def _names(fh, user: str) -> bool:
    """Steht der Name noch darin? In einem Pfad zählt er immer, als einzelnes Wort erst ab vier Zeichen: „max“ steht in jedem Log."""
    hits = []
    for enc in ("utf-8", "utf-16-le"):
        name, gap = re.escape(user.lower().encode(enc)), b"\0?" if enc == "utf-16-le" else b""
        path = rb"[\\/]" + gap + name + rb"(?=[\\/])|[\\/]" + gap + name + rb"(?![\w.\-])"
        hits.append((user.lower().encode(enc), re.compile(path + (rb"|(?<![\w\-])" + name + rb"(?![\w\-])" if len(user) > 3 and not gap else b""))))
    rest = b""
    while piece := fh.read(PIECE):
        now = rest + piece.lower()
        if any(raw in now and rx.search(now) for raw, rx in hits):
            return True
        rest = now[-200:]
    return False


def still_named(folder: Path, user: str | None = None) -> list[str]:
    """Dateien im Paket, in denen der eigene Benutzername noch steht. Sieht auch in .zip und Spielstände. Bilder kann niemand so lesen."""
    user = me() if user is None else user
    out = []
    if not user or user.lower() in KEEP:
        return out
    for f in sorted(folder.iterdir()):
        if not f.is_file() or f.suffix.lower() in PICTURES:
            continue
        try:
            if zipfile.is_zipfile(f):
                with zipfile.ZipFile(f) as z:
                    for name in z.namelist():
                        with z.open(name) as fh:
                            if _names(io.BytesIO(name.encode("utf-8")), user) or _names(fh, user):
                                out.append(f"{f.name} ({name})")
            else:
                with f.open("rb") as fh:
                    if _names(fh, user):
                        out.append(f.name)
        except (OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError, zlib.error):
            continue                                        # unlesbar oder verschlüsselt
    return out


# --------------------------------------------------------------------------
# Frühere Fälle
# --------------------------------------------------------------------------

SIZES = ("klein", "mittel", "groß")
WAYS = ("nur lokal", "lokal, Claude bei unklar", "gleich Claude")
OLD_WAYS = {"lokal, Claude prüft": WAYS[1]}                  # so hieß der Weg in 1.64
WAITS = ("prüfen", "analysieren")                           # Kontingent war leer: Claude muss noch …


@dataclass
class Case:
    id: str
    title: str = ""
    status: str = ""            # leer = Fall aus einer Version ohne Status
    link: str = ""
    verdict: str = ""
    names: dict[str, str] = field(default_factory=dict)     # klein geschrieben -> Event-ID oder Schlüssel
    file: Path = Path()
    since: str = ""             # Mod-Version der Meldung oder des letzten Nachtests
    files: frozenset = frozenset()                          # Dateien, um die es im Fall geht
    localisation: bool = False  # reine Textkorrektur
    edition: str = ""           # beta oder public, leer bei älteren Fällen
    kind: str = ""              # suggestion = Vorschlag (suggest.py), sonst ein Fehler
    level: str = ""             # Stufe des Ergebnisses, siehe glance.LEVELS
    level_word: str = ""        # dasselbe als Zeichen und Wort
    result: str = ""            # Ergebnis der letzten Analyse, siehe RESULTS
    described: bool = True      # hat eine Beschreibung
    auto: str = ""              # vom Werkzeug gefunden (similar.py), nicht vom Tester
    hard: bool = False          # Haken „Komplexes Thema“
    new_game: bool = False      # Haken „Braucht ein neues Spiel“
    unproven: bool = False      # vom Werkzeug gefunden und noch nicht bestätigt (proof.py)
    proof: str = ""             # wer ihn bestätigt hat
    held: bool = False          # … und deshalb gesperrt
    empire: str = ""            # Reich aus dem Bugreport
    begun: str = ""             # Mod-Version, mit der der Spielstand begann
    size: str = ""              # Einschätzung der KI beim Vorsortieren (triage.py), siehe SIZES
    way: str = ""               # empfohlener oder selbst gewählter Weg, siehe WAYS
    why: str = ""
    wait: str = ""              # siehe WAITS
    tags: tuple = ()            # Tags fürs Forum, nur selbst gewählte oder schon gemeldete
    forum: str = ""             # englischer Titel im Forum, leer = wie title
    suggestion: str = ""        # Kennung des Vorschlags, der daraus entstanden ist
    report: str = ""            # Bericht im Berichte-Repo, aus dem der Fall stammt (pullcase.py)
    asked: int = 0              # Rückfragen der Entwickler, die auf eine Antwort warten (devtalk.py)
    sent: bool = False          # selbst ins Berichte-Repo gemeldet, nicht von dort geholt
    belongs: str = ""           # gehört der Bericht dort dem Tester oder jemand anderem? (whose.py)
    due: int = 0                # Dateien, die beim Bericht im Berichte-Repo noch fehlen (attach.py)
    adds: int = 0               # Nachmeldungen (followup.py)
    adds_open: int = 0          # … davon noch nicht dort, wo der Fall steht
    tests: int = 0              # Nachtests, die als Nachtrag am Fall liegen (retested.py)
    tests_open: int = 0
    tally: tuple = ()           # letzter Nachtest je Karte mit der zuletzt getesteten Version: (Version, ((Karte, behoben?), …))
    talks: int = 0              # Nachrichten im Verlauf mit dem Entwickler
    into: str = ""              # Titel des Hauptfalls, in dem dieser aufgegangen ist (merge.py)
    words: frozenset = frozenset()                          # Wörter mit Unterstrich aus Titel und Beschreibung, klein: mögliche Schlüssel

    @property
    def archived(self) -> bool:
        return self.file.parent.name == "_archiv"

    @property
    def day(self) -> str:
        m = re.match(r"(\d{4})-(\d\d)-(\d\d)", self.id)
        return f"{m.group(3)}.{m.group(2)}.{m.group(1)}" if m else self.id


def titles(rep: dict) -> tuple[str, str]:
    """(eigener Titel, englischer für das Forum) aus dem Bugreport eines Falls. Vor 1.83.0 ersetzte die Übersetzung den eigenen, er steht dann in „german“."""
    fields, german = rep.get("vars", {}), rep.get("german")
    own, forum = str(fields.get("title") or ""), str(fields.get("title_en") or "")
    before = str(german.get("title") or "").strip() if isinstance(german, dict) else ""
    return (before, own) if before and own.strip() and not forum and before != own.strip() else (own, forum)


def shots_own(rep: dict, images: list[str]) -> bool:
    """Hat der Tester die Bilder im Bugreport selbst geändert? Vor 1.84.1 stand das nicht im Fall: Weicht die Liste von der Fehlersuche ab, gilt sie als geändert."""
    if isinstance(rep.get("shots_own"), bool):
        return rep["shots_own"]
    return bool(rep.get("shots_used") or rep.get("shots")) and set(rep.get("shots", [])) != set(images)


def in_forum(status: str) -> str:
    """Hinweis beim Draufzeigen."""
    return "" if not status else f"{tr(status)} · {tr('im Forum:')} {FORUM[status]}" if status in FORUM else f"{tr(status)} · {tr('gibt es im Forum nicht')}"


def waiting(known, also=()) -> tuple[list["Case"], list["Case"]]:
    """(Rückfragen, bitte nachtesten): was auf den Menschen wartet. Die Startseite und der Zugang für Claude Code zeigen dasselbe. also: Kennungen, bei denen das Team im Berichte-Repo etwas wissen möchte."""
    mine = [c for c in known if not c.kind and not c.archived]
    return [c for c in mine if c.asked or c.status == ASKS or c.id in also], [c for c in mine if c.status in (RETEST, "in Entwicklung behoben")]


def with_forum(status: str) -> str:
    """„angenommen · To be Fixed“: der eigene Name und der im Berichte-Repo, in jeder Auswahl gleich. Gespeichert wird immer nur der eigene."""
    own, there = tr(status), REPO.get(status, "")
    return own + (f" · {there}" if there and there.lower() != own.lower() else "")


def forum_list() -> str:
    return "\n".join(in_forum(s) for s in STATUS)


def tags_of(rep: dict) -> list[str] | None:
    """Tags aus dem Bugreport eines Falls. None = nie gewählt (auch bei Fällen vor 1.93.0)."""
    got = rep.get("tags")
    return list(dict.fromkeys(str(t) for t in got if str(t).strip())) if isinstance(got, list) else None


def case_names(d: dict) -> dict[str, str]:
    """Worum geht es im Fall? Nur ausdrücklich Genanntes, nicht jeder Treffer der Suche."""
    rep = d.get("bugreport", {})
    fields, texts = rep.get("vars", {}), rep.get("txt", {})
    said = "\n".join(str(x) for x in (d.get("desc", ""), d.get("terms", ""), *titles(rep), fields.get("recent_event", "")))
    names = bugsearch.find_event_ids(said) + bugsearch.find_debug_keys(said)
    names += [h["key"] for h in d.get("hits", []) if h.get("art") == "Objekt"]
    if str(fields.get("what_where", "")).startswith("localisation/"):       # Textkorrekturen: „- `KEY` – …“
        names += re.findall(r"^- `([^`]+)`", texts.get("problem", ""), re.M)
    return {n.lower(): n for n in names} | d.get("log_ids", {})             # Fälle aus dem error.log: dieselbe Meldung


def case_files(d: dict) -> frozenset:
    """Dateien des Falls: gefundene Events und Objekte, Texte des Events und alles, was im Bericht steht."""
    rep = d.get("bugreport", {})
    names = [n.lower() for n in case_names(d)]
    out = {h.get("file", "") for h in d.get("hits", []) if h.get("art") in ("Event", "Objekt") or h.get("text") == "im error.log genannt"
           or (h.get("art") == "Text" and any(f"{h.get('key', '')}.".lower().startswith(n + ".") for n in names))}
    said = "\n".join([str(rep.get("vars", {}).get("what_where", "")), *(str(x) for x in rep.get("txt", {}).values())])
    return frozenset(f.replace("\\", "/") for f in out | set(chain.FILE_REF.findall(said.replace("\\", "/"))) if f)


def select(known: list[Case], status: str, text: str = "", archive: bool = True, none: str = "ohne Status",
           every: str = "alle", tag: str = "") -> list[Case]:
    """Filter der Übersicht: Status, Suchtext (alle Wörter in Titel, Tags, Event oder Schlüssel), Archiv und Tag."""
    words = text.lower().split()
    return [c for c in known if (status == every or c.status == ("" if status == none else status)) and (archive or not c.archived) and (not tag or tag in c.tags)
            and all(w in f"{c.title} {c.forum} {' '.join(c.tags)} {' '.join(c.names.values())} {c.id}".lower() for w in words)]


def told_version(f: Path) -> str:
    """Mod-Version, zu der dieser Fall gemeldet wurde."""
    try:
        return str(json.loads(f.read_text(encoding="utf-8")).get("bugreport", {}).get("vars", {}).get("mod_version") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def write_fields(f: Path, **fields) -> bool:
    """Einzelne Angaben (Status, Nachtest) eines nicht geöffneten Falls ändern, alles andere bleibt."""
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        d.update(fields)
        new = f.with_suffix(".tmp")                         # erst vollständig schreiben, dann ersetzen
        new.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        new.replace(f)
        return True
    except (OSError, ValueError, TypeError):
        return False


def write_report(f: Path, **fields) -> bool:
    """Wie write_fields, für Angaben im Bugreport eines Falls."""
    try:
        rep = json.loads(f.read_text(encoding="utf-8")).get("bugreport")
    except (OSError, ValueError, AttributeError):
        return False
    return write_fields(f, bugreport=(rep if isinstance(rep, dict) else {}) | fields)


def new_id(folder: Path) -> str:
    """Zeitstempel als Kennung. Ist die Sekunde schon vergeben, die nächste freie, sonst überschriebe ein Fall den anderen."""
    t = time.time()
    while True:
        cid = time.strftime("%Y-%m-%d_%H%M%S", time.localtime(t))
        if not any((d / f"{cid}.json").exists() for d in (folder, folder / "_archiv")):
            return cid
        t += 1


def triage_of(v) -> dict:
    """Einschätzung aus dem Fall. Unbekanntes und Fälle von früher ergeben leere Felder."""
    v = v if isinstance(v, dict) else {}
    text = lambda k: v[k] if isinstance(v.get(k), str) else ""
    way = OLD_WAYS.get(text("way"), text("way"))
    return {"size": text("size") if text("size") in (*SIZES, "unklar") else "", "way": way if way in WAYS else "", "wait": text("wait") if text("wait") in WAITS else "", "why": str(v.get("why", ""))}


def suffixes(cases: list[Case]) -> dict[str, str]:
    """Fall -> „ · STH_policy.999“, wenn ein anderer Fall denselben Titel hat. Der gespeicherte Titel bleibt, wie er ist."""
    groups: dict[str, list[Case]] = {}
    for c in cases:
        groups.setdefault(" ".join(c.title.split()).casefold(), []).append(c)
    out = {}
    for group in groups.values():
        for c in group if len(group) > 1 else ():
            only = [v for k, v in c.names.items() if not all(k in o.names for o in group)]      # was ihn von den anderen unterscheidet
            if name := next(iter(only or c.names.values()), ""):
                out[c.id] = f" · {name}"
    return out


def _words(text: str) -> frozenset:
    return frozenset(w.lower().rstrip(".") for w in re.findall(r"[A-Za-z]\w*_[\w.]*", text))


class CaseIndex:
    """Merkt sich gelesene Fälle, bis sich ihre Datei ändert."""

    def __init__(self, folder: Path):
        self.folder = Path(folder)
        self._seen: dict[Path, tuple[tuple[int, int], Case]] = {}

    def read(self, f: Path) -> Case | None:
        try:
            stamp = (st := f.stat()).st_mtime_ns, st.st_size        # zweimal kurz hintereinander gespeichert: dieselbe Zeit
            if self._seen.get(f, (None,))[0] != stamp:
                d = json.loads(f.read_text(encoding="utf-8"))
                import devtalk                               # erst hier: Alle brauchen dieses Modul
                import followup
                import glance
                import proof
                import retested
                sent = str(d.get("status", "")), str(d.get("link", ""))
                unproven = proof.unproven(str(d.get("auto") or ""), *sent, proof.of(d))
                own, forum = titles(d.get("bugreport", {}))
                title = own or d.get("title") or f.stem
                what = str(d.get("bugreport", {}).get("vars", {}).get("what_where", ""))
                self._seen[f] = (stamp, Case(f.stem, title, d.get("status", ""), d.get("link", ""), d.get("verdict", ""),
                                             case_names(d), f,
                                             d.get("retested") or d.get("bugreport", {}).get("vars", {}).get("mod_version", ""),
                                             case_files(d), what.startswith("localisation/"),
                                             d.get("bugreport", {}).get("edition", ""),
                                             result=d["result"] if d.get("result") in RESULTS else result_of(d.get("analysis", ""), d.get("verdict", "")),
                                             **triage_of(d.get("triage")), described=bool(d.get("desc", "").strip()), hard=bool(d.get("complex")), unproven=unproven, proof=proof.of(d), held=unproven and not proof.of(d), new_game=bool(d.get("new_game")), begun=str(d.get("bugreport", {}).get("vars", {}).get("save_start_version") or "").strip(), empire=" ".join(str(d.get("bugreport", {}).get("vars", {}).get("empire") or "").split())[:120], suggestion=str(d.get("suggestion") or ""), auto=d.get("auto", ""), forum=forum, tags=tuple(tags_of(d.get("bugreport", {})) or ()), level=glance.level(d), level_word=glance.word(d), asked=devtalk.waiting(d.get("dialog")), talks=len(devtalk.clean(d.get("dialog"))), due=len(d["due"]["names"]) if isinstance(d.get("due"), dict) and isinstance(d["due"].get("names"), list) and d["due"].get("done") is not True else 0, **followup.count(d.get("adds"), sent[1]), tally=retested.tally(d.get("retests")), report=str(d.get("report") or ""), sent=d.get("sent") is True, belongs=str(d.get("belongs") or ""),
                                             into=str(d["merged_into"].get("title", "")) if isinstance(d.get("merged_into"), dict) else "", words=_words(f"{title}\n{forum}\n{d.get('desc', '')}\n{d.get('terms', '')}")))
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            return None
        return self._seen[f][1]

    def stamp(self) -> frozenset:
        """Woran man merkt, dass sich im Ordner etwas geändert hat. Gelesen wird dafür kein Fall."""
        out = set()
        for d in (self.folder, self.folder / "_archiv"):
            try:
                with os.scandir(d) as found:
                    out |= {(e.path, (st := e.stat()).st_mtime_ns, st.st_size) for e in found if e.name.endswith(".json")}
            except OSError:                                  # gibt es nicht
                pass
        return frozenset(out)

    def all(self) -> list[Case]:
        files = list(self.folder.glob("*.json")) + list((self.folder / "_archiv").glob("*.json"))
        return [c for f in sorted(files, key=lambda f: f.stem, reverse=True) if (c := self.read(f))]


def earlier(names: dict[str, str], cases: list[Case], own_id: str) -> list[tuple[Case, list[str]]]:
    """Andere Fälle zum selben Event oder Schlüssel, gemeldete zuerst, dann neueste."""
    found = [(c, [names[n] for n in names if n in c.names]) for c in cases if c.id != own_id]
    return sorted((x for x in found if x[1]), key=lambda x: x[0].status in UNSENT)


def earlier_text(found: list[tuple[Case, list[str]]], limit: int = 3) -> str:
    """Eine Zeile je früherem Fall."""
    lines = [f"Schon gemeldet? {', '.join(same[:3])}: Fall vom {c.day} – {c.title[:60]} ({c.status or 'ohne Status'})"
             for c, same in found[:limit]]
    return "\n".join(lines + ([more_cases(len(found) - limit)] if len(found) > limit else []))


def more_cases(n: int) -> str:
    return "… und 1 weiterer Fall" if n == 1 else f"… und {n} weitere Fälle"


def delete_question(cases: list[Case], limit: int = 10, more: dict[str, str] | None = None) -> str:
    """Rückfrage vor dem Löschen: Titel aller Fälle, mit deutlicher Warnung bei gemeldeten."""
    known = [c for c in cases if c.link or c.status not in UNSENT]
    lines = ["Diese Fälle in den Papierkorb legen?", ""]
    lines += [f"• {c.day} – {c.title[:70]}{(more or {}).get(c.id, '')}" + (f"  [{tr(c.status)}]" if c.status else "") for c in cases[:limit]]
    lines += [more_cases(len(cases) - limit)] if len(cases) > limit else []
    if known:
        lines += ["", f"⚠ ACHTUNG: Davon schon gemeldet: {len(known)}.",
                  "Der Link zum Beitrag geht verloren, und „Bitte nachtesten?“ und „Schon gemeldet?“ kennen den Fall nicht mehr.",
                  "Besser: ins Archiv."]
    return "\n".join(lines + ["", "Mit gelöscht wird der Fallordner mit den Kopien der Bilder und Spielstände.",
                              "Debug-Protokoll und Bugreport-Ordner bleiben."])


EVENT_KEY = re.compile(r"^([A-Za-z]\w*\.\d+)(?:\.|_|$)")


def event_candidates(hits: list, known, limit: int = 5) -> list[tuple[str, str]]:
    """Events, zu denen die Suchtreffer gehören: (Event-ID, gefundener Text), beste zuerst. known: Name -> bool."""
    out: dict[str, str] = {}
    for h in hits:
        m = EVENT_KEY.match(h.key)
        if m and m.group(1) not in out and known(m.group(1)):
            out[m.group(1)] = "" if h.art == "Event" else re.sub(r"^(?:EN|DE): ", "", h.text)[:80]
    return list(out.items())[:limit]


# --------------------------------------------------------------------------
# Ampel
# --------------------------------------------------------------------------

STEPS = re.compile(r"^\s*(?:1[.)]|step 1\b)|\bsteps\b|\breproduc|\bnachstell|\bschritte?\b", re.I | re.M)


def checklist(r: rp.Report, german: list[str], found: list | None = None, beginner: bool = False, hardware: bool = False,
              needs: set[str] | None = None, crash: bool = False, ai: bool = True) -> tuple[str, list[str]]:
    """(Farbe, Hinweise). rot = so nicht melden, gelb = besser ergänzen, grün = fertig. german: noch deutsche Zeilen. needs: siehe kinds.NEEDS.
    crash: Es geht um einen Absturz, aber der Bericht von Stellaris fehlt noch. ai: Gibt es in dieser Stufe das Übersetzen mit KI?"""
    needs = {"save", "shot", "steps"} if needs is None else needs
    red, yellow = [], []
    loc = r.what_where.startswith("localisation/")          # Textkorrekturen brauchen keinen Spielstand
    if not r.title.strip():
        red.append("Titel fehlt")
    if not r.problem.strip():
        red.append("Problem fehlt")
    if not r.mod_version.strip():
        red.append("Mod-Version fehlt")
    if crash:
        red.append("Absturzbericht von Stellaris fehlt: „💥 Stellaris-Absturz anhängen“ klicken. Hat Stellaris keinen angelegt, „Es gibt keinen Absturzbericht“ ankreuzen")
    if german:
        red.append("Noch deutsch. Das Forum ist englisch, bitte umschreiben. Texte aus dem Spiel in Anführungszeichen dürfen bleiben:"
                   if beginner or not ai else
                   "Noch deutsch (Forum ist englisch) – „🌐 Felder ins Englische“ klicken oder anpassen. Spieltexte in „…“ dürfen "
                   "deutsch bleiben:")
        red += [f"    {g}" for g in german[:4]]
    if not loc:
        if not r.game_version.strip():
            yellow.append("Spielversion fehlt")
        if "save" in needs and not r.saves:
            yellow.append("Spielstand fehlt")
        if "shot" in needs and not r.screenshots:
            yellow.append("Screenshot fehlt")
        if "log" in needs and not r.logs and r.game_mode != "multi":
            yellow.append("error.log fehlt")
        if r.game_mode == "multi" and not r.logs and needs & {"steps", "log"}:
            yellow.append("error.log fehlt. Im Mehrspieler gibt es keine Konsole und damit keine Event-ID, das Log hilft dort am meisten")
        if "steps" in needs and not r.recent_action.strip() and not STEPS.search(r.problem):
            yellow.append("Schritte zum Nachstellen fehlen: „Letzte Aktion“ ausfüllen oder im Problem nummerieren (1., 2., …)")
    if hardware and not r.gpu.strip():
        yellow.append("Grafikkarte fehlt. Hat der PC mehrere, bitte die wählen, auf der Stellaris läuft")
    if r.is_short() and not r.summary.strip() and not beginner:
        yellow.append("Beitrag ist gekürzt: Kurzfassung ausfüllen")
    if found:
        yellow += earlier_text(found).split("\n")
    return ("rot" if red else "gelb" if yellow else "grün"), red + yellow

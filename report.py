"""
Bugreport für die STNH-Foren (Beta und öffentlich) auf Discord zusammenbauen (ohne Bot, ohne externe Dienste).

Vorlage des Forums:
  Titel:  [MOD-VERSION] - Kurzer Titel
  Inhalt: What/Where, Map, Year, Empire, letzte Aktion, letztes Event, Screenshots, Save + error.log
Discord-Grenzen: Thread-Titel 100 Zeichen, Nachricht 2000 Zeichen (ohne Nitro) -> lange Berichte werden geteilt.
"""
from __future__ import annotations

import functools
import json
import re
import shutil
import time
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import cleansave
import guard

DISCORD_LIMIT = 2000      # je Nachricht, Leerzeichen und Zeilenumbrüche zählen mit
MSG_LIMIT = 1985          # etwas Luft unter 2000
TITLE_LIMIT = 100
MAX_FILES = 10            # Anhänge je Nachricht
DETAILS = "report_details.md"   # voller Bericht als Anhang, wenn der Beitrag gekürzt ist


# --------------------------------------------------------------------------
# Spielstand und Versionen
# --------------------------------------------------------------------------

@dataclass
class SaveInfo:
    path: Path
    version: str = ""
    date: str = ""
    name: str = ""
    mods: list[str] = field(default_factory=list)
    size_mb: float = 0.0
    run: str = ""               # „2“ beim zweiten Durchgang mit demselben Reich

    @property
    def game_mode(self) -> str:
        """„multi“ oder „single“, leer wenn der Spielstand nicht lesbar war. Das Spiel nennt jede Mehrspieler-Partie „mp_<Reich>“."""
        return "" if not self.name else "multi" if self.name.startswith("mp_") else "single"

    @property
    def year(self) -> str:
        return self.date.split(".")[0] if self.date else ""

    @property
    def empire(self) -> str:
        # Speichername enthält oft Schlüssel wie "empire_star navy_size A…" -> nur lesbare Teile behalten
        name = self.name.removeprefix("mp_")
        parts = [p for p in name.split() if "_" not in p]
        return " ".join(parts).strip() or name.strip()

    @property
    def realm(self) -> str:
        """Das Reich für den Bericht: ohne die Nummer des Durchgangs, die gehört nicht zum Namen."""
        name = self.empire
        return name.removesuffix(" " + self.run).rstrip() if self.run else name


def clean_game_text(s: str) -> str:
    """Steuerzeichen aus Spieltexten entfernen: \x13symbol\x13 (Symbole), \x11X … \x11! (Farben), §X, £icon£."""
    s = re.sub(r"\x13[^\x13]*\x13", "", s)
    s = re.sub(r"\x11.", "", s)
    s = re.sub(r"§.|£[^£\s]*£", "", s)
    s = "".join(ch for ch in s if ch >= " " or ch == "\n")
    return re.sub(r"[ \t]{2,}", " ", s).strip()


def read_save(path: Path) -> SaveInfo:
    info = SaveInfo(path=path, size_mb=round(path.stat().st_size / 1_048_576, 2))
    try:
        with zipfile.ZipFile(path) as z:
            meta = guard.member(z, "meta", guard.SMALL).decode("utf-8", "replace")
    except (OSError, KeyError, zipfile.BadZipFile):
        return info
    for key in ("version", "date", "name"):
        m = re.search(rf'^{key}="([^"]*)"', meta, re.M)
        if m:
            setattr(info, key, clean_game_text(m.group(1)))
            if key == "name" and (n := re.search(r"\x11!\s*(\d+)\s*$", m.group(1))):       # hinter dem Ende des farbigen Namens. „Sektor 7“ hat sie davor
                info.run = n.group(1)
    m = re.search(r"mods=\s*\{([^}]*)\}", meta)
    if m:
        info.mods = re.findall(r'"([^"]+)"', m.group(1))
    return info


def newest_saves(save_root: Path, n: int = 5) -> list[Path]:
    if not save_root.is_dir():
        return []
    return sorted(save_root.rglob("*.sav"), key=lambda p: p.stat().st_mtime, reverse=True)[:n]


def game_version(game_root: Path) -> str:
    try:
        data = json.loads((game_root / "launcher-settings.json").read_text(encoding="utf-8"))
        return data.get("rawVersion") or data.get("version", "")
    except (OSError, ValueError):
        return ""


def mod_hash(beta_version: str) -> str:
    """'NX 1902 … Closed Beta (2f84d094)' -> '2f84d094'"""
    m = re.search(r"\(([0-9a-f]{6,12})\)", beta_version)
    return m.group(1) if m else beta_version


# --------------------------------------------------------------------------
# Bericht
# --------------------------------------------------------------------------

UNPROVEN = "**Unconfirmed suspicion:** found automatically, nobody has seen it in the game yet."
EDITIONS = {"beta": "Beta", "public": "Public (Steam Workshop)"}
GAME_MODES = {"single": "Singleplayer", "multi": "Multiplayer"}
FORUMS = {"beta": "https://discord.com/channels/265897918752489472/1090930319730933791",        # stnh-beta-forum
          "public": "https://discord.com/channels/265897918752489472/1086291862945546300"}      # stnh_bugs_forum
INVITE = "https://discord.gg/pdg"                                                               # Server der Mod, von Spock genannt


def box(text: str) -> str:
    """Als Kasten (Codeblock)."""
    text = text.strip()
    if "```" in text or "**" in text:                            # Markdown (Listen, fett) nicht einsperren
        return text
    return "```\n" + re.sub(r"`([^`\n]+)`", r"\1", text) + "\n```"        # `x` wäre im Kasten sichtbar


@dataclass
class Report:
    title: str = ""
    mod_version: str = ""
    edition: str = ""           # beta oder public, leer bei Fällen aus älteren Versionen
    game_version: str = ""
    game_mode: str = ""         # single oder multi, leer = nicht angegeben
    save_start_version: str = ""
    system: str = ""            # Betriebssystem, siehe osinfo.py
    store: str = ""             # woher das Spiel stammt, siehe locate.store
    gpu: str = ""               # Grafikkarte mit Treiber und Arbeitsspeicher, siehe hardware.py; leer = nicht im Bericht
    ram: str = ""
    what_where: str = ""
    map: str = ""
    year: str = ""
    empire: str = ""
    recent_action: str = ""
    recent_event: str = ""
    summary: str = ""           # Kurzfassung oder Frage an die Entwickler, steht immer ungekürzt oben
    problem: str = ""
    cause: str = ""
    fix: str = ""
    fix_tested: bool = False
    area: str = ""
    saves: list[Path] = field(default_factory=list)
    files: list[Path] = field(default_factory=list)      # weitere Anhänge (z. B. CSV einer Sammelmeldung)
    save_links: dict[Path, str] = field(default_factory=dict)       # Spielstand -> Beitrag, in dem er schon steckt; wird nicht noch einmal hochgeladen
    screenshots: list[Path] = field(default_factory=list)
    logs: list[Path] = field(default_factory=list)
    excerpts: dict[str, str] = field(default_factory=dict)  # Textanhänge, z. B. game.log-Auszug
    no_crash: bool = False                                  # Absturz, aber Stellaris hat keinen Bericht angelegt
    unproven: bool = False                                  # Verdacht des Werkzeugs, den noch niemand bestätigt hat (proof.py)
    guessed: bool = False                                   # Ursache stammt von einer KI und ist nicht gegengeprüft
    boxed: bool = True                                      # Problem und Ursache als Kasten (Codeblock)
    short: bool = False                                     # langer Bericht: eine Nachricht, der Rest als Datei

    @property
    def pictures(self) -> dict[Path, str]:
        """Unter diesen Namen gehen die Bilder hinaus."""
        return cleansave.neutral([*self.screenshots, *self.files])

    def full_title(self) -> str:
        t = f"[{self.mod_version}] - {self.title.strip()}" if self.mod_version else self.title.strip()
        return t[:TITLE_LIMIT]

    def _head(self) -> list[str]:
        def line(label, value):
            return f"**{label}:** {value}" if value and value.strip() else None

        head = [
            line("Game Version", self.game_version),
            line("Savegame-Start-Version", self.save_start_version),
            line("Report-Version", self.mod_version),
            line("Mod Edition", EDITIONS.get(self.edition, "")),
            line("Game Mode", GAME_MODES.get(self.game_mode, "")),
            line("OS", self.system),
            line("Store", self.store),
            line("Graphics", self.gpu),
            line("RAM", self.ram),
            line("Crash report", "No crash report was created" if self.no_crash else ""),
            line("Area", self.area),
            line("Empire / Year / Map", " / ".join(x for x in (clean_game_text(self.empire), self.year, self.map) if x)),
            line("What / Where", self.what_where),
            line("Recent action", self.recent_action),
            line("Recent event", f"`{self.recent_event}`" if self.recent_event and " " not in self.recent_event
                 else self.recent_event),
        ]
        return ([UNPROVEN] if self.unproven else []) + [h for h in head if h]

    @property
    def cause_head(self) -> str:
        return "Possible cause (assumption by an AI, not verified)" if self.guessed else "Possible cause"

    def _box(self, text: str) -> str:
        return box(text) if self.boxed else text.strip()

    def _fix(self) -> list[str]:
        if not self.fix.strip():
            return []
        tag = "tested in a local patch mod" if self.fix_tested else "untested"
        fix = self.fix.strip()
        if "```" not in fix:
            fix = f"```txt\n{fix}\n```"
        return ["", f"**Suggested fix** ({tag})", fix]

    def _summary(self) -> list[str]:
        return ["", "**Summary / question to the devs**", self.summary.strip()] if self.summary.strip() else []

    def _attachments(self, *extra: str) -> list[str]:
        att = [f"`{n}`" for n in extra]
        if new := [p for p in self.saves if p not in self.save_links]:
            att.append("save " + ", ".join(f"`{p.name}`" for p in new))
        if self.logs:
            att.append(", ".join(f"`{p.name}`" for p in self.logs))
        if self.files:
            names = self.pictures
            att.append(", ".join(f"`{names.get(p, p.name)}`" for p in self.files))
        if self.excerpts:
            att.append(", ".join(f"`{n}`" for n in self.excerpts))
        if self.screenshots:
            att.append(f"{len(self.screenshots)} screenshot(s)")
        linked = [f"**Save:** `{p.name}` is the same file as in {self.save_links[p]}" for p in self.saves if p in self.save_links]
        return ([""] if att or linked else []) + (["**Attachments:** " + "; ".join(att)] if att else []) + linked

    def body(self) -> str:
        """Vollständiger Bericht."""
        out = self._head() + self._summary()
        if self.problem.strip():
            out += ["", "**Problem**", self._box(self.problem)]
        if self.cause.strip():
            out += ["", f"**{self.cause_head}**", self._box(self.cause)]
        return _clean("\n".join(out + self._fix() + self._attachments()))

    def is_short(self) -> bool:
        """Gekürzt wird nur, wenn der volle Bericht nicht in eine Nachricht passt – und die gekürzte Fassung schon."""
        return self.short and len(split_message(self.body())) > 1 and msg_len(self.short_body()) <= MSG_LIMIT

    def short_body(self) -> str:
        """Eine Nachricht: Kopf, Kurzfassung und Hinweis auf die Lösung immer, Problem und Ursache, soweit Platz ist.
        Alles Übrige steht in DETAILS."""
        head, att = self._head() + self._summary(), self._attachments(DETAILS)
        note = f"*Shortened – full report in `{DETAILS}`.*"
        room = MSG_LIMIT - msg_len("\n".join(head + ["", note] + att)) - 10
        # Platz für die Lösung vorab freihalten: eine kurze ganz, sonst den Hinweis, wo sie steht
        fix = self._fix()
        hint = ["", f"{fix[1]}: see `{DETAILS}`"] if fix else []
        size = msg_len("\n".join(fix)) + 1
        held = size if fix and size <= room // 4 else msg_len("\n".join(hint)) + 1 if fix else 0
        room -= held
        # Problem zuerst; die Ursache bekommt mindestens ein Drittel, wenn beide zu lang sind
        cause_len = msg_len(self._box(self.cause)) + len(self.cause_head) + 11 if self.cause.strip() else 0
        out: list[str] = []
        for label, text, keep in (("Problem", self.problem, min(cause_len, room // 3)), (self.cause_head, self.cause, 0)):
            if text.strip():
                block = _shorten(text, room - keep - len(label) - 8, self._box)
                if block:
                    out += ["", f"**{label}**", block]
                    room -= msg_len(block) + len(label) + 8
        if fix:
            out += fix if size <= room + held else hint      # halber Code hilft niemandem: ganz oder gar nicht
        return _clean("\n".join(head + out + ["", note] + att))

    def parts(self) -> list[str]:
        return split_message(self.short_body() if self.is_short() else self.body())

    def search_words(self) -> str:
        """Stichworte für die Duplikat-Suche im Forum."""
        words = re.findall(r"[A-Za-z][\w\-]{3,}", self.title + " " + self.recent_event)
        return " ".join(dict.fromkeys(words))


def _clean(text: str) -> str:
    return "".join(ch for ch in text.strip() if ch >= " " or ch in "\n\t")   # keine Steuerzeichen nach Discord


def _shorten(text: str, limit: int, wrap) -> str:
    """Text so weit übernehmen, dass wrap(Text) höchstens limit lang ist – möglichst bis zu einem Satz- oder Zeilenende."""
    text = text.strip()
    if msg_len(wrap(text)) <= limit:
        return wrap(text)
    text = text.replace("```", "")                           # ein abgeschnittener Codeblock bliebe offen
    room = limit - (msg_len(wrap("x")) - 1) - 2
    if room < 40:
        return ""
    cut = text[:room]
    while msg_len(cut) > room:                               # Emojis zählen doppelt
        cut = cut[:-1]
    ends = [m.end() for m in re.finditer(r"[.!?](?=\s)|\n", cut)]
    stop = ends[-1] if ends and ends[-1] >= room // 2 else cut.rfind(" ")
    return wrap((cut[:stop] if stop > 0 else cut).rstrip() + " …")


def msg_len(text: str) -> int:
    """Länge, wie Discord sie zählt: Leerzeichen und Zeilenumbrüche zählen mit, die meisten Emojis doppelt."""
    return len(text.encode("utf-16-le")) // 2


def _long_lines(line: str, limit: int) -> list[str]:
    """Überlange Zeile an Leerzeichen zerlegen."""
    out = []
    while msg_len(line) > limit:
        cut = line.rfind(" ", 1, limit // 2)
        cut = cut if cut > 0 else limit // 2
        out.append(line[:cut])
        line = line[cut:].lstrip()
    return out + [line]


@functools.lru_cache(maxsize=8)
def _split(text: str, limit: int) -> tuple[str, ...]:
    """So wenige Nachrichten wie möglich; bei gleicher Zahl an der günstigsten Stelle trennen."""
    room = limit - 12                                  # Platz für die Zählung „*(10/12)*“ und den Umbruch davor
    lines = [p for l in text.split("\n") for p in _long_lines(l, room - 60)]
    n = len(lines)
    fence, opened = [""], ""                           # fence[i]: Kopf des Codeblocks, der vor Zeile i offen ist
    for l in lines:
        if l.lstrip().startswith("```") and l.count("```") % 2:
            opened = "" if opened else l.strip()
        fence.append(opened)
    size = [msg_len(l) + 1 for l in lines]

    def bad(i: int) -> int:
        """Wie ungünstig ist eine Trennung vor Zeile i?"""
        prev = next((lines[k] for k in range(i - 1, -1, -1) if lines[k].strip()), "").strip()
        score = 0 if not lines[i].strip() or not lines[i - 1].strip() else 4
        if fence[i]:
            score += 30                                # mitten im Codeblock
        elif lines[i].startswith("|") and lines[i - 1].startswith("|"):
            score += 25                                # mitten in einer Tabelle
        if prev.endswith(":") or re.fullmatch(r"\*\*[^*]+\*\*(?: \(.*\))?|#+ .*", prev):
            score += 20                                # Überschrift bliebe allein stehen
        return score

    best: list[tuple[int, int, int]] = [(0, 0, 0)] + [(10 ** 9, 0, 0)] * n   # (Nachrichten, Strafe, Anfang)
    for i in range(n):
        if best[i][0] >= 10 ** 9:
            continue
        used = len(fence[i]) + 1 if fence[i] else 0
        cost = best[i][1] + (bad(i) if i else 0)
        for j in range(i + 1, n + 1):
            used += size[j - 1]
            if used + (4 if fence[j] else 0) > room:
                if used > room:
                    break
                continue
            best[j] = min(best[j], (best[i][0] + 1, cost, i))
    cuts, j = [], n
    while j > 0:
        cuts.append((best[j][2], j))
        j = best[j][2]
    parts = []
    for i, j in reversed(cuts):
        p = "\n".join(lines[i:j]).strip("\n")
        parts.append((fence[i] + "\n" if fence[i] else "") + p + ("\n```" if fence[j] else ""))
    parts = [p for p in parts if p.strip()]
    return tuple(f"{p}\n*({k}/{len(parts)})*" for k, p in enumerate(parts, 1))


def split_message(text: str, limit: int = MSG_LIMIT) -> list[str]:
    """Bericht auf Discord-Nachrichten verteilen. Codeblöcke werden geschlossen und neu geöffnet."""
    chunks = re.split(r"(```.*?```)", text, flags=re.S)       # überflüssige Leerzeichen/-zeilen nur außerhalb von Code
    text = "".join(c if k % 2 else re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]+\n", "\n", c)) for k, c in enumerate(chunks)).strip()
    return [text] if msg_len(text) <= limit else list(_split(text, limit))


def make_package(report: Report, base: Path, clean=None, left: list[Path] | None = None) -> Path:
    """Legt einen Ordner mit Text und allen Anhängen an (zum Hineinziehen in Discord).
    clean(Pfad) bereinigt jede Datei im Paket, die Originale bleiben unberührt. Spielstände gehen immer nur ohne Spielernamen mit.
    left: dort stehen danach die Spielstände, die nicht dabei sind, weil sich die Namen nicht sicher herausnehmen ließen."""
    slug = re.sub(r"[^\w\-]+", "_", report.title.strip())[:40].strip("_") or "bugreport"
    name = f"{time.strftime('%Y-%m-%d_%H%M')}_{slug}"
    folder, n = base / name, 1
    while folder.exists():                             # nie in einen alten Ordner: dort lägen auch entfernte Dateien
        n += 1
        folder = base / f"{name}_{n}"
    folder.mkdir(parents=True)
    text = ["TITEL:", report.full_title(), "", "SUCHWÖRTER (Duplikat-Suche):", report.search_words(), ""]
    for i, p in enumerate(report.parts(), 1):
        text += [f"===== NACHRICHT {i} =====", p, ""]
    (folder / "bugreport.txt").write_text("\n".join(text), encoding="utf-8")
    names = report.pictures
    for src in [p for p in report.saves if p not in report.save_links] + report.screenshots + report.files:
        if not src.is_file():
            continue
        if src in names:
            shutil.copy2(src, folder / names[src])
            continue
        if src.suffix.lower() == ".zip" and not cleansave.bare(src):      # ein Spielstand mit Namen, nur anders verpackt
            if left is not None:
                left.append(src)
            continue
        if src.suffix.lower() != ".sav":
            shutil.copy2(src, folder / src.name)
            continue
        try:
            cleansave.copy(src, folder / src.name)
        except cleansave.Unknown:
            if left is not None:
                left.append(src)
    if report.is_short():
        (folder / DETAILS).write_text(f"# {report.full_title()}\n\n{report.body()}\n", encoding="utf-8")
    for name, text in report.excerpts.items():
        (folder / name).write_text(text, encoding="utf-8")
    for src in report.logs:
        if src.is_file():
            name = src.name if src.name != "error.log" else f"error_{time.strftime('%Y-%m-%d_%H%M')}.log"
            shutil.copy2(src, folder / name)
    for f in folder.iterdir() if clean else ():
        clean(f)
    return folder


def attachments(folder: Path) -> list[Path]:
    """Was in Discord angehängt wird: alles im Paket außer bugreport.txt (der Text steht ja im Beitrag).
    Bilder und Bericht zuerst, damit sie bei mehr als MAX_FILES Dateien auf jeden Fall dabei sind."""
    first = {".md": 0, ".png": 1, ".jpg": 1, ".jpeg": 1, ".webp": 1, ".sav": 2}
    files = [p for p in folder.iterdir() if p.is_file() and p.name != "bugreport.txt"]
    return sorted(files, key=lambda p: (first.get(p.suffix.lower(), 3), p.name.lower()))


GERMAN_HINTS = re.compile(r"[äöüß]|\b(der|die|das|des|dem|den|und|nicht|ist|wird|wurde|eine?n?|mit|auf|für|bei|von|im|zu|fehlt|zerstört|ende)\b", re.I)


def german_left(text: str) -> list[str]:
    """Zeilen außerhalb von Codeblöcken, die noch deutsch aussehen (für den englischen Forumsbeitrag)."""
    out, in_code = [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        free = re.sub(r"`[^`]*`|„[^“”]*[“”]|»[^«]*«|“[^”]*”|\"[^\"]*\"", "", line)     # zitierte Spieltexte dürfen deutsch sein
        if not in_code and len(GERMAN_HINTS.findall(free)) >= 2:
            out.append(line.strip()[:80])
    return out


def guess_area(paths: list[str], areas: dict[str, str]) -> str:
    """Zuständigkeit aus den betroffenen Dateien raten."""
    text = " ".join(paths).lower()
    def pick(key):
        return f"{key} ({areas[key]})" if key in areas else ""
    if "localisation" in text or "loc" in text.split():
        return pick("loc")
    if "/models/" in text or ".mesh" in text or ".asset" in text:
        return pick("3d")
    if "interface/" in text or "gfx/" in text or ".gui" in text:
        return pick("2d/submods")
    if "events/" in text or "common/" in text:
        return pick("events/code")
    return ""

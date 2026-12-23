"""
Bugreport für das STNH-Beta-Forum auf Discord zusammenbauen (ohne Bot, ohne externe Dienste).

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

DISCORD_LIMIT = 2000      # je Nachricht, Leerzeichen und Zeilenumbrüche zählen mit
MSG_LIMIT = 1985          # etwas Luft unter 2000
TITLE_LIMIT = 100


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

    @property
    def year(self) -> str:
        return self.date.split(".")[0] if self.date else ""

    @property
    def empire(self) -> str:
        # Speichername enthält oft Schlüssel wie "empire_star navy_size A…" -> nur lesbare Teile behalten
        parts = [p for p in self.name.split() if "_" not in p]
        return " ".join(parts).strip() or self.name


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
            meta = z.read("meta").decode("utf-8", "replace")
    except (OSError, KeyError, zipfile.BadZipFile):
        return info
    for key in ("version", "date", "name"):
        m = re.search(rf'^{key}="([^"]*)"', meta, re.M)
        if m:
            setattr(info, key, clean_game_text(m.group(1)))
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

@dataclass
class Report:
    title: str = ""
    mod_version: str = ""
    game_version: str = ""
    save_start_version: str = ""
    what_where: str = ""
    map: str = ""
    year: str = ""
    empire: str = ""
    recent_action: str = ""
    recent_event: str = ""
    problem: str = ""
    cause: str = ""
    fix: str = ""
    fix_tested: bool = False
    area: str = ""
    saves: list[Path] = field(default_factory=list)
    files: list[Path] = field(default_factory=list)      # weitere Anhänge (z. B. CSV einer Sammelmeldung)
    screenshots: list[Path] = field(default_factory=list)
    logs: list[Path] = field(default_factory=list)
    excerpts: dict[str, str] = field(default_factory=dict)  # Textanhänge, z. B. game.log-Auszug
    boxed: bool = True                                      # Problem und Ursache als Kasten (Codeblock)

    def full_title(self) -> str:
        t = f"[{self.mod_version}] - {self.title.strip()}" if self.mod_version else self.title.strip()
        return t[:TITLE_LIMIT]

    def body(self) -> str:
        def line(label, value):
            return f"**{label}:** {value}" if value and value.strip() else None

        head = [
            line("Game Version", self.game_version),
            line("Savegame-Start-Version", self.save_start_version),
            line("Report-Version", self.mod_version),
            line("Area", self.area),
            line("Empire / Year / Map", " / ".join(x for x in (clean_game_text(self.empire), self.year, self.map) if x)),
            line("What / Where", self.what_where),
            line("Recent action", self.recent_action),
            line("Recent event", f"`{self.recent_event}`" if self.recent_event and " " not in self.recent_event
                 else self.recent_event),
        ]
        out = [h for h in head if h]

        def box(text: str) -> str:
            text = text.strip()
            if not self.boxed or "```" in text or "**" in text:      # Markdown (Listen, fett) nicht einsperren
                return text
            return "```\n" + re.sub(r"`([^`\n]+)`", r"\1", text) + "\n```"   # `x` wäre im Kasten sichtbar
        if self.problem.strip():
            out += ["", "**Problem**", box(self.problem)]
        if self.cause.strip():
            out += ["", "**Possible cause**", box(self.cause)]
        if self.fix.strip():
            tag = "tested in a local patch mod" if self.fix_tested else "untested"
            fix = self.fix.strip()
            if "```" not in fix:
                fix = f"```txt\n{fix}\n```"
            out += ["", f"**Suggested fix** ({tag})", fix]
        att = []
        if self.saves:
            att.append("save " + ", ".join(f"`{p.name}`" for p in self.saves))
        if self.logs:
            att.append(", ".join(f"`{p.name}`" for p in self.logs))
        if self.files:
            att.append(", ".join(f"`{p.name}`" for p in self.files))
        if self.excerpts:
            att.append(", ".join(f"`{n}`" for n in self.excerpts))
        if self.screenshots:
            att.append(f"{len(self.screenshots)} screenshot(s)")
        if att:
            out += ["", "**Attachments:** " + "; ".join(att)]
        text = "\n".join(out).strip()
        return "".join(ch for ch in text if ch >= " " or ch in "\n\t")   # keine Steuerzeichen nach Discord

    def parts(self) -> list[str]:
        return split_message(self.body())

    def search_words(self) -> str:
        """Stichworte für die Duplikat-Suche im Forum."""
        words = re.findall(r"[A-Za-z][\w\-]{3,}", self.title + " " + self.recent_event)
        return " ".join(dict.fromkeys(words))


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


def make_package(report: Report, base: Path) -> Path:
    """Legt einen Ordner mit Text und allen Anhängen an (zum Hineinziehen in Discord)."""
    slug = re.sub(r"[^\w\-]+", "_", report.title.strip())[:40].strip("_") or "bugreport"
    folder = base / f"{time.strftime('%Y-%m-%d_%H%M')}_{slug}"
    folder.mkdir(parents=True, exist_ok=True)
    text = ["TITEL:", report.full_title(), "", "SUCHWÖRTER (Duplikat-Suche):", report.search_words(), ""]
    for i, p in enumerate(report.parts(), 1):
        text += [f"===== NACHRICHT {i} =====", p, ""]
    (folder / "bugreport.txt").write_text("\n".join(text), encoding="utf-8")
    for src in report.saves + report.screenshots + report.files:
        if src.is_file():
            shutil.copy2(src, folder / src.name)
    for name, text in report.excerpts.items():
        (folder / name).write_text(text, encoding="utf-8")
    for src in report.logs:
        if src.is_file():
            name = src.name if src.name != "error.log" else f"error_{time.strftime('%Y-%m-%d_%H%M')}.log"
            shutil.copy2(src, folder / name)
    return folder


GERMAN_HINTS = re.compile(r"[äöüß]|\b(der|die|das|des|dem|den|und|nicht|ist|wird|wurde|eine?n?|mit|auf|für|bei|von|im|zu|fehlt|zerstört|ende)\b", re.I)


def german_left(text: str) -> list[str]:
    """Zeilen außerhalb von Codeblöcken, die noch deutsch aussehen (für den englischen Forumsbeitrag)."""
    out, in_code = [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        free = re.sub(r"`[^`]*`|„[^“”]*[“”]|»[^«]*«", "", line)     # zitierte Spieltexte dürfen deutsch sein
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

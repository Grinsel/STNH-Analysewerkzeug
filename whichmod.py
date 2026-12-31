"""
Welcher der gefundenen Ordner von STNH ist was: veröffentlichte Fassung, Beta, zum Veröffentlichen oder Entwicklungsstand? Es wird nur gelesen.

  look      alle Ordner mit einem Vorschlag und dem Grund dafür
  sure      nur die, bei denen es feststeht. Nur sie übernimmt das Werkzeug von selbst
  unclear   muss der Mensch etwas dazu sagen?

Im Zweifel ist ein Ordner der Entwicklungsstand oder unbekannt, nie Beta oder öffentlich: Aus einer Beta entstehen Analysen und Berichte, der Entwicklungsstand ist aber nicht öffentlich.
Die Adresse eines Repos kommt hier nirgends vor. Verweisen in einem Git-Ordner auf einen anderen Rechner folgt das Werkzeug nicht (role.git_dir).
"""
from __future__ import annotations

import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import guard
import role

PUBLIC, BETA, RELEASE, DEV, UNKNOWN = "public", "beta", "release", "dev", ""
NAMES = {PUBLIC: "Veröffentlichte Fassung", BETA: "Beta", RELEASE: "Zum Veröffentlichen", DEV: "Entwicklungsstand", UNKNOWN: "Unbekannt"}
FOLDER = {PUBLIC: "mod_public", BETA: "mod_beta", RELEASE: "release_root", DEV: "dev_root"}      # Einstellung dazu
SHOP = "688086068"                               # STNH im Workshop
COMMITS = 10
VERSION = re.compile(r"(?=[a-f]*[0-9])[0-9a-f]{6,12}\b")      # so beginnen die Commits der Beta. Eine Ziffer muss dabei sein, sonst zählten auch Wörter wie „facade“

released, tested = {"287b59"}, set()             # bekannte Versionen der veröffentlichten Fassung und der Beta, siehe know
apart: dict[str, str] = {}                       # Ordner -> RELEASE oder DEV, aus den Einstellungen
_seen: dict[tuple, tuple] = {}                   # schon gelesene Verläufe


@dataclass(frozen=True)
class Found:
    root: Path
    kind: str
    sure: bool
    why: str
    version: str = ""
    when: float = 0.0


def know(public, beta=()) -> None:
    """Versionen, die das Berichte-Repo kennt."""
    released.update(public)
    tested.update(beta)


OPEN = "?"                                       # noch nicht gesagt, was es ist: gilt bis dahin als nicht öffentlich


def keep(cfg: dict) -> None:
    import locate
    import modlist
    apart.clear()
    apart.update({locate.key(p): kind or OPEN for p, kind in modlist.hidden(cfg)})


def set_apart(path) -> str:
    """Ist der Ordner nicht öffentlich eingetragen, oder liegt er in einem solchen? Ergebnis: seine Art, OPEN, wenn sie noch niemand gesagt hat."""
    import locate
    at = locate.key(path) + "/"
    return next((kind for p, kind in sorted(apart.items(), key=lambda x: x[1] != DEV) if at.startswith(p + "/")), UNKNOWN)


def far(path) -> bool:
    """Liegt das auf einem anderen Rechner? Dort sucht das Werkzeug nicht von selbst."""
    if not guard.near(path):
        return True
    drive = Path(path).drive
    if sys.platform != "win32" or not re.fullmatch(r"[A-Za-z]:", drive):
        return False
    import ctypes
    return ctypes.WinDLL("kernel32").GetDriveTypeW(drive + "\\") == 4


def version(root: Path) -> str:
    try:
        text = (root / "interface" / "frontend.gui").read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""
    m = re.search(r'name\s*=\s*"stnh_version".*?text\s*=\s*"([^"]+)"', text, re.S)
    m = re.search(r"[0-9a-f]{6,12}\b", m[1]) if m else None
    return m[0] if m else ""


def _history(root: Path) -> tuple[bool, list[tuple[str, float]]]:
    """(gibt es einen Git-Verlauf, [(Betreff, Zeit)] neueste zuerst). Nicht lesbar: leer."""
    if not (root / ".git").exists():
        return False, []
    try:
        at, conf = role.git_dir(root), role.git_config(root)
        if not at or not conf:
            return True, []
        head = (at / "HEAD").read_text(encoding="utf-8").strip()
        import modnews
        repo = modnews.Repo(conf.parent)
        sha = repo.ref(head[4:].strip()) if head.startswith("ref:") else head
        if (key := (str(at), sha)) not in _seen:             # der Commit, nicht der Name des Zweigs: Der bleibt nach einem Pull gleich
            _seen[key] = tuple((subject, when) for _, subject, when in repo.history(sha, COMMITS))
        return True, list(_seen[key])
    except Exception:  # noqa: BLE001 – ein fremdes oder kaputtes Repo: dann weiß man es eben nicht
        return True, []


def _shop_file(root: Path) -> bool:
    """Steht in der eigenen Datei der Mod die Nummer von STNH im Workshop? Die trägt der Launcher beim Hochladen ein."""
    try:
        return bool(re.search(rf'^\s*remote_file_id\s*=\s*"{SHOP}"', (root / "descriptor.mod").read_text(encoding="utf-8-sig", errors="replace"), re.M))
    except OSError:
        return False


def judge(root: Path) -> Found:
    import locate
    ver, (git, log) = version(root), _history(root)
    try:
        when = log[0][1] if log else (root / "interface" / "frontend.gui").stat().st_mtime
    except OSError:
        when = 0.0
    out = lambda kind, sure, why: Found(root, kind, sure, why, ver, when)
    if (kind := set_apart(root)) in (DEV, RELEASE):
        return out(kind, True, "So steht es in deinen Einstellungen.")
    if kind := locate.chosen.get(locate.key(root)):
        return out(kind, True, "So hast du es selbst festgelegt.")
    if locate.by_place(root) == locate.PUBLIC:
        return out(PUBLIC, True, "Liegt im Workshop von Steam.")
    if git:
        marked = [m[0] for subject, _ in log if (m := VERSION.match(subject))]
        if log and len(marked) == len(log) and (len(log) >= 3 or ver and marked[0][:6] == ver[:6]):
            return out(BETA, True, "Jeder Stand im Git-Verlauf ist mit einer Version der Mod beschriftet, so sieht die Beta aus.")
        if not log:
            return out(UNKNOWN, False, "Der Git-Verlauf ist nicht lesbar.")
        return out(DEV, False, "Der Git-Verlauf sieht nach laufender Arbeit aus, nicht nach der Beta.")
    if ver and ver in released:
        return out(PUBLIC, True, "Diese Version ist veröffentlicht.")
    if ver and ver in tested:
        return out(BETA, True, "Diese Version ist als Beta bekannt.")
    if _shop_file(root):
        return out(RELEASE, False, "Der Ordner gehört zum Eintrag im Workshop, die Version ist aber noch nicht als veröffentlicht bekannt.")
    return out(UNKNOWN, False, "Weder Git-Verlauf noch Version verraten, was es ist.")


def look(stellaris_docs: list[Path], extra: tuple = (), fresh: bool = False) -> list[Found]:
    """Sicheres zuerst. extra: eingetragene Ordner, die woanders liegen."""
    import locate
    if fresh:
        _seen.clear()
    order = [PUBLIC, BETA, RELEASE, DEV, UNKNOWN]
    rows, seen = [], set()
    for d in (*locate.candidates(stellaris_docs), *(Path(p) for p in extra if p)):
        if (k := locate.key(d)) not in seen:
            seen.add(k)
            rows.append(judge(d))
    return sorted(rows, key=lambda f: (order.index(f.kind), not f.sure, len(f.root.as_posix())))


def sure(rows: list[Found], kind: str) -> list[Path]:
    return [f.root for f in rows if f.sure and f.kind == kind]


def unclear(rows: list[Found]) -> bool:
    """Etwas ist nicht sicher, oder zwei Ordner sind dasselbe."""
    return any(not f.sure for f in rows) or any(len(sure(rows, k)) > 1 for k in (PUBLIC, BETA))


def day(when: float) -> str:
    return time.strftime("%d.%m.%Y %H:%M", time.localtime(when)) if when else ""

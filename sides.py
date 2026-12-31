"""
Zwei beliebige Fassungen der Mod nebeneinander: jede Seite ist ein Ordner, wie er daliegt, oder ein Stand aus einem Git-Verlauf. Es wird nur gelesen.

  found     alle Fassungen aus „Meine Fassungen der Mod“ (modlist.py), die es auf diesem PC gibt
  Source    eine Quelle mit ihren Ständen. Der erste ist der Ordner selbst, danach kommen die Zweige mit ihren letzten Commits
  Folder, Commit    eine Seite des Vergleichs, beide mit files() und text()
  differing Dateien, die sich unterscheiden. Verglichen wird die Prüfsumme, mit der auch Git arbeitet, und bei Texten der Inhalt ohne Zeilenenden
  summary   kurze Zusammenfassung zum Kopieren, englisch, für Discord
"""
from __future__ import annotations

import hashlib
import os
import re
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import locate
import modlist
import modnews
import role
import whichmod
from lang import tr

WORKSHOP, RELEASE, BETA, DEV = "workshop", "release", "beta", "dev"
NAMES = {WORKSHOP: "Workshop", RELEASE: "Zum Veröffentlichen", BETA: "Beta", DEV: "Entwicklungsstand"}
ENGLISH = {WORKSHOP: "Workshop", RELEASE: "release folder", BETA: "beta", DEV: "development"}
OF = {whichmod.PUBLIC: WORKSHOP, whichmod.BETA: BETA, whichmod.RELEASE: RELEASE, whichmod.DEV: DEV, whichmod.UNKNOWN: DEV}      # von wem noch niemand gesagt hat, was es ist, der gilt als Entwicklungsstand
OPEN = (WORKSHOP,)                                # nur das kann jeder sehen
VERSION = re.compile(r"^[0-9a-f]{6,12}\b")        # so beginnen die Commits der Beta: mit der Version der Mod
COMMITS = 30


@dataclass
class Stand:
    label: str                                   # wie er in der Auswahl steht
    sha: str = ""                                # leer = der Ordner, wie er daliegt
    short: str = ""                              # Mod-Version oder Datum, für Überschriften
    when: float = 0.0
    what: str = ""                               # Version oder das, was ein Entwickler dazu geschrieben hat


class Folder:
    """Der Ordner, wie er jetzt daliegt."""

    def __init__(self, root: Path):
        self.root, self._files = Path(root), None

    def files(self, say=lambda m: None) -> dict[str, str]:
        if self._files is None:
            self._files = {}
            for top in modnews.FOLDERS:
                for at, dirs, names in os.walk(self.root / top):
                    dirs[:] = [d for d in dirs if d != ".git"]
                    for n in names:
                        f = Path(at) / n
                        try:
                            data = f.read_bytes()
                        except OSError:
                            continue
                        self._files[f.relative_to(self.root).as_posix()] = blob(data)
                        if len(self._files) % 500 == 0:
                            say(f"Lese Dateien … {len(self._files)}")
        return self._files

    def text(self, path: str, blob: str = "") -> str:
        try:
            return (self.root / path).read_bytes().decode("utf-8-sig", "replace").replace("\r\n", "\n")
        except OSError:
            return ""


class Commit:
    """Ein Stand aus dem Git-Verlauf, gelesen ohne git.exe."""

    def __init__(self, repo: modnews.Repo, sha: str):
        self.repo, self.sha, self._files = repo, sha, None

    def files(self, say=lambda m: None) -> dict[str, str]:
        if self._files is None:
            self._files, root = {}, self.repo.root(self.sha)

            def walk(prefix: str, tree: str):
                for name, (is_dir, sha) in self.repo.tree(tree).items():
                    if is_dir:
                        walk(f"{prefix}/{name}", sha)
                    else:
                        self._files[f"{prefix}/{name}"] = sha
            for top in modnews.FOLDERS:
                if at := self.repo.sub(root, top):
                    say(f"Lese den Git-Verlauf … {top}")
                    walk(top, at)
        return self._files

    def text(self, path: str, blob: str = "") -> str:
        return self.repo.text(blob or self.files().get(path, ""))


def blob(data: bytes) -> str:
    """Prüfsumme, wie Git sie bildet."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def git_index(file: Path) -> dict[str, tuple[int, int, str]]:
    """Pfad -> (Zeit, Größe, Prüfsumme) beim letzten Auschecken. Leer bei einer Fassung, die das Werkzeug nicht kennt: dann werden die Dateien gelesen."""
    data = file.read_bytes()
    if data[:4] != b"DIRC" or int.from_bytes(data[4:8], "big") not in (2, 3):
        return {}
    out, i = {}, 12
    for _ in range(int.from_bytes(data[8:12], "big")):
        at = i + (64 if data[i + 60] & 0x40 else 62)
        end = data.index(b"\0", at)
        out[data[at:end].decode("utf-8", "replace")] = (int.from_bytes(data[i + 8:i + 12], "big"), int.from_bytes(data[i + 36:i + 40], "big"), data[i + 40:i + 60].hex())
        i += (end - i) // 8 * 8 + 8
    return out


def differing(a, b, say=lambda m: None) -> list[tuple[str, str, str]]:
    """[(Pfad, Prüfsumme links, Prüfsumme rechts)], leer, wenn es die Datei dort nicht gibt"""
    if isinstance(a, Commit) and isinstance(b, Commit) and (a.repo is b.repo or a.repo.d == b.repo.d):      # derselbe Verlauf: gleiche Ordner werden gar nicht erst gelesen
        return a.repo.changed_files(a.sha, b.sha)
    x, y = a.files(say), b.files(say)
    out = []
    for p in sorted(set(x) | set(y)):
        if x.get(p) == y.get(p) or p in x and p in y and p.lower().endswith(modnews.TEXT_EXT) and a.text(p) == b.text(p):      # nur andere Zeilenenden
            continue
        out.append((p, x.get(p, ""), y.get(p, "")))
    return out


@dataclass
class Source:
    key: str
    root: Path
    problem: str = ""                            # Git-Verlauf nicht lesbar
    name: str = ""                               # eigener Name aus der Liste, nur für den Bildschirm
    fact: whichmod.Found | None = None           # Version und Datum
    _repo: modnews.Repo | None = field(default=None, repr=False)

    @property
    def id(self) -> str:
        return locate.key(self.root)

    @property
    def when(self) -> float:
        return self.fact.when if self.fact else 0.0

    def label(self) -> str:
        """So steht sie zur Auswahl: Name, Version, Datum."""
        f = self.fact
        return " · ".join(x for x in (self.name or tr(NAMES[self.key]), f and f.version, f and f.when and time.strftime("%d.%m.%Y", time.localtime(f.when))) if x)

    @property
    def public(self) -> bool:
        return self.key in OPEN

    @property
    def repo(self) -> modnews.Repo | None:
        if self._repo is None and (f := role.git_config(self.root)):
            self._repo = modnews.Repo(f.parent)
        return self._repo

    def stands(self, others: bool = False) -> list[Stand]:
        """Zuerst der Verlauf, neueste oben. Am Schluss der Ordner selbst, ohne Git ist er der einzige. others: danach auch die anderen Zweige, soweit dort die Mod liegt."""
        out, seen = [], set()
        self.problem = ""
        try:
            for branch, sha in self._branches()[:None if others else 1]:
                for sha, subject, when in self.repo.history(sha, COMMITS):
                    if sha in seen or not self._is_mod(sha):
                        continue
                    seen.add(sha)
                    out.append(self._stand(sha, subject, when, branch))
        except Exception as exc:  # noqa: BLE001             # fremdes Repo: lieber der Ordner allein als gar nichts
            self.problem = f"Git-Verlauf nicht lesbar: {exc}"
        return out + [Stand(tr("Ordner, wie er jetzt ist"), "", self.version(), self.when)]

    def own_changes(self) -> bool | None:
        """Liegt im Ordner etwas anderes als im neuesten Commit? None: ließ sich nicht feststellen. Wie bei Git genügen Größe und Zeit, gelesen wird nur, was danach anders sein könnte."""
        try:
            want, known = Commit(self.repo, self.here()[1]).files(), git_index(role.git_dir(self.root) / "index")
            there: dict[str, os.stat_result] = {}
            for top in modnews.FOLDERS:
                walk = [self.root / top] if (self.root / top).is_dir() else []
                while walk:
                    for e in os.scandir(walk.pop()):
                        if e.is_dir():
                            walk.append(Path(e.path)) if e.name != ".git" else None
                        else:
                            there[Path(e.path).relative_to(self.root).as_posix()] = e.stat()
            if set(there) != set(want):
                return True
            written = (role.git_dir(self.root) / "index").stat().st_mtime
            for path, sha in want.items():
                st, ix = there[path], known.get(path)
                if ix == (int(st.st_mtime), st.st_size, sha) and st.st_mtime < written - 2:
                    continue
                data = (self.root / path).read_bytes()
                if sha not in (blob(data), blob(data.replace(b"\r\n", b"\n"))):
                    return True
            return False
        except Exception:  # noqa: BLE001 – fremdes Repo
            return None

    def _is_mod(self, sha: str) -> bool:
        """Liegt in diesem Commit überhaupt die Mod? Ein Repo kann auch Zweige mit ganz anderem enthalten."""
        top = self.repo.tree(self.repo.root(sha))
        return all(top.get(name, (False,))[0] for name in ("common", "events"))

    def at(self, sha: str) -> Stand | None:
        """Ein Stand, der nicht in der Liste steht, zum Beispiel ein älterer. None, wenn es ihn hier nicht gibt."""
        try:
            c = self.repo.commit(sha)
            return self._stand(sha, c["subject"], c["time"]) if self._is_mod(sha) else None
        except Exception:  # noqa: BLE001 – fremdes Repo
            return None

    def _stand(self, sha: str, subject: str, when: float, branch: str = "") -> Stand:
        day = time.strftime("%Y-%m-%d %H:%M", time.localtime(when))
        if self.key != DEV and VERSION.match(subject):
            return Stand(f"{subject[:12]}  ({day})", sha, subject[:12], when, subject[:12])
        what = f"{branch + ': ' if branch else ''}{subject[:60]}"
        return Stand(f"{day}  {what}", sha, day, when, what)      # Entwickler schreiben dorthin, was sie getan haben

    def _branches(self) -> list[tuple[str, str]]:
        if not self.repo:
            return []
        name, head = self.here()
        rest = [(n, s) for n, s in self.repo.branches().items() if s != head and n != name]
        return [(name, head), *rest]

    def here(self) -> tuple[str, str]:
        """Zweig und Commit, der im Ordner gerade ausgecheckt ist. Bei einem zweiten Arbeitsordner steht das nicht im Repo selbst."""
        if not (at := role.git_dir(self.root)):
            raise OSError(".git")
        ref = (at / "HEAD").read_text(encoding="utf-8").strip()
        if not ref.startswith("ref:"):
            return ref[:8], ref
        name = ref[4:].strip()
        return name.removeprefix("refs/heads/"), self.repo.ref(name)

    def version(self) -> str:
        """Version der Mod im Ordner. Beim Entwicklungsstand das Datum, seine Version sagt nichts."""
        import versions
        if self.fact:
            return self.fact.version if self.key != DEV and self.fact.version else time.strftime("%Y-%m-%d", time.localtime(self.fact.when)) if self.fact.when else ""
        try:
            return versions.recent_versions(self.root, 1)[0][0] if self.key == BETA and self.repo else ""
        except (IndexError, OSError):
            return ""

    def side(self, stand: Stand):
        return Commit(self.repo, stand.sha) if stand.sha else Folder(self.root)


def found(cfg: dict) -> list[Source]:
    """Die neueste zuerst, sobald look nachgesehen hat."""
    return [Source(OF[x["kind"]], Path(x["path"]), name=x["name"]) for x in modlist.rows(cfg) if x["kind"] != modlist.SKIP and (Path(x["path"]) / "common").is_dir()]


def look(sources: list[Source]) -> list[Source]:
    """Trägt Version und Datum ein, sortiert nach Datum und macht die Beschriftungen eindeutig. Dauert bei vielen Ordnern, darum neben dem Fenster."""
    for s in sources:
        s.fact = whichmod.judge(s.root)
    out, seen = sorted(sources, key=lambda s: -s.when), set()
    for s in out:
        n, name = 1, s.name
        while s.label() in seen:
            n += 1
            s.name = f"{name} ({n})"
        seen.add(s.label())
    return out


def title(source: Source, stand: Stand, english: bool = False) -> str:
    name = ENGLISH[source.key] if english else tr(NAMES[source.key])
    return f"{name} {stand.short}".strip()


def base(name: str) -> str:
    return re.sub(r" \(\d+\)$", "", name)


def touched(changes: list[modnews.Change], rows: list[dict]) -> list[tuple[dict, list[modnews.Change]]]:
    """Berichte aus dem Berichte-Repo, die eine geänderte Stelle nennen. rows: reposync.Store.links. Geändert heißt nicht behoben."""
    by: dict[str, list[modnews.Change]] = {}
    for c in changes:
        if c.state != "nur Kommentare/Leerzeichen" and c.kind != "Datei":
            by.setdefault(base(c.name).lower(), []).append(c)
    out, seen = [], set()
    for r in rows:
        if r["no"] in seen or r.get("kind") == "suggestion":
            continue
        if hit := [c for n in r.get("names") or () for c in by.get(n, ())]:
            seen.add(r["no"])
            out.append((r, hit))
    return sorted(out, key=lambda x: x[0]["no"])


def not_yet(changes: list[modnews.Change], between) -> set[int]:
    """Nummern der Änderungen, die auf dieser dritten Seite (der Beta) noch nicht so stehen: Die gibt es bisher nur in der Entwicklung."""
    texts: dict[str, dict[str, str]] = {}
    out = set()
    for i, c in enumerate(changes):
        if c.kind in ("Datei", "Karte"):
            continue
        if c.file not in texts:
            t = between.text(c.file)
            texts[c.file] = {m.group(1): m.group(2) for m in map(modnews.LOC.match, t.splitlines()) if m} if c.file.endswith(".yml") else modnews.definitions(t)
        if modnews._norm(texts[c.file].get(c.name, "")) != modnews._norm(c.new):
            out.add(i)
    return out


FIXED = ("in Entwicklung behoben", "bitte nachtesten", "teilweise behoben", "Tester sagt: behoben", "behoben")


def summary(changes: list[modnews.Change], old: str, new: str, reports, secret: tuple[str, ...] = (), only_dev: set[int] | None = None, english=lambda status: status, most: int = 12) -> str:
    """Englisch, für Discord. secret: welche der beiden Quellen nicht öffentlich sind. only_dev: siehe not_yet, None = nicht gefragt."""
    real = [(i, c) for i, c in enumerate(changes) if c.state != "nur Kommentare/Leerzeichen"]
    n = Counter(c.state for _, c in real)
    out = [f"**STNH: {old} → {new}**"]
    if secret:
        out.append(f"⚠ Not public: {', '.join(secret)}. Please do not post this in public channels.")
    out.append(f"{n['neu']} added, {n['geändert']} changed, {n['entfernt']} removed." if real else "No differences in scripts, events, texts or maps.")

    def names(rows) -> str:
        got = list(dict.fromkeys(f"`{base(c.name)}`" for _, c in rows))
        return ", ".join(got[:most]) + (f" and {len(got) - most} more" if len(got) > most else "")
    for state, head in (("neu", "New"), ("entfernt", "Removed")):
        if rows := [x for x in real if x[1].state == state and not x[1].kind.startswith("Text")]:
            out.append(f"**{head}:** {names(rows)}")
    if only_dev is not None:
        rows = [x for x in real if x[0] in only_dev and not x[1].kind.startswith("Text")]
        out.append(f"**Only in development, not in the beta yet:** {names(rows)}" if rows else "**Only in development:** nothing, the beta has all of this.")
    said = lambda rows: [f"- #{r['no']} {r['title'][:90]} [{english(r.get('status') or '')}] – changed: {names([(0, c) for c in hit])}" for r, hit in rows[:most]] + ([f"- … and {len(rows) - most} more"] if len(rows) > most else [])
    fixed = [x for x in reports if x[0].get("status") in FIXED]
    for rows, head in ((fixed, "Reported as fixed"), ([x for x in reports if x not in fixed], "Other reports that name a changed place")):
        if rows:
            out += [f"**{head}:**", *said(rows)]
    if reports:
        out.append("_Changed does not mean fixed. Only the status says that._")
    return "\n".join(out)

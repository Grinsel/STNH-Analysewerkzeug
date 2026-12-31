"""
Mod-Versionen aus dem Git-Verlauf der Beta (nur lesen).

- Jeder Commit im Beta-Zweig trägt als Beschreibung den Mod-Hash aus dem Hauptmenü (z. B. 2f84d094).
- .git/logs/HEAD (Reflog) hält fest, WANN Fork bei dir welchen Commit geholt hat.
=> Für einen Spielstand: Zeitpunkt des ersten Spielstands der Kampagne -> damals aktiver Commit -> Mod-Hash.
"""
from __future__ import annotations

import glob
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import zlib
from pathlib import Path

import guard


def _number(folder: str) -> list[int]:
    """2.9.1 ist älter als 2.56.1: Teile als Zahlen vergleichen."""
    return [int(n) for n in re.findall(r"\d+", os.path.basename(folder))]


def find_git() -> str | None:
    exe = shutil.which("git")
    if exe:
        return exe
    cands = [r"C:\Program Files\Git\bin\git.exe", r"C:\Program Files\Git\cmd\git.exe",
             r"C:\Program Files (x86)\Git\bin\git.exe"]
    local = os.environ.get("LOCALAPPDATA", "")
    if local:   # Fork bringt sein eigenes Git mit (Ordnerstruktur je nach Fork-Version)
        homes = (("Fork", "git"), ("Fork", "gitInstance"), ("Fork", "current", "gitInstance"))
        for folder in sorted((f for home in homes for f in glob.glob(os.path.join(glob.escape(local), *home, "*"))), key=_number, reverse=True):
            cands += [os.path.join(folder, *sub, "git.exe") for sub in (("cmd",), ("bin",), ("mingw64", "bin"))]
    return next((c for c in cands if os.path.isfile(c)), None)


# --------------------------------------------------------------------------
# Kleines Git zum Lesen ohne git.exe (nur Commits: Betreff, Zeit, Eltern)
# --------------------------------------------------------------------------
class MiniGit:
    def __init__(self, git_dir: Path):
        self.d = Path(git_dir)
        self._packs: list[tuple[Path, bytes, int]] | None = None
        self._there: list[Path] = []
        self._lock = threading.Lock()

    def _load_packs(self) -> bool:
        """Neu lesen, wenn sich dort etwas geändert hat. Die Liste wird erst fertig gebaut und dann eingesetzt: Ein zweiter Thread sähe sonst eine halbe und fände Commits nicht."""
        with self._lock:
            there = sorted((self.d / "objects" / "pack").glob("*.idx"))
            if self._packs is not None and there == self._there:
                return False
            self._packs, self._there = self._open_packs(there), there
            return True

    @staticmethod
    def _open_packs(there: list[Path]) -> list[tuple[Path, bytes, int]]:
        out = []
        for idx in there:
            try:
                data = idx.read_bytes()
            except OSError:
                continue
            if data[:4] != b"\377tOc" or struct.unpack(">I", data[4:8])[0] != 2:
                continue
            n = struct.unpack(">I", data[8 + 255 * 4:8 + 256 * 4])[0]
            out.append((idx.with_suffix(".pack"), data, n))
        return out

    def _find(self, sha: bytes) -> tuple[Path, int] | None:
        if self._packs is None:
            self._load_packs()
        for pack, data, n in self._packs:
            fan = 8
            lo = struct.unpack(">I", data[fan + (sha[0] - 1) * 4:fan + sha[0] * 4])[0] if sha[0] else 0
            hi = struct.unpack(">I", data[fan + sha[0] * 4:fan + (sha[0] + 1) * 4])[0]
            names = fan + 256 * 4
            while lo < hi:
                mid = (lo + hi) // 2
                cur = data[names + mid * 20:names + mid * 20 + 20]
                if cur == sha:
                    offs = names + n * 20 + n * 4
                    off = struct.unpack(">I", data[offs + mid * 4:offs + mid * 4 + 4])[0]
                    if off & 0x80000000:
                        big = offs + n * 4 + (off & 0x7FFFFFFF) * 8
                        off = struct.unpack(">Q", data[big:big + 8])[0]
                    return pack, off
                if cur < sha:
                    lo = mid + 1
                else:
                    hi = mid
        return None

    @staticmethod
    def _inflate(f) -> bytes:
        d, out = zlib.decompressobj(), []
        while not d.eof:
            chunk = f.read(65536)
            if not chunk:
                break
            out.append(d.decompress(chunk))
        return b"".join(out)

    def _read_packed(self, pack: Path, off: int, depth: int = 0) -> tuple[int, bytes]:
        with pack.open("rb") as f:
            f.seek(off)
            c = f.read(1)[0]
            typ = (c >> 4) & 7
            while c & 0x80:
                c = f.read(1)[0]
            if typ == 6:                                   # OFS_DELTA
                c = f.read(1)[0]
                rel = c & 0x7F
                while c & 0x80:
                    c = f.read(1)[0]
                    rel = ((rel + 1) << 7) | (c & 0x7F)
                delta = self._inflate(f)
                btyp, base = self._read_packed(pack, off - rel, depth + 1)
                return btyp, self._apply(base, delta)
            if typ == 7:                                   # REF_DELTA
                base_sha = f.read(20)
                delta = self._inflate(f)
                btyp, base = self._read(base_sha, depth + 1)
                return btyp, self._apply(base, delta)
            return typ, self._inflate(f)

    @staticmethod
    def _apply(base: bytes, delta: bytes) -> bytes:
        i = 0

        def varint():
            nonlocal i
            v = shift = 0
            while True:
                c = delta[i]
                i += 1
                v |= (c & 0x7F) << shift
                shift += 7
                if not c & 0x80:
                    return v
        varint()
        varint()
        out = bytearray()
        while i < len(delta):
            op = delta[i]
            i += 1
            if op & 0x80:
                off = size = 0
                for k in range(4):
                    if op & (1 << k):
                        off |= delta[i] << (8 * k)
                        i += 1
                for k in range(3):
                    if op & (1 << (4 + k)):
                        size |= delta[i] << (8 * k)
                        i += 1
                out += base[off:off + (size or 0x10000)]
            elif op:
                out += delta[i:i + op]
                i += op
        return bytes(out)

    def _read(self, sha: bytes, depth: int = 0) -> tuple[int, bytes]:
        if depth > 60:
            raise ValueError("Delta-Kette zu lang")
        hx = sha.hex()
        loose = self.d / "objects" / hx[:2] / hx[2:]
        if loose.is_file():
            raw = zlib.decompress(loose.read_bytes())
            head, body = raw.split(b"\0", 1)
            return {b"commit": 1, b"tree": 2, b"blob": 3, b"tag": 4}.get(head.split()[0], 0), body
        hit = self._find(sha)
        if not hit and self._load_packs():                   # inzwischen wurde etwas geholt
            hit = self._find(sha)
        if not hit:
            raise KeyError(hx)
        return self._read_packed(*hit, depth)

    def commit(self, sha_hex: str) -> dict:
        typ, body = self._read(bytes.fromhex(sha_hex))
        head, _, msg = body.decode("utf-8", "replace").partition("\n\n")
        parents, when = [], 0.0
        for line in head.splitlines():
            if line.startswith("parent "):
                parents.append(line.split()[1])
            elif line.startswith("committer "):
                try:
                    when = float(line.split()[-2])
                except ValueError:
                    pass
        return {"sha": sha_hex, "parents": parents, "time": when, "subject": msg.strip().splitlines()[0] if msg.strip() else ""}

    def head(self) -> str:
        ref = (self.d / "HEAD").read_text(encoding="utf-8").strip()
        if not ref.startswith("ref:"):
            return ref
        return self.ref(ref[4:].strip())

    def ref(self, name: str) -> str:
        """Commit zu refs/heads/… oder refs/remotes/…. Der Name kann aus einer fremden Mod stammen: Er führt nie aus dem Repo heraus, schon gar nicht auf einen anderen Rechner."""
        if not re.fullmatch(r"refs/[^\\:]+", name) or ".." in name:
            raise KeyError(name)
        p = self.d / name
        if p.is_file():
            return p.read_text(encoding="utf-8").strip()
        for line in (self.d / "packed-refs").read_text(encoding="utf-8").splitlines():
            if line.endswith(" " + name):
                return line.split()[0]
        raise KeyError(name)

    def branches(self) -> dict[str, str]:
        """Zweige mit ihrem Commit, zuletzt geänderte zuerst. Steht derselbe Commit auch beim Server, genügt der eigene Name."""
        got: dict[str, str] = {}
        try:
            for line in (self.d / "packed-refs").read_text(encoding="utf-8").splitlines():
                if m := re.fullmatch(r"([0-9a-f]{40}) refs/((?:heads|remotes)/.+)", line):
                    got[m[2]] = m[1]
        except OSError:
            pass
        for kind in ("heads", "remotes"):
            for f in (self.d / "refs" / kind).rglob("*"):
                if f.is_file() and re.fullmatch(r"[0-9a-f]{40}", text := f.read_text(encoding="utf-8", errors="replace").strip()):
                    got[f.relative_to(self.d / "refs").as_posix()] = text
        out: dict[str, str] = {}
        for name, sha in sorted(got.items()):                # heads kommt vor remotes
            if not name.endswith("/HEAD") and sha not in out.values():
                out[name.split("/", 1)[1]] = sha
        when = {}
        for name, sha in out.items():
            try:
                when[name] = self.commit(sha)["time"]
            except (OSError, KeyError, ValueError, zlib.error, IndexError):
                when[name] = 0.0
        return {n: out[n] for n in sorted(out, key=lambda n: -when[n])[:20]}


def _mini(mod_root: Path) -> MiniGit | None:
    d = Path(mod_root) / ".git"
    return MiniGit(d) if d.is_dir() else None


def own(git: Path) -> bool:
    """Ein gewöhnlicher Verlauf in seinem eigenen Ordner. Verweise nach draußen könnten in einer fremden Mod auf einen anderen Rechner zeigen, dorthin geht git.exe nie.
    Solche Repos liest MiniGit, das ihnen nicht folgt."""
    return git.is_dir() and not any((git / x).exists() for x in ("commondir", "objects/info/alternates", "objects/info/http-alternates"))


def _git(mod_root: Path, *args) -> str:
    exe = find_git() if own(Path(mod_root) / ".git") else ""      # ohne Verlauf (Steam-Fassung) gar nicht erst ein Programm starten
    if not exe:
        return ""
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        return subprocess.run([exe, "--git-dir", str(mod_root / ".git"), *guard.GIT, *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=20, creationflags=flags).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def recent_versions(mod_root: Path, n: int = 15) -> list[tuple[str, str]]:
    """[(Mod-Hash, Datum)] der letzten Beta-Versionen, neueste zuerst."""
    out = _git(mod_root, "log", f"-{n}", "--format=%s\t%cd", "--date=format:%Y-%m-%d %H:%M")
    res = []
    for line in out.splitlines():
        if "\t" in line:
            subj, date = line.split("\t", 1)
            res.append((subj.strip()[:12], date))
    if res:
        return res
    g = _mini(mod_root)                    # ohne git.exe: Commits direkt aus dem .git-Ordner lesen
    if not g:
        return []
    try:
        sha = g.head()
        for _ in range(n):
            c = g.commit(sha)
            res.append((c["subject"][:12], time.strftime("%Y-%m-%d %H:%M", time.localtime(c["time"]))))
            if not c["parents"]:
                break
            sha = c["parents"][0]
    except (OSError, KeyError, ValueError, zlib.error, IndexError):
        pass
    return res


def reflog(mod_root: Path) -> list[tuple[float, str]]:
    """[(Zeitpunkt, Commit)] – wann welcher Stand lokal aktiv wurde (älteste zuerst)."""
    path = mod_root / ".git" / "logs" / "HEAD"
    res = []
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            head = line.split("\t", 1)[0].split()
            if len(head) >= 5:
                res.append((float(head[-2]), head[1]))
    except (OSError, ValueError):
        pass
    return sorted(res, key=lambda x: x[0])               # in derselben Sekunde gilt die Reihenfolge der Datei


def subject_of(mod_root: Path, sha: str) -> str:
    out = _git(mod_root, "log", "-1", "--format=%s", sha).strip()[:12] if re.fullmatch(r"[0-9a-fA-F]{4,40}", sha) else ""      # nie ein Schalter
    if out:
        return out
    g = _mini(mod_root)
    try:
        return g.commit(sha)["subject"][:12] if g else ""
    except (OSError, KeyError, ValueError, zlib.error, IndexError):
        return ""


def version_at(mod_root: Path, timestamp: float) -> str:
    """Mod-Hash, der zu einem Zeitpunkt bei dir installiert war ('' wenn unbekannt)."""
    active = None
    for ts, sha in reflog(mod_root):
        if ts <= timestamp:
            active = sha
        else:
            break
    return subject_of(mod_root, active) if active else ""


def campaign_start_time(save: Path) -> float:
    """Ältester Spielstand im selben Kampagnenordner ≈ Start der Kampagne."""
    try:
        return min(p.stat().st_mtime for p in save.parent.glob("*.sav"))
    except ValueError:
        return save.stat().st_mtime


def fmt(ts: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))

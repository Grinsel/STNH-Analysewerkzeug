"""
Lokale Test-Mod "STNH Testfixes" neben der STNH-Beta.

Idee: Die Beta (Fork/Git) bleibt unverändert. Geänderte Dateien liegen in einer eigenen kleinen Mod, die im
Launcher NACH der Beta geladen wird und deren Dateien ersetzt.
  - Skriptdateien (events/…, common/…): ganze Datei mit gleichem Pfad und Namen ersetzt das Original.
  - Texte: einzelne Schlüssel über localisation/replace/<sprache>/… ersetzen.
Ein Protokoll (testfixes.json) merkt sich, von welchem Stand des Originals kopiert wurde. Ändert Russ die
Originaldatei mit einem Update, meldet das Werkzeug „Original geändert“.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import shutil
import time
from pathlib import Path

import locate

# je Fassung: (Name der Testmod, Ordner, Name der STNH-Fassung im Launcher). Getrennt, denn die Testmod enthält ganze Dateien
NAMES = {locate.BETA: ("STNH Testfixes (lokal)", "stnh_testfixes", "New Horizons Beta Testing"),
         locate.PUBLIC: ("STNH Testfixes public (lokal)", "stnh_testfixes_public", "Star Trek: New Horizons")}
LOC_FILE = "zz_stnh_testfixes_l_{lang}.yml"


def _sha(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest() if path.is_file() else ""


def inside(rel) -> bool:
    """Ein gewöhnlicher Pfad innerhalb eines Ordners: kein Laufwerk, keine Freigabe, kein „..“."""
    if not isinstance(rel, str) or not rel.strip() or len(rel) > 400:
        return False
    parts = rel.replace("\\", "/").split("/")
    return ":" not in rel and all(p.strip() and p.strip(". ") for p in parts)


def _own_name(mod_root: Path) -> str:
    try:
        m = re.search(r'^\s*name\s*=\s*"([^"\n]{1,120})"', (Path(mod_root) / "descriptor.mod").read_text(encoding="utf-8-sig", errors="replace"), re.M)
    except OSError:
        return ""
    return m[1] if m else ""


class TestMod:
    def __init__(self, mod_root: Path):
        self.mod_root = Path(mod_root)                  # …/mod/newhorizons
        self.name, self.folder, self.base_mod_name = NAMES[locate.edition(mod_root)]
        if locate.by_place(mod_root) != locate.edition(mod_root):      # selbst festgelegt: Im Launcher heißt sie, wie es in ihrer eigenen Datei steht
            self.base_mod_name = _own_name(self.mod_root) or self.base_mod_name
        self.mods_dir = locate.mods_dir(self.mod_root)  # …/mod
        self.root = self.mods_dir / self.folder
        self.manifest_path = self.root / "testfixes.json"

    # ---------- Einrichten ----------
    @property
    def exists(self) -> bool:
        return (self.mods_dir / f"{self.folder}.mod").is_file() and self.root.is_dir()

    def setup(self, game_version: str = "") -> None:
        if self.linked:
            raise ValueError("Der Ordner der Testmod zeigt auf die Mod selbst")
        self.root.mkdir(parents=True, exist_ok=True)
        ver = re.sub(r"^v?(\d+\.\d+).*", r"v\1.*", game_version) if game_version else "v4.*"
        desc = (f'name="{self.name}"\n'
                f'version="1"\n'
                f'tags={{\n\t"Utilities"\n}}\n'
                f'dependencies={{\n\t"{self.base_mod_name}"\n}}\n'
                f'supported_version="{ver}"\n')
        (self.root / "descriptor.mod").write_text(desc, encoding="utf-8")
        (self.mods_dir / f"{self.folder}.mod").write_text(desc + f'path="mod/{self.folder}"\n', encoding="utf-8")
        if not self.manifest_path.exists():
            self._save({"files": {}, "loc": {}})

    @property
    def linked(self) -> bool:
        """Zeigt der Ordner der Testmod über eine Verknüpfung in die Mod selbst oder umgekehrt? Dann schriebe jede Korrektur in die Beta."""
        try:
            mine, mod = self.root.resolve(), self.mod_root.resolve()
        except OSError:
            return True
        return mine == mod or mine.is_relative_to(mod) or mod.is_relative_to(mine)

    # ---------- Protokoll ----------
    def _load(self) -> dict:
        """Ein Eintrag, der aus dem Ordner hinausführt, zählt nicht: Die Testmod kann von jemand anderem stammen."""
        try:
            data = json.loads(self.manifest_path.read_text(encoding="utf-8"))
            files = data.get("files") if isinstance(data, dict) else None
            data["files"] = {rel: x for rel, x in files.items() if isinstance(x, dict) and inside(rel)} if isinstance(files, dict) else {}
            data["loc"] = data["loc"] if isinstance(data.get("loc"), dict) else {}
            return data
        except (OSError, ValueError, TypeError, AttributeError):
            return {"files": {}, "loc": {}}

    def _save(self, data: dict) -> None:
        self.manifest_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    # ---------- Dateien ----------
    def place(self, base: Path, rel: str) -> Path:
        """Datei in base. Ein Name, der aus dem Ordner hinausführt, gilt nicht."""
        p = (base / rel).resolve()
        if not p.is_relative_to(base.resolve()):
            raise ValueError(f"liegt nicht im Ordner: {rel}")
        return p

    def own(self, rel: str) -> Path:
        """Datei der Testmod, in die geschrieben werden darf. ValueError, wenn sie woanders liegt, auch über eine Verknüpfung."""
        p = self.place(self.root, rel)
        if p.is_relative_to(self.mod_root.resolve()) or not p.is_relative_to(self.mods_dir.resolve() / self.folder):
            raise ValueError(f"liegt nicht in der Testmod: {rel}")
        return p

    def add_file(self, original: Path, note: str = "", case: str = "") -> Path:
        rel = original.resolve().relative_to(self.mod_root.resolve()).as_posix()
        target = self.own(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(original, target)
        data = self._load()
        data["files"].setdefault(rel, {"sha_original": _sha(original), "added": time.strftime("%Y-%m-%d %H:%M"),
                                       "note": note, "case": case})
        self._save(data)
        return target

    def remove_file(self, rel: str, archive: Path) -> None:
        """Nimmt eine Testkorrektur heraus (verschiebt sie ins Archiv, nichts geht verloren)."""
        src = self.place(self.root, rel)
        if src.exists():
            dst = archive / time.strftime("%Y-%m-%d_%H%M%S") / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
        data = self._load()
        data["files"].pop(rel, None)
        self._save(data)

    def status(self) -> list[dict]:
        out = []
        for rel, meta in self._load()["files"].items():
            orig, mine = self.mod_root / rel, self.root / rel
            if not orig.exists():
                state = "Original fehlt"
            elif _sha(orig) != meta.get("sha_original"):
                state = "Original geändert (Update!)"
            elif _sha(orig) == _sha(mine):
                state = "noch unverändert"
            else:
                state = "aktiv"
            out.append({"rel": rel, "state": state, **meta})
        return out

    def diff(self, rel: str) -> str:
        orig, mine = self.mod_root / rel, self.root / rel
        a = orig.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        b = mine.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        return "\n".join(difflib.unified_diff(a, b, f"STNH/{rel}", f"fix/{rel}", lineterm="", n=2))

    def add_note(self, rel: str, text: str) -> None:
        """An die Notiz einer Datei anhängen, was noch nicht dasteht."""
        data = self._load()
        if (meta := data["files"].get(rel)) is not None and text not in (old := str(meta.get("note") or "")):
            meta["note"] = " · ".join(x for x in (old, text) if x)
            self._save(data)

    # ---------- Texte (Lokalisierung) ----------
    def set_loc(self, key: str, texts: dict[str, str], case: str = "") -> None:
        """texts: {"german": "…", "english": "…"} – leere Texte werden übersprungen.
        Ein geänderter Text gilt als neuer, noch ungetesteter Versuch."""
        data = self._load()
        old = dict(data["loc"].get(key, {}))
        meta = data.setdefault("loc_meta", {}).setdefault(key, {})
        if case and not meta.get("case"):
            meta["case"] = case
        if any(t.strip() and old.get(lang) != t for lang, t in texts.items()):
            meta.update(result="", note="")
        for lang, text in texts.items():
            if not text.strip():
                continue
            path = self.own(f"localisation/replace/{lang}/{LOC_FILE.format(lang=lang)}")
            path.parent.mkdir(parents=True, exist_ok=True)
            lines = path.read_text(encoding="utf-8-sig").splitlines() if path.exists() else [f"l_{lang}:"]
            entry = f' {key}:0 "{text}"'
            for i, l in enumerate(lines):
                if re.match(rf"^\s*{re.escape(key)}:\d*\s", l):
                    lines[i] = entry
                    break
            else:
                lines.append(entry)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")   # mit BOM, wie Stellaris es braucht
            data["loc"].setdefault(key, {})[lang] = text
        self._save(data)

    def loc_entries(self) -> dict:
        return self._load().get("loc", {})

    def remove_loc(self, key: str) -> None:
        """Textkorrektur herausnehmen (Zeile in den replace-Dateien löschen)."""
        data = self._load()
        for lang in list(data["loc"].get(key, {})):
            path = self.own(f"localisation/replace/{lang}/{LOC_FILE.format(lang=lang)}")
            if path.exists():
                lines = [l for l in path.read_text(encoding="utf-8-sig").splitlines()
                         if not re.match(rf"^\s*{re.escape(key)}:\d*\s", l)]
                path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
        data["loc"].pop(key, None)
        data.get("loc_meta", {}).pop(key, None)
        self._save(data)

    def set_case(self, kind: str, idents: list[str], case: str) -> None:
        """Einträge einem anderen Fall zuordnen (z. B. Textsammlung -> Fall des Bugreports)."""
        data = self._load()
        store = data["files"] if kind == "file" else data.setdefault("loc_meta", {})
        for i in idents:
            store.setdefault(i, {})["case"] = case
        self._save(data)

    # ---------- Testergebnisse ----------
    def meta(self, kind: str, ident: str) -> dict:
        data = self._load()
        return dict((data["files"] if kind == "file" else data.get("loc_meta", {})).get(ident, {}))

    def result(self, kind: str, ident: str) -> str:
        """'ok', 'fail', '' (ungetestet) oder 'changed' (Datei nach dem Test noch einmal geändert)."""
        m = self.meta(kind, ident)
        r = m.get("result", "")
        if kind == "file" and r and m.get("result_sha") != _sha(self.root / ident):
            return "changed"
        return r

    def mark(self, kind: str, ident: str, result: str, note: str = "", case: str = "") -> None:
        """Testergebnis setzen. Bei 'fail' wird der Versuch festgehalten (für „Tried without success“).
        Der Test gehört zu dem Fall, in dem er gemacht wurde (case)."""
        data = self._load()
        store = data["files"] if kind == "file" else data.setdefault("loc_meta", {})
        m = store.setdefault(ident, {})
        m.update(result=result, note=note, tested=time.strftime("%Y-%m-%d %H:%M"))
        if case:
            m["case"] = case
        if kind == "file":
            m["result_sha"] = _sha(self.root / ident)
        if result == "fail":
            snap = {"kind": kind, "id": ident, "note": note, "when": m["tested"], "case": m.get("case", "")}
            if kind == "loc":
                snap["texts"] = dict(data["loc"].get(ident, {}))
            else:
                try:
                    snap["diff"] = self.diff(ident)
                except OSError:
                    snap["diff"] = ""
            att = data.setdefault("attempts", [])
            same = [a for a in att if a["kind"] == kind and a["id"] == ident
                    and a.get("texts") == snap.get("texts") and a.get("diff") == snap.get("diff")]
            for a in same:
                att.remove(a)
            att.append(snap)
        self._save(data)

    def attempts(self) -> list[dict]:
        return list(self._load().get("attempts", []))

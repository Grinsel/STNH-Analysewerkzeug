"""
Fehlende Bilder und Icons der Mod (ohne KI, nur lesen).

  Pfad      „gfx/…/x.dds“ steht im Skript, die Datei gibt es weder in der Mod noch im Grundspiel
  Sprite    icon, picture oder spriteType nennt einen GFX-Namen, den keine .gfx-Datei anlegt
  Name      icon = x bei Gebäuden, Technologien …: Das Spiel sucht das Bild unter diesem Namen
  ohne Icon Technologie, Gebäude, Distrikt, Aufstiegsvorteil oder Job ohne icon: Dann zählt der eigene Name

Geeicht am Grundspiel: Nur Ordner, in denen dort kein Bild fehlt (Jobs: eines). Was auch im Grundspiel fehlt, gilt als Rest aus Vanilla.
"""
from __future__ import annotations

import os
import re
import zipfile
from collections import defaultdict
from pathlib import Path

import audit

EXT = (".dds", ".png", ".tga", ".jpg", ".bmp")
SOURCES = (("common", (".txt",)), ("events", (".txt",)), ("interface", (".gui", ".gfx")), ("gfx", (".gfx",)))
PATHS = re.compile(r'"?(gfx/[^"\s{}#=$@|]+?\.(?:dds|png|tga))(?![\w.])', re.I)
SPRITE = re.compile(r'\b(?:icon|picture|spriteType|quadTextureSprite|background)\s*=\s*"?((?:STH_)?GFX_[^\s"{}#=]+)', re.I)     # Namen dürfen + enthalten
NAMED = re.compile(r'\bname\s*=\s*"?([^\s"{}#=]+)', re.I)
ICON = re.compile(r'^\s*icon\s*=\s*"?([^\s"{}#=]+)', re.M)
COMPOSED = re.compile(r"[$@|\[\]]")                        # wird erst im Spiel zusammengesetzt
TOP = re.compile(r"^\s*([A-Za-z_][\w.\-]*)\s*=\s*\{")
# Ordner in common -> Vorsatz des Bildnamens. Ohne icon zählt der Name des Objekts
OWN = {"technology": "", "buildings": "", "districts": "", "ascension_perks": "", "pop_jobs": "job_"}
ONLY_ICON = {"decisions": "", "deposits": "", "scripted_modifiers": "", "ship_sizes": ""}      # nur wenn icon dasteht
NOT_OBJECTS = {"inline_script"}


def _images(root: Path) -> set[str]:
    out = set()
    for d, _, names in os.walk(Path(root) / "gfx"):
        rel = Path(d).relative_to(root).as_posix().lower()
        out |= {f"{rel}/{n.lower()}" for n in names if n.lower().endswith(EXT)}
    return out


def _code(text: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def _texts(root: Path) -> list[tuple[str, str]]:
    """(Datei, Text ohne Kommentare); Zeilennummern bleiben gleich."""
    out = []
    for sub, exts in SOURCES:
        for p in sorted((Path(root) / sub).rglob("*")):
            if p.suffix.lower() in exts:
                try:
                    out.append((p.relative_to(root).as_posix(), _code(p.read_text(encoding="utf-8-sig", errors="replace"))))
                except OSError:
                    pass
    return out


def _dlc(game_root: Path) -> tuple[set[str], list[str]]:
    """Bilder und .gfx-Texte aus gepackten Erweiterungen."""
    images, texts = set(), []
    for z in (Path(game_root) / "dlc").rglob("*.zip"):
        try:
            with zipfile.ZipFile(z) as f:
                for n in f.namelist():
                    if n.lower().endswith(EXT):
                        images.add(n.lower())
                    elif n.lower().endswith(".gfx"):
                        texts.append(_code(f.read(n).decode("utf-8-sig", "replace")))
        except (OSError, zipfile.BadZipFile):
            pass
    return images, texts


def _objects(text: str):
    """Oberste Definitionen: (Name, Zeile, Inhalt). Zählt Klammern, denn nicht alles ist eingerückt."""
    depth, name, start, body = 0, "", 0, []
    for no, line in enumerate(text.splitlines(), 1):
        if depth == 0 and (m := TOP.match(line)):
            name, start, body = m.group(1), no, []
            line = line[m.end() - 1:]
        body.append(line)
        depth = max(0, depth + line.count("{") - line.count("}"))
        if depth == 0 and name:
            yield name, start, "\n".join(body)
            name = ""


def _sprites(texts) -> set[str]:
    return {n.lower() for t in texts for n in NAMED.findall(t)}


def _missing(texts: list[tuple[str, str]], images: set[str], sprites: set[str]) -> dict[tuple[str, str], list]:
    """(Art, Name klein geschrieben) -> [Name, Hinweis, Stufe, Stellen …]"""
    found: dict[tuple[str, str], list] = {}
    icons = {Path(p).stem for p in images if "/icons/" in p}

    def add(kind, name, note, level, rel, line):
        found.setdefault((kind, name.lower()), [name, note, level, []])[3].append((rel, line))

    for rel, text in texts:
        at = lambda pos: text.count("\n", 0, pos) + 1
        parts = rel.split("/")
        folder = parts[1] if parts[0] == "common" and len(parts) == 3 else ""
        for m in PATHS.finditer(text):
            path = re.sub(r"/+", "/", m.group(1))
            if path.lower() not in images:
                add("Pfad", path, "Die Datei gibt es weder in der Mod noch im Grundspiel.", audit.SURE, rel, at(m.start()))
        for m in SPRITE.finditer(text):
            if m.group(1).lower() not in sprites and not COMPOSED.search(m.group(1)):
                sets = folder == "component_sets"
                add("Sprite", m.group(1), "Keine .gfx-Datei legt dieses Bild an." + (" Bei Bauteilgruppen zeigt das Spiel es oft gar nicht." if sets else ""),
                    audit.CHECK if sets else audit.SURE, rel, at(m.start()))
        if folder not in OWN and folder not in ONLY_ICON:
            continue
        pre = OWN.get(folder, "")
        for name, line, body in _objects(text):
            m = ICON.search(body)
            want = m.group(1) if m else name
            if name in NOT_OBJECTS or name.startswith("@") or "/" in want or COMPOSED.search(want) or want.lower().startswith(("gfx_", "sth_gfx_")):
                continue
            if not m and (folder in ONLY_ICON or "inline_script" in body):
                continue                                    # das Bild kann aus dem eingefügten Skript kommen
            low = want.lower()
            if {low, pre + low} & icons or {f"gfx_{low}", f"gfx_{pre}{low}"} & sprites:
                continue
            if m:
                add("Name", want, "Unter gfx/interface/icons gibt es kein Bild mit diesem Namen.", audit.SURE, rel, line + body.count("\n", 0, m.start(1)))
            else:
                add("Eigener Name", name, "Hat kein icon, und ein Bild mit dem eigenen Namen gibt es nicht. Nur wichtig, wenn man es im Spiel sieht.",
                    audit.CHECK, rel, line)
    return found


def check(mod_root: Path, game_root: Path | None, progress=None) -> list[audit.Issue]:
    if not game_root:
        raise ValueError("Für die Bilder braucht das Werkzeug den Ordner von Stellaris (⚙ Einstellungen).")
    say = progress or (lambda m: None)
    say("Lese Bildverzeichnis …")
    dlc_images, dlc_texts = _dlc(game_root)
    van_images = _images(game_root) | dlc_images
    images = van_images | _images(mod_root)
    say("Lese Skripte des Grundspiels …")
    vanilla = _texts(game_root)
    van_sprites = _sprites([t for r, t in vanilla if r.endswith(".gfx")] + dlc_texts)
    say("Lese Skripte der Mod …")
    own = _texts(mod_root)
    sprites = van_sprites | _sprites(t for r, t in own if r.endswith(".gfx"))
    say("Vergleiche Bilder …")
    known = _missing(vanilla, van_images, van_sprites)
    out = []
    for key, (name, note, level, places) in _missing(own, images, sprites).items():
        rel, line = places[0]
        out.append(audit.Issue(audit.PICTURE, level, name, rel, line, note, len(places), leftover=key in known))
    return sorted(out, key=lambda i: (i.level != audit.SURE, i.file, i.line))

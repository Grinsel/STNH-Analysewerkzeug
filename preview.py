"""
Vorschau ohne Spiel: zu einem Textschlüssel das passende Icon/Bild, die Texte mit Spielfarben und die Stelle,
an der das Ding im Spiel auftaucht. Nur lesen, keine KI, keine Zusatzpakete (eigener DDS-Leser).
"""
from __future__ import annotations

import os
import re
import struct
import zlib
from dataclasses import dataclass, field
from pathlib import Path

import bugsearch
import loclang
import scanner


# --------------------------------------------------------------------------
# Bilder: DDS -> PNG
# --------------------------------------------------------------------------
def _png(w: int, h: int, rgba: bytes) -> bytes:
    def chunk(t: bytes, d: bytes) -> bytes:
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    s = w * 4
    raw = b"".join(b"\0" + rgba[y * s:(y + 1) * s] for y in range(h))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(raw, 1)) + chunk(b"IEND", b"")


def _c565(c: int) -> tuple[int, int, int]:
    r, g, b = c >> 11, (c >> 5) & 63, c & 31
    return (r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)


def _dxt(data: bytes, w: int, h: int, kind: bytes) -> bytes:
    bw, bh = (w + 3) // 4, (h + 3) // 4
    size = 8 if kind == b"DXT1" else 16
    stride = bw * 16
    out = bytearray(stride * bh * 4)
    pos = 0
    for by in range(bh):
        for bx in range(bw):
            blk = data[pos:pos + size]
            pos += size
            if len(blk) < size:
                break
            c0, c1, bits = struct.unpack("<HHI", blk[-8:])
            a, b = _c565(c0), _c565(c1)
            if kind != b"DXT1" or c0 > c1:
                pal = [a, b, tuple((2 * x + y) // 3 for x, y in zip(a, b)), tuple((x + 2 * y) // 3 for x, y in zip(a, b))]
                pal = [bytes((*c, 255)) for c in pal]
            else:
                pal = [bytes((*a, 255)), bytes((*b, 255)),
                       bytes((*((x + y) // 2 for x, y in zip(a, b)), 255)), b"\0\0\0\0"]
            alpha = None
            if kind == b"DXT3":
                n = int.from_bytes(blk[:8], "little")
                alpha = [((n >> (4 * i)) & 15) * 17 for i in range(16)]
            elif kind == b"DXT5":
                a0, a1 = blk[0], blk[1]
                t = [a0, a1] + ([((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)] if a0 > a1 else
                                [((5 - i) * a0 + i * a1) // 5 for i in range(1, 5)] + [0, 255])
                n = int.from_bytes(blk[2:8], "little")
                alpha = [t[(n >> (3 * i)) & 7] for i in range(16)]
            for y in range(4):
                row = bytearray(b"".join(pal[(bits >> (2 * (y * 4 + x))) & 3] for x in range(4)))
                if alpha:
                    row[3::4] = bytes(alpha[y * 4:y * 4 + 4])
                o = (by * 4 + y) * stride + bx * 16
                out[o:o + 16] = row
    if bw * 4 == w:
        return bytes(out[:w * h * 4])
    return b"".join(bytes(out[y * stride:y * stride + w * 4]) for y in range(h))


def load_image(path: Path, frame: int = 1, frames: int = 1) -> tuple[bytes, int, int]:
    """Bilddatei -> (PNG-Bytes, Breite, Höhe). frame zählt ab 1 (Bildstreifen nebeneinander)."""
    d = Path(path).read_bytes()
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", d[16:24])
        return d, w, h
    if d[:4] != b"DDS ":
        raise ValueError(f"Bildformat {path.suffix} wird nicht unterstützt")
    h, w = struct.unpack("<II", d[12:20])
    fourcc = d[84:88]
    bits, mr, mg, mb, ma = struct.unpack("<IIIII", d[88:108])
    if fourcc in (b"DXT1", b"DXT3", b"DXT5"):
        px = _dxt(d[128:], w, h, fourcc)
    elif fourcc == b"\0\0\0\0" and bits in (24, 32):
        n = bits // 8
        src = d[128:128 + w * h * n]
        if len(src) < w * h * n:
            raise ValueError("Bilddatei ist unvollständig")
        buf = bytearray(b"\xff" * (w * h * 4))
        for i, m in enumerate((mr, mg, mb, ma if n == 4 else 0)):
            if m:
                buf[i::4] = src[((m & -m).bit_length() - 1) // 8::n]
        px = bytes(buf)
    else:
        raise ValueError(f"DDS-Format {fourcc!r} wird nicht unterstützt")
    if frames > 1 and w >= frames:
        fw = w // frames
        x = min(max(frame, 1), frames) - 1
        px = b"".join(px[(y * w + x * fw) * 4:(y * w + (x + 1) * fw) * 4] for y in range(h))
        w = fw
    return _png(w, h, px), w, h


# --------------------------------------------------------------------------
# Verzeichnis der Bilder, Farben und Bauteile
# --------------------------------------------------------------------------
SPRITE_NAME = re.compile(r'\bname\s*=\s*"?([^"\s{}]+)', re.I)
SPRITE_FILE = re.compile(r'\btexturefile\s*=\s*"?([^"\n{}]+?)"?\s*(?=[\n}]|\w+\s*=)', re.I)
SPRITE_FRAMES = re.compile(r'\bnoOfFrames\s*=\s*(\d+)', re.I)
ICON = re.compile(r'^\s*(?:\d+\s)?\s*(icon|picture)\s*=\s*"?([^"\s{}#]+)', re.M)

FOLDER_DE = {
    "component_templates": "Schiffskomponente", "section_templates": "Schiffssektion", "technology": "Technologie",
    "traditions": "Tradition", "tradition_categories": "Traditionsbaum", "ascension_perks": "Aufstiegsvorteil",
    "buildings": "Gebäude", "districts": "Bezirk", "edicts": "Edikt", "policies": "Politik", "traits": "Merkmal",
    "governments": "Regierung / Staatsprinzip", "espionage_operation_types": "Spionage-Operation",
    "espionage_assets": "Spionage-Aktivposten", "megastructures": "Megastruktur", "static_modifiers": "Modifikator",
    "relics": "Relikt", "decisions": "Entscheidung", "situations": "Situation", "special_projects": "Spezialprojekt",
    "ship_sizes": "Schiffsklasse", "pop_jobs": "Beruf", "war_goals": "Kriegsziel", "casus_belli": "Kriegsgrund",
    "starbase_modules": "Sternenbasis-Modul", "starbase_buildings": "Sternenbasis-Gebäude", "armies": "Armee",
    "leader_classes": "Anführerklasse", "council_agendas": "Ratsagenda", "deposits": "Vorkommen",
    "strategic_resources": "Ressource", "event_chains": "Ereigniskette", "anomalies": "Anomalie",
    "archaeological_site_types": "Ausgrabungsstätte", "resolutions": "Resolution", "ethics": "Ethik",
    "component_sets": "Bauteilgruppe", "diplomatic_actions": "Diplomatische Aktion", "colony_types": "Kolonietyp",
    "agreement_presets": "Vertragsart", "message_types": "Benachrichtigung", "first_contact": "Erstkontakt",
}
WHERE = {
    "Schiffskomponente": "Schiffsdesigner, Bauteil-Auswahl", "Schiffssektion": "Schiffsdesigner, Name der Sektion",
    "Technologie": "Technologie-Übersicht", "Tradition": "Traditionen", "Edikt": "Regierung → Edikte",
    "Politik": "Regierung → Politik", "Spionage-Operation": "Spionage → Operation starten",
    "Gebäude": "Planetenansicht → Gebäude", "Bezirk": "Planetenansicht → Bezirke", "Relikt": "Relikte",
    "Schiffsklasse": "Schiffsdesigner und Werft", "Beruf": "Planetenansicht → Bevölkerung",
    "Merkmal": "Spezies- oder Anführer-Details", "Aufstiegsvorteil": "Traditionen → Aufstiegsvorteile",
    "Regierung / Staatsprinzip": "Regierung", "Event": "Event-Fenster", "Situation": "Situationsprotokoll",
    "Spezialprojekt": "Situationsprotokoll", "Entscheidung": "Planetenansicht → Entscheidungen",
    "Megastruktur": "Megastruktur-Bau und -Ansicht", "Modifikator": "Tooltip der aktiven Effekte",
    "Kriegsziel": "Krieg erklären", "Resolution": "Galaktische Gemeinschaft",
}
SIZE_DE = {"small": "klein", "medium": "mittel", "large": "groß", "extra_large": "sehr groß", "titanic": "titanisch",
           "aux": "Hilfsslot", "torpedo": "Torpedo", "point_defence": "Punktverteidigung"}


@dataclass
class Info:
    """Alles, was die Vorschau zu einem Schlüssel zeigt."""
    key: str
    kind: str = ""
    title: str = ""                                            # Schlüssel des Namens
    texts: list[tuple[str, str]] = field(default_factory=list)  # (Rolle, Schlüssel)
    facts: list[tuple[str, str]] = field(default_factory=list)  # (Bezeichnung, Wert)
    image: Path | None = None
    image_name: str = ""
    frame: int = 1
    frames: int = 1
    note: str = ""                                             # Bildproblem
    places: list[tuple[str, int, str]] = field(default_factory=list)   # (Datei, Zeile, Codezeile)


WORST = ("fehlt EN + DE", "EN fehlt", "DE fehlt", "unübersetzt")


def status_of(index: "scanner.LocIndex", key: str, lang: str = "german") -> str:
    """„DE“ steht in diesen Wörtern für die Sprache neben Englisch, welche es auch ist. Anzeigen mit loclang.adapt."""
    e = index.entries.get("english", {}).get(key)
    d = index.entries.get(lang, {}).get(key)
    if e is None and d is None:
        return "fehlt EN + DE"
    if d is None:
        return "DE fehlt"
    if e is None:
        return "EN fehlt"
    if e.text == d.text:
        return "gleich (Eigenname?)" if scanner._is_trivial(key, d.file, e.text) and " " not in e.text.strip() else "unübersetzt"
    return "übersetzt"


class Catalog:
    """Verzeichnis für die Vorschau. Aufbau im Hintergrund-Thread, danach nur noch lesen."""

    def __init__(self, search: "bugsearch.ModSearch", game_root: Path | None, progress=None, lang: str = "german"):
        """lang: die Sprache neben Englisch, siehe loclang.pick"""
        self.lang = lang
        self.s = search
        self.index = search.index
        self.mod = search.mod_root
        self.roots = [r for r in (search.mod_root, game_root) if r]
        say = progress or (lambda m: None)
        search._load_files(say)
        say("Lese Bildverzeichnis …")
        self.sprites: dict[str, tuple[str, int]] = {}
        for root in reversed(self.roots):                      # Mod überschreibt Vanilla
            for p in (root / "interface").rglob("*.gfx"):
                self._read_gfx(p)
        self.files: dict[str, Path] = {}                       # Dateiname ohne Endung -> Pfad (für Icons ohne Sprite)
        for root in reversed(self.roots):
            for sub in ("gfx/interface/icons", "gfx/event_pictures"):
                for d, _, names in os.walk(root / sub):
                    for n in names:
                        if n.lower().endswith((".dds", ".png")):
                            self.files[n.rsplit(".", 1)[0].lower()] = Path(d) / n
        self.colors = self._read_colors()
        say("Ordne Bauteile zu …")
        self.parts: dict[str, tuple[str, int]] = {}            # key = "X" in Bauteilen/Sektionen
        self.set_ships: dict[str, list[str]] = {}              # Bauteilgruppe -> Schiffsklassen
        self.events: dict[str, tuple[str, int]] = {}
        rx_key = re.compile(r'^\s*key\s*=\s*"?([\w.\-]+)')
        rx_set = re.compile(r'^\s*required_component_set\s*=\s*"?([\w.\-]+)')
        rx_id = re.compile(r'^\s*id\s*=\s*"?([\w]+\.\d+)"?\s*(?:#.*)?$')
        rx_top = re.compile(r'^\s*([\w.\-]+)\s*=\s*\{')
        for rel, lines in search._files or []:
            if "component_templates/" in rel or "section_templates/" in rel:
                for no, l in enumerate(lines, 1):
                    m = rx_key.match(l)
                    if m:
                        self.parts.setdefault(m.group(1), (rel, no))
            elif "/ship_sizes/" in rel:
                cur, depths = "", search.depths[rel]
                for no, l in enumerate(lines):
                    if depths[no] == 0:
                        m = rx_top.match(l)
                        cur = m.group(1) if m else cur
                    m = rx_set.match(l)
                    if m:
                        self.set_ships.setdefault(m.group(1), []).append(cur)
            elif rel.startswith("events/"):
                depths = search.depths[rel]
                for no, l in enumerate(lines, 1):
                    m = rx_id.match(l)
                    if m and depths[no - 1] == 1:
                        self.events.setdefault(m.group(1), (rel, no))

    # ---------- Einlesen ----------
    def _read_gfx(self, path: Path):
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            return
        text = "\n".join(l.split("#", 1)[0] for l in text.splitlines())
        # Jeder Name gehört zum nächsten Bildpfad im selben Block
        for m in re.finditer(r'(?i)\b\w*(?:sprite|tile)\w*\s*=\s*\{', text):
            body, depth, i = "", 1, m.end()
            while i < len(text) and depth and i - m.end() < 4000:
                c = text[i]
                depth += (c == "{") - (c == "}")
                i += 1
            body = text[m.end():i]
            if re.search(r'(?i)\w*spriteType\w*\s*=\s*\{', body):
                continue                                       # Sammelblock spriteTypes = { … }
            n, f, fr = SPRITE_NAME.search(body), SPRITE_FILE.search(body), SPRITE_FRAMES.search(body)
            if n and f:
                self.sprites[n.group(1)] = (f.group(1).strip().replace("\\", "/").replace("//", "/"),
                                            int(fr.group(1)) if fr else 1)

    def _read_colors(self) -> dict[str, str]:
        out = {}
        for root in reversed(self.roots):
            try:
                t = (root / "interface" / "fonts.gfx").read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            i = t.find("textcolors", t.find("bitmapfonts"))
            for l in t[i:i + 6000].splitlines()[1:]:
                m = re.match(r"\s*(\w)\s*=\s*\{\s*(\d+)\s+(\d+)\s+(\d+)\s*\}", l)
                if m:
                    out[m.group(1)] = "#%02x%02x%02x" % tuple(min(255, int(x)) for x in m.groups()[1:])
        return out or {"Y": "#f7fc34", "G": "#29e126", "R": "#fc5646", "B": "#33a7ff", "H": "#fbaa29", "W": "#ffffff"}

    # ---------- Texte ----------
    def raw(self, lang: str, key: str) -> str | None:
        e = self.index.entries.get(lang, {}).get(key)
        if e is None:
            real = self.index.lower.get(lang, {}).get(key.lower())
            e = self.index.entries.get(lang, {}).get(real) if real else None
        return e.text if e else None

    def resolve(self, lang: str, text: str, depth: int = 4) -> str:
        """$schlüssel$ durch den Text ersetzen (wie im Spiel), Unbekanntes bleibt als $…$ stehen."""
        if depth <= 0:
            return text

        def rep(m):
            name = m.group(1).split("|")[0]
            t = self.raw(lang, name)
            return self.resolve(lang, t, depth - 1) if t is not None and "_" in name else m.group(0)
        return re.sub(r"\$([A-Za-z0-9_.\-|+=%']+)\$", rep, text)

    def segments(self, lang: str, text: str) -> list[tuple[str, str, str]]:
        """Text -> [(art, inhalt, farbe)]; art: text, icon, befehl."""
        text = self.resolve(lang, text).replace("\\n", "\n").replace('\\"', '"')
        out: list[tuple[str, str, str]] = []
        stack: list[str] = []
        for t in re.split(r"(§.|£[^£\s]*[£ ]|\[[^\]\n]*\]|\$[^$\s]+\$)", text):
            if not t:
                continue
            if t[0] == "§" and len(t) == 2:
                if t[1] == "!":
                    if stack:
                        stack.pop()
                else:
                    stack.append(self.colors.get(t[1], ""))
                continue
            col = stack[-1] if stack else ""
            if t[0] == "£" and len(t) > 2:
                out.append(("icon", t.strip("£ "), col))
            elif (t[0] == "[" and t[-1] == "]") or (t[0] == "$" and t[-1] == "$" and len(t) > 2):
                out.append(("befehl", t, col))
            else:
                out.append(("text", t, col))
        return out

    # ---------- Bilder ----------
    def find_file(self, rel: str) -> Path | None:
        for root in self.roots:
            p = root / rel
            if p.is_file():
                return p
        return None

    def sprite(self, name: str) -> tuple[Path | None, int, str]:
        """GFX-Name, Pfad oder Dateiname -> (Datei, Anzahl Bilder, Problem)."""
        name = name.strip('"')
        if "/" in name:
            p = self.find_file(name)
            return p, 1, "" if p else f"Bilddatei fehlt: {name}"
        for n in (name, "GFX_" + name):
            if n in self.sprites:
                rel, frames = self.sprites[n]
                p = self.find_file(rel) or self.files.get(rel.rsplit("/", 1)[-1].rsplit(".", 1)[0].lower())
                return p, frames, "" if p else f"{n} verweist auf eine fehlende Datei: {rel}"
        for n in (name, name[4:] if name.startswith("GFX_") else name):
            if n.lower() in self.files:
                return self.files[n.lower()], 1, ""
        return None, 1, f"Bild {name} ist nicht definiert"

    # ---------- Suche ----------
    def search_text(self, query: str, only_problems: bool = False, limit: int = 300) -> list[tuple[str, str, str, str]]:
        """Sichtbaren Text oder Schlüssel suchen. [(status, schlüssel, deutsch, englisch)]"""
        def clean(t: str) -> str:
            t = re.sub(r"§.|£[^£\s]*[£ ]", "", t).replace("\\n", " ")
            return re.sub(r"\s+", " ", t).strip().lower()
        q = clean(query)
        qk = query.strip().lower().replace(" ", "_")
        if len(q) < 2:
            return []
        en, de = self.index.entries.get("english", {}), self.index.entries.get(self.lang, {})
        found: list[tuple[int, int, tuple[str, str, str, str]]] = []
        for key in dict.fromkeys([*en, *de]):
            e, d = en.get(key), de.get(key)
            te, td = e.text if e else "", d.text if d else ""
            rank = 9
            for t in (te, td):
                if t and q in (c := clean(t)):
                    rank = min(rank, 0 if c == q else 1 if c.startswith(q) else 3)
            if qk in key.lower():
                rank = min(rank, 0 if key.lower() == qk else 2)
            if rank == 9:
                continue
            st = self.status(key)
            if only_problems and st in ("übersetzt", "gleich (Eigenname?)"):
                continue
            found.append((rank, len(te or td), (st, key, td, te)))
        for key in self.parts:                                 # Bauteile ganz ohne Text
            if qk in key.lower() and self.raw("english", key) is None and self.raw(self.lang, key) is None:
                found.append((0 if key.lower() == qk else 2, 0, ("fehlt EN + DE", key, "", "")))
        words = [w for w in re.findall(r"[^\W\d_]{3,}", q)]
        if not found and len(words) > 1:                       # Text mit eingesetzten Namen/Zahlen: alle Wörter
            for key in dict.fromkeys([*en, *de]):
                e, d = en.get(key), de.get(key)
                for t in (e.text if e else "", d.text if d else ""):
                    if t and all(w in t.lower() for w in words):
                        st = self.status(key)
                        if not only_problems or st not in ("übersetzt", "gleich (Eigenname?)"):
                            found.append((5, len(t), (st, key, d.text if d else "", e.text if e else "")))
                        break
        found.sort(key=lambda x: (x[0], x[1]))
        return [f[2] for f in found[:limit]]

    def status(self, key: str) -> str:
        return status_of(self.index, key, self.lang)

    def problems(self) -> list[tuple[str, str, str, str]]:
        """Alles, was fehlt oder unübersetzt ist, das Schlimmste zuerst. Zeilen wie bei search_text."""
        en, de = self.index.entries.get("english", {}), self.index.entries.get(self.lang, {})
        rows = [(st, key, d.text if (d := de.get(key)) else "", e.text if (e := en.get(key)) else "") for key in dict.fromkeys([*en, *de]) if (st := self.status(key)) in WORST]
        rows += [(WORST[0], key, "", "") for key in self.parts if self.raw("english", key) is None and self.raw(self.lang, key) is None]
        return sorted(rows, key=lambda r: (WORST.index(r[0]), r[1].lower()))

    # ---------- Zuordnung ----------
    def _owner(self, key: str) -> tuple[str, str, int] | None:
        """(Objektname, Datei, Zeile) des Dings, zu dem der Text gehört."""
        m = re.match(r"([A-Za-z_]\w*\.\d+)(?:\.|$)", key)
        if m and m.group(1) in self.events:
            return (m.group(1), *self.events[m.group(1)])
        base = re.sub(r"(?i)(_desc|_title|_name|_effects?|_tooltip|_tt|_plural|_delayed)$", "", key)
        for cand in dict.fromkeys((key, base)):
            for pre in ("", "mod_", "policy_", "edict_", "job_", "sm_", "decision_"):
                c = cand[len(pre):] if pre and cand.lower().startswith(pre) else cand if not pre else ""
                if not c:
                    continue
                if c in self.parts:
                    return (c, *self.parts[c])
                if c in self.s.defs:
                    return (c, *self.s.defs[c])
        return None

    def references(self, key: str, limit: int = 12) -> list[tuple[str, int, str]]:
        rx = re.compile(r"(?<![\w.\-])" + re.escape(key) + r"(?![\w.\-])")
        out = []
        for rel, lines in self.s._files or []:
            for no, l in enumerate(lines, 1):
                if key in l and rx.search(l.split("#", 1)[0]):
                    out.append((rel, no, l.strip()[:160]))
                    if len(out) >= limit:
                        return out
        return out

    def name(self, key: str) -> str:
        """Anzeigename eines Objekts (deutsch, sonst englisch, sonst Schlüssel), ohne Formatzeichen."""
        t = self.raw(self.lang, key) or self.raw("english", key)
        if not t:
            return key
        t = re.sub(r"§.|£[^£\s]*[£ ]", "", self.resolve(self.lang, t)).replace("\\n", " ").strip()
        return f"{t} ({key})" if t else key

    def info(self, key: str) -> Info:
        r = Info(key)
        r.places = self.references(key)
        own = self._owner(key)
        if not own and r.places:                               # kein eigenes Objekt: das, was den Text benutzt
            rel, no, _ = r.places[0]
            if rel.startswith("events/"):
                own = next(((e, f, n) for e, (f, n) in self.events.items() if f == rel and
                            self._same_block(rel, n, no)), None)
            else:
                own = next(((d, f, n) for d, (f, n) in self.s.defs.items() if f == rel and
                            self._same_block(rel, n, no)), None)
        guess = False
        if not own:                                            # sonst: längster passender Namensanfang
            stem = key
            while not own and stem.count("_") > 1:
                stem = stem.rsplit("_", 1)[0]
                if stem in self.parts or stem in self.s.defs:
                    own, guess = (stem, *(self.parts.get(stem) or self.s.defs[stem])), True
        r.title = key
        if not own:
            r.kind = "Text ohne gefundenes Objekt"
            r.texts = [("Text", key)]
            iface = [p for p in r.places if p[0].startswith("interface/")]
            if iface:
                r.kind = "Text der Oberfläche"
                r.facts.append(("Fenster", iface[0][0]))
            return r
        obj, rel, line = own
        block = self._block(rel, line)
        folder = rel.split("/")[1] if rel.startswith("common/") and rel.count("/") > 1 else ""
        r.kind = "Event" if rel.startswith("events/") else FOLDER_DE.get(folder, folder or "Skript")
        if r.kind in WHERE:
            r.facts.append(("Zu sehen in", WHERE[r.kind]))
        r.facts.append(("Objekt", obj + ("  (vermutet, nach dem Namensanfang)" if guess else "")))
        r.facts.append(("Definition", f"{rel}, Zeile {line}"))
        # Texte des Objekts
        seen: set[str] = set()

        def add(role: str, k: str):
            if k and k.lower() not in seen and (self.raw("english", k) is not None or self.raw(self.lang, k) is not None
                                        or k == key):
                seen.add(k.lower())
                r.texts.append((role, k))
        if r.kind == "Event":
            for role, rx in (("Titel", r'^\s*title\s*=\s*"?([\w.\-]+)'), ("Text", r'^\s*(?:desc|text)\s*=\s*"?([\w.\-]+)'),
                             ("Option", r'^\s*name\s*=\s*"?([\w.\-]+)')):
                for k in re.findall(rx, block, re.M):
                    add(role, k)
        else:
            add("Name", obj)
            add("Beschreibung", obj + "_desc")
            add("Beschreibung", obj + "_DESC")
            for k in re.findall(r'^\s*(?:desc|custom_tooltip)\s*=\s*"?([\w.\-]+)', block, re.M):
                add("Zusatztext", k)
        add("Gesuchter Text", key)
        self._component_facts(r, block)
        self._image(r, obj, block, folder)
        return r

    def _same_block(self, rel: str, start: int, line: int) -> bool:
        if line < start - 3:
            return False
        d = self.s.depths[rel]
        end = start
        while end < len(d) and d[end] > 0:
            end += 1
        return line <= end

    def _block(self, rel: str, line: int) -> str:
        """Ganzer Block (ohne Zeilennummern), in dem die Zeile steht."""
        lines, d = self.s.lines[rel], self.s.depths[rel]
        a = line - 1
        while a > 0 and d[a] > 0:
            a -= 1
        b = a + 1
        while b < len(lines) and d[b] > 0:
            b += 1
        return "\n".join(l.split("#", 1)[0] for l in lines[a:b])

    def _component_facts(self, r: Info, block: str):
        def one(rx: str) -> str:
            m = re.search(rx, block, re.M)
            return m.group(1).strip().strip('"') if m else ""
        if r.kind == "Schiffskomponente":
            size = one(r'^\s*size\s*=\s*"?(\w+)')
            if size:
                r.facts.append(("Slotgröße", SIZE_DE.get(size, size)))
            cs = one(r'^\s*component_set\s*=\s*"?([\w.\-]+)')
            if cs:
                r.facts.append(("Bauteilgruppe", cs))
                ships = list(dict.fromkeys(self.set_ships.get(cs, [])))
                if ships:
                    more = f" … (+{len(ships) - 6})" if len(ships) > 6 else ""
                    r.facts.append(("Eingebaut in", ", ".join(self.name(s) for s in ships[:6]) + more))
            pot = re.search(r"potential\s*=\s*\{([^{}]*)\}", block)
            if pot and pot.group(1).strip():
                r.facts.append(("Nur wenn", " ".join(pot.group(1).split())))
        if r.kind == "Schiffssektion":
            ship = one(r'^\s*ship_size\s*=\s*"?([\w.\-]+)')
            slot = one(r'^\s*fits_on_slot\s*=\s*"?([\w.\-]+)')
            if ship:
                r.facts.append(("Gehört zu", self.name(ship)))
            if slot:
                r.facts.append(("Position", slot))
        pre = re.search(r"prerequisites\s*=\s*\{([^{}]*)\}", block)
        if pre:
            techs = re.findall(r"[\w.\-]+", pre.group(1))
            if techs:
                r.facts.append(("Braucht Technologie", ", ".join(self.name(t) for t in techs[:4])))
        cat = re.search(r"categor(?:y|ies)\s*=\s*\{?\s*\"?([\w\s]+?)\"?\s*[}\n]", block)
        if cat and r.kind in ("Spionage-Operation", "Technologie"):
            r.facts.append(("Kategorie", ", ".join(self.name(c) for c in cat.group(1).split()[:3])))

    def _image(self, r: Info, obj: str, block: str, folder: str):
        cands: list[str] = []
        named = [m.group(2) for m in ICON.finditer(block)]
        order = {"picture": 0, "icon": 1} if r.kind in ("Event", "Spionage-Operation") else {"icon": 0, "picture": 1}
        named = [m.group(2) for m in sorted(ICON.finditer(block), key=lambda m: order[m.group(1)])]
        cands += named[:3]
        guesses = {"technology": [obj], "traditions": [f"GFX_tradition_{obj}", f"GFX_{obj}", obj],
                   "ascension_perks": [f"GFX_{obj}", obj], "governments": [f"GFX_{obj}", obj],
                   "static_modifiers": [], "buildings": [obj]}.get(folder, [f"GFX_{obj}", obj])
        for n in cands + guesses:
            p, frames, _ = self.sprite(n)
            if p:
                r.image, r.image_name, r.frames = p, n, frames
                m = re.search(r"^\s*icon_frame\s*=\s*(\d+)", block, re.M)
                r.frame = int(m.group(1)) if m else 1
                break
        if named and folder == "section_templates":
            return                                             # Sektionen haben auch in Vanilla kein eigenes Bild
        if named and (not r.image or r.image_name != named[0]):
            r.note = "⚠ " + self.sprite(named[0])[2]
        elif not r.image:
            r.note = "Kein eigenes Bild angegeben."


# --------------------------------------------------------------------------
# Übersetzen (lokal) mit Schutz der Spielbefehle
# --------------------------------------------------------------------------
TOKENS = re.compile(r"\[[^\]]*\]|\$[^$\s]+\$|£[^£\s]*[£ ]|§.|\\n|%[\w%]*%?")


def tokens(text: str) -> list[str]:
    return sorted(t.strip() for t in TOKENS.findall(text))


def check_translation(en: str, de: str) -> str:
    """'' wenn alle Spielbefehle unverändert enthalten sind, sonst Beschreibung des Problems."""
    a, b = tokens(en), tokens(de)
    miss, extra = list(a), []
    for t in b:
        if t in miss:
            miss.remove(t)
        else:
            extra.append(t)
    msg = []
    if miss:
        msg.append("fehlt: " + " ".join(dict.fromkeys(miss)))
    if extra:
        msg.append("zu viel: " + " ".join(dict.fromkeys(extra)))
    if de.count('"') % 2:
        msg.append('ungerade Anzahl "')
    return "; ".join(msg)


def translation_prompt(cat: Catalog, key: str, en: str, info: Info | None) -> str:
    """Prompt mit bereits übersetzten STNH-Texten als Vorbild (gleiche Wortwahl)."""
    words = {w.lower() for w in re.findall(r"[A-Za-z]{4,}", en)} - scanner.EN_STOPWORDS
    E, D = cat.index.entries.get("english", {}), cat.index.entries.get(cat.lang, {})
    scored = []
    for k, e in E.items():
        d = D.get(k)
        if d is None or d.text == e.text or len(e.text) > 90 or k == key:
            continue
        w = {x.lower() for x in re.findall(r"[A-Za-z]{4,}", e.text)}
        n = len(words & w)
        if n:
            scored.append((n / (len(w) + 1), n, k, e.text, d.text))
    scored.sort(key=lambda x: (-x[1], -x[0]))
    ex = "\n".join(f'EN "{a}" -> {loclang.code(cat.lang)} "{b}"' for _, _, _, a, b in scored[:12])
    what = f"Der Text gehört zu: {info.kind}." if info and info.kind else ""
    return (f"Übersetze den englischen Spieltext der Stellaris-Mod Star Trek New Horizons in diese Sprache: {loclang.english(cat.lang)}. "
            f"{what} Schlüssel: {key}\n"
            "Regeln: kurz und natürlich wie in einem Spielmenü; Eigennamen aus Star Trek bleiben; "
            "[…], $…$, £…£, §-Farbcodes und \\n unverändert übernehmen; vor einem [Namen] keinen Artikel setzen. "
            "Benutze dieselben Begriffe wie die Beispiele. Gib NUR den übersetzten Text aus, ohne Anführungszeichen.\n\n"
            + (f"Schon übersetzte Texte der Mod:\n{ex}\n\n" if ex else "") + f"Englisch:\n{en}")

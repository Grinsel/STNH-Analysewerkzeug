"""
STNH-Lokalisierungsscanner – Kern (ohne GUI, ohne KI).

Liest die Lokalisierung (YAML) von Mod und Vanilla-Spiel nur lesend ein,
sammelt die im Skript verwendeten Schlüssel und vergleicht beides.

Status-Kategorien:
  FEHLT_BEIDE    Schlüssel wird im Skript benutzt, steht aber weder in EN noch in DE
                 (Mod und Vanilla) -> im Spiel erscheint der rohe Schlüssel oder nichts
  FEHLT_DE       Schlüssel hat englischen Text, aber keinen deutschen
  UNUEBERSETZT   deutscher Eintrag ist identisch mit dem englischen
  SCHREIBWEISE   Schlüssel existiert nur in anderer Groß-/Kleinschreibung
  DOPPELT        Schlüssel steht in der Mod mehrfach, aber mit verschiedenem Text
  DATEI          Formfehler einer YAML-Datei (BOM, Kopfzeile, Dateiname, Tabs, unlesbare Zeilen)
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

import loclang

LANGS = ("english", "german")

# --------------------------------------------------------------------------
# Datenstrukturen
# --------------------------------------------------------------------------

@dataclass
class LocEntry:
    key: str
    text: str
    file: str
    line: int
    source: str  # "mod" oder "vanilla"


@dataclass
class Reference:
    key: str
    kategorie: str
    file: str
    line: int
    alt: str = ""  # gleichwertige Schreibweise (z. B. ohne Präfix)


@dataclass
class Finding:
    status: str
    key: str
    kategorie: str
    file: str
    line: int
    text_en: str = ""
    text_de: str = ""
    hinweis: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class LocIndex:
    entries: dict[str, dict[str, LocEntry]] = field(default_factory=dict)   # lang -> key -> entry
    lower: dict[str, dict[str, str]] = field(default_factory=dict)          # lang -> key.lower() -> key
    file_issues: list[Finding] = field(default_factory=list)
    duplicates: dict[tuple[str, str], list[LocEntry]] = field(default_factory=dict)   # (Sprache, Schlüssel), nur Mod
    compared: int = 0                                     # englische Mod-Texte, bei denen Gleichheit auffiele
    vanilla_refs: set[str] = field(default_factory=set)   # $…$-Verweise aller Vanilla-Texte, kleingeschrieben


# --------------------------------------------------------------------------
# YAML-Lokalisierung
# --------------------------------------------------------------------------

LOC_LINE = re.compile(r"""^(\s*)([A-Za-z0-9_.\-']+):\d*\s*"(.*)"\s*(#.*)?$""")
LOC_LINE_LOOSE = re.compile(r"""^(\s*)([A-Za-z0-9_.\-']+):\d*\s*"(.*)$""")


def _read_text(path: Path) -> tuple[str, bool]:
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    return raw.decode("utf-8-sig", errors="replace"), has_bom


def load_loc_dir(root: Path, lang: str, source: str, index: LocIndex) -> None:
    """Liest alle *_l_<lang>.yml unter root/localisation/<lang> (rekursiv)."""
    base = root / "localisation" / lang
    if not base.is_dir():
        return
    store = index.entries.setdefault(lang, {})
    lower = index.lower.setdefault(lang, {})
    check_files = source == "mod"

    for path in sorted(base.rglob("*.yml")):
        rel = str(path.relative_to(root)).replace("\\", "/")
        try:
            content, has_bom = _read_text(path)
        except OSError as exc:
            if check_files:
                index.file_issues.append(Finding("DATEI", path.name, "Datei", rel, 0,
                                                 hinweis=f"Datei nicht lesbar: {exc}"))
            continue

        lines = content.splitlines()
        header = next((l.strip() for l in lines if l.strip() and not l.strip().startswith("#")), "")

        if check_files:
            if not has_bom:
                index.file_issues.append(Finding("DATEI", path.name, "Datei", rel, 1,
                    hinweis="UTF-8-BOM fehlt – Stellaris ignoriert die Datei komplett."))
            if not path.name.lower().endswith(f"_l_{lang}.yml"):
                index.file_issues.append(Finding("DATEI", path.name, "Datei", rel, 1,
                    hinweis=f"Dateiname endet nicht auf _l_{lang}.yml – wird nicht geladen."))
            if header != f"l_{lang}:":
                index.file_issues.append(Finding("DATEI", path.name, "Datei", rel, 1,
                    hinweis=f"Kopfzeile ist '{header[:40]}', erwartet 'l_{lang}:'."))

        for no, line in enumerate(lines, start=1):
            s = line.strip()
            if not s or s.startswith("#") or s == f"l_{lang}:" or s.startswith("l_"):
                continue
            m = LOC_LINE.match(line)
            if not m:
                m2 = LOC_LINE_LOOSE.match(line)
                if check_files:
                    if m2:
                        hint = "Schließendes Anführungszeichen fehlt – der Text kann in die nächsten Zeilen überlaufen."
                    else:
                        hint = f"Zeile ist kein gültiger Lokalisierungseintrag: '{s[:60]}'"
                    index.file_issues.append(Finding("DATEI", (m2.group(2) if m2 else s[:40]), "Datei",
                                                     rel, no, hinweis=hint))
                if not m2:
                    continue
                indent, key, text = m2.group(1), m2.group(2), m2.group(3).rstrip('"')
            else:
                indent, key, text = m.group(1), m.group(2), m.group(3)
            if check_files and "\t" in indent:
                index.file_issues.append(Finding("DATEI", key, "Datei", rel, no,
                    hinweis="Zeile mit Tab eingerückt – Stellaris erwartet ein Leerzeichen."))
            elif check_files and indent == "":
                index.file_issues.append(Finding("DATEI", key, "Datei", rel, no,
                    hinweis="Zeile nicht eingerückt (Vanilla rückt mit einem Leerzeichen ein). Wahrscheinlich harmlos, aber unsauber."))
            if source == "vanilla" and "$" in text:       # vor dem Überschreiben durch die Mod festhalten
                index.vanilla_refs.update(n.lower() for n in VAR_REF.findall(text))
            # Mod überschreibt Vanilla, erster Treffer innerhalb einer Quelle gewinnt
            first = store.get(key)
            if first and first.source == source:
                if check_files:
                    index.duplicates.setdefault((lang, key), [first]).append(LocEntry(key, text, rel, no, source))
                continue
            store[key] = LocEntry(key, text, rel, no, source)
            lower.setdefault(key.lower(), key)


def build_loc_index(mod_root: Path, game_root: Path | None, langs=LANGS, index: LocIndex | None = None) -> LocIndex:
    index = index or LocIndex()
    for lang in langs:
        if game_root:
            load_loc_dir(game_root, lang, "vanilla", index)
        load_loc_dir(mod_root, lang, "mod", index)
    return index


# --------------------------------------------------------------------------
# Paradox-Skript: einfacher Tokenizer
# --------------------------------------------------------------------------

TOKEN = re.compile(r'#[^\n]*|"(?:[^"\\\n]|\\.)*"|[{}]|[<>!=]=|[<>=]|[^\s{}=<>!"#]+')


def tokenize(text: str) -> tuple[list[str], list[int]]:
    """Liefert (Token, Zeilennummern) ohne Kommentare. Kein Token geht über ein Zeilenende, deshalb zeilenweise."""
    toks: list[str] = []
    lines: list[int] = []
    findall = TOKEN.findall
    for no, row in enumerate(text.split("\n"), 1):
        found = findall(row)
        if not found:
            continue
        if found[-1][0] == "#":           # ein Kommentar reicht immer bis zum Zeilenende
            found.pop()
        toks += found
        lines += [no] * len(found)
    return toks, lines


def unquote(tok: str) -> str:
    return tok[1:-1] if len(tok) >= 2 and tok[0] == '"' and tok[-1] == '"' else tok


# Ordner, deren oberste Einträge eigene Lokalisierung brauchen: (Ordner, Kategorie, Beschreibungs-Suffix)
# Ordner -> (Kategorie, Präfix des Lok-Schlüssels, Suffix der Beschreibung)
# Abgeglichen mit den Vanilla-Dateien: Regeln, die schon bei Vanilla massenhaft
# Fehltreffer liefern (Komponenten-, Traditions- und Spezies-Recht-Beschreibungen), sind nicht enthalten.
TOPLEVEL_FOLDERS = {
    "traits": ("Trait / Leader-Trait", "", "_desc"),
    "traditions": ("Tradition", "", ""),
    "technology": ("Technologie", "", "_desc"),
    "ascension_perks": ("Aufstiegsvorteil", "", "_desc"),
    "edicts": ("Edikt", "edict_", "_desc"),
    "policies": ("Politik", "policy_", "_desc"),
    "buildings": ("Gebäude", "", "_desc"),
    "relics": ("Relikt", "", "_desc"),
    "starbase_modules": ("Sternenbasis-Modul", "sm_", "_desc"),
    "starbase_buildings": ("Sternenbasis-Gebäude", "sm_", "_desc"),
    "megastructures": ("Megastruktur", "", "_DESC"),
    "decisions": ("Entscheidung", "", "_desc"),
    "species_rights": ("Spezies-Recht", "", ""),
    "pop_jobs": ("Job", "job_", "_desc"),
    "tradition_categories": ("Traditionskategorie", "", ""),
}
# In diesen Ordnern bekommt der Wert von name = ... ein Präfix
NAME_PREFIX = {"pop_jobs": "job_"}

# Attribute, deren Wert ein Lokalisierungsschlüssel ist
LOC_ATTRS = {
    "name", "desc", "title", "text", "custom_tooltip", "custom_tooltip_fail",
    "tooltip", "fail_text", "response_text", "custom_tooltip_with_params",
    "picture_tooltip", "location_tooltip", "option_name", "show_tooltip",
}

KEY_LIKE = re.compile(r"^[A-Za-z][A-Za-z0-9_.\-]*$")
SKIP_FOLDERS = {"name_lists", "random_names", "species_names", "defines", "scripted_variables",
                "on_actions", "colors", "named_colors", "graphical_culture", "portrait_sets",
                "portrait_categories", "ship_sets", "ambient_objects", "prescripted_flags",
                "frontend_backgrounds", "achievements.txt", "component_sets",
                "component_slot_templates", "ship_behaviors", "global_ship_designs", "inline_scripts",
                "scripted_loc", "planet_classes", "solar_system_initializers"}


def looks_like_key(v: str) -> bool:
    return bool(KEY_LIKE.match(v)) and ("_" in v or "." in v) and not v.startswith(("@", "$", "["))


# Blöcke, deren Einträge Modifier sind (Anzeige im Tooltip über den Lokalisierungsschlüssel mod_<name>)
MOD_BLOCKS = {"modifier", "planet_modifier", "country_modifier", "fleet_modifier", "ship_modifier",
              "pop_modifier", "army_modifier", "starbase_modifier", "system_modifier", "station_modifier",
              "orbital_station_modifier", "councilor_modifier", "self_modifier"}
NUMBER = re.compile(r"^-?\d+(\.\d+)?$|^@[A-Za-z0-9_]+$")
# „modifier = { factor = … }“ in Gewichtungen ist KEIN Spielwert-Modifier
WEIGHT_CTX = {"ai_weight", "weight", "weight_modifier", "ai_chance", "chance", "mean_time_to_happen",
              "random_weight", "spawn_chance", "ai_will_do", "opinion_modifier", "cost", "upkeep", "produces",
              "ai_weight_modifier", "selection_weight", "weight_mult", "inline_script", "random_list"}
MOD_SKIP = {"add", "factor", "set", "mult", "weight", "base", "subtract", "value", "min", "max", "months", "days",
            "years"}


def scan_modifiers(toks: list[str], lines: list[int], rel: str, refs: list[Reference]) -> None:
    """Modifier-Namen in modifier = { … } und verwandten Blöcken."""
    stack: list[str] = []          # Namen der offenen Blöcke
    in_mod = False                 # innerster Block ist ein Modifier-Block
    n = len(toks)
    for i, tok in enumerate(toks):
        if tok == "{":
            stack.append(toks[i - 2] if i >= 2 and toks[i - 1] == "=" else "")
            in_mod = stack[-1] in MOD_BLOCKS
        elif tok == "}":
            if stack:
                stack.pop()
            in_mod = bool(stack) and stack[-1] in MOD_BLOCKS
        elif in_mod and i + 2 < n and toks[i + 1] == "=" \
                and NUMBER.match(toks[i + 2]) and tok not in MOD_SKIP \
                and not WEIGHT_CTX.intersection(stack) and not tok.startswith("@"):
            refs.append(Reference("mod_" + tok, "Modifier (Tooltip-Text)", rel, lines[i], alt=tok))


def scan_script_file(path: Path, rel: str, folder: str, refs: list[Reference], only_modifiers: bool = False) -> None:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return
    scan_text(text, rel, folder, refs, only_modifiers)


def scan_text(text: str, rel: str, folder: str, refs: list[Reference], only_modifiers: bool = False) -> None:
    """Welche Texte braucht dieses Stück Skript? folder: Ordner unter common, bei Events „events“."""
    has_mod = "modifier" in text   # jeder Name in MOD_BLOCKS enthält das Wort
    if only_modifiers and not has_mod:
        return
    toks, lines = tokenize(text)
    if has_mod:
        scan_modifiers(toks, lines, rel, refs)
    if only_modifiers:
        return
    n = len(toks)
    depth = 0
    top = TOPLEVEL_FOLDERS.get(folder)
    in_component = False
    for i, tok in enumerate(toks):
        if tok == "{":
            depth += 1
            continue
        if tok == "}":
            depth = max(0, depth - 1)
            if depth == 0:
                in_component = False
            continue
        if i + 2 >= n or toks[i + 1] != "=":
            continue
        val, line, vline = toks[i + 2], lines[i], lines[i + 2]

        # Oberste Definition (z. B. Trait, Tradition, Technologie)
        if depth == 0 and val == "{" and not tok.startswith("@"):
            if folder in ("component_templates", "section_templates"):
                in_component = True
            elif top:
                kat, prefix, desc_suffix = top
                pk = tok if tok.startswith(prefix) else prefix + tok
                refs.append(Reference(pk, kat, rel, line, alt=tok))
                if desc_suffix:
                    refs.append(Reference(pk + desc_suffix, kat + " (Beschreibung)", rel, line, alt=tok + desc_suffix))
            continue

        if val in ("{", "="):
            continue
        v = unquote(val)

        # Schiffskomponenten: key = "X"  ->  Name X (X_DESC ist auch bei Vanilla oft nicht vorhanden)
        if in_component and depth == 1 and tok == "key":
            if folder == "section_templates":
                # Sektionsnamen erscheinen im Schiffsdesigner; KI-Hilfsschlüssel (ai_…) nie
                if not v.lower().startswith("ai_"):
                    refs.append(Reference(v, "Schiffssektion", rel, vline))
            else:
                refs.append(Reference(v, "Schiffskomponente", rel, vline))
            continue
        if folder == "section_templates":
            continue                      # Slot-Namen usw. in Sektionen sind keine Anzeigetexte

        if folder == "traditions" and tok == "name":
            continue  # Swap-Namen der Traditionen: auch bei Vanilla ohne eigenen Text
        if tok in LOC_ATTRS and looks_like_key(v):
            if tok == "name" and folder in NAME_PREFIX and not v.startswith(NAME_PREFIX[folder]):
                v = NAME_PREFIX[folder] + v
            kat = f"{folder}: {tok}" + (" (Beschreibung)" if tok == "desc" and folder != "events" else "")
            refs.append(Reference(v, kat, rel, vline))


def collect_references(mod_root: Path, progress=None, only_modifiers: bool = False) -> list[Reference]:
    refs: list[Reference] = []
    files: list[tuple[Path, str]] = []
    for sub in ("common", "events"):
        base = mod_root / sub
        if not base.is_dir():
            continue
        for path in base.rglob("*.txt"):
            rel = str(path.relative_to(mod_root)).replace("\\", "/")
            parts = rel.split("/")
            folder = parts[1] if sub == "common" and len(parts) > 2 else sub
            if folder in SKIP_FOLDERS or (len(parts) > 1 and parts[1] in SKIP_FOLDERS):
                continue
            if folder == "technology" and len(parts) > 3:
                continue  # technology/tier, technology/category: keine Technologien
            files.append((path, folder))
    for n, (path, folder) in enumerate(files, start=1):
        rel = str(path.relative_to(mod_root)).replace("\\", "/")
        scan_script_file(path, rel, folder, refs, only_modifiers)
        if progress and n % 100 == 0:
            progress(n, len(files))
    if progress:
        progress(len(files), len(files))
    return refs


def collect_species_name_keys(*roots: Path) -> set[str]:
    """Einträge aus common/species_names gelten als gültige Namen (z. B. für rename_species)."""
    keys: set[str] = set()
    for root in roots:
        base = root / "common" / "species_names"
        if not base.is_dir():
            continue
        for path in base.rglob("*.txt"):
            depth = 0
            toks, _ = tokenize(path.read_text(encoding="utf-8-sig", errors="replace"))
            for i, tok in enumerate(toks):
                if tok == "{":
                    depth += 1
                elif tok == "}":
                    depth = max(0, depth - 1)
                elif depth == 1 and i + 2 < len(toks) and toks[i + 1] == "=" and toks[i + 2] == "{":
                    keys.add(tok)
    return keys


# --------------------------------------------------------------------------
# Auswertung
# --------------------------------------------------------------------------

TIER_SUFFIX = re.compile(r"^(.*?)(_\d+)(_desc)?$")


EN_STOPWORDS = {"the", "of", "and", "to", "is", "a", "an", "our", "your", "their", "will", "with", "for",
                 "this", "that", "has", "have", "are", "be", "in", "on", "from", "we", "they", "it", "by",
                 "can", "not", "all", "its", "into", "been", "was", "were", "more", "than"}


NAME_KEY = re.compile(r"(^NAME_|_SHIP_|_CHR_|_FLEET_|_PLANET_|_ARMY_|_CLASS_|_SYSTEM_|_STATION_|_ORD$|_SEQ|NCC"
                      r"|_xx|^format\.)", re.IGNORECASE)


def _is_trivial(key: str, file: str, text: str) -> bool:
    """True, wenn Gleichheit EN = DE normal ist (Eigennamen, Schiffsnamen, Namenslisten, Variablen)."""
    clean = re.sub(r"\$[^$]*\$|\[[^\]]*\]|§.|£[^£ ]*£?|\\n", " ", text)
    words = [w for w in re.findall(r"[A-Za-z']+", clean.lower()) if len(w) > 1]
    if clean.strip().startswith(("<", "%")):
        return True                       # Platzhalter wie <…_names> oder %N/C%
    if sum(w in EN_STOPWORDS for w in words) >= 2:
        return False                      # erkennbar englischer Satz
    if "name_list" in file or "random_names" in file or NAME_KEY.search(key):
        return True                       # Namenslisten: Eigennamen bleiben gleich
    return len(words) < 2                 # einzelne Wörter / Eigennamen


VAR_REF = re.compile(r"\$([A-Za-z0-9_.\-']+)(?:\|[^$]*)?\$")
# Automatisch gebildeter Modifier-Name, z. B. "Planet Administrators Unity Produces Mult"
AUTONAME = re.compile(r"^(?:[A-Z][A-Za-z]*\s){2,}(?:Mult|Add)$")


TOP_OBJ = re.compile(r"^([A-Za-z0-9_.\-]+)\s*=\s*\{", re.M)


def script_object_names(*roots: Path) -> set[str]:
    """Namen aller Top-Level-Objekte in common/ (Jobs, Gebäude, Ressourcen …) – die Engine kennt sie als $name$."""
    names: set[str] = set()
    for root in roots:
        if not root or not (root / "common").is_dir():
            continue
        for p in (root / "common").rglob("*.txt"):
            try:
                names |= {m.lower() for m in TOP_OBJ.findall(p.read_text(encoding="utf-8-sig", errors="replace"))}
            except OSError:
                pass
    return names


def check_text_quality(index: "LocIndex", only_mod: bool = True, extra_known: set[str] | None = None,
                       lang2: str = "german") -> list[Finding]:
    """Verweise $schlüssel$ auf nicht vorhandene Schlüssel und rohe Modifier-Namen als Text.
    extra_known: weitere gültige Namen (Skriptobjekte, von Vanilla benutzte Verweise), alles kleingeschrieben."""
    out: list[Finding] = []
    # Was Vanilla selbst per $…$ einbindet, löst die Engine auf – auch ohne Eintrag in den Textdateien
    known_low = set(extra_known or ()) | index.vanilla_refs
    for lang in index.lower.values():
        known_low |= set(lang)
    seen: set[tuple[str, str, str]] = set()
    for lang in ("english", lang2):
        for key, e in index.entries.get(lang, {}).items():
            if only_mod and e.source != "mod":
                continue
            for name in VAR_REF.findall(e.text):
                # Laufzeitvariablen ($VALUE$, $NAME$, $num$) sind keine Schlüssel – geprüft werden nur
                # kleingeschriebene mit _ und Modifier-Namen ($MOD_…$, in Tooltips üblich)
                if "_" not in name or (name != name.lower() and not name.startswith("MOD_")) \
                        or name.lower() in known_low \
                        or (key, lang, name) in seen:
                    continue
                seen.add((key, lang, name))
                out.append(Finding("VERWEIS", key, f"Textverweis ({lang})", e.file, e.line,
                                   text_en=index.entries.get("english", {}).get(key, e).text if lang == "english" else "",
                                   text_de=e.text if lang != "english" else "",
                                   hinweis=f"Der Text bindet ${name}$ ein, diesen Schlüssel gibt es nicht – "
                                           f"im Spiel bleibt die Stelle leer."))
            if AUTONAME.match(e.text.strip()):
                out.append(Finding("ROHNAME", key, f"Text ({lang})", e.file, e.line,
                                   text_en=e.text if lang == "english" else "",
                                   text_de=e.text if lang != "english" else "",
                                   hinweis="Der Text ist ein automatisch gebildeter englischer Modifier-Name "
                                           "(Platzhalter), kein echter Text."))
    return out


def check_duplicates(index: "LocIndex") -> list[Finding]:
    """Schlüssel, die in der Mod mehrfach mit verschiedenem Text stehen. Gleiche Texte und Namenslisten zählen nicht."""
    out: list[Finding] = []
    for (lang, key), entries in index.duplicates.items():
        first = entries[0]
        other = next((e for e in entries[1:] if e.text.strip() != first.text.strip()), None)
        if other is None or NAME_KEY.search(key) \
                or any("name_list" in e.file or "random_names" in e.file for e in entries):
            continue
        both = " ≠ ".join(f"“{e.text[:120]}” ({e.file}:{e.line})" for e in (first, other))
        out.append(Finding("DOPPELT", key, f"Text ({lang})", other.file, other.line,
                           text_en=both if lang == "english" else "",
                           text_de=both if lang != "english" else "",
                           hinweis=f"Der Schlüssel steht schon in {first.file}:{first.line}, dort mit anderem Text. "
                                   f"Welcher Text erscheint, entscheidet das Spiel beim Laden – einen Eintrag entfernen."))
    return out


def analyse(mod_root: str | Path, game_root: str | Path | None = None, progress=None,
            index_out: list | None = None, lang: str = "german") -> list[Finding]:
    """index_out: optionale Liste, in die der LocIndex für die Detailansicht gelegt wird.
    lang: Sprache, die mit Englisch verglichen wird. Finding.text_de enthält dann deren Text."""
    named = loclang.name(lang)
    mod_root = Path(mod_root)
    game_root = Path(game_root) if game_root else None

    if progress:
        progress(0, 0, "Lese Lokalisierung …")
    index = build_loc_index(mod_root, game_root, ("english", lang))
    if index_out is not None:
        index_out.append(index)
    en = index.entries.get("english", {})
    de = index.entries.get(lang, {})
    en_low = index.lower.get("english", {})
    de_low = index.lower.get(lang, {})

    findings: list[Finding] = list(index.file_issues)

    if progress:
        progress(0, 0, "Lese Skriptdateien …")
    refs = collect_references(mod_root, (lambda n, t: progress(n, t, "Lese Skriptdateien …")) if progress else None)

    species_names = collect_species_name_keys(*(p for p in (game_root, mod_root) if p))

    def known(k: str) -> bool:
        return k in en or k in de

    vanilla_mods: set[str] = set()
    if game_root and any(r.kategorie.startswith("Modifier") for r in refs):
        if progress:
            progress(0, 0, "Vergleiche Modifier mit Vanilla …")
        vanilla_mods = {r.alt for r in collect_references(game_root, only_modifiers=True)}

    # Geschwister-Beleg: gleiche Bauart mit anderer Größe / anderem Endstück hat einen Text
    # dict statt set: feste Reihenfolge, sonst nennt jeder Lauf ein anderes Gegenstück (Hash-Zufall von Python)
    known_low_all = dict.fromkeys([*en_low, *de_low])
    by_stem: dict[str, str] = {}
    by_dot: dict[str, str] = {}
    for k in known_low_all:
        if "." in k:
            by_dot.setdefault(k.rsplit(".", 1)[0], k)
        elif "_" in k:
            by_stem.setdefault(k.rsplit("_", 1)[0], k)
    sizes = ("small_", "medium_", "large_", "extra_large_", "titanic_", "point_defence_")
    buckets: dict[str, list[tuple[str, str]]] = {}     # Anfang -> (Schlüssel, Schlüssel ohne Endnummer)
    for k in known_low_all:
        buckets.setdefault(k[:8], []).append((k, k.rstrip("0123456789")))

    def similar(key: str) -> str:
        """Fast gleicher vorhandener Schlüssel (Tippfehler / Copy-Paste), nicht bloß eine andere Nummer."""
        import difflib
        kl = key.lower()
        base = kl.rstrip("0123456789")
        cands = [c for c, b in buckets.get(kl[:8], []) if b != base]
        m = difflib.get_close_matches(kl, cands, n=1, cutoff=0.9)
        return (en_low.get(m[0]) or de_low.get(m[0]) or m[0]) if m else ""

    def sibling(key: str) -> str:
        kl = key.lower()
        for p in sizes:
            if kl.startswith(p):
                for q in sizes:
                    if q != p and q + kl[len(p):] in known_low_all:
                        return (en_low.get(q + kl[len(p):]) or de_low.get(q + kl[len(p):]) or q + kl[len(p):])
        if "." in kl:                                  # Event-Texte: gleiches Event/gleiche Option hat Texte
            stem = kl.rsplit(".", 1)[0]
            k = stem if stem in known_low_all else by_dot.get(stem, "")
        else:
            stem = kl.rsplit("_", 1)[0]
            k = by_stem.get(stem, "") if stem != kl and len(stem) >= 8 else ""
        return (en_low.get(k) or de_low.get(k) or k) if k else ""

    seen: set[str] = set()
    for r in refs:
        if r.key in seen:
            continue
        seen.add(r.key)
        if known(r.key) or (r.alt and known(r.alt)) or r.key in species_names:
            continue
        if r.kategorie.startswith("Modifier"):
            # MOD_… in Großbuchstaben ist normal; von Vanilla benutzte Modifier benennt die Engine selbst
            if r.key.lower() in en_low or r.key.lower() in de_low or r.alt in vanilla_mods:
                continue
            findings.append(Finding("FEHLT_BEIDE", r.key, r.kategorie, r.file, r.line,
                                    hinweis=f"Modifier „{r.alt}“ hat keinen Text (mod_/MOD_{r.alt}) – im Tooltip "
                                            f"erscheint ein automatisch gebildeter englischer Name."))
            continue
        # Gestufte Traits (…_2, …_3): Vanilla definiert dafür keinen eigenen Text, das Spiel nutzt den Grundnamen
        m = TIER_SUFFIX.match(r.key)
        if m and r.kategorie.startswith("Trait") and known(m.group(1) + (m.group(3) or "")):
            continue
        is_desc = r.kategorie.endswith("(Beschreibung)")
        alt = en_low.get(r.key.lower()) or de_low.get(r.key.lower())
        if alt:
            findings.append(Finding("SCHREIBWEISE", r.key, r.kategorie, r.file, r.line,
                                    text_en=en[alt].text if alt in en else "",
                                    text_de=de[alt].text if alt in de else "",
                                    hinweis=f"Nur als '{alt}' vorhanden. Prüfen, ob Stellaris hier Groß-/Kleinschreibung unterscheidet."))
            continue
        if is_desc:
            findings.append(Finding("FEHLT_BESCHREIBUNG", r.key, r.kategorie, r.file, r.line,
                                    hinweis=f"Beschreibungstext fehlt in EN und {loclang.code(lang)}. Kann Absicht sein – im Spiel prüfen, ob ein roher Schlüssel im Tooltip erscheint."))
        else:
            sib = sibling(r.key)
            sim = similar(r.key)
            findings.append(Finding("FEHLT_BEIDE", r.key, r.kategorie, r.file, r.line,
                                    hinweis=("Im Skript verwendet, aber weder englischer noch deutscher Text vorhanden." if lang == "german" else
                                             f"Im Skript verwendet, aber weder auf Englisch noch auf {named} ein Text vorhanden.")
                                    + (f" Ähnlicher vorhandener Schlüssel: {sim} – Tippfehler/Copy-Paste?" if sim else "")
                                    + (f" Beleg: Das Gegenstück {sib} hat einen Text – hier fehlt er sehr "
                                       f"wahrscheinlich wirklich." if sib else
                                       " Kein Gegenstück mit Text gefunden – kann auch ein versteckter Eintrag sein.")))

    if progress:
        progress(0, 0, "Prüfe Textverweise …")
    extra = script_object_names(mod_root, game_root)
    findings += check_text_quality(index, extra_known=extra, lang2=lang)
    findings += check_duplicates(index)
    rohname = {f.key for f in findings if f.status == "ROHNAME"}

    # Vergleich EN <-> Sprache (nur Schlüssel, die die Mod selbst definiert)
    for key, e in en.items():
        if e.source != "mod":
            continue
        index.compared += not _is_trivial(key, e.file, e.text)
        d = de.get(key)
        if d is None:
            findings.append(Finding("FEHLT_DE", key, "Übersetzung", e.file, e.line, text_en=e.text,
                                    hinweis="Englischer Text vorhanden, deutscher fehlt." if lang == "german" else
                                    f"Englischer Text vorhanden, auf {named} fehlt er."))
        elif d.text == e.text and key not in rohname and not _is_trivial(key, d.file, e.text):
            findings.append(Finding("UNUEBERSETZT", key, "Übersetzung", d.file, d.line,
                                    text_en=e.text, text_de=d.text,
                                    hinweis="Deutscher Eintrag ist identisch mit dem englischen." if lang == "german" else
                                    f"Der Eintrag auf {named} ist identisch mit dem englischen."))
    if lang != "german" and index_out is not None:      # der Rest des Werkzeugs arbeitet weiter mit Englisch und Deutsch
        index.lower.pop(lang, None)
        build_loc_index(mod_root, game_root, ("german",), index)
    return findings


if __name__ == "__main__":
    import argparse, csv, collections, sys, time
    ap = argparse.ArgumentParser(description="STNH-Lokalisierungsscanner")
    ap.add_argument("mod")
    ap.add_argument("--game", default=None)
    ap.add_argument("--csv", default=None)
    ap.add_argument("--lang", default="german", help="Ordnername der Sprache, z. B. russian")
    a = ap.parse_args()
    t0 = time.time()
    res = analyse(a.mod, a.game, lambda n, t, msg="": print(f"\r{msg} {n}/{t}", end="", file=sys.stderr), lang=a.lang)
    print(file=sys.stderr)
    print(collections.Counter(f.status for f in res), f"{time.time() - t0:.1f} s")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, fieldnames=list(Finding("", "", "", "", 0).as_dict()), delimiter=";")
            w.writeheader()
            for f in res:
                w.writerow(f.as_dict())

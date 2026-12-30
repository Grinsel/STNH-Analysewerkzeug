"""Sprachen der Mod-Texte: Welche gibt es, und wie heißen sie? (nicht zu verwechseln mit der Sprache des Werkzeugs)"""
from __future__ import annotations

from pathlib import Path

# Ordnername -> (deutsch, englisch, Kürzel). Unbekannte Ordner funktionieren auch, sie heißen dann wie der Ordner.
NAMES = {
    "german": ("Deutsch", "German", "DE"),
    "russian": ("Russisch", "Russian", "RU"),
    "spanish": ("Spanisch", "Spanish", "ES"),
    "french": ("Französisch", "French", "FR"),
    "polish": ("Polnisch", "Polish", "PL"),
    "braz_por": ("Portugiesisch (Brasilien)", "Brazilian Portuguese", "PT"),
    "simp_chinese": ("Chinesisch", "Simplified Chinese", "ZH"),
    "japanese": ("Japanisch", "Japanese", "JA"),
    "korean": ("Koreanisch", "Korean", "KO"),
}


def _entry(lang: str) -> tuple[str, str, str]:
    plain = lang.replace("_", " ").title()
    return NAMES.get(lang, (plain, plain, lang[:2].upper()))


def name(lang: str) -> str:
    return _entry(lang)[0]


def english(lang: str) -> str:
    return _entry(lang)[1]


def code(lang: str) -> str:
    return _entry(lang)[2]


# Sprache des Werkzeugs -> Sprachordner der Mod. Für Finnisch, Italienisch und Walisisch hat Stellaris keinen
OWN = {"de": "german", "ru": "russian", "es": "spanish", "fr": "french", "pl": "polish", "pt": "braz_por"}


def pick(cfg: dict, there: list[str], own: str) -> str:
    """Welche Sprache steht neben Englisch? Die gewählte, sonst die des Nutzers, sonst Deutsch, und nur eine, zu der die Mod Texte hat."""
    return next((x for x in (cfg.get("texts_lang"), OWN.get(own), "german") if x in there), there[0] if there else "german")


def adapt(text: str, lang: str) -> str:
    """Kurze Beschriftung wie „Fehlt EN + DE“ oder „German entry missing“ für eine andere Sprache."""
    return text if lang == "german" else text.replace("DE", code(lang)).replace("German", english(lang))


def available(mod_root: Path) -> list[str]:
    """Sprachordner der Mod außer Englisch: nur solche mit passenden Dateien (…_l_<sprache>.yml)."""
    base = Path(mod_root) / "localisation"
    try:
        found = [d.name for d in base.iterdir() if d.is_dir() and d.name != "english" and next(d.rglob(f"*_l_{d.name}.yml"), None)]
    except OSError:
        return []
    order = list(NAMES)
    return sorted(found, key=lambda x: (order.index(x) if x in order else 99, x))

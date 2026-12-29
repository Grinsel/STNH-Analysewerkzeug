"""Wie heißt ein fett gedruckter Name aus der deutschen Anleitung in einer anderen Sprache? Für test_guides.py und für alle, die eine Anleitung übersetzen:

  python tests/guidewords.py <Sprache>      alle Namen mit ihrer Übersetzung, so müssen sie in der Anleitung stehen
"""
import functools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import guidesite  # noqa: E402

BOLD = re.compile(r"\*\*(.+?)\*\*")
bare = lambda s: re.sub(r"\s+", " ", re.sub(r"[\s….:]+$", "", s.strip()))


@functools.cache
def table(lang: str) -> dict[str, str]:
    """deutscher Text -> dieser Text, Lücken auf Englisch"""
    both = json.loads((ROOT / "sprachen.json").read_text(encoding="utf-8"))
    own = {k: v[lang] for k, v in both.items()} if lang in ("en", "fi") else json.loads((ROOT / "sprachen" / f"{lang}.json").read_text(encoding="utf-8"))
    return {k: own.get(k) or v["en"] for k, v in both.items()}


@functools.cache
def _bare(lang: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for de, said in table(lang).items():
        if "\n" not in de and len(de) < 200:
            out.setdefault(bare(de), said)
    return out


@functools.cache
def _open(lang: str) -> list[tuple[re.Pattern, str]]:
    return [(re.compile("(.{1,12})".join(re.escape(p) for p in re.sub(r" +", " ", de).split("{}"))), re.sub(r" +", " ", said)) for de, said in table(lang).items() if "{}" in de and len(de.replace("{}", "").strip(" :…()")) > 2 and "\n" not in de]


def name(de: str, lang: str) -> str:
    """Leer = im Werkzeug steht er nicht genau so in der Tabelle, zum Beispiel ein Eigenname"""
    if de in table(lang):
        return table(lang)[de]
    if (b := bare(de)) in _bare(lang):
        said = _bare(lang)[b]
        end = de[len(de.rstrip("….: ")):].strip()                     # so schließt der Name im deutschen Text
        return bare(said) + (" " + end if end == "…" else end)
    for rx, said in sorted(_open(lang), key=lambda x: -len(x[0].pattern)):
        for whole in (de, de + " ", de + " (1)", de + "1"):
            if m := rx.fullmatch(whole):
                if whole == de:
                    values = iter(m.groups())
                    return re.sub(r"\{\}", lambda _: next(values), said)
                return bare(re.sub(r"\s*\(?\{\}\)?$", "", said))
    return ""


def bolds(text: str) -> list[str]:
    return [b for line in text.splitlines() for b in BOLD.findall(re.sub(r"`[^`]*`", "x", line))]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    seen = dict.fromkeys(b for level in guidesite.LEVELS for b in bolds((ROOT / "anleitung" / f"{level}.md").read_text(encoding="utf-8")))
    print(json.dumps({b: name(b, sys.argv[1]) for b in seen}, ensure_ascii=False, indent=1))

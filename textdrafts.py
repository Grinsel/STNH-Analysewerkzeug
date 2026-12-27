"""
Angefangene Korrekturen im Reiter „Texte & Vorschau“: je Schlüssel, was getippt, aber noch nicht in der Sammlung ist. Übersteht einen Neustart.
"""
from __future__ import annotations

import json
from pathlib import Path


class Store:
    def __init__(self, file: Path):
        self.file, self.dirty = Path(file), False
        try:
            d = json.loads(self.file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        d = d if isinstance(d, dict) else {}
        self.texts: dict[str, dict[str, str]] = {str(k): {str(a): str(b) for a, b in v.items()} for k, v in d.items() if isinstance(v, dict)}

    def put(self, key: str, texts: dict[str, str]) -> bool:
        """Leer = nichts mehr offen. Ergebnis: Ist der Schlüssel dazugekommen oder weggefallen?"""
        before = self.texts.get(key)
        if (before or {}) == texts:
            return False
        if texts:
            self.texts[key] = dict(texts)
        else:
            self.texts.pop(key, None)
        self.dirty = True
        return (before is None) != (not texts)

    def save(self) -> None:
        """Bleibt die Datei gesperrt, versucht es der nächste Aufruf noch einmal."""
        if not self.dirty:
            return
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            new = self.file.with_suffix(".tmp")
            new.write_text(json.dumps(self.texts, ensure_ascii=False, indent=1), encoding="utf-8")
            new.replace(self.file)
            self.dirty = False
        except OSError:
            pass

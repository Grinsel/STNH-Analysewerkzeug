"""
Vorschläge für das Feld „Reich“: eigene Fälle zuerst, dann eigene Spielstände, dann die Reiche der Mod. Alles bleibt auf dem PC, freier Text bleibt erlaubt.

  of_mod     vorgegebene Reiche (prescripted_countries) mit Namen aus der Lokalisierung. Der Bericht ist englisch, darum steht der englische Name vorn
  of_saves   je Kampagne der neueste Spielstand
  find       Treffer am Wortanfang, ab drei Zeichen auch mittendrin
  Names      hält fest, was schon gelesen ist, je Mod-Ordner einmal
"""
from __future__ import annotations

import re
import threading
from pathlib import Path

import report as rp
import suggestbox
from lang import tr

CASE, SAVE, MOD = "aus deinen Fällen", "aus deinen Spielständen", "aus der Mod"
CAMPAIGNS = 40                                   # so viele Spielstände werden höchstens geöffnet
NAME = re.compile(r'^\s*name\s*=\s*"?([^"\n#{}]+?)"?\s*(?:#.*)?$')


def _blocks(text: str) -> list[str]:
    """name = … auf der ersten Ebene jedes Reichs, nicht der Name des Herrschers darin."""
    out, depth = [], 0
    for line in text.splitlines():
        if depth == 1 and (m := NAME.match(line)):
            out.append(m[1].strip())
        code = re.sub(r'"[^"]*"', "", line).split("#")[0]
        depth += code.count("{") - code.count("}")
    return out


def of_mod(mod: Path) -> list[tuple[str, str]]:
    """[(englischer Name, deutscher Name oder leer)]. Ein Name ohne Text in der Lokalisierung fehlt."""
    keys: dict[str, None] = {}
    for f in sorted((mod / "prescripted_countries").glob("*.txt")):
        try:
            keys |= dict.fromkeys(_blocks(f.read_text(encoding="utf-8-sig", errors="replace")))
        except OSError:
            continue
    wanted = [k.encode() for k in keys if re.fullmatch(r"[\w.\-]+", k)]
    if not wanted:
        return []
    line = re.compile(rb'^[ \t]*(' + b"|".join(map(re.escape, wanted)) + rb'):\d*[ \t]*"(.*)"', re.M)
    texts: dict[str, dict[str, str]] = {"english": {}, "german": {}}
    for lang, got in texts.items():
        for folder in (mod / "localisation" / lang, mod / "localisation" / "replace" / lang):      # replace zuletzt, es gewinnt
            for f in sorted(folder.rglob("*.yml")):
                try:
                    data = f.read_bytes()
                except OSError:
                    continue
                for m in line.finditer(data):
                    got[m[1].decode()] = rp.clean_game_text(m[2].decode("utf-8", "replace"))
    out = {}
    for k in keys:
        en, de = texts["english"].get(k, ""), texts["german"].get(k, "")
        if (name := en or de) and not re.search(r"[$\[\]]", name):
            out.setdefault(name, de if de != name and not re.search(r"[$\[\]]", de) else "")
    return sorted(out.items())


def of_saves(root: Path) -> list[str]:
    """Neueste zuerst."""
    newest: dict[Path, tuple[float, Path]] = {}
    try:
        for p in root.rglob("*.sav") if root.is_dir() else ():
            newest[p.parent] = max(newest.get(p.parent, (0.0, p)), (p.stat().st_mtime, p))
    except OSError:
        pass
    out = []
    for _, p in sorted(newest.values(), reverse=True)[:CAMPAIGNS]:
        try:
            out.append(rp.read_save(p).realm)
        except (OSError, ValueError):
            continue
    return list(dict.fromkeys(x for x in out if x))


def find(text: str, rows: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
    """rows: (Name, anderer Name, Herkunft), die wichtigsten zuerst. Steht schon genau das da, gibt es nichts vorzuschlagen."""
    typed, first, later, seen = " ".join(text.split()).casefold(), [], [], set()
    for row in rows:
        names = [n.casefold() for n in row[:2] if n]
        if names[0] in seen:
            continue
        seen.add(names[0])
        if any(n.startswith(typed) or re.search(rf"(?<!\w){re.escape(typed)}", n) for n in names):
            first.append(row)
        elif len(typed) > 2 and any(typed in n for n in names):
            later.append(row)
    got = (first + later)[:suggestbox.MOST]
    return [] if [r[0].casefold() for r in got] == [typed] else got


class Names:
    def __init__(self, app):
        self.app, self.mod, self.saves, self.where, self.lock = app, [], None, None, threading.Lock()

    def _cases(self) -> list[tuple[str, str, str]]:
        return [(c.empire, "", CASE) for c in sorted(self.app.known_cases, key=lambda c: c.id, reverse=True) if c.empire]

    def rows(self) -> list[tuple[str, str, str]]:
        return self._cases() + [(n, "", SAVE) for n in self.saves or ()] + [(en, de, MOD) for en, de in self.mod]

    def read(self) -> None:
        """Im Hintergrund, die Mod nur einmal je Ordner."""
        with self.lock:
            now = str(self.app.cfg.get("mod_root") or ""), str(self.app.cfg.get("save_root") or "")
            if self.where != now:
                self.mod = of_mod(Path(now[0])) if now[0] else []
                self.saves = of_saves(Path(now[1])) if now[1] else []
                self.where = now

    @staticmethod
    def shown(rows: list[tuple[str, str, str]]) -> list[tuple[str, str, str, str]]:
        return [(name, name, other, tr(source)) for name, other, source in rows]

    def suggest(self, text: str) -> list[tuple[str, str, str, str]]:
        self.read()
        return self.shown(find(text, self.rows()))

    def recent(self) -> list[tuple[str, str, str, str]]:
        """Leeres Feld: zuletzt benutzte, ohne die Reiche der Mod."""
        rows = {n: (n, "", s) for n, _, s in reversed(self._cases() + [(n, "", SAVE) for n in self.saves or ()])}
        return self.shown(list(reversed(rows.values()))[:suggestbox.MOST])

    def attach(self, entry, var) -> suggestbox.Box:
        return suggestbox.Box(self.app, entry, self.suggest, var.set, self.recent, least=1)

"""
Schnelle Suche in allen Texten, für Vorschläge beim Tippen und „Meintest du …?“. Ohne Fenster, läuft im Hintergrund.

Alles wird einmal vorbereitet, danach dauert eine Suche in 100.000 Texten nur Hundertstelsekunden.
"""
from __future__ import annotations

import difflib
import re
import time

import scanner

SIGNS = re.compile(r"§.|£[^£\s]*[£ ]")
ALIKE = 0.62                                     # so ähnlich müssen sie sein (1 = gleich)


def clean(text: str) -> str:
    """Wie man den Text im Spiel sieht, klein geschrieben."""
    return " ".join(SIGNS.sub("", text).replace("\\n", " ").split()).lower()


class Quick:
    def __init__(self, index: "scanner.LocIndex", lang: str = "german"):
        self.index, self.lang = index, lang
        en, de = index.entries.get("english", {}), index.entries.get(lang, {})
        self.rows: list[tuple[str, str, str, str]] = []      # (Schlüssel, klein, Englisch, Deutsch)
        for n, key in enumerate(dict.fromkeys([*en, *de])):
            self.rows.append((key, key.lower(), clean(e.text) if (e := en.get(key)) else "", clean(d.text) if (d := de.get(key)) else ""))
            if n % 500 == 0:
                time.sleep(0)                                # die Oberfläche kommt zwischendurch dran

    def find(self, query: str, limit: int = 10) -> list[str]:
        """Schlüssel. Erst was so beginnt, dann was es enthält, Kurzes zuerst."""
        q = clean(query)
        k = query.strip().lower().replace(" ", "_")
        if len(q) < 2:
            return []
        begins, inside = [], []
        for key, low, en, de in self.rows:
            if low.startswith(k) or en.startswith(q) or de.startswith(q):
                begins.append((min(len(t) for t, w in ((low, k), (en, q), (de, q)) if t.startswith(w)), key))
            elif len(begins) < limit and (k in low or q in en or q in de):
                inside.append((min(len(t) for t, w in ((low, k), (en, q), (de, q)) if w in t), key))
        begins.sort()
        inside.sort()
        return [key for _, key in (begins + inside)[:limit]]

    def like(self, query: str, limit: int = 5) -> list[tuple[str, str]]:
        """(Schlüssel, ähnliche Schreibweise), die ähnlichsten zuerst. Erst grob nach gemeinsamen Buchstabengruppen, dann genau."""
        q = clean(query)
        if len(q) < 3:
            return []
        as_key = q.replace(" ", "_")
        near = []
        for want, parts in ((as_key, (1,)), (q, (2, 3))):
            groups = {want[i:i + 3] for i in range(len(want) - 2)}
            for row in self.rows:
                for n in parts:
                    text = row[n]
                    if abs(len(text) - len(want)) <= max(3, len(want) * .4) and (same := sum(g in text for g in groups)) * 4 >= len(groups):
                        near.append((same / (len(groups) + abs(len(text) - len(want))), want, text, row[0]))
        near.sort(reverse=True)
        best: dict[str, tuple[float, str]] = {}
        for _, want, text, key in near[:300]:
            if (score := difflib.SequenceMatcher(None, want, text, False).ratio()) >= ALIKE and text not in best:
                best[text] = (score, key)
        return [(key, text) for text, (_, key) in sorted(best.items(), key=lambda x: -x[1][0])[:limit]]

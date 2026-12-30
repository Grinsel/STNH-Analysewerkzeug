"""
„Meintest du …?“: Schlüssel und Event-IDs im Fall, die es weder in der Mod noch im Grundspiel gibt.

  suspects   Wörter, die wie ein Schlüssel oder eine Event-ID aussehen
  Names      alles, was es gibt, und die ähnlichsten Namen dazu
  Panel      Hinweis unter den Suchbegriffen: Ein Klick übernimmt einen Namen in die Suche

Ein Schlüssel, der wirklich fehlt, kann selbst der gemeldete Fehler sein. Darum ersetzt das Werkzeug nie etwas von selbst.
"""
from __future__ import annotations

import difflib
import re
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import bugsearch
import langgaps
from lang import tr
from tips import tip

MOST = 3                                         # Vorschläge je Wort
ALIKE = 0.8                                      # so ähnlich müssen sie sein (1 = gleich)
WORD = re.compile(r"(?<![\w./\\$@#-])([A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+)(?![\w/\\$]|\.\w|-\w)")
SAFE = re.compile(r"^(?:l_[a-z]+|autosave_.*|(?:save|bild|screenshot|error|game|testplan)_[\d_]+|[A-Za-z]+_\d{4}_.*)$", re.I)


def suspects(text: str) -> list[str]:
    """In der Reihenfolge des Textes. Dateinamen, Pfade und Spielstände zählen nicht."""
    ids = [i for i in bugsearch.find_event_ids(text) if re.search(rf"(?<![\w./\\]){re.escape(i)}(?!\w|\.\w)", text) and not SAFE.match(i)]
    keys = [w for w in WORD.findall(text) if len(w) >= 6 and not SAFE.match(w)]
    return list(dict.fromkeys(ids + keys))[:12]


class Names:
    """s: bugsearch.ModSearch, nach chain._index. Das Grundspiel wird erst gelesen, wenn etwas unbekannt ist."""

    def __init__(self, s, index, game: Path | None):
        self.s, self.index, self.game = s, index, Path(game) if game else None
        self.ids = {k.lower(): k for k in getattr(s, "event_defs", {})}
        self.names = {k.lower(): k for store in (index.entries.get("english", {}), getattr(s, "keyed", {}), s.defs) for k in store}
        self._parts: dict[str, set[str]] | None = None

    def exists(self, word: str) -> bool:
        low = word.lower()
        if low in self.names or low in self.ids or low in self.index.lower.get("german", {}):
            return True
        if low in langgaps._script_words(self.s):
            return True
        return self._in_game(word)

    def _in_game(self, word: str) -> bool:
        """Kommt das Wort im Skript des Grundspiels vor?"""
        if not self.game:
            return False
        want, rx = word.lower().encode(), re.compile(rb"(?<![\w.])" + re.escape(word.lower().encode()) + rb"(?![\w])")
        for sub in ("common", "events"):
            for p in (self.game / sub).rglob("*.txt"):
                try:
                    raw = p.read_bytes().lower()
                except OSError:
                    continue
                if want in raw and rx.search(raw):
                    return True
        return False

    def like(self, word: str) -> list[str]:
        """Höchstens MOST ähnliche Namen, die ähnlichsten zuerst. Objekte der Mod zählen etwas mehr als bloße Textschlüssel."""
        low = word.lower()
        if "." in low:
            pool, where = [i for i in self.ids if i[:2] == low[:2] or i.split(".")[0] == low.split(".")[0]], self.ids
        else:
            if self._parts is None:
                self._parts = {}
                for n in self.names:
                    if len(n) < 90:
                        for part in set(re.split(r"[_.]", n)):
                            self._parts.setdefault(part, set()).add(n)
            sets = sorted((self._parts.get(p, set()) for p in set(low.split("_")) if len(p) > 1 or p.isdigit()), key=len)
            pool, where = set(), self.names
            for some in sets:                                # seltene Teile zuerst, häufige nur, solange es wenige sind
                if some and (len(some) <= 4000 or not pool):
                    pool |= some
                if len(pool) > 9000:
                    break
            pool = [n for n in pool if abs(len(n) - len(low)) <= 4]
        found = []
        m = difflib.SequenceMatcher(None, b=low, autojunk=False)
        for n in pool:
            m.set_seq1(n)
            if m.real_quick_ratio() >= ALIKE and m.quick_ratio() >= ALIKE and (r := m.ratio()) >= ALIKE:
                found.append((r + (0.02 if where[n] in self.s.defs else 0), n))
        return [where[n] for _, n in sorted(found, key=lambda x: (-x[0], x[1]))[:MOST]]


def look(names: Names, text: str, known: list[str] = ()) -> list[dict]:
    """[{word, like}]. known: vom Tester schon entschiedene Wörter."""
    done = {k.lower() for k in known}
    found = [{"word": w, "like": names.like(w)} for w in suspects(text) if w.lower() not in done and not names.exists(w)]
    return [t for t in found if t["like"] or "_" in t["word"]][:5]      # „Beta7.5“ ist keine Event-ID


def finding(t: dict) -> str:
    return f"{t['word']} steht im Fall, aber weder in der Mod noch im Grundspiel." + (f" Ähnlich heißen: {', '.join(t['like'])}." if t["like"] else "") + " Tippfehler des Testers oder selbst der Fehler, das ist nicht geprüft."


def note(found: list[dict]) -> str:
    """Kurz, für die Liste einer Reihe."""
    return "" if not found else " · ⚠ " + "; ".join(tr(f"{t['word']} gibt es nicht") + (f" ({tr('ähnlich')}: {t['like'][0]})" if t["like"] else "") for t in found[:2])


class Panel(ttk.Frame):
    """take(Wort, Name, auch in der Beschreibung?), leave(Wort): so lassen und nicht mehr fragen"""

    def __init__(self, parent, scale: float, take, leave):
        super().__init__(parent)
        self.scale, self.take, self.leave, self.shown = scale, take, leave, None

    def show(self, found: list[dict]) -> bool:
        """Ergebnis: Ist etwas zu sehen?"""
        if found == self.shown:
            return bool(found)
        self.shown = [dict(t) for t in found]
        for w in self.winfo_children():
            w.destroy()
        if not found:
            return False
        self.var_desc = tk.BooleanVar(self, False)
        for t in found:
            row = ttk.Frame(self)
            row.pack(fill="x", pady=1)
            ttk.Label(row, text=f"⚠ {t['word']} gibt es weder in der Mod noch im Grundspiel." + (" Meintest du:" if t["like"] else " Nichts heißt ähnlich."), style="Muted.TLabel").pack(anchor="w")
            line = ttk.Frame(row)
            line.pack(fill="x")
            for name in t["like"]:
                ttk.Button(line, text=name, style="Small.TButton", command=lambda w=t["word"], n=name: self.take(w, n, self.var_desc.get())).pack(side="left", padx=(0, 4))
            tip(ttk.Button(line, text="stimmt so", style="Small.TButton", command=lambda w=t["word"]: self.leave(w)), "Der Schlüssel ist richtig geschrieben und fehlt wirklich. Danach nicht mehr fragen.").pack(side="left")
        if any(t["like"] for t in found):
            ttk.Checkbutton(self, text="beim Übernehmen auch in Beschreibung und Auftrag ändern", variable=self.var_desc).pack(anchor="w")
        return True

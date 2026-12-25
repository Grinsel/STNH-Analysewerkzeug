"""
Große Fälle in mehreren Schritten: Enthält der Auftrag mehrere Fragen oder Punkte, bearbeitet die lokale KI jeden einzeln.

  points    zerlegt den Auftrag, sonst die Beschreibung, in Punkte
  findings  Fundstellen nur für einen Punkt
  prompt    Anfrage für einen Punkt
  join      führt die Ergebnisse zusammen: Ursache und Lösung schreibt eine letzte Anfrage, Textänderungen und Dateien sammelt das Werkzeug selbst
  Window    zeigt die Schritte vorher, sie lassen sich ändern oder weglassen

Der Stand steht im Fall (Feld „stages“) und wird nach jedem Schritt gespeichert. Nach Abbrechen, Absturz oder Neustart geht es beim nächsten weiter.
An Claude geht hier nichts.
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

import bugsearch
import cases as cs
import localtools
import places
import precheck

MARK = "TEILERGEBNISSE ZUSAMMENFÜHREN"           # daran erkennt das Debug-Protokoll die Anfrage, siehe gui.complete
MOST = 12                                        # mehr Schritte zeigt das Fenster nicht einzeln
ITEM = re.compile(r"^[ \t]*(?:\(?\d{1,2}[.)]|[a-z]\)|[-*•–▪])[ \t]+(\S.*)$")
HEADS = ("Ursache", "Lösung", "Textänderungen", "Dateien", "Kurzfassung", "Discord")
UNCLEAR, DONE = "unklar", "fertig"


# --------------------------------------------------------------------------
# Punkte
# --------------------------------------------------------------------------

def _list(text: str) -> list[str]:
    """Aufzählung: Was ohne neues Zeichen folgt, gehört zum Punkt davor."""
    out: list[str] = []
    for line in text.splitlines():
        if m := ITEM.match(line):
            out.append(m.group(1).strip())
        elif out and line.strip():
            out[-1] += " " + line.strip()
    return out


def _questions(text: str) -> list[str]:
    parts = [p.strip() for p in re.findall(r"[^?]+\?+", " ".join(text.split()))]
    rest = " ".join(text.split())[sum(len(p) for p in re.findall(r"[^?]+\?+", " ".join(text.split()))):].strip()
    return parts + ([rest] if len(rest) > 15 else []) if len(parts) > 1 else []


def points(desc: str, task: str) -> list[str]:
    """Höchstens MOST Punkte, leer = kleiner Fall. Der Auftrag zählt zuerst, eine Aufzählung in der Beschreibung nur, wenn er keine hat."""
    own = bugsearch.split_task(desc)
    task = "\n".join(x for x in (task.strip(), *own[1]) if x)
    lines = [x.strip() for x in task.splitlines() if len(x.strip()) > 10]
    found = next((p for p in (_list(task), _questions(task), lines if len(lines) > 2 else [], _list(own[0].split(bugsearch.READ_MARK)[0])) if len(p) > 1), [])
    return found[:MOST - 1] + ([" / ".join(found[MOST - 1:])] if len(found) >= MOST else [])


def fresh(desc: str, task: str, old: dict | None = None) -> dict:
    """Schritte für diesen Fall. Was für denselben Punkt schon fertig ist, bleibt."""
    old = old if isinstance(old, dict) and not old.get("done") else {}
    if old.get("about") == [desc, task] and old.get("steps"):
        return old
    have = {s["text"]: s for s in old.get("steps", []) if isinstance(s, dict) and s.get("answer")}
    return {"about": [desc, task], "steps": [have.get(p, {"text": p, "answer": "", "state": ""}) for p in points(desc, task)]}


def next_step(state: dict) -> int:
    """Index des ersten offenen Schritts, Anzahl der Schritte = alle fertig."""
    return next((n for n, s in enumerate(state["steps"]) if not s.get("answer")), len(state["steps"]))


# --------------------------------------------------------------------------
# Anfragen
# --------------------------------------------------------------------------

LOOSE = re.compile(r"\n?## Gefundene Anzeigetexte \(Lokalisierung\).*\Z", re.S)


def findings(s, ctx: str, point: str) -> str:
    """Befunde, Vorprüfung und Event bleiben. Texte des Events nur, wenn sie zum Punkt passen, dazu eine eigene Suche nach dem Punkt."""
    terms = bugsearch.extract_terms(point) or bugsearch.task_terms(point)
    words = {w[:7] for t in terms for w in re.findall(r"\w{4,}", t.casefold())} | {k.lower() for k in precheck.KEY.findall(point)}

    def fitting(m: re.Match) -> str:
        rows = localtools.LOC_ROW.findall(m[2])
        said = {}
        for _, key, _, _, text in rows:
            said[key] = said.get(key, key) + " " + text.casefold()
        hits = [{k for k, t in said.items() if w in t.casefold()} for w in words]
        keys = set().union(*(h for h in hits if len(h) <= max(3, len(said) // 5)))      # „Tooltip“ steht überall und sagt nichts
        if not keys:
            return m[0]                                      # nichts passt sichtbar: lieber alle, gekürzt wird vor dem Senden
        kept = [f'{lang} {key}  ({file}:{no}):\n   "{text}"' for lang, key, file, no, text in rows if key in keys]
        return f"{m[1]}\n" + "\n".join(kept) + f"\n({len({r[1] for r in rows}) - len(keys)} weitere Texte passen nicht zu diesem Punkt)"
    base = localtools.OWN_TEXTS.sub(fitting, LOOSE.sub("", "\n" + ctx)).lstrip("\n")
    base = localtools.SPARE.sub(fitting, base)
    if s is None or not terms:
        return base
    found: dict[str, set[str]] = {}
    texts = s.search_loc(terms, found=found)[:10]
    scripts = s.search_script([h.key for h in texts], found=found) if texts else []
    return base + "\n\n" + bugsearch.build_context_text(point, texts, scripts, s, max_chars=9000)


def about(point: str, n: int, total: int, task: str) -> str:
    """Auftrag für einen Schritt."""
    return (f"Bearbeite NUR diesen einen Punkt (Schritt {n} von {total}), die übrigen kommen einzeln dran:\n{point}"
            + (f"\n\nDer ganze Auftrag, nur zur Einordnung:\n{task.strip()[:1500]}" if task.strip() and _flat(task) != _flat(point) else ""))


def _flat(text: str) -> str:
    return " ".join(text.split()).casefold()


def sections(answer: str) -> dict[str, str]:
    """Überschrift -> Text, wie die Analyse sie verlangt."""
    out, found = {}, list(re.finditer(r"^#+[ \t]*\**(" + "|".join(HEADS) + r")\b[^\n]*$", answer, re.M | re.I))
    for m, after in zip(found, [*found[1:], None]):
        out.setdefault(next(h for h in HEADS if h.lower() == m[1].lower()), answer[m.end():after.start() if after else len(answer)].strip())
    return out


def _nothing(text: str) -> bool:
    return text.strip(" .-*\n").casefold() in ("", "keine", "none", "ei mitään")


def summary_prompt(desc: str, steps: list[dict]) -> str:
    parts = []
    for n, s in enumerate(steps, 1):
        got = sections(s["answer"])
        body = "unklar geblieben, kein Beleg" if s["state"] == UNCLEAR else f"Ursache: {got.get('Ursache', s['answer'])[:3000]}\nLösung: {got.get('Lösung', '')[:2000]}"
        parts.append(f"## Punkt {n}: {s['text'][:400]}\n{body}")
    return f"""{MARK}

Ein Fehler in der Stellaris-Mod "Star Trek New Horizons" wurde Punkt für Punkt untersucht. Führe die Teilergebnisse zu einer Analyse zusammen.
- Übernimm nur, was unten steht, samt Dateien und Zeilennummern. Erfinde nichts und lass kein Ergebnis weg.
- Haben mehrere Punkte dieselbe Ursache, nenne sie einmal und sag, für welche Punkte sie gilt. Sonst behalte die Nummern.
- Widersprechen sich zwei Ergebnisse, sag das.
- Unklare Punkte bleiben unklar. Die übrigen Ergebnisse gelten trotzdem.

Fehlerbeschreibung des Testers:
\"\"\"{desc.strip()[:3000]}\"\"\"

{chr(10).join(parts)}

Antworte genau mit diesen Überschriften:
### Ursache
### Lösung
### Kurzfassung (English)
(höchstens drei Sätze auf Englisch)
### Discord (English)
(Bugreport auf Englisch für das Discord-Forum, höchstens 1500 Zeichen, mit Dateien und Zeilennummern)
"""


def join(desc: str, steps: list[dict], ask) -> str:
    """ask(Prompt) -> Antwort. Eine unbrauchbare Zusammenfassung verwirft keine Ergebnisse: Dann stehen sie nummeriert untereinander."""
    clear = [(n, s, sections(s["answer"])) for n, s in enumerate(steps, 1) if s["state"] != UNCLEAR]
    open_ones = [(n, s) for n, s in enumerate(steps, 1) if s["state"] == UNCLEAR]
    if not clear:
        return "### Belege fehlen\n" + "\n".join(f"- Punkt {n}, {s['text'][:160]}: " + " ".join(re.sub(r"^#+.*$", "", s["answer"], flags=re.M).split())[:400] for n, s in open_ones)
    got = sections(ask(summary_prompt(desc, steps)))
    plain = lambda head: "\n\n".join(f"**Punkt {n}: {s['text'][:160]}**\n{part.get(head) or (s['answer'].strip() if head == 'Ursache' else '–')}" for n, s, part in clear)
    cause, fix = got.get("Ursache") or plain("Ursache"), got.get("Lösung") or plain("Lösung")
    if open_ones:                                            # das sagt das Werkzeug selbst, die KI vergisst es gern
        cause += "\n\n**Unklar geblieben:**\n" + "\n".join(f"- Punkt {n}: {s['text'][:200]}" for n, s in open_ones)
    every = lambda head: "\n".join(dict.fromkeys(line for _, _, part in clear if not _nothing(part.get(head, "")) for line in part[head].splitlines() if line.strip())) or "keine"
    out = [("Ursache", cause), ("Lösung", fix), ("Textänderungen", every("Textänderungen")), ("Dateien", every("Dateien"))]
    out += [(f"{h} (English)", got[h]) for h in ("Kurzfassung", "Discord") if got.get(h)]
    return "\n\n".join(f"### {h}\n{text}" for h, text in out)


# --------------------------------------------------------------------------
# Speichern
# --------------------------------------------------------------------------

def keep(app, case: str, state: dict) -> None:
    """In den Fall schreiben, für den gerechnet wird, auch wenn inzwischen ein anderer offen ist."""
    if case == app.case_id(create=False):
        app._stages = state
        app.save_case()
        return
    f = next((p for p in (app.CASES / f"{case}.json", app.CASES / "_archiv" / f"{case}.json") if p.is_file()), None)
    if f:
        cs.write_fields(f, stages=state)


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Window(tk.Toplevel):
    """Vor dem Start: Schritte ansehen, ändern, weglassen, oder doch alles in einer Anfrage."""

    def __init__(self, app, state: dict, go):
        """go(Stand der Schritte oder None = alles in einer Anfrage)"""
        super().__init__(app)
        self.app, self.case, self.state, self.go = app, app.case_id(), state, go
        self.rows: list[tuple[tk.BooleanVar, tk.StringVar, dict]] = []
        self.title("In mehreren Schritten analysieren")
        places.remember(app, self, "stages", (int(900 * app.scale), int(480 * app.scale)))
        self.minsize(int(640 * app.scale), int(300 * app.scale))
        self.transient(app)
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="Der Fall hat mehrere Punkte", style="Head.TLabel").pack(anchor="w")
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Die lokale KI bearbeitet jeden Punkt einzeln, nur mit den passenden Fundstellen, und fasst am Ende alles zusammen. Das dauert länger, sie sieht dafür mehr. "
                               "Du kannst die Punkte ändern oder abwählen. Jedes Ergebnis wird sofort gespeichert.")).pack(fill="x", pady=(0, 8))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, style="Accent.TButton", command=self.start)
        self.btn.pack(side="right")
        ttk.Button(low, text="Alles in einer Anfrage", command=lambda: self.leave(None)).pack(side="right", padx=8)
        ttk.Button(low, text="Abbrechen", command=self.destroy).pack(side="right")
        ttk.Button(low, text="＋ Schritt", command=lambda: self.add({"text": "", "answer": "", "state": ""}).focus_set()).pack(side="left")
        self.var_info = tk.StringVar(self)
        app._wrapped(ttk.Label(f, textvariable=self.var_info, style="Muted.TLabel")).pack(side="bottom", fill="x", pady=(6, 0))
        self.box = ttk.Frame(f)
        self.box.pack(fill="both", expand=True)
        for s in state["steps"]:
            self.add(s)
        self.bind("<Escape>", lambda e: self.destroy())
        if next_step(state):
            self.again = ttk.Button(low, text="Von vorn", command=self.restart)
            self.again.pack(side="left", padx=8)
            self.var_info.set("Fertige Schritte sind gespeichert. Änderst du ihren Text, werden sie neu bearbeitet.")
        app.apply_theme()
        self.count()

    def add(self, s: dict) -> ttk.Entry:
        row = ttk.Frame(self.box)
        row.pack(fill="x", pady=2)
        on, text = tk.BooleanVar(self, True), tk.StringVar(self, s["text"])
        ttk.Checkbutton(row, variable=on, command=self.count).pack(side="left")
        ttk.Label(row, text=f"{len(self.rows) + 1}.", width=3).pack(side="left")
        entry = ttk.Entry(row, textvariable=text)
        entry.pack(side="left", fill="x", expand=True)
        if s.get("answer"):
            ttk.Label(row, text="✓ fertig" if s["state"] != UNCLEAR else "✓ unklar", style="Muted.TLabel").pack(side="left", padx=6)
        self.rows.append((on, text, s))
        text.trace_add("write", lambda *_: self.count())
        return entry

    def chosen(self) -> list[dict]:
        out = []
        for on, text, s in self.rows:
            if on.get() and (t := text.get().strip()):
                out.append(s if t == s["text"] else {"text": t, "answer": "", "state": ""})
        return out

    def count(self):
        steps = self.chosen()
        n = next_step({"steps": steps})
        self.btn.configure(state="normal" if steps else "disabled", text="▶ Zusammenfassen" if steps and n == len(steps) else f"▶ Weiter bei Schritt {n + 1} von {len(steps)}" if n else
                           "▶ 1 Schritt analysieren" if len(steps) == 1 else f"▶ {len(steps)} Schritte analysieren")

    def restart(self):
        for _, _, s in self.rows:
            s.update(answer="", state="")
        self.state["steps"] = [s for _, _, s in self.rows]
        self.again.destroy()
        for w in self.box.winfo_children():
            w.destroy()
        steps, self.rows = [s | {"text": t.get()} for _, t, s in self.rows], []
        for s in steps:
            self.add(s)
        self.var_info.set("")
        self.count()

    def start(self):
        self.leave(self.state | {"steps": self.chosen()})

    def leave(self, state: dict | None):
        app = self.app
        if app._busy or app.batch or app.case_id(create=False) != self.case:
            self.var_info.set("Das geht erst, wenn die laufende Arbeit fertig ist." if app._busy or app.batch else "Inzwischen ist ein anderer Fall offen. Bitte dort neu starten.")
            return
        self.destroy()
        self.go(state)

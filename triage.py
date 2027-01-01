"""
Viele Entwürfe vorsortieren: Was ist klein, was ist groß, was geht lokal, wo soll Claude prüfen?

  parcels    Entwürfe zu möglichst wenigen Anfragen bündeln
  prompt     Auftrag an die KI: nur Titel, Beschreibung, Auftrag und die Zahl der Bilder, keine Fundstellen
  read       Antwort der KI in Einschätzungen zerlegen
  Window     Tabelle: ansehen, Weg ändern, abwählen, starten. Abgearbeitet wird die Reihe von batch.py

Die Einschätzung ist nur eine Empfehlung. Sie steht im Entwurf (Feld „triage“), eine Ursache oder ein Urteil steht nie darin.
"""
from __future__ import annotations

import json
import re
import tkinter as tk
from functools import partial
from pathlib import Path
from tkinter import messagebox, ttk

import batch
import cases as cs
import costs
import lang
import places
import aibutton
import ais
import steps
import tables
from lang import tr

MARK = "VORSORTIEREN VON ENTWÜRFEN"              # daran erkennt das Debug-Protokoll die Anfrage, siehe gui.complete
SIZES, WAYS = cs.SIZES, cs.WAYS
LOCAL, CHECKED, CLAUDE = WAYS
UNCLEAR = "unklar"
DESC, TASK, WHY = 1500, 500, 160
LINE = re.compile(r"^\W*E\s?(\d+)\W*\|(.+)$", re.M)
ON, OFF = "☑", "☐"


def draft(f: Path) -> dict | None:
    """Was die KI von einem Entwurf zu sehen bekommt."""
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        title = cs.titles(d.get("bugreport", {}))[0] or d.get("title") or ""
        pics = {str(p) for p in [*d.get("images", []), *d.get("bugreport", {}).get("shots", [])] if p}
        return {"id": f.stem, "title": str(title), "desc": str(d.get("desc", "")).strip(), "task": str(d.get("task", "")).strip(), "pics": len(pics)}
    except (OSError, ValueError, AttributeError, TypeError):
        return None


def told(n: int, d: dict) -> str:
    """Ein Entwurf als Text, lange Beschreibungen gekürzt."""
    short = lambda s, limit: s if len(s) <= limit else s[:limit].rstrip() + " … (gekürzt)"
    return "\n".join([f"## E{n}", f"Titel: {short(d['title'], 200)}", f"Beschreibung: {short(d['desc'], DESC)}"]
                     + ([f"Auftrag: {short(d['task'], TASK)}"] if d["task"] else []) + [f"Bilder: {d['pics']}"])


def parcels(drafts: list[dict], engine: str, context: int = 32768) -> list[list[dict]]:
    """Bündel für je eine Anfrage."""
    room = min(ais.get(engine).room, int(context * 1.5)) if ais.local(engine) else ais.get(engine).room
    out, used = [], 0
    for d in drafts:
        size = len(told(1, d))
        if not out or len(out[-1]) >= ais.get(engine).many or used + size > room:
            out.append([])
            used = 0
        out[-1].append(d)
        used += size
    return out


def prompt(drafts: list[dict]) -> str:
    return cs.private(f"""{MARK}

Ein Tester der Stellaris-Mod „Star Trek: New Horizons“ hat beim Spielen Fehler notiert. Schätze für jeden Entwurf nur ein, wie aufwendig die Prüfung wird.
Du hast keine Dateien und keine Fundstellen. Sieh nirgends nach, benutze keine Werkzeuge, und nenne weder eine Ursache noch, ob es wirklich ein Fehler ist.

GRÖSSE, genau eines davon:
- klein: Tippfehler, fehlender oder falscher Text, ein Symbol, ein einzelner Wert
- mittel: ein Event, Gebäude, Schiff oder eine Technologie verhält sich falsch, vermutlich eine Stelle
- groß: mehrere Dinge hängen zusammen, lange Ereigniskette, tritt nur manchmal auf, Absturz, Verhalten der Computergegner
- unklar: Die Beschreibung reicht nicht zum Einschätzen

WEG, genau einer davon:
- {LOCAL}: ein kleines Modell auf dem eigenen PC reicht (meist bei klein)
- {CHECKED}: das kleine Modell analysiert, Claude hilft nur, wenn es unklar bleibt (meist bei mittel)
- {CLAUDE}: gleich an Claude (meist bei groß)

GRUND: höchstens 15 Wörter, {lang.ANSWER_IN[lang.current]}. Bei „unklar“: was in der Beschreibung fehlt.

Antworte nur mit einer Zeile je Entwurf, in genau dieser Form und ohne weiteren Text:
E1 | GRÖSSE | WEG | GRUND
Zum Beispiel:
E1 | klein | {LOCAL} | nur ein fehlender Name
E2 | groß | {CLAUDE} | tritt nur manchmal auf, mehrere Events beteiligt

Die Entwürfe ({len(drafts)}):

""" + "\n\n".join(told(n, d) for n, d in enumerate(drafts, 1)))


def _size(text: str) -> str:
    text = text.lower().replace("gross", "groß")
    return next((s for s in (*SIZES, UNCLEAR) if s in text), "")


def _way(text: str) -> str:
    text = text.lower()
    return CLAUDE if "gleich" in text else CHECKED if "claude" in text or "prüft" in text else LOCAL if "lokal" in text else ""


def read(answer: str, ids: list[str]) -> dict[str, dict]:
    """Fall -> {size, way, why}. Was nicht der Form entspricht, fehlt, geraten wird nichts."""
    out: dict[str, dict] = {}
    for m in LINE.finditer(answer):
        n, parts = int(m.group(1)), [p.strip(" *`") for p in m.group(2).strip().strip("|").split("|")]
        if not 1 <= n <= len(ids) or len(parts) < 2 or ids[n - 1] in out or not (size := _size(parts[0])):
            continue
        way = _way(parts[1])
        if not way and size != UNCLEAR:
            continue
        why = " ".join(parts[2].split()) if len(parts) > 2 else ""
        out[ids[n - 1]] = {"size": size, "way": "" if size == UNCLEAR else way, "why": why[:WHY]}
    return out


def store(app, case: str, value: dict) -> bool:
    """In den Entwurf schreiben, auch wenn er gerade offen ist."""
    if case == app.case_id(create=False):
        app._triage = value
        app.save_case()
        return True
    f = app.CASES / f"{case}.json"
    return f.is_file() and cs.write_fields(f, triage=value)


def question(ways: dict[str, str]) -> str:
    """Die eine Rückfrage für alles."""
    n = {w: sum(x == w for x in ways.values()) for w in WAYS}
    total = n[CHECKED] + n[CLAUDE]                          # „automatisch“ gibt je Entwurf höchstens einmal weiter
    lines = ["1 Entwurf analysieren?" if len(ways) == 1 else f"{len(ways)} Entwürfe nacheinander analysieren?", ""]
    lines += [f"• {tr(w)}: {n[w]}" for w in WAYS if n[w]]
    return "\n".join(lines + ["", costs.text(total)])


class Window(tk.Toplevel):
    """Bleibt offen, bis gestartet wird. Schon Eingeschätztes steht gleich da, gefragt wird die KI nur auf Klick."""

    def __init__(self, app, page, chosen: list[cs.Case]):
        super().__init__(app)
        self.app, self.page = app, page
        self.todo = {c.id: c for c in chosen}
        self.on = {c.id: False for c in chosen}
        self.plan: dict[str, dict] = {}
        self.asking = False
        self.title("Entwürfe vorsortieren")
        s = app.scale
        places.remember(app, self, "triage", (int(1180 * s), int(560 * s)))
        self.minsize(int(760 * s), int(320 * s))
        self.transient(app)
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Die KI bekommt Titel, Beschreibung, Auftrag und die Zahl der Bilder, mehrere Entwürfe in einer Anfrage. "
                               "Es ist nur eine Empfehlung: Den Weg kannst du je Entwurf ändern.")).pack(fill="x")
        self.steps, self.looked, self.warned = steps.Heads(self.STEPS), False, False
        self.steps.add(f, 1).pack(fill="x", pady=(8, 0))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(4, 8))
        self.pair = aibutton.Pair(row, app, "🖥  Lokal einschätzen", "☁  Mit Claude einschätzen", self.ask)
        self.btns = {"ollama": self.pair.first, "claude": self.pair.second}
        self.pair.place(app.shelf, padx=(0, 6))
        self.badge = ttk.Label(row, text="", style="Badge.TLabel")
        self.badge.pack(side="left", padx=8)
        self.steps.add(f, 2).pack(fill="x")
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(2, 6))
        ttk.Label(row, text="Klick auf ☑ wählt ab oder an. Weg ändern: Zeilen markieren (Strg + A: alle), dann rechts wählen.", style="Muted.TLabel").pack(side="left")
        self.cmb_way = ttk.Combobox(row, state="readonly", width=20, values=[tr(w) for w in WAYS])
        self.cmb_way.pack(side="right")
        self.cmb_way.bind("<<ComboboxSelected>>", lambda e: self.set_way(WAYS[self.cmb_way.current()]))
        ttk.Label(row, text="Weg der markierten:").pack(side="right", padx=(0, 4))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(2, 0))
        self.steps.add(f, 3).pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_start = ttk.Button(low, text="▶ Entwürfe jetzt analysieren", style="Accent.TButton", command=self.start)
        self.btn_start.pack(side="right")
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right", padx=8)
        self.var_sum = tk.StringVar(self)
        ttk.Label(low, textvariable=self.var_sum).pack(side="left")
        self.var_steps, self.many = tk.BooleanVar(self, bool(app.cfg.get("batch_steps", True))), {c.id: batch.steps_of(c) for c in chosen}
        self.chk_steps = ttk.Checkbutton(low, variable=self.var_steps)      # nur zu sehen, wenn ein lokaler Entwurf mehrere Punkte hat
        self.var_info = tk.StringVar(self)
        app._wrapped(ttk.Label(f, textvariable=self.var_info, style="Muted.TLabel")).pack(side="bottom", fill="x", pady=(6, 0))
        self.tree = app._tree(f, (("title", "Titel", 330, True), ("on", "Dabei", 60, False), ("pics", "Bilder", 60, False), ("size", "Größe", 80, False),
                                  ("way", "Weg", 150, False), ("why", "Grund", 420, True)))
        self.tree.bind("<ButtonRelease-1>", self._click)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self._whole())
        self.tree.bind("<space>", lambda e: self.toggle(self.tree.selection()))
        self.raw = tk.Text(self)                             # was die KI gerade schreibt, bleibt unsichtbar
        self.bind("<Escape>", lambda e: self.destroy())
        tables.mark_from_anywhere(self, self.tree)
        for c in chosen:
            self.tree.insert("", "end", iid=c.id)
            self.plan[c.id] = self._stored(c)
            self.on[c.id] = bool(self.plan[c.id].get("way"))
            self.show(c.id)
        app.dress(self)
        self.count()
        self._look()

    STEPS = {1: "1. Einschätzen lassen", 2: "2. Weg ansehen und ändern", 3: "3. Analysieren"}

    def next_step(self) -> int:
        """Erst einschätzen, dann ansehen. Wer eine Zeile angesehen, ab- oder umgewählt hat, kann starten."""
        if any(not self.plan[i].get("size") and not self.plan[i].get("way") for i in self.todo):
            return 1
        return 3 if self.looked and self.ways() else 2

    # ---------- Zeilen ----------
    def _stored(self, c: cs.Case) -> dict:
        """Gespeicherte Einschätzung. „Komplexes Thema“ hast du selbst angekreuzt, das geht nur mit Claude."""
        v = {"size": c.size, "way": c.way, "why": c.why, "wait": c.wait}
        return self._hard(c, v)

    @staticmethod
    def _hard(c: cs.Case, v: dict) -> dict:
        return v | {"way": CLAUDE} if c.hard else v

    def show(self, i: str):
        c, v = self.todo[i], self.plan[i]
        d = draft(c.file)
        both = [x for x, o in self.todo.items() if x != i and set(o.names) & set(c.names)]      # nennen dasselbe Event oder denselben Schlüssel. Was die KI für dasselbe hält, stimmte zu oft nicht
        same = [self.app.label(self.todo[x], 40) for x in both]
        why = [x for x in ("⚠ " + tr("vermutlich dasselbe wie:") + " " + ", ".join(same) if same else "", tr("komplexes Thema, nur mit Claude") if c.hard else "",
                           tr("wartet auf Claude") if v.get("wait") else "",
                           v.get("why", "")) if x]
        self.tree.item(i, values=(self.app.label(c), ON if self.on[i] else OFF, d["pics"] if d else "", tr(v.get("size", "")) or "–", tr(v.get("way", "")) or "–", " · ".join(why)))

    def _whole(self):
        """Der Grund der markierten Zeile ungekürzt, in der Spalte ist oft kein Platz."""
        self.looked = self.looked or bool(self.tree.selection())
        if len(sel := self.tree.selection()) == 1 and not self.asking and (text := self.tree.set(sel[0], "why")):
            self.var_info.set(text)

    def _click(self, e):
        if self.tree.identify_region(e.x, e.y) == "cell" and self.tree.table.column_at(e.x) == "on" and (i := self.tree.identify_row(e.y)):
            self.toggle([i])

    def toggle(self, ids):
        """Der erste entscheidet. Wer dabei ist, braucht einen Weg: ohne Einschätzung der billigste."""
        self.looked, ids = True, [i for i in ids if i in self.todo]
        on = bool(ids) and not self.on[ids[0]]
        for i in ids:
            self.on[i] = on
            if on and not self.plan[i].get("way"):
                self._keep(i, {"way": CLAUDE if self.todo[i].hard else LOCAL})
            self.show(i)
        self.count()
        return "break"

    def set_way(self, way: str):
        ids = [i for i in self.tree.selection() if i in self.todo]
        self.cmb_way.set("")
        self.looked = True
        if not ids:
            self.var_info.set("Bitte zuerst eine oder mehrere Zeilen markieren.")
            return
        stuck = [i for i in ids if self.todo[i].hard and way != CLAUDE]
        for i in ids:
            if i not in stuck:
                self.on[i] = True
                self._keep(i, {"way": way, "wait": ""} if way != self.plan[i].get("way") else {"way": way})
                self.show(i)
        self.count()
        self.var_info.set("Komplexe Themen gehen nur mit Claude. Das Häkchen dazu steht im Fall unter „Suchen“." if stuck else "")

    def _keep(self, i: str, new: dict):
        """Ändern und im Entwurf speichern."""
        self.plan[i] = self.plan[i] | new
        if not store(self.app, i, {k: v for k, v in self.plan[i].items() if v}):
            self.var_info.set("Ein Entwurf ließ sich nicht speichern. Gibt es ihn noch?")

    def ways(self) -> dict[str, str]:
        return {i: self.plan[i]["way"] for i in self.todo if self.on[i] and self.plan[i].get("way")}

    def count(self):
        got = list(self.ways().values())
        self.btn_start.configure(text="▶ Entwürfe jetzt analysieren" if not got else "▶ 1 Entwurf jetzt analysieren" if len(got) == 1 else f"▶ {len(got)} Entwürfe jetzt analysieren")
        steps = sum(self.many.get(i, 0) for i, w in self.ways().items() if w != CLAUDE)
        self.chk_steps.configure(text=f"Punkte einzeln bearbeiten: {steps} Schritte")
        if steps:
            self.chk_steps.pack(side="left", padx=(16, 0))
        else:
            self.chk_steps.pack_forget()
        n = got.count(CHECKED) + got.count(CLAUDE)
        self.var_sum.set((f"Dabei: {len(got)} von {len(self.todo)}") + " · " + ("keine Anfrage an Claude" if not n else "höchstens 1 Anfrage an Claude" if n == 1 else
                                                                                  f"höchstens {n} Anfragen an Claude"))

    # ---------- Einschätzen ----------
    def _look(self):
        if self.winfo_exists():
            busy = self.app._busy
            for b in self.btns.values():
                b.configure(state="disabled" if busy else "normal")
            self.btn_start.configure(state="disabled" if busy or not self.ways() else "normal")
            if not busy:
                self.steps.show(self.next_step())
            if self.asking and not busy:                     # fertig, abgebrochen oder fehlgeschlagen
                self.asking = False
                self.badge.configure(text="")
            self.after(300, self._look)

    def ask(self, engine: str):
        """Nur was noch keine Einschätzung hat. Haben alle eine, werden alle neu eingeschätzt."""
        app = self.app
        if app._busy:
            return
        if not app.engine_ready(engine):
            self.var_info.set(ais.missing(engine))
            return
        self.fresh()
        open_ones = [i for i in self.todo if not self.plan[i].get("size")] or list(self.todo)
        drafts = [d for i in open_ones if (d := draft(self.todo[i].file))]
        if not drafts:
            return
        parts = parcels(drafts, engine, int(app.cfg.get("ollama_num_ctx", 32768)))
        if engine in costs.PAID and not costs.allowed(app, costs.text(len(parts)) if engine == ais.CLAUDE else costs.text(len(parts), "", engine), *(() if engine == ais.CLAUDE else (engine,))):
            self.var_info.set(ais.say("Nicht gestartet, Claude wurde nicht gefragt.", engine))
            return
        app._paid = {engine} & set(costs.PAID)
        texts = [prompt(p) for p in parts]
        self.missing: list[str] = []

        def job(complete) -> str:
            out = []
            for part, text in zip(parts, texts):
                out.append(complete(engine, text))
                app.q.put(("callback", partial(self.take, [d["id"] for d in part], out[-1])))     # was da ist, ist da, auch wenn das nächste Bündel scheitert
            return "\n".join(out)
        app._ai_case, app._extra_dirs = "", []
        app.run_ai(engine, "", self.raw, self.badge, self.done, job=job, apart=True)
        self.asking = True
        self.badge.configure(text=self.badge.cget("text") + " …")
        self.var_info.set("Die KI schätzt 1 Entwurf ein …" if len(drafts) == 1 else f"Die KI schätzt {len(drafts)} Entwürfe ein …")

    def take(self, ids: list[str], answer: str):
        """Ein Bündel ist fertig."""
        got = read(answer, ids)
        self.missing += [i for i in ids if i not in got]
        for i, v in got.items():
            if i not in self.plan or not self.winfo_exists():
                store(self.app, i, v)
                continue
            self._keep(i, self._hard(self.todo[i], v))
            self.on[i] = bool(self.plan[i]["way"])
            self.show(i)
        if self.winfo_exists():
            self.count()
        self.app.refresh_cases()
        self.page.fill()

    def done(self, _final: str):
        if not self.winfo_exists():
            return
        gone, vague = len(self.missing), sum(v.get("size") == UNCLEAR for v in self.plan.values())
        self.var_info.set("\n".join(["Eingeschätzt. Bitte ansehen, dann unten analysieren."]
                                    + ([f"Ohne brauchbare Antwort: {gone}. Noch einmal klicken fragt nur nach diesen."] if gone else [])
                                    + ([f"Beschreibung reicht nicht: {vague}. Bitte ergänzen oder den Weg selbst wählen."] if vague else [])))

    # ---------- Starten ----------
    def fresh(self):
        """Neuester Stand der Entwürfe, samt dem gerade offenen. Gelöschte fallen weg."""
        app = self.app
        app.report_page.link_entered()
        app.keep_case()
        app.refresh_cases()
        now = {c.id: c for c in app.known_cases}
        for i in list(self.todo):
            if i in now:
                self.todo[i], self.many[i] = now[i], batch.steps_of(now[i])
                self.plan[i] = self._hard(now[i], self.plan[i])
                self.show(i)
            else:
                del self.todo[i], self.on[i], self.plan[i]
                self.tree.delete(i)
        self.count()

    def start(self):
        app = self.app
        if app._busy or app.batch:
            self.var_info.set(app.why_busy())
            return
        self.fresh()
        ways, skipped, todo = self.ways(), [], []
        for i, way in ways.items():
            ok, no = batch.split([self.todo[i]], ais.CLAUDE if way == CLAUDE else ais.LOCAL, app.edition)
            todo += ok
            skipped += no
        ways = {c.id: ways[c.id] for c in todo}
        if not todo:
            self.var_info.set("Es ist kein Entwurf angekreuzt, der sich analysieren lässt.")
            return
        far, here = ais.strong(app), ais.used(app, ais.LOCAL)      # ohne lokale KI übernimmt die andere alle drei Wege
        if here and any(w != CLAUDE for w in ways.values()) and not app.engine_ready("ollama"):
            self.var_info.set("Ollama ist nicht bereit. Rechts oben auf ↻ klicken.")
            return
        if not self.warned and not any(self.plan[i].get("size") for i in ways):
            if not messagebox.askyesno("Noch nicht eingeschätzt", "Noch kein Entwurf ist eingeschätzt. Schritt 1 empfiehlt für jeden einen Weg, lokal kostet das nichts.\n\nTrotzdem jetzt analysieren?", default="no", parent=self):
                self.var_info.set("Oben bei Schritt 1 auf „Lokal einschätzen“ klicken.")
                return
            self.warned = True                               # einmal reicht
        paid = not here or any(w != LOCAL for w in ways.values())
        if paid and not app.engine_ready(far):
            self.var_info.set(ais.missing(far))
            return
        if paid and not messagebox.askyesno("Entwürfe analysieren", ais.say(question(ways if here else dict.fromkeys(ways, CLAUDE)), far), default="no", parent=self):
            return
        name = ais.get(far).name if far else ""
        how = {i: (far, "") if not here else ("ollama", name, True) if w == CHECKED and self.todo[i].wait == cs.WAITS[0] else
               {LOCAL: ("ollama", "lokal"), CHECKED: ("ollama", "automatisch" if ais.deep(far) else name), CLAUDE: (far, "")}[w] for i, w in ways.items()}
        page, model, steps = self.page, self.page.cmb_model.get(), batch.keep_choice(app, self.var_steps.get())
        self.destroy()
        batch.Batch(app, sorted(todo, key=lambda c: c.id), skipped, "ollama" if here else far, page._analysed, model=model, how=how, steps=steps)

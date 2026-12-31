"""
Einen ganzen Fall mit allen Runden zusammenfassen.

  overtaken  frühere Ursachen, die eine spätere Runde ersetzt hat, kommen gar nicht erst zur KI
  history    Beschreibung, Fragen, Ergebnisse und Tests aller Runden in der richtigen Reihenfolge, aus dem Debug-Protokoll des Falls
  sections   Antwort der KI in Abschnitte zerlegen
  Preview    gemeinsames Vorschaufenster: Felder bearbeiten, ankreuzen, übernehmen. Getipptes wird nie ungefragt ersetzt
  ToReport   daraus der Bugreport: Titel, Problem, Ursache, Lösung, Zuständigkeit
  ToSuggestion   daraus ein Vorschlag: Wie ist es jetzt? Was schlage ich vor? Warum?
"""
from __future__ import annotations

import json
import re
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import caseflow
import cases as cs
import lang
import places
import aibutton
import ais
import report as rp
import retested
import suggest
from lang import tr

MARK = "ZUSAMMENFASSUNG EINES FALLS"            # daran erkennt das Debug-Protokoll die Anfrage, siehe gui.complete
FINAL = re.compile(r"(\d+)_R(\d+)_endergebnis\.txt")
CAUSE = re.compile(r"^#+\s*\**Ursache\b", re.M)
ASSUMED = "Assumption, not confirmed yet:"


def history(folder: Path | None, shown: str = "") -> list[dict]:
    """Runden: nr, kind, text (Frage oder Auftrag), result (Urteil), tests, answer. shown: Was im Feld „KI-Analyse“ steht, wenn das Protokoll fehlt."""
    rounds, answers = [], {}
    if folder and folder.is_dir():
        for f in sorted(folder.glob("*_endergebnis.txt"), key=lambda f: int(m.group(1)) if (m := FINAL.fullmatch(f.name)) else 0):
            if m := FINAL.fullmatch(f.name):                 # je Runde zählt das letzte
                try:
                    answers[int(m.group(2))] = f.read_text(encoding="utf-8", errors="replace").strip()
                except OSError:
                    pass
        try:
            rounds = json.loads((folder / "runden.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    out = [{"nr": r.get("nr", n), "kind": r.get("art", ""), "text": r.get("text", ""), "result": r.get("ergebnis", ""), "tests": r.get("tests", []),
            "answer": answers.get(r.get("nr", n), "")} for n, r in enumerate(rounds, 1) if isinstance(r, dict)]
    if not any(r["answer"] for r in out) and shown.strip():
        out.append({"nr": len(out) + 1, "kind": "Analyse", "text": "", "result": "", "tests": [], "answer": shown.strip()})
    return [r for r in out if r["answer"] or r["tests"]]


def overtaken(rounds: list[dict]) -> tuple[list[dict], list[str]]:
    """Ursache und Lösung früherer Runden herausnehmen, sobald eine spätere Runde eine eigene nennt. Kleine lokale Modelle griffen sonst zur ersten."""
    last = max((n for n, r in enumerate(rounds) if CAUSE.search(r["answer"])), default=-1)
    out, notes = [], []
    for n, r in enumerate(rounds):
        if n < last and (m := CAUSE.search(r["answer"])):
            r = r | {"answer": r["answer"][:m.start()].rstrip() + f"\n(Ursache und Lösung dieser Runde sind überholt, es gilt Runde {rounds[last]['nr']}.)"}
            notes.append(tr(f"Ursache und Lösung aus Runde {r['nr']}: überholt durch Runde {rounds[last]['nr']}."))
        out.append(r)
    return out, notes


def told(rounds: list[dict], limit: int) -> tuple[str, list[str]]:
    """(Verlauf als Text, was dabei gekürzt wurde). Passt nicht alles hinein, wird bei den ältesten Runden gekürzt: Die späteren gelten."""
    blocks, cut, room = [], [], limit
    for r in reversed(rounds):
        head = f"### RUNDE {r['nr']}: {r['kind']}" + (f" ({r['result']})" if r["result"] else "")
        lines = [head] + ([f"Frage oder Auftrag des Testers: {r['text']}"] if r["text"] else [])
        tests = [f"Test im Spiel: {t}" for t in r["tests"]]
        answer = r["answer"]
        if len(answer) > max(room, 0):
            answer = answer[:max(room, 0)] + "\n… (gekürzt)" if room > 500 else "(aus Platzgründen weggelassen)"
            cut.append(tr(f"Runde {r['nr']} war zu lang und wurde gekürzt."))
        room -= len(answer) + sum(map(len, lines + tests))
        blocks.append("\n".join(lines + ([answer] if answer else []) + tests))
    return "\n\n".join(reversed(blocks)), cut[::-1]


def sections(answer: str, names: tuple[str, ...]) -> dict[str, str]:
    """Text unter „## NAME“, leer, wo die KI nichts geschrieben hat."""
    answer = re.sub(rf"^(#+[ \t]*\**(?:{'|'.join(names)}))\**[ \t]*[:–-]\**[ \t]*(\S.*)$", r"\1\n\2", answer, flags=re.M)      # „## TITLE: Text“ in einer Zeile
    parts = re.split(rf"^[#*\s]*({'|'.join(names)})\s*[:*]*[ \t]*$", answer, flags=re.M)
    out = {n: "" for n in names}
    for name, text in zip(parts[1::2], parts[2::2]):
        text = text.strip()
        out[name] = "" if text.strip(".()-– ").lower() in ("", "none", "n/a", "unknown", "nothing", "nichts", "keine") else text
    if "LEFT OUT" in out:                                       # kleine Modelle schreiben dort gern den ganzen Auftrag ab
        out["LEFT OUT"] = re.split(r"^#+ (?:BESCHREIBUNG|GESICHERTER|VERLAUF|RUNDE)\b", out["LEFT OUT"], maxsplit=1, flags=re.M)[0].strip()
    return out


def rules(own: str) -> str:
    """Was für jede Zusammenfassung gilt."""
    return (f"""{own}

Regeln:
- Die Runden stehen in zeitlicher Reihenfolge. Eine spätere Aussage schlägt eine frühere: Was später korrigiert, widerlegt oder im Spiel erfolglos getestet wurde, kommt nicht mehr vor.
- Erfinde nichts und ergänze nichts, was nicht im Fall steht. Fehlt etwas, bleibt der Abschnitt leer.
- Antworten an den Tester, Erklärungen zum Werkzeug, Anleitungen für seinen PC und Rückfragen fallen weg. Der Leser ist das Entwicklerteam und kennt das Gespräch nicht.
- Dateien, Zeilen, Schlüssel, Event-IDs und Code unverändert übernehmen. Spieltexte in Anführungszeichen bleiben in ihrer Sprache.
- Alle Abschnitte auf Englisch, nur LEFT OUT {lang.ANSWER_IN[lang.current]}.
- Unter LEFT OUT stichwortartig: was du weggelassen hast und warum, auch überholte Ursachen und Lösungen.
- Gib nur die Abschnitte aus, jede Überschrift genau so in einer eigenen Zeile.""")


def case_part(app, engine: str) -> tuple[str, list[str], list[dict]]:
    """Der offene Fall als Text für die KI, dazu was gekürzt wurde, und die Runden."""
    case = app.case_id(create=False)
    rounds = history(app.journal.case_dir(case) if case else None, app.txt_bug_ai.get("1.0", "end"))
    limit = ais.get(engine).talk if not ais.local(engine) else min(ais.get(engine).talk, int(int(app.cfg.get("ollama_num_ctx", 32768)) * 1.5))
    valid, notes = overtaken(rounds)
    text, cut = told(valid, limit)
    desc = app.txt_desc.get("1.0", "end").strip()
    facts = "\n".join(f"- {f}" for f in app._bug_facts)
    return "\n\n".join(x for x in (f"## BESCHREIBUNG DES TESTERS\n{desc[:12000]}" if desc else "", retested.for_ai(app._retests).strip(), f"## GESICHERTER BEFUND (ohne KI)\n{facts[:4000]}" if facts else "",
                                   f"## VERLAUF\n{text}" if text else "") if x), notes + cut, rounds


# --------------------------------------------------------------------------
# Vorschau
# --------------------------------------------------------------------------

class Preview(tk.Toplevel):
    """Vorschlag für mehrere Felder: ansehen, ändern, ankreuzen, übernehmen. Bleibt beim Fall, für den es geöffnet wurde."""

    TITLE = HINT = PLAIN = ""                   # PLAIN: ohne KI
    FIELDS: tuple = ()                          # (Feld, Beschriftung, Zeilen)
    NAMES: tuple[str, ...] = ()                 # Abschnitte der Antwort

    def __init__(self, app):
        super().__init__(app)
        self.app, self.case, self.cut = app, app.case_id(), []
        self.engine = self.source = ""
        self.title(self.TITLE)
        s = app.scale
        h = min(int(840 * s), self.winfo_screenheight() - 90)
        places.remember(app, self, type(self).__name__, (int(900 * s), h))
        self.minsize(int(620 * s), int(520 * s))
        self.transient(app)
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text=self.HINT if app.expert else self.PLAIN or self.HINT, style="Muted.TLabel")).pack(fill="x")
        row = ttk.Frame(f)
        row.pack(fill="x", pady=8)
        self.pair = aibutton.Pair(row, app, "🖥  Lokal zusammenfassen", "☁  Mit Claude zusammenfassen", self.ask)
        self.btns = {"ollama": self.pair.first, "claude": self.pair.second}
        if app.expert:
            self.pair.place(app.shelf, padx=(0, 6))
        self.more(row)
        self.badge = ttk.Label(row, text="", style="Badge.TLabel")
        self.badge.pack(side="left", padx=8)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn_take = ttk.Button(low, text="Angekreuztes übernehmen", style="Accent.TButton", command=self.take, state="disabled")
        self.btn_take.pack(side="right")
        ttk.Button(low, text="Abbrechen", style="Stop.TButton", command=self.close).pack(side="right", padx=8)
        self.var_info = tk.StringVar(self)
        ttk.Label(low, textvariable=self.var_info, style="Muted.TLabel").pack(side="left")
        self.txt, self.use, self.lbl, self.seen = {}, {}, {}, {}
        for key, label, lines in (*self.FIELDS, ("left", "Weggelassen", 4)):
            head = ttk.Frame(f)
            head.pack(fill="x", pady=(6, 1))
            if key == "left":
                ttk.Label(head, text=label, style="Head.TLabel").pack(side="left")
            else:
                self.use[key] = tk.BooleanVar(self, False)
                ttk.Checkbutton(head, text=label, variable=self.use[key]).pack(side="left")
                self.lbl[key] = ttk.Label(head, style="Muted.TLabel")
                self.lbl[key].pack(side="left", padx=10)
            t = self.txt[key] = app._textbox(f, height=lines, mono=False)
            t.master.pack(fill="both", expand=lines > 1)
        self.raw = tk.Text(self)                                # was die KI gerade schreibt, bleibt unsichtbar
        self.bind("<Destroy>", self._forget)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        self._look()

    # ---------- je Fenster ----------
    def more(self, row):
        """Weitere Knöpfe."""

    def current(self) -> dict[str, str]:
        """Was jetzt in den Zielfeldern steht."""
        return {}

    def prompt(self, engine: str) -> str:
        return ""

    def proposal(self, got: dict[str, str]) -> dict[str, str]:
        """Antwort der KI -> Text je Feld."""
        return {}

    def store(self, values: dict[str, str]):
        """Übernehmen."""

    # ---------- Ablauf ----------
    @property
    def running(self) -> bool:
        return self.app._busy and self.app.ai_target is self.raw

    def _look(self):
        if self.winfo_exists():
            for b in self.btns.values():
                b.configure(state="disabled" if self.app._busy else "normal")
            if not self.app._busy and self.badge.cget("text").endswith("…"):
                self.badge.configure(text="")                   # abgebrochen oder fehlgeschlagen
            self.after(300, self._look)

    def ask(self, engine: str):
        app = self.app
        if app._busy:
            self.var_info.set(app.why_busy())
            return
        if app.case_id(create=False) != self.case:
            self.var_info.set("Dieses Fenster gehört zu einem anderen Fall. Bitte dort öffnen.")
            return
        if not app.engine_ready(engine):
            self.var_info.set(ais.missing(engine))
            return
        text = self.prompt(engine)
        if not app.may_ask(engine):
            self.var_info.set(ais.say("Nicht gestartet, Claude wurde nicht gefragt.", engine))
            return
        self.engine, self.source = engine, text.lower()
        app._ai_case, app._extra_dirs = "", []                  # alles Nötige steht im Auftrag
        self.var_info.set("Die KI fasst zusammen …")
        app.run_ai(engine, text, self.raw, self.badge, self.got)
        self.badge.configure(text=self.badge.cget("text") + " …")

    def got(self, final: str):
        if not self.winfo_exists():
            return
        self.badge.configure(text=self.badge.cget("text").removesuffix(" …"))
        found = sections(final, self.NAMES)
        if not any(found.values()):
            self.app._set_text(self.txt["left"], final)
            self.var_info.set("Die Antwort hatte nicht die verlangte Form, sie steht unten. Bitte noch einmal versuchen.")
            return
        self.fill(self.proposal(found), "\n".join(x for x in (*self.doubts(found), *self.cut, found.get("LEFT OUT", "")) if x))
        self.var_info.set("Bitte durchlesen. Übernommen wird nur, was angekreuzt ist.")

    def doubts(self, found: dict[str, str]) -> list[str]:
        """Prüfung ohne KI: Namen, die im Fall gar nicht vorkommen. Kleine Modelle verwechseln außerdem ähnliche Namen."""
        said = "\n".join(v for k, v in found.items() if k not in ("LEFT OUT", "CERTAINTY"))
        odd = [n for n in dict.fromkeys(re.findall(r"[A-Za-z]\w*_\w+", said)) if n.lower() not in self.source]
        return ([tr(f"⚠ Steht nicht im Fall: {', '.join(odd[:6])}")] if odd else []) + (
            [tr("⚠ Lokale Modelle verwechseln leicht ähnliche Namen. Bitte mit dem Fall vergleichen.")] if ais.local(self.engine) else [])

    def fill(self, new: dict[str, str], left: str = ""):
        now = self.current()
        for key, *_ in self.FIELDS:
            self.app._set_text(self.txt[key], cs.private(new.get(key, "")))
            self.mark(key, now)
        self.app._set_text(self.txt["left"], left)
        self.btn_take.configure(state="normal")

    def mark(self, key: str, now: dict[str, str]):
        """Leere Felder sind angekreuzt. Steht schon etwas darin, muss der Tester zustimmen."""
        have, text = now.get(key, "").strip(), self.txt[key].get("1.0", "end").strip()
        self.seen[key] = have
        self.use[key].set(bool(text) and not have)
        self.lbl[key].configure(text=("Steht schon so da." if have == text else f"Ankreuzen ersetzt: {' '.join(have.split())[:70]}") if have and text else "")

    def take(self):
        app = self.app
        chosen = [k for k, v in self.use.items() if v.get()]
        if not chosen:
            self.var_info.set("Es ist nichts angekreuzt.")
            return
        if app.locked:
            self.var_info.set("Das geht erst, wenn die laufende Arbeit fertig ist.")
            return
        with caseflow.at(app, self.case) as place:
            if place.gone:
                self.var_info.set("Den Fall dazu gibt es nicht mehr.")
                return
            now = self.current()
            if changed := [k for k in chosen if now.get(k, "").strip() not in ("", self.seen[k])]:     # inzwischen selbst etwas getippt
                for k in changed:
                    self.mark(k, now)
                self.var_info.set("In ein Feld wurde inzwischen getippt. Bitte neu ankreuzen, wenn es ersetzt werden soll.")
                return
            values = {k: self.txt[k].get("1.0", "end").strip() for k in chosen}
            self.store(values)
        if not place.other:
            app.save_case()
        self.destroy()

    def close(self):
        if self.running:
            self.app.cancel()
        self.destroy()

    def _forget(self, e):
        if e.widget is self:
            if self.app.ai_target is self.raw:                  # späte Teile der Antwort haben kein Ziel mehr
                self.app.ai_target = self.app.ai_done = None
            mine = {str(t) for t in self.txt.values()}
            self.app.texts[:] = [t for t in self.app.texts if str(t) not in mine]


class ToReport(Preview):
    TITLE = "Bericht aus dem ganzen Fall"
    HINT = ("Alle Runden des Falls werden zu einem Bericht zusammengefasst, auf Englisch. Spätere Korrekturen zählen, Antworten an dich fallen weg. "
            "Übernommen wird erst, wenn du zustimmst.")
    FIELDS = (("title_en", "Titel im Forum (englisch)", 1), ("problem", "Problem", 5), ("cause", "Mögliche Ursache", 5), ("fix", "Lösungsvorschlag", 5), ("area", "Zuständig", 1))
    NAMES = ("TITLE", "PROBLEM", "CAUSE", "FIX", "AREA", "CERTAINTY", "LEFT OUT")

    def __init__(self, app):
        self.tested = False
        super().__init__(app)

    def current(self) -> dict[str, str]:
        r = self.app.report_page
        return {k: r.vars[k].get() if k in r.vars else r.txt[k].get("1.0", "end") for k, *_ in self.FIELDS}

    def prompt(self, engine: str) -> str:
        app = self.app
        text, self.cut, rounds = case_part(app, engine)
        self.tested = app.report_page.var_tested.get() or any(t.startswith(app.testmod_page.RESULT_LABEL["ok"]) for r in rounds[-1:] for t in r["tests"][-1:])
        areas = app.cfg.get("zustaendig", {})
        return (MARK + "\n\n" + rules("Fasse den folgenden Fall zu einem Bugreport für das Entwicklerteam der Stellaris-Mod „Star Trek: New Horizons“ zusammen.") + f"""

Abschnitte:
## TITLE
Höchstens 80 Zeichen, ohne Punkt.
## PROBLEM
Was im Spiel passiert und was richtig wäre. Schritte zum Nachstellen, wenn sie genannt sind.
## CAUSE
Die zuletzt gültige Ursache mit Datei und Zeile.
## FIX
Die zuletzt gültige Lösung, Code in einem ```-Block.
## AREA
Genau eines dieser Wörter: {', '.join(areas) or 'unknown'}. Ist es unklar: unknown
## CERTAINTY
cause: proven oder assumed
fix: proven oder assumed
Belegt ist nur, was eine gezeigte Zeile, der Befund oder ein Test im Spiel zeigt. Im Zweifel assumed.
## LEFT OUT

{text}""")

    def proposal(self, got: dict[str, str]) -> dict[str, str]:
        app, areas = self.app, self.app.cfg.get("zustaendig", {})
        sure = lambda what: bool(re.search(rf"\b{what}\W+proven\b", got["CERTAINTY"], re.I))
        out = {"title_en": got["TITLE"].splitlines()[0].strip(" .*") if got["TITLE"] else "", "problem": got["PROBLEM"], "cause": got["CAUSE"], "fix": got["FIX"]}
        # Dem Wort der KI allein wird nicht geglaubt: Eine Lösung ist erst nach einem Test sicher, eine Ursache nicht gegen das Urteil des Prüfers.
        # Die lokale KI darf eine Ursache nur belegt nennen, wenn die Gegenprüfung sie bestätigt hat
        doubt = app._verdict in ("TEILWEISE", "UNKLAR", "WIDERLEGT", cs.NO_EVIDENCE) or ais.local(self.engine) and app._verdict != "BESTÄTIGT"
        if out["cause"] and (not sure("cause") or doubt):
            out["cause"] = f"{ASSUMED}\n{out['cause']}"
        if out["fix"] and not (sure("fix") and self.tested):
            out["fix"] = f"{ASSUMED}\n{out['fix']}"
        word = got["AREA"].strip(" .`*").lower()
        out["area"] = next((f"{k} ({v})" for k, v in areas.items() if word in (k.lower(), f"{k} ({v})".lower())), "")
        return out

    def store(self, values: dict[str, str]):
        app, r = self.app, self.app.report_page
        r.fill_auto()
        app.jlog("Bericht aus dem ganzen Fall", meta={"übernommen": ", ".join(values)}, files={"bugreport_vorher.json": json.dumps(r.export(), ensure_ascii=False, indent=1)})
        for k, v in values.items():
            if k in r.vars:
                r.vars[k].set(v)
            else:
                r._set(r.txt[k], v)
        r.preview()
        app.var_info.set("Bericht aus dem ganzen Fall übernommen. Bitte gegenlesen.")


def to_report(app) -> ToReport | None:
    case = app.case_id(create=False)
    if not (app.txt_desc.get("1.0", "end").strip() or case and history(app.journal.case_dir(case))):
        messagebox.showinfo("Bericht aus dem ganzen Fall", "In diesem Fall steht noch nichts.")
        return None
    return ToReport(app)


class ToSuggestion(Preview):
    TITLE = "Vorschlag aus diesem Fall"
    settles = False                                         # der Fall gilt danach als „so gewollt“, siehe as_kind
    HINT = ("Kein Fehler, sondern eine Idee? Beschreibung, Analyse und Rückfragen werden auf die drei Felder des Vorschlags verteilt, mit KI auf Englisch. "
            "Der Fall bleibt erhalten und verweist danach auf den Vorschlag.")
    PLAIN = "Kein Fehler, sondern eine Idee? Beschreibung und Bericht kommen in die drei Felder des Vorschlags. Bitte auf Englisch schreiben, der Kanal ist englisch. Der Fall bleibt erhalten und verweist danach auf den Vorschlag."
    FIELDS = (("title", "Kurzer Titel", 1), ("now", "Wie ist es jetzt?", 5), ("idea", "Was schlage ich vor?", 5), ("why", "Warum?", 5))
    NAMES = ("TITLE", "NOW", "SUGGESTION", "WHY", "LEFT OUT")

    def more(self, row):
        self.btn_plain = ttk.Button(row, text="Ohne KI: Texte übernehmen", command=self.plain)
        self.btn_plain.pack(side="left")
        if not self.app.expert:
            self.btn_plain.configure(text="Texte aus dem Fall übernehmen", style="Accent.TButton")

    def current(self) -> dict[str, str]:
        return {}                                               # es entsteht immer ein neuer Vorschlag

    def prompt(self, engine: str) -> str:
        text, self.cut, _ = case_part(self.app, engine)
        return (MARK + "\n\n" + rules("Mache aus dem folgenden Fall einen Vorschlag für das Entwicklerteam der Stellaris-Mod „Star Trek: New Horizons“. Es ist kein Fehlerbericht: "
                                      "Der Tester möchte, dass etwas anders wird.") + f"""

Abschnitte:
## TITLE
Höchstens 80 Zeichen, ohne Punkt.
## NOW
Wie es jetzt im Spiel ist, mit den genannten Zahlen, Dateien und Schlüsseln.
## SUGGESTION
Was der Tester geändert haben möchte.
## WHY
Seine Gründe. Nennt er keine, bleibt der Abschnitt leer.
## LEFT OUT

{text}""")

    def proposal(self, got: dict[str, str]) -> dict[str, str]:
        return {"title": got["TITLE"].splitlines()[0].strip(" .*") if got["TITLE"] else "", "now": got["NOW"], "idea": got["SUGGESTION"], "why": got["WHY"]}

    def plain(self):
        """Texte so übernehmen, wie sie sind: der ausgefüllte Bugreport vor Beschreibung und Analyse."""
        app, r = self.app, self.app.report_page
        if app.case_id(create=False) != self.case:
            self.var_info.set("Dieses Fenster gehört zu einem anderen Fall. Bitte dort öffnen.")
            return
        rep = {k: t.get("1.0", "end").strip() for k, t in r.txt.items()}
        last = next((x["answer"] for x in reversed(case_part(app, "claude")[2]) if CAUSE.search(x["answer"])), app._last_bug_analysis)
        part = lambda name: m.group(1).strip() if (m := re.search(rf"^#+\s*\**{name}\**[ \t]*:?[ \t]*$(.*?)(?=^#+\s|\Z)", last, re.S | re.M)) else ""
        self.cut, self.engine = [], ""
        self.fill({"title": r.vars["title_en"].get().strip() or r.vars["title"].get().strip() or app._case_title(), "now": rep["problem"] or app.txt_desc.get("1.0", "end").strip(),
                   "idea": rep["fix"] or part("Lösung"), "why": rep["cause"] or part("Ursache")})
        self.var_info.set("Texte übernommen, wie sie sind. Bitte auf Englisch umschreiben, der Kanal ist englisch.")

    def store(self, values: dict[str, str]):
        app, r = self.app, self.app.report_page
        s = suggest.Suggestion(title=values.pop("title", ""), edition=r.edition or app.edition, mod_version=r.vars["mod_version"].get() or rp.mod_hash(app.version),
                               game_version=r.vars["game_version"].get() or rp.game_version(Path(app.cfg["game_root"])), case=self.case, points=[suggest.Point(**values)])
        f = suggest.new_file(app.SUGGESTIONS)
        suggest.write(f, s)
        app._to_suggestion = f.stem
        app.jlog("Vorschlag aus dem Fall gemacht", meta={"Datei": f.name})
        app.after_idle(lambda: made(app, self.case, f, self.settles))


def made(app, case: str, f: Path, close: bool = False):
    """Der Vorschlag ist angelegt, der Fall gespeichert. Ein Entwurf bliebe sonst doppelt offen: einmal fragen, dann den Vorschlag zeigen."""
    c = app.known.read(app.CASES / f"{case}.json")
    if c and c.status in cs.UNSENT and messagebox.askyesno("Vorschlag angelegt", "Soll der Fall jetzt ins Archiv? Er bleibt dort mit allem Inhalt erhalten und verweist auf den Vorschlag.\n\n"
                                                           "Bei „Nein“ bleibt er als Entwurf in der Liste."):
        app.to_archive([c.file])
    app.open_suggestion(f)
    if close:
        settled(app, case)


def as_kind(app) -> ToSuggestion | None:
    """„Kein Fehler, ein Vorschlag“ aus der Auswahl des Status: Vorschlag anlegen, den Fall schließen und im Berichte-Repo Bescheid geben. Wer das Fenster schließt, ändert nichts."""
    case = app.case_id(create=False)
    got = to_suggestion(app)
    if got:
        got.settles = True
    elif suggest.find(app.SUGGESTIONS, app._to_suggestion):
        settled(app, case)
    return got


def settled(app, case: str):
    """Ein gemeldeter Fall gilt als „so gewollt“. Steht er im Berichte-Repo, öffnet sich dort die Vorschau, abgeschickt wird erst mit dem Knopf darin."""
    import followup
    import statuspush
    if app.case_id(create=False) != case or (r := app.report_page).status in cs.UNSENT:
        return
    if r.status != "so gewollt":
        r.set_status("so gewollt")
        app.refresh_cases()
        app.cases_page.fill()
    item = statuspush.idea(app, case, app._case_title(), followup.issue(app, r.link, app._report))
    if item:
        statuspush.Window(app, app, [item])


def to_suggestion(app) -> ToSuggestion | None:
    """Vorschau öffnen, oder den Vorschlag, den es zu diesem Fall schon gibt."""
    if f := suggest.find(app.SUGGESTIONS, app._to_suggestion):
        app.open_suggestion(f)
        return None
    if not app.has_content():
        messagebox.showinfo("Vorschlag aus diesem Fall", "In diesem Fall steht noch nichts.")
        return None
    return ToSuggestion(app)

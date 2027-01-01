"""
Ergebnis auf einen Blick: Was ist es? Was ist die Lösung? Was machst du jetzt?

  build   Angaben aus Analyse, Urteil und Gegenprüfung, ohne KI. Auch für ältere Fälle
  Box     farbiger Kasten über der Analyse

Vier Stufen: grün = gefunden und bestätigt, gelb = gefunden, etwas ist offen, orange = Belege fehlen, rot = widerlegt oder abgebrochen.
Neben der Farbe steht immer ein Zeichen und ein Wort. Der Kasten gehört zum Fall (Feld „glance“), in den Bugreport kommt er nicht.
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

import bugsearch
import cases as cs
import stages
from lang import tr
from tips import tip

GREEN, YELLOW, ORANGE, RED = LEVELS = ("grün", "gelb", "orange", "rot")
SIGN = {GREEN: "✓", YELLOW: "◐", ORANGE: "?", RED: "✗"}
WORD = {GREEN: "bestätigt", YELLOW: "noch zu klären", ORANGE: "Beweis fehlt noch", RED: "Ursache falsch"}      # nicht „kein Fehler“: Widerlegt ist die genannte Ursache, den Fehler kann es trotzdem geben
WERE = {"Punkte offen": "noch zu klären", "Belege fehlen": "Beweis fehlt noch", "widerlegt": "Ursache falsch"}      # bis 1.313, steht noch in gemerkten Filtern
STOPPED, NONE = "abgebrochen", "keine Analyse"
HEAD = {GREEN: "Ursache gefunden und bestätigt", YELLOW: "Ursache gefunden, einzelnes ist noch zu klären", ORANGE: "Beweis fehlt noch, keine Ursache gefunden", RED: "Diese Ursache ist falsch, so nicht melden"}
COLOURS = {GREEN: ("#1a7f37", "#3fb950"), YELLOW: ("#e0b000", "#f2cc3a"), ORANGE: ("#c2500a", "#f0883e"), RED: ("#b3202c", "#f85149")}      # helle, dunkle Designs
INK = {GREEN: ("#ffffff", "#000000"), YELLOW: ("#000000", "#000000"), ORANGE: ("#ffffff", "#000000"), RED: ("#ffffff", "#000000")}      # Schrift darauf
# Bei Farbschwäche (Einstellungen, Aussehen): Blau statt Grün, und Stufen, die sich auch in der Helligkeit unterscheiden. tests/test_colours.py rechnet es nach
SAFE = {GREEN: ("#0a55b0", "#58a6ff"), YELLOW: ("#f0c800", "#ffe04d"), ORANGE: ("#d9691a", "#e0741c"), RED: ("#4a1238", "#ffc9dc")}
safe = False                                     # gilt für das ganze Werkzeug, gui.apply_theme stellt es ein


def colour(level: str, dark: bool) -> str:
    return (SAFE if safe else COLOURS)[level][int(dark)]


def ink(level: str, dark: bool) -> str:
    """Schrift auf dieser Farbe."""
    return ("#000000" if safe else INK[level][int(dark)]) if level == ORANGE else INK[level][int(dark)]
OPEN = 5                                         # höchstens so viele offene Punkte


# --------------------------------------------------------------------------
# Angaben
# --------------------------------------------------------------------------

def short(text: str, limit: int = 300) -> str:
    """Die ersten ein, zwei Sätze ohne Markdown und Codeblöcke."""
    text = re.sub(r"```.*?(?:```|\Z)", " ", text, flags=re.S)
    text = re.sub(r"\*\*|__|`|^#+\s*", "", text, flags=re.M)
    text = " ".join(re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", line) for line in text.splitlines() if line.strip())
    text = re.sub(r"^(?:\(?(?:gesichert|vermutung|proven|assumed)[^:.]{0,40}[:.)]+)\s*", "", " ".join(text.split()), flags=re.I)
    ends = [m.end() for m in re.finditer(r"(?<![0-9])(?<!z\. B)(?<!d\. h)[.!?](?=\s+[A-ZÄÖÜ„\"])", text)]
    cut = next((e for e in reversed(ends[:2]) if e <= limit), 0) or (len(text) if len(text) <= limit else 0)
    return text[:cut].strip() if cut else text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:") + " …"


def _review(ai: str) -> str:
    """Text der letzten Gegenprüfung aus dem Verlauf der KI."""
    parts = re.split(r"^═══ (.*?) ═══[ \t]*$", ai, flags=re.M)
    found = [body for head, body in zip(parts[1::2], parts[2::2]) if re.search(r"Gegenprüfung|Claude prüft|Claude sucht", head)]
    return re.split(r"^[#*\s]*KORRIGIERTE ANALYSE", found[-1], maxsplit=1, flags=re.M)[0] if found else ""


def open_points(ai: str) -> list[str]:
    """Was die letzte Gegenprüfung für unbelegt oder falsch hielt."""
    out, review = [], _review(ai)
    for line in review.splitlines():
        m = re.match(r"^\s*(?:[-*•]|\d+[.)])?\s*(.+?)\s*(?:→|->|–|—|:|\||\()\s*\**\s*(teilweise belegt|nicht belegt|unbelegt|falsch|unproven|unsupported|wrong|false)\b", line, re.I)
        if m and not line.lstrip(" *#").upper().startswith(("URTEIL", "PRÜFLISTE:  ")):
            text = short(re.sub(r"^PRÜFLISTE:\s*", "", m[1]), 180)
            out.append(text + (" (falsch)" if m[2].lower() in ("falsch", "wrong", "false") else ""))
    if not out and (m := re.search(r"^[*\s]*KORREKTUR:?[*\s]*(.+?)(?=^[*\s]*[A-ZÄÖÜ]{6,}:|\Z)", review, re.S | re.M)) and len(m[1].strip()) > 15:
        out = [short(m[1], 260)]
    return list(dict.fromkeys(out))


PLAIN = "Das ist keine Analyse"
CAUSE = re.compile(r"^[#*\s]*(?:Ursache|Belege fehlen)\b", re.I | re.M)


def plain(d: dict) -> bool:
    """Steht dort irgendein Text statt einer Analyse? Zum Beispiel die Nachricht eines Entwicklers. Was gegengeprüft wurde, zählt immer als Analyse."""
    text = str(d.get("analysis", "")).strip()
    return bool(text) and not d.get("verdict") and not CAUSE.search(text) and not (d.get("glance") or {}).get("stopped")


def of(d: dict) -> dict:
    """Der Kasten zu einem gespeicherten Fall."""
    kept = d.get("glance")
    return kept if isinstance(kept, dict) and kept and not plain(d) else build(d)


def level(d: dict) -> str:
    """Stufe eines gespeicherten Falls, leer = nie analysiert."""
    if plain(d):
        return ORANGE
    kept = d.get("glance")
    if isinstance(kept, dict) and kept.get("level") in LEVELS:
        return kept["level"]
    verdict, analysis = d.get("verdict", ""), str(d.get("analysis", "")).strip()
    if verdict == cs.NO_EVIDENCE:
        return ORANGE
    if not analysis:
        return ""
    unclear = any(s.get("state") == stages.UNCLEAR for s in _steps(d))
    return RED if verdict == "WIDERLEGT" else GREEN if verdict == "BESTÄTIGT" and not unclear else YELLOW


def word(d: dict) -> str:
    """Zeichen und Wort für die Übersicht."""
    at = level(d)
    return f"{SIGN[at]} {tr(NONE)}" if plain(d) else f"{SIGN[at]} {tr(STOPPED if (d.get('glance') or {}).get('stopped') else WORD[at])}" if at else ""


def _steps(d: dict) -> list[dict]:
    got = d.get("stages")
    return [s for s in got.get("steps", []) if isinstance(s, dict)] if isinstance(got, dict) and got.get("done") else []


def build(d: dict) -> dict:
    """d: Fall, wie er gespeichert wird. Leer, wenn es keine Analyse gibt."""
    at = level({k: v for k, v in d.items() if k != "glance"})
    if not at:
        return {}
    if plain(d):
        return {"level": ORANGE, "plain": True, "what": "Dem Text fehlt die Überschrift „Ursache“. Er ist keine Analyse, das Werkzeug kann nichts daraus ableiten.", "fix": "Ohne Ursache gibt es noch keine.",
                "now": "Hat ein Entwickler das geschrieben? Rechtsklick in den Text, dann „In den Verlauf mit Entwicklern verschieben“. Sonst neu analysieren.", "open": [], "points": []}
    verdict, ai, part = d.get("verdict", ""), str(d.get("ai", "")), stages.sections(str(d.get("analysis", "")))
    points = [{"text": short(s.get("text", ""), 120), "level": ORANGE if s.get("state") == stages.UNCLEAR else RED if at == RED else GREEN if verdict == "BESTÄTIGT" else YELLOW} for s in _steps(d)]
    out = {"level": at, "what": short(part.get("Ursache") or str(d.get("analysis", ""))), "fix": short(part.get("Lösung", "")) or "In der Analyse steht keine.", "now": "", "open": [], "points": points}
    if at == ORANGE:
        gap = re.sub(r"^[#*\s]*Belege (?:fehlen|reichen nicht)\b[*:.\s]*", "", bugsearch.missing_evidence(ai.split("═══")[-1]) or bugsearch.missing_evidence(ai) or "")
        look = [short(x, 160) for x in re.findall(r"Als Nächstes prüfen:\s*(\S.*)", gap)]
        lacks = [short(x, 220) for x in re.findall(r"Es fehlt:\s*(\S.*)", gap)]
        out |= {"what": "Noch offen. " + (f"Es fehlt: {lacks[0]}" if lacks else "Die KI hat keinen Beleg für eine Ursache gefunden."), "fix": "Ohne Ursache gibt es noch keine.",
                "now": "Noch nicht melden. " + (f"Als Nächstes prüfen: {look[0]}" if look else "Beschreibung oder Schlüssel ergänzen und noch einmal analysieren, oder Claude fragen.")}
    elif at == RED:
        out |= {"now": "Nicht melden. Die Gegenprüfung hält die Ursache für falsch: Einwände unten ansehen und neu analysieren, am besten mit Claude.", "open": open_points(ai)[:OPEN]}
    elif at == YELLOW:
        found = [p["text"] + " (unklar geblieben)" for p in points if p["level"] == ORANGE] + open_points(ai) if verdict != "KORRIGIERT" else [p["text"] + " (unklar geblieben)" for p in points if p["level"] == ORANGE]
        out["open"] = list(dict.fromkeys([short(x, 180) for x in d.get("claims", []) if "gibt es" in x] + found))[:OPEN]
        out["now"] = ("Claudes Fassung hat niemand mehr geprüft: im Spiel testen, dann in den Bericht übernehmen." if verdict == "KORRIGIERT" else
                      "Es gab keine Gegenprüfung: im Spiel testen oder noch einmal mit Prüfer analysieren, dann melden." if not verdict else
                      "Die offenen Punkte im Spiel oder in den Dateien prüfen. Was stimmt, kann in den Bericht." if out["open"] else
                      "Die Gegenprüfung war nicht eindeutig: Einwände unten lesen und im Spiel testen, dann melden.")
    else:
        out["now"] = "Kurz im Spiel nachsehen, dann in den Bericht übernehmen und melden."
    return out


def stopped(why: str = "") -> dict:
    return {"level": RED, "stopped": True, "what": f"Die Analyse ist fehlgeschlagen: {short(why, 200)}" if why else "Die Analyse wurde abgebrochen, es gibt kein Ergebnis.",
            "fix": "Noch keine.", "now": "Nicht melden, noch einmal analysieren.", "open": [], "points": []}


def next_step(d: dict, reported: bool) -> str:
    """Was jetzt zu tun ist. Ein schon gemeldeter Fall wird nie noch einmal gemeldet."""
    now = str(d.get("now", "")).replace("in den Bugreport", "in den Bericht")      # so steht es in Fällen bis 2.9
    if not reported or d.get("plain") or "melde" not in now.lower() and "in den Bericht" not in now:
        return now
    return "Der Fall ist schon gemeldet. Neues dazu im Beitrag schreiben, Antworten unter „💬 Entwickler …“ festhalten."


# --------------------------------------------------------------------------
# Anzeige
# --------------------------------------------------------------------------

class Missing(tk.Toplevel):
    """Was genau fehlt? Aus dem gespeicherten Fall, ohne ihn zu öffnen."""

    def __init__(self, app, case: cs.Case, open_=lambda: None):
        super().__init__(app)
        import json
        import places
        try:
            d = json.loads(case.file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        got, s = build(d) if isinstance(d, dict) else {}, app.scale
        self.title("Was ist noch zu klären?")
        self.transient(app)
        places.remember(app, self, "missing", (int(620 * s), int(320 * s)))
        self.minsize(int(420 * s), int(220 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.btn = tip(ttk.Button(low, text="Fall öffnen", style="Accent.TButton", command=lambda: (self.destroy(), open_())), "Öffnet den Fall, dort steht die ganze Analyse.")
        self.btn.pack(side="right", padx=8)
        app._wrapped(ttk.Label(f, text=case.title, style="Head.TLabel")).pack(fill="x")
        self.lines = [str(x) for x in got.get("open") or []] or [p["text"] for p in got.get("points") or [] if p["level"] == ORANGE] or [str(got.get("what") or "–")]
        app._wrapped(ttk.Label(f, text="\n".join(f"• {tr(x)}" for x in self.lines), justify="left")).pack(fill="x", pady=8)
        app._wrapped(ttk.Label(f, text=next_step(got, bool(case.link) or case.status not in cs.UNSENT), style="Muted.TLabel", justify="left")).pack(fill="x")
        self.bind("<Escape>", lambda e: self.destroy())
        app.dress(self)


class Box(tk.Frame):
    """Kasten über dem Text der Analyse. Ein Klick auf die farbige Zeile klappt die Angaben ein und aus."""

    def __init__(self, app, text: tk.Text):
        super().__init__(text.master, highlightthickness=2, bd=0)
        self.app, self.text, self.data, self.unfolded = app, text, {}, True
        self.head = tk.Label(self, anchor="w", font=("Segoe UI", 10, "bold"), padx=8, pady=3, cursor="hand2")
        self.head.pack(fill="x")
        self.head.bind("<Button-1>", lambda e: self.fold())
        self.body = tk.Frame(self, padx=8, pady=4)
        self.body.bind("<Configure>", lambda e: self._wrap(e.width))

    def fold(self):
        self.unfolded = not self.unfolded
        self.show(self.data)

    def show(self, data: dict):
        self.data = data if isinstance(data, dict) and data.get("level") in LEVELS else {}
        for w in self.body.winfo_children():
            w.destroy()
        if not self.data:
            self.pack_forget()
            return
        app, p, d, at, dark = self.app, self.app.pal, self.data, self.data["level"], int(self.app.dark)
        back = colour(at, dark)
        self.configure(highlightbackground=back, highlightcolor=back, bg=p["bg"])
        self.body.configure(bg=p["bg"])
        head = "Abgebrochen" if d.get("stopped") else PLAIN if d.get("plain") else HEAD[at]
        page = getattr(app, "report_page", None)
        reported = page is not None and (bool(page.link) or page.status not in cs.UNSENT)
        self.head.configure(bg=back, fg=ink(at, dark), text=f"{'▾' if self.unfolded else '▸'}  {SIGN[at]}  {'' if safe else tr(at.capitalize()) + ': '}{tr(head)}")
        rows = [("Was ist es?", d.get("what", "")), ("Was ist die Lösung?", d.get("fix", "")), ("Was machst du jetzt?", next_step(d, reported))]
        for label, value in rows:
            self._row(tr(label), tr(value) or "–")
        if d.get("open"):
            self._row(tr("Noch offen:"), "\n".join(f"• {tr(x)}" for x in d["open"][:OPEN]))
        for n, x in enumerate(d.get("points") or [], 1):
            self._row(tr(f"Punkt {n}:"), f"{SIGN[x['level']]} {tr(WORD[x['level']])} · {x['text']}", colour(x["level"], dark))
        if self.unfolded:
            self.body.pack(fill="x")
        else:
            self.body.pack_forget()
        self.pack(side="top", fill="x", pady=(0, 4), before=self.master.pack_slaves()[0] if self.master.pack_slaves()[0] is not self else self.text)
        self._wrap(self.body.winfo_width())

    def _row(self, label: str, value: str, mark: str = ""):
        p, n = self.app.pal, self.body.grid_size()[1]
        tk.Label(self.body, text=label, bg=p["bg"], fg=p["fg"], font=("Segoe UI", 9, "bold"), anchor="nw").grid(row=n, column=0, sticky="nw", padx=(0, 8), pady=1)
        w = tk.Label(self.body, text=value, bg=p["bg"], fg=p["fg"], font=("Segoe UI", 9), anchor="nw", justify="left")
        w.grid(row=n, column=2, sticky="nw", pady=1)
        if mark:
            tk.Frame(self.body, bg=mark, width=6).grid(row=n, column=1, sticky="ns", padx=(0, 6), pady=2)
        self.body.columnconfigure(2, weight=1)

    def _wrap(self, width: int):
        first = max([w.winfo_reqwidth() for w in self.body.grid_slaves(column=0)] or [0])
        for w in self.body.grid_slaves(column=2):
            w.configure(wraplength=max(200, width - first - 40))

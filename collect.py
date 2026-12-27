"""
Sammelfall: mehrere Funde der Großprüfung (sweep.py) in einem Fall, statt je Zeile einen.

  draft    neuer Sammelfall, Beschreibung deutsch, Bericht englisch, eine Zeile je Fund mit Datei und Zeile
  append   Funde an einen bestehenden Fall hängen. Was dort schon steht, kommt nicht doppelt
  put      schreibt beides, auch für bundles.py
  addendum kurzer englischer Nachtrag für einen Fall, der schon gemeldet ist
  Window   Titel und Ziel wählen, dann anlegen
Der Fall merkt sich jeden Fund mit seiner Kennung (log_ids). Daran erkennt ihn „Schon ein Fall?“ später wieder.
"""
from __future__ import annotations

import json
import re
import time
import tkinter as tk
from tkinter import ttk

import bars
import caseflow
import cases as cs
import places
import proof
import report as rp
from lang import tr
from sweepbase import SURE

MOST = 300                                       # so viele Zeilen stehen im Fall, der Rest wird gezählt
KIND_EN = {"Text": "text", "Modifikator": "modifier", "Gebäude": "building", "Ratsposten": "council position", "Keine Wirkung": "no effect", "Gibt es nicht": "missing target",
           "Abgeschaltet": "disabled target", "Text fehlt": "missing text", "Auf Deutsch falsch": "wrong in German", "Grundgewicht": "base weight", "Doppelter Wert": "duplicate value", "Falsche Vorstufe": "wrong previous tier"}


def rows(found: list) -> list[dict]:
    return [r for g in found for r in g.rows]


def titles(area, found: list) -> tuple[str, str]:
    """Vorschlag, deutsch und englisch: Bereich, Ursache, Anzahl."""
    kinds, n = list(dict.fromkeys(g.kind for g in found)), len(rows(found))
    one = kinds[0] if len(kinds) == 1 else ""
    return (f"{area.NAME}: " + (f"{one}, " if one else "") + (f"{n} Funde" if n != 1 else "1 Fund"),
            f"{area.ENGLISH}: " + (f"{KIND_EN.get(one, 'same cause')}, " if one else "") + (f"{n} findings" if n != 1 else "1 finding"))


def german(r: dict) -> str:
    return f"- {r['key']} ({r['place']}): {r['note']}" + (f" Zitat: {r['quote']}" if r.get("quote") else "")


def english(r: dict) -> str:
    return f"- `{r['key']}` ({r['place']}): {r['english']}"


def marked(g, one) -> str:
    """In einem Fall mit Bestätigtem muss jeder andere Fund als Verdacht zu erkennen sein."""
    return "" if g.ready else " (noch nicht bestätigt)" if one is german else " (not confirmed yet)"


def _lines(found: list, one, rest: str) -> list[str]:
    all_ = list(dict.fromkeys(one(r) + marked(g, one) for g in found for r in g.rows))
    return all_[:MOST] + ([rest.format(len(all_) - MOST)] if len(all_) > MOST else [])


def source(found: list) -> tuple[str, str]:
    """Woher die Funde stammen. Ein Verdacht bleibt als solcher zu erkennen."""
    if all(g.ready for g in found) and not all(g.level == SURE for g in found):
        return "Aus der Großprüfung, geprüft und bestätigt.", "found by a script check and a local AI, each one confirmed"
    if all(g.level == SURE for g in found):
        return "Von der Großprüfung ohne KI gefunden, steht so in den Dateien.", "found by a script check"
    some = any(g.ready for g in found)
    return ("Aus der Großprüfung. " + ("Ein Teil ist nur ein Verdacht" if some else "Alles nur ein Verdacht") + ", noch nicht bestätigt.",
            "found by a script check and a small local AI, " + ("some are only suspicions" if some else "only suspicions") + ", not confirmed yet")


def ids(found: list) -> dict[str, str]:
    return {k: v for g in found for k, v in g.ids().items()}


def draft(area, found: list, title: str, version: str, edition: str, auto: str) -> dict:
    de, en = source(found)
    proposed, forum = titles(area, found)
    files = list(dict.fromkeys(r["place"].rpartition(":")[0] for r in rows(found)))
    return {"when": time.strftime("%Y-%m-%d %H:%M"), "title": title or proposed, "desc": "\n".join([title or proposed, "", de, ""] + _lines(found, german, "- dazu {} weitere")), "status": "Entwurf", "auto": auto, "proof": (proof.SURE if all(g.level == SURE for g in found) else proof.CLAUDE) if all(g.ready for g in found) else "",
            "log_ids": ids(found), "terms": ", ".join(list(dict.fromkeys(r["key"] for r in rows(found)))[:5]),
            "task": "Prüfe, ob das wirklich Fehler sind oder so gewollt sein kann. Vergleiche mit dem Grundspiel.",
            "bugreport": {"edition": edition, "vars": {"title": title or proposed, "title_en": forum, "what_where": ", ".join(files[:3]) + (f" (+{len(files) - 3})" if len(files) > 3 else ""), "mod_version": version},
                          "txt": {"problem": "\n".join([f"{area.ENGLISH}: {en}."] + _lines(found, english, "- and {} more"))}}}


def fresh(d: dict, found: list) -> list:
    """Was der Fall noch nicht kennt."""
    return [g for g in found if not set(g.ids()) & {k.lower() for k in d.get("log_ids", {})}]


def _named(text: str, key: str) -> bool:
    return bool(re.search(r"(?<![\w.])" + re.escape(key) + r"(?!\w|\.\w)", text))


def append(d: dict, found: list, day: str = "") -> dict:
    """Neuer Stand des Falls. Steht ein Schlüssel schon in der Beschreibung, zum Beispiel von Hand, merkt sich der Fall nur die Kennung."""
    d = json.loads(json.dumps(d))
    new = fresh(d, found)
    rep = d.setdefault("bugreport", {})
    txt = rep.setdefault("txt", {})
    head = day or time.strftime("%d.%m.%Y")
    for get, put, one, words in ((lambda: d.get("desc", ""), lambda s: d.__setitem__("desc", s), german, f"Dazugekommen am {head}:"),
                                 (lambda: txt.get("problem", ""), lambda s: txt.__setitem__("problem", s), english, "Added later:")):
        old = get()
        more = list(dict.fromkeys(one(r) + marked(g, one) for g in new for r in g.rows if not _named(old, r["key"])))
        if more:
            put("\n".join(x for x in (old.rstrip(), "", words, *more[:MOST]) if x or old.strip()))
    if d.get("auto") and not all(g.ready for g in new):
        d["proof"] = ""                                      # der Fall enthält jetzt auch Unbestätigtes
    d["log_ids"] = {**d.get("log_ids", {}), **ids(new)}
    return d


def addendum(area, found: list) -> list[str]:
    """Nachrichten für Discord."""
    n = len(rows(found))
    return rp.split_message(f"**More of the same** ({area.ENGLISH.lower()}, {n} more):\n" + "\n".join(_lines(found, english, "- and {} more")))


def put(app, area, found: list, title: str, c: cs.Case | None, resp: str = "") -> tuple[str, list[str]]:
    """Neuer Sammelfall (c = None) oder an c anhängen. Ergebnis: (Kennung, Nachtrag für Discord, falls schon gemeldet)"""
    if not c:
        app.CASES.mkdir(exist_ok=True)
        cid, d = cs.new_id(app.CASES), draft(area, found, title, rp.mod_hash(app.version), app.edition, "sweep")
        who = (app.cfg.get("zustaendig") or {}).get(resp)
        if who:
            d["bugreport"]["vars"]["area"] = f"{resp} ({who})"
        caseflow.write(app.CASES / f"{cid}.json", d)
        return cid, []
    app.report_page.link_entered()
    app.keep_case()                                          # im offenen Fall kann noch etwas Getipptes stehen
    d = json.loads(c.file.read_text(encoding="utf-8"))
    left = fresh(d, found)
    sent = addendum(area, left) if left and c.status not in cs.UNSENT else []
    d = append(d, left)
    if was_open := app.case_id(create=False) == c.id:
        app.new_case(keep=False)                             # gespeichert ist er schon, sonst schriebe er später den alten Stand zurück
    try:
        caseflow.write(c.file, d)
    finally:
        if was_open:
            app._load_case(c.file)
    return c.id, sent


def targets(known: list[cs.Case]) -> list[cs.Case]:
    """Woran sich etwas hängen lässt: Fehler, die nicht im Archiv liegen. Selbst Angelegtes aus der Großprüfung zuerst."""
    return sorted((c for c in known if not c.kind and not c.archived), key=lambda c: (c.auto != "sweep", [-ord(x) for x in c.id]))


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Window(tk.Toplevel):
    def __init__(self, parent, app, area, found: list, done=lambda cid: None):
        super().__init__(parent)
        self.app, self.area, self.every, self.done = app, area, found, done
        self.found = [g for g in found if g.ready]           # Unbestätigtes nur, wenn der Tester es einzeln dazunimmt
        self.title("Sammelfall")
        s = app.scale
        places.remember(app, self, "collect", (int(860 * s), int(560 * s)))
        self.minsize(int(620 * s), int(400 * s))
        self.transient(parent)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.var_new = tk.BooleanVar(self, True)
        row = ttk.Frame(f)
        row.pack(fill="x")
        ttk.Radiobutton(row, text="Neuer Fall mit dem Titel:", value=True, variable=self.var_new, command=self.show).pack(side="left")
        self.proposed = titles(area, self.found or found)[0]
        self.var_title = tk.StringVar(self, self.proposed)
        self.ent = ttk.Entry(row, textvariable=self.var_title)
        self.ent.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.ent.bind("<Key>", lambda e: self.var_new.set(True))
        self.var_title.trace_add("write", lambda *_: self.show())
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(6, 0))
        self.cases = targets(app.known_cases)
        ttk.Radiobutton(row, text="An diesen Fall anhängen:", value=False, variable=self.var_new, command=self.show, state="normal" if self.cases else "disabled").pack(side="left")
        self.cmb = ttk.Combobox(row, state="readonly", values=[f"{c.day} · {tr(c.status) or '–'} · {app.label(c, 90)}" for c in self.cases])
        self.cmb.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.cmb.bind("<<ComboboxSelected>>", lambda e: (self.var_new.set(False), self.show()))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="Anlegen", style="Accent.TButton", command=self.go)
        self.btn.pack(side="right")
        ttk.Button(low, text="Abbrechen", command=self.destroy).pack(side="right", padx=8)
        self.lbl = app._wrapped(ttk.Label(low, style="Muted.TLabel"))
        self.lbl.pack(side="left", fill="x", expand=True)
        if waiting := [g for g in found if not g.ready]:
            app._wrapped(ttk.Label(f, text="Noch nicht bestätigt. Anklicken nimmt einen Fund trotzdem dazu, der Fall trägt dann das Schild „Unbestätigt“:", foreground=app.pal["warn"])).pack(fill="x", pady=(10, 2))
            box = ttk.Frame(f)
            box.pack(fill="x")
            self.lst = tk.Listbox(box, selectmode="multiple", height=min(6, len(waiting)), relief="flat", highlightthickness=0, activestyle="none", exportselection=False, bg=app.pal["field"], fg=app.pal["fg"],
                                  selectbackground=app.pal["sel"], selectforeground=app.pal["selfg"], font=("Segoe UI", 10))
            bars.upright(self.lst)
            self.lst.insert("end", *(f"{tr(g.kind)}: {g.title} – {tr(g.rows[0]['note'])}" for g in waiting))
            self.lst.bind("<<ListboxSelect>>", lambda e: self.pick([waiting[i] for i in self.lst.curselection()]))
        ttk.Label(f, text="Das kommt in den Fall", style="Head.TLabel").pack(anchor="w", pady=(10, 2))
        self.txt = app._textbox(f, height=14)
        self.txt.master.pack(fill="both", expand=True)
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.show()

    def pick(self, more: list):
        self.found = [g for g in self.every if g.ready or g in more]
        if self.var_title.get() == self.proposed:            # nicht von Hand geändert
            self.proposed = titles(self.area, self.found or self.every)[0]
            self.var_title.set(self.proposed)
        self.show()

    def chosen(self) -> cs.Case | None:
        return None if self.var_new.get() or self.cmb.current() < 0 else self.cases[self.cmb.current()]

    def _read(self, c: cs.Case) -> dict:
        return json.loads(c.file.read_text(encoding="utf-8"))

    def show(self):
        c, new = self.chosen(), self.var_new.get()
        say, ready = "", bool(self.var_title.get().strip()) if new else c is not None
        if c:
            try:
                d = self._read(c)
                left = fresh(d, self.found)
                text = "\n".join(german(r) for r in rows(left))
                say = ("Der Fall kennt schon alles davon." if not left else "Der Fall ist schon gemeldet. Danach gibt es einen kurzen Nachtrag zum Kopieren." if c.status not in cs.UNSENT else "")
                ready = bool(left)
            except (OSError, ValueError):
                text, say, ready = "", "Der Fall lässt sich nicht lesen.", False
        else:
            text = "\n".join(german(r) for r in rows(self.found)) if new else ""
        self.btn.configure(text="Anlegen" if new else "Anhängen", state="normal" if ready and self.found else "disabled")
        self.lbl.configure(text=say)
        self.app._set_text(self.txt, text)

    def go(self):
        app, c = self.app, self.chosen()
        if app.locked or app.batch:
            self.lbl.configure(text="Das geht erst, wenn die laufende Arbeit fertig ist.")
            return
        if not self.var_new.get() and not c:
            return
        try:
            cid, sent = put(app, self.area, self.found, self.var_title.get().strip(), c)
        except (OSError, ValueError) as exc:
            self.lbl.configure(text=f"Nicht gespeichert: {exc}")
            return
        app.refresh_cases()
        self.destroy()
        self.done(cid)
        app.var_info.set("Sammelfall angelegt. Er ist in „Meldungen“ markiert." if not c else "An den Fall angehängt.")
        if sent:
            Addendum(app, sent)


class Addendum(tk.Toplevel):
    """Nachtrag für einen gemeldeten Fall. Verschickt wird nichts von selbst."""

    def __init__(self, app, parts: list[str]):
        super().__init__(app)
        self.title("Nachtrag für Discord")
        s = app.scale
        places.remember(app, self, "addendum", (int(700 * s), int(420 * s)))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Der Fall ist schon gemeldet. Diesen Text kannst du im Beitrag als Antwort einfügen.")).pack(fill="x", pady=(0, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btns = []
        for n, part in enumerate(parts, 1):
            b = ttk.Button(low, text="📋 Kopieren" if len(parts) == 1 else f"📋 Nachricht {n}", command=lambda p=part: app.copy_str(p))
            b.pack(side="left", padx=(0, 6))
            self.btns.append(b)
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.txt = app._textbox(f, height=10)
        self.txt.master.pack(fill="both", expand=True)
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        app._set_text(self.txt, "\n\n".join(parts))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()

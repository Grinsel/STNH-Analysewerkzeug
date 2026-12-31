"""
Mehrere Entwürfe mit derselben Ursache zu einem zusammenlegen.

  joined   der Hauptfall mit allem, was die anderen dazu beitragen. Ändert keine Datei
  Window   Vorschau: Hauptfall wählen, ansehen, was herauskommt, zusammenlegen
  run      schreiben: erst die Anhänge, dann der Hauptfall, zuletzt kommen die anderen ins Archiv

Der Hauptfall behält Titel und Bericht. Von den anderen kommt nur dazu, was dort noch nicht steht. Verworfen wird nichts: Was sich widerspricht,
steht in der Beschreibung, und die anderen Fälle liegen unverändert im Archiv, mit einem Verweis auf den Hauptfall.
"""
from __future__ import annotations

import copy
import json
import re
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import bugsearch
import cases as cs
import caseflow
import glance
import devtalk
import guard
import places
import precheck
from casefiles import same
from lang import tr

OLD = "ℹ Dieser Fall wurde zusammengelegt. Alles darunter ist davor entstanden. Bitte neu suchen und neu analysieren."
OLD_CHECK = "## VORPRÜFUNG (vor dem Zusammenlegen, veraltet)"      # ohne die gültige Überschrift sucht „Lokal analysieren“ von selbst neu
OWN_PC = ("title", "title_en", "mod_version", "game_version", "save_start_version", "system", "store", "gpu", "ram", "map", "game_mode", "area")      # Unterschiede hier sagen nichts über den Fehler
LISTS = (("shots", "Bilder"), ("saves", "Spielstände"), ("files", "Dateien"))


def _flat(text: str) -> str:
    return " ".join(text.split()).casefold()


def more(old: str, new: str) -> str:
    """Absätze aus new, die in old noch nicht stehen."""
    have = _flat(old)
    out = []
    for part in re.split(r"\n[ \t]*\n", new.strip()):
        if part.strip() and _flat(part) not in have:
            out.append(part.rstrip())
            have += "\n" + _flat(part)
    return "\n\n".join(out)


def _add(old: str, new: str, head: str = "") -> str:
    fresh = more(old, new)
    return old if not fresh else "\n\n".join(x for x in (old.rstrip(), (head + "\n" if head else "") + fresh) if x)


def _own_terms(d: dict) -> list[str]:
    """Suchbegriffe, die jemand von Hand eingetragen hat. Selbst gebildete entstehen beim nächsten Suchen neu, dann auch aus dem neuen Text."""
    desc, task = d.get("desc", ""), d.get("task", "")
    found = bugsearch.extract_terms(desc)
    made = {t.lower() for t in found + bugsearch.task_terms("\n".join([task] + bugsearch.split_task(desc)[1]), found)}
    terms = [t.strip() for t in d.get("terms", "").split(",") if t.strip()]
    return terms if any(t.lower() not in made for t in terms) else []


class _Files:
    """Anhänge ohne Doppelte. files: CaseFiles, für die Kopien im Fallordner."""

    def __init__(self, files):
        self.files, self.copies = files, {}

    def real(self, case: str, path: str) -> Path | None:
        """Womit weitergearbeitet wird. Hat das Spiel die Vorlage überschrieben (Autosave), gilt die Kopie von damals."""
        if case not in self.copies:
            self.copies[case] = self.files.copies(case)
        p, kept = Path(path or "?"), self.copies[case].get(path)
        return kept if kept and not (guard.there(p) and same(p, kept)) else p if guard.there(p) else None

    def join(self, main: str, mine: list[str], others: list[tuple[str, list[str]]]) -> list[str]:
        """Eigene bleiben, wie sie sind. Fehlende Dateien der anderen kann niemand mehr übernehmen."""
        have = [p for x in mine if (p := self.real(main, x))]
        out = []
        for case, paths in others:
            for x in paths:
                p = self.real(case, x)
                if p and str(p) not in out + mine and not any(same(p, h) for h in have):
                    have.append(p)
                    out.append(str(p))
        return out


def joined(main: str, data: dict[str, dict], titles: dict[str, str], files, when: str = "") -> dict:
    """main: Kennung des Hauptfalls, data: Kennung -> Inhalt aller Fälle, titles: ihre Titel."""
    d, find = copy.deepcopy(data[main]), _Files(files)
    rest = [(i, x) for i, x in data.items() if i != main]
    rep = d.setdefault("bugreport", {})
    fields, texts = rep.setdefault("vars", {}), rep.setdefault("txt", {})
    german = rep.get("german") if isinstance(rep.get("german"), dict) else {}
    terms = [_own_terms(x) for x in (data[main], *(x for _, x in rest))]
    if not d.get("desc", "").strip() and not str(fields.get("title", "")).strip():
        fields["title"] = titles.get(main, "")               # sonst käme der Titel aus dem Angehängten
    for i, x in rest:
        m = re.match(r"(\d{4})-(\d\d)-(\d\d)", i)
        head = f"— Aus dem Fall {f'vom {m[3]}.{m[2]}.{m[1]}' if m else i}: {titles.get(i, '')} —"
        other = x.get("bugreport", {})
        differs = []
        for k, v in other.get("vars", {}).items():
            if not str(v).strip() or _flat(str(fields.get(k, ""))) == _flat(str(v)):
                continue
            if not str(fields.get(k, "")).strip() and k not in ("title", "title_en"):
                fields[k] = v
            elif k not in OWN_PC:
                differs.append(f"{NAMES.get(k, k)}: {v}")
        d["desc"] = _add(d.get("desc", ""), "\n\n".join([x.get("desc", ""), *differs]), head)
        d["task"] = _add(d.get("task", ""), x.get("task", ""))
        for k, v in other.get("txt", {}).items():
            was = other.get("german") if isinstance(other.get("german"), dict) else {}
            if german.get(k):                                # sonst holte „Deutsch zurück“ die Fassung ohne das Angehängte
                german[k] = _add(german[k], was.get(k) or v)
            texts[k] = _add(texts.get(k, ""), v)
        d["log_ids"] = {**x.get("log_ids", {}), **d.get("log_ids", {})}
    d["terms"] = ", ".join(dict.fromkeys(t for own in terms for t in own))
    if source := next((x["report"] for x in data.values() if x.get("report")), ""):
        d.setdefault("report", source)
    if talk := devtalk.together(*(x.get("dialog") for x in data.values())):
        d["dialog"] = talk
    d["new_game"] = any(bool(x.get("new_game")) for x in data.values())
    d["complex"] = any(bool(x.get("complex")) for x in data.values())
    # Bilder, Spielstände, Dateien
    d["images"] = d.get("images", []) + find.join(main, d.get("images", []), [(i, x.get("images", []) + [x.get("image", "")]) for i, x in rest])
    reports = {i: x.get("bugreport", {}) for i, x in data.items()}
    own = {i: cs.shots_own(r, data[i].get("images", [])) for i, r in reports.items()}
    rep["shots_own"] = any(own.values())
    if rep["shots_own"] or any(r.get("shots") for r in reports.values()):          # sonst kommen die Bilder der Fehlersuche ohnehin von selbst
        shots = {i: r.get("shots", []) if own[i] else list(dict.fromkeys(r.get("shots", []) + data[i].get("images", []))) for i, r in reports.items()}
        rep["shots"] = shots[main] + find.join(main, shots[main], [(i, shots[i]) for i, _ in rest])
    if chosen := [t for r in reports.values() for t in cs.tags_of(r) or []]:
        rep["tags"] = list(dict.fromkeys((cs.tags_of(rep) or []) + chosen))
    mine = rep.get("saves", [])
    extra = find.join(main, mine, [(i, reports[i].get("saves", [])) for i, _ in rest])
    links = {str(p): link for i, _ in rest for x, link in (reports[i].get("save_links") or {}).items() if (p := find.real(i, x)) and str(p) in extra}
    if links:
        rep["save_links"] = links | (rep.get("save_links") or {})
    rep["saves"] = extra + mine                              # der letzte zählt bei Suche und Analyse, das bleibt der des Hauptfalls
    rep["files"] = rep.get("files", []) + find.join(main, rep.get("files", []), [(i, reports[i].get("files", [])) for i, _ in rest])
    # Was die KI bisher gesagt hat, gehört zum alten Stand
    if d.get("ai") and not d["ai"].startswith(OLD):
        d["ai"] = OLD + "\n\n" + d["ai"]
    if d.get("ctx"):
        d["ctx"] = OLD + "\n\n" + d["ctx"].removeprefix(OLD).lstrip().replace(precheck.HEAD, OLD_CHECK)
    if isinstance(d.get("triage"), dict):
        d["triage"] = {k: v for k, v in d["triage"].items() if k not in ("same", "wait")}
    if kept := d.get("glance") or glance.build(d):           # der Stand davor ist höchstens noch ein Hinweis
        d["glance"] = kept | {"level": glance.YELLOW if kept["level"] == glance.GREEN else kept["level"], "now": "Der Fall wurde zusammengelegt. Bitte neu suchen und analysieren.", "points": []}
    d.pop("stages", None)                                    # Beschreibung und Auftrag sind andere
    d["merged"] = [*d.get("merged", []), *({"id": i, "title": titles.get(i, ""), "when": when or time.strftime("%Y-%m-%d %H:%M")} for i, _ in rest)]
    return d


NAMES = {"empire": "Reich", "year": "Jahr", "what_where": "Was / Wo", "recent_action": "Letzte Aktion", "recent_event": "Letztes Event"}


def summary(d: dict, before: dict, title: str, others: list[str]) -> str:
    """Vorschau als Text."""
    rep, was = d.get("bugreport", {}), before.get("bugreport", {})
    out = [f"{tr('Titel')}: {title}", "", tr("BESCHREIBUNG"), d.get("desc", "") or "–"]
    if d.get("task"):
        out += ["", tr("AUFTRAG AN DIE KI"), d["task"]]
    for k, label in (("summary", "Kurzfassung"), ("problem", "Problem"), ("cause", "Mögliche Ursache"), ("fix", "Lösungsvorschlag")):
        if text := rep.get("txt", {}).get(k):
            out += ["", f"{tr('BUGREPORT')}, {tr(label)}", text]
    out += ["", tr("ANHÄNGE (+ = kommt dazu)")]
    kinds = [("Bilder in der Fehlersuche", d.get("images", []), before.get("images", []))] + [(label, rep.get(k, []), was.get(k, [])) for k, label in LISTS]
    for label, now, old in kinds:
        out.append(f"{tr(label)}: " + (", ".join(("" if p in old else "+ ") + Path(p).name for p in now) or "–"))
    return "\n".join(out + ["", tr("INS ARCHIV"), *(f"• {t}" for t in others)])


def fitting(chosen: list[cs.Case]) -> tuple[list[cs.Case], str]:
    """(Entwürfe, die sich zusammenlegen lassen, Grund, warum es nicht geht)"""
    ok = [c for c in chosen if not c.kind and not c.archived and c.status in ("", cs.STATUS[0]) and not c.link]
    if len(ok) < len(chosen):
        return ok, "Zusammenlegen geht nur mit Entwürfen. Gemeldete Fälle, Vorschläge und Archiviertes bitte nicht mit markieren."
    if len(ok) < 2:
        return ok, "Bitte mindestens zwei Entwürfe markieren, zum Beispiel mit Strg + Klick."
    if len({c.edition for c in ok if c.edition}) > 1:
        return ok, "Die markierten Entwürfe gehören zu verschiedenen Fassungen der Mod (Beta und öffentlich)."
    return ok, ""


def run(app, main: str, group: list[cs.Case]) -> str:
    """Zusammenlegen. Ergebnis: leer, oder warum nichts geändert wurde."""
    by, was_open = {c.id: c for c in group}, app.case_id(create=False)
    try:
        data = {i: json.loads(c.file.read_text(encoding="utf-8")) for i, c in by.items()}
        new = joined(main, data, {i: c.title for i, c in by.items()}, app.files)
        rep = new["bugreport"]
        failed = app.files.sync(main, [Path(p) for p in dict.fromkeys(new["images"] + rep.get("shots", []) + rep.get("saves", []))])
    except (OSError, ValueError, AttributeError, TypeError) as exc:
        return f"Nichts geändert, ein Fall ließ sich nicht lesen: {exc}"
    if failed:
        return f"Nichts geändert, diese Anhänge ließen sich nicht kopieren: {', '.join(failed)}"
    app.jlog("Zusammengelegt", "\n".join(f"- dazu: {c.title} ({i})" for i, c in by.items() if i != main), case=main, title=by[main].title,
             files={"vor_dem_zusammenlegen.json": json.dumps(data[main], ensure_ascii=False, indent=1)})
    if was_open in by:
        app.new_case(keep=False)                             # gespeichert ist er schon, sonst schriebe er später den alten Stand zurück
    try:
        caseflow.write(by[main].file, new)
    except OSError as exc:
        if was_open in by:
            app._load_case(by[was_open].file)
        return f"Nichts geändert, der Hauptfall ließ sich nicht speichern: {exc}"
    rest = [c for i, c in by.items() if i != main]
    for c in rest:
        cs.write_fields(c.file, merged_into={"id": main, "title": by[main].title})
    app.to_archive([c.file for c in rest])
    note = ""
    try:
        moved = app.plan_points_to([c.id for c in rest], main)
        note = "" if not moved else " Im Testplan zeigt 1 Punkt jetzt auf den Hauptfall." if moved == 1 else f" Im Testplan zeigen {moved} Punkte jetzt auf den Hauptfall."
    except OSError as exc:
        note = f" Der Testplan ließ sich nicht ändern: {exc}"
    if was_open in by:
        app._load_case(by[main].file)
    app.activity.note("Fall", f"zusammengelegt: {', '.join(c.id for c in rest)} -> {main}")
    app.refresh_cases()
    app.cases_page.fill()
    app.cases_page.tree.selection_set([main] if main in app.cases_page.shown else [])
    app.var_info.set(f"{len(by)} Entwürfe zusammengelegt. Bitte den Hauptfall neu suchen und analysieren, „Lokal analysieren“ macht beides. Die anderen liegen im Archiv." + note)
    return ""


class Window(tk.Toplevel):
    def __init__(self, app, group: list[cs.Case]):
        super().__init__(app)
        self.app, self.group = app, {c.id: c for c in group}
        self.data = {c.id: json.loads(c.file.read_text(encoding="utf-8")) for c in group}
        self.title("Entwürfe zusammenlegen")
        places.remember(app, self, "merge", (int(900 * app.scale), int(640 * app.scale)))
        self.minsize(int(620 * app.scale), int(420 * app.scale))
        self.transient(app)
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="Hauptfall", style="Head.TLabel").pack(anchor="w")
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Er behält Titel und Bericht. Von den anderen kommt dazu, was dort noch nicht steht. Sie selbst kommen unverändert ins Archiv.")).pack(fill="x", pady=(0, 4))
        full = lambda i: (sum(bool(str(x).strip()) for x in self.data[i].get("bugreport", {}).get("txt", {}).values()), len(self.data[i].get("desc", "")))
        self.var_main = tk.StringVar(self, max(self.group, key=full))        # vorgewählt: der mit dem meisten Text im Bericht
        for c in group:
            ttk.Radiobutton(f, text=f"{c.day} – {app.label(c, 110)}", value=c.id, variable=self.var_main, command=self.show).pack(anchor="w")
        row = ttk.Frame(f)
        row.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(row, text="Zusammenlegen", style="Accent.TButton", command=self.go)
        self.btn.pack(side="right")
        ttk.Button(row, text="Abbrechen", style="Stop.TButton", command=self.destroy).pack(side="right", padx=8)
        self.var_info = tk.StringVar(self)
        app._wrapped(ttk.Label(row, textvariable=self.var_info, style="Muted.TLabel")).pack(side="left", fill="x", expand=True)
        ttk.Label(f, text="So sieht er danach aus", style="Head.TLabel").pack(anchor="w", pady=(10, 2))
        self.txt = app._textbox(f, height=16, mono=False)
        self.txt.master.pack(fill="both", expand=True)
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.show()

    def show(self):
        main = self.var_main.get()
        new = joined(main, self.data, {i: c.title for i, c in self.group.items()}, self.app.files)
        self.txt.configure(state="normal")
        self.app._set_text(self.txt, summary(new, self.data[main], self.group[main].title, [f"{c.day} – {self.app.label(c)}" for i, c in self.group.items() if i != main]))
        self.txt.configure(state="disabled")

    def go(self):
        app = self.app
        if app.locked or app.batch:
            self.var_info.set("Das geht erst, wenn die laufende Arbeit fertig ist.")
            return
        app.report_page.link_entered()
        app.keep_case()                                      # im Hintergrund lässt sich weiter tippen, solange die Vorschau offen ist
        app.refresh_cases()
        now = {c.id: c for c in app.known_cases}
        group, why = fitting([now[i] for i in self.group if i in now])
        if len(group) < len(self.group) or why:
            self.var_info.set(why or "Einen der Entwürfe gibt es nicht mehr. Bitte schließen und neu markieren.")
            return
        if why := run(app, self.var_main.get(), group):
            self.var_info.set(why)
            return
        self.destroy()

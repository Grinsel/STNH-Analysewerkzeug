"""
Sprachübersicht ohne KI: alle Texte zu den Events und Schlüsseln eines Falls in allen Sprachen.

  collect    zählt je Sprache: vorhanden, noch englisch, fehlt; dazu, welche Texte das Skript überhaupt nennt
  overview   kleine Tabelle für die Fundstellen
  finding    dasselbe als ein Satz für die gesicherten Befunde
  write      Datei mit den Lücken, je Sprache ein Block im Format der Lokalisierung
  translate  füllt die Lücken mit der lokalen KI, in kleinen Portionen und mit Prüfung der Farben, Symbole und Befehle
  Window     Fenster dazu

Die Mod wird nur gelesen. Was die KI übersetzt, ist in der Datei als ungeprüft gekennzeichnet.
"""
from __future__ import annotations

import re
import threading
import time
import tkinter as tk
from dataclasses import dataclass, field
from pathlib import Path
from tkinter import ttk

import bugsearch
import caseflow
import loclang
import places
import precheck
import aibutton
import ais
import preview
import scanner
from lang import tr

HEAD = "### Sprachübersicht"
MANY = 5                                         # bis vier Schlüssel stehen ohnehin einzeln in der Vorprüfung
ENTRY = re.compile(r"^[ \t]*([^\s:#\"]+):\d*[ \t]*\"(.*)\"", re.M)
ENGLISH, MISSING = "noch englisch", "fehlt"
BATCH, ROOM = 8, 1800                            # Texte und Zeichen je Anfrage: Die Antwort muss ganz in die Höchstlänge passen
PREFIX = "translation_gaps_"
MARK = "Translate these English texts"           # daran erkennt das Debug-Protokoll die Anfrage, siehe gui.complete


@dataclass
class Gaps:
    about: str = ""                                                         # Events und Schlüssel, um die es geht
    texts: dict[str, str] = field(default_factory=dict)                     # Schlüssel -> englischer Text
    used: set[str] = field(default_factory=set)                             # nennt das Skript
    open: dict[str, dict[str, str]] = field(default_factory=dict)           # Sprache -> Schlüssel -> ENGLISH oder MISSING

    def count(self, lang: str, what: str = "", only_used: bool = False) -> int:
        return len(self.keys(lang, what, only_used))

    def keys(self, lang: str, what: str = "", only_used: bool = False) -> list[str]:
        return [k for k, w in self.open.get(lang, {}).items() if (not what or w == what) and (not only_used or k in self.used)]


def _keys(index, said: str, got: precheck.Asked) -> tuple[str, list[str]]:
    """(worum es geht, Schlüssel der Texte)"""
    en, low = index.entries.get("english", {}), index.lower.get("english", {})
    ids = bugsearch.find_event_ids(said)
    starts = tuple(i.lower() + "." for i in ids)
    keys = [k for k in en if starts and k.lower().startswith(starts)]
    named = [low[x.lower()] for k in dict.fromkeys(precheck.KEY.findall(said) + got.keys) for x in (k, k + "_desc", k + "_delayed", k + "_tooltip") if x.lower() in low]
    about = ids + [k for k in dict.fromkeys(named) if k not in keys and not k.endswith(("_desc", "_delayed", "_tooltip"))]
    return ", ".join(about[:4]) + (f" und {len(about) - 4} weiteren" if len(about) > 4 else ""), list(dict.fromkeys(keys + named))


def _script_words(s) -> set[str]:
    """Alles, was im Skript und in den Fenstern als Wort vorkommt, klein geschrieben. Einmal je Suchlauf."""
    if getattr(s, "_word_set", None) is None:
        s._load_files()
        words: set[str] = set()
        for lines in s.lines.values():
            for line in lines:
                words.update(re.findall(r"[\w.\-]+", line.split("#", 1)[0].lower()))
        s._word_set = words
    return s._word_set


def _find(langs: precheck.Languages, lang: str, wanted: dict[str, str], files: list[str]) -> dict[str, str]:
    """Texte dieser Sprache: Schlüssel klein -> Text. files: Dateien der englischen Einträge, die gesuchten heißen meist genauso."""
    got: dict[str, str] = {}
    for root in langs.roots:                                 # erst die Mod, dann das Grundspiel
        folder = root / "localisation" / lang
        guess = [p for f in files if (p := root / f.replace("/english/", f"/{lang}/").replace("_l_english", f"_l_{lang}")).is_file()]
        for p in dict.fromkeys([*guess, *(sorted(folder.rglob("*.yml")) if folder.is_dir() else [])]):
            if len(got) == len(wanted):
                return got
            try:
                raw = p.read_bytes()
            except OSError:
                continue
            open_ones = [k for k in wanted if k not in got]
            if p not in guess and not any(k.encode() in raw.lower() for k in open_ones[:400]):
                continue
            for k, text in ENTRY.findall(raw.decode("utf-8-sig", "replace")):
                if k.lower() in wanted:
                    got.setdefault(k.lower(), text)
    return got


def collect(s, index, langs: precheck.Languages, said: str, got: precheck.Asked) -> Gaps:
    about, keys = _keys(index, said, got)
    en = index.entries.get("english", {})
    out = Gaps(about, {k: en[k].text for k in keys})
    if not keys:
        return out
    words = _script_words(s)
    out.used = {k for k in keys if k.lower() in words}
    wanted, files = {k.lower(): k for k in keys}, list(dict.fromkeys(en[k].file for k in keys))
    for lang in langs.names:
        if lang == "english":
            continue
        have = _find(langs, lang, wanted, files)
        out.open[lang] = {k: what for low, k in wanted.items()
                          if (what := MISSING if low not in have else ENGLISH if have[low] == en[k].text and not scanner._is_trivial(k, en[k].file, en[k].text) and en[k].text.strip() else "")}
    return out


def overview(g: Gaps) -> str:
    if len(g.texts) < MANY or not any(g.open.values()):
        return ""
    rows = [f"{HEAD}: {len(g.texts)} Texte zu {g.about}, {len(g.used)} davon nennt das Skript", "| Sprache | vorhanden | noch englisch | fehlt |", "|---|---|---|---|"]
    for lang in g.open:
        rows.append(f"| {lang} | {len(g.texts) - g.count(lang)} | {g.count(lang, ENGLISH)} | {g.count(lang, MISSING)} |")
    return "\n".join(rows + ["Einzelne Wörter und Eigennamen, die überall gleich heißen dürfen, zählen als vorhanden."])


def finding(g: Gaps) -> str:
    if not overview(g):
        return ""
    bad = [f"{loclang.name(x)} {g.count(x)}" for x in g.open if g.count(x)]
    good = [loclang.name(x) for x in g.open if not g.count(x)]
    return (f"Übersetzung zu {g.about}: Von {len(g.texts)} Texten sind noch englisch oder fehlen: {', '.join(bad)}." + (f" Vollständig: {', '.join(good)}." if good else "")
            + f" {len(g.used)} der {len(g.texts)} Texte nennt das Skript.")


# --------------------------------------------------------------------------
# Datei und Übersetzung
# --------------------------------------------------------------------------

def write(path: Path, g: Gaps, langs: list[str], only_used: bool, version: str, done: dict[str, dict[str, str]] | None = None, model: str = "") -> int:
    """Je Sprache ein Block. done: Sprache -> Schlüssel -> Übersetzung. Ergebnis: Anzahl der Einträge."""
    out = [f"# Translation gaps for {g.about} in Star Trek: New Horizons" + (f", version {version}" if version else ""),
           f"# {len(g.texts)} texts checked, scripts refer to {len(g.used)} of them." + (" Only those are listed." if only_used else "")]
    if model:
        out.append(f'# MACHINE TRANSLATION, NOT REVIEWED: made with a local AI ("{model}"). Please check every line before using it.')
    out += ["# Empty entries are not translated yet. Do not ship them, an empty text shows nothing in the game.", ""]
    n = 0
    for lang in langs:
        keys = g.keys(lang, only_used=only_used)
        if not keys:
            continue
        out.append(f"l_{lang}:")
        for k in keys:
            n += 1
            out += [f' # {"missing" if g.open[lang][k] == MISSING else "still English"}: "{g.texts[k]}"', f' {k}:0 "{(done or {}).get(lang, {}).get(k, "")}"']
        out.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out), encoding="utf-8-sig")
    return n


def parcels(texts: list[str]) -> list[list[str]]:
    out: list[list[str]] = []
    for t in texts:
        if not out or len(out[-1]) >= BATCH or sum(map(len, out[-1])) + len(t) > ROOM:
            out.append([])
        out[-1].append(t)
    return out


def prompt(texts: list[str], lang: str) -> str:
    return (f"{MARK} from the user interface of the Stellaris mod 'Star Trek: New Horizons' into {loclang.english(lang)}.\n"
            "Copy these parts unchanged, each exactly as often as in the original: [commands], $keys$, £icons£, § with the character after it, and \\n (backslash and n, never a real line break). "
            "Star Trek names stay. Add nothing and explain nothing.\n"
            f"Answer only with the same numbered lines, in {loclang.english(lang)}.\n\n" + "\n".join(f"{n}. {t}" for n, t in enumerate(texts, 1)))


def read(answer: str, texts: list[str]) -> dict[str, str]:
    """Original -> Übersetzung. Nur, was alle Farben, Symbole, Befehle und Umbrüche genauso enthält."""
    out = {}
    for no, line in re.findall(r"^\s*(\d+)[.)]\s*(\S.*?)\s*$", re.sub(r"(?s)<think>.*?</think>", "", answer), re.M):
        n = int(no) - 1
        if not 0 <= n < len(texts) or texts[n] in out:
            continue
        en, new = texts[n], line
        if len(new) > 1 and new[0] in "\"„“«" and new[-1] in "\"“”»" and en[:1] != "\"":
            new = new[1:-1]
        fine = not preview.check_translation(en, new) and new.count('"') == en.count('"') and len(new) < 40 + 3 * len(en)
        same = new.casefold() == en.casefold() and len(re.findall(r"[A-Za-z]{3,}", en)) > 2
        if fine and not same:
            out[en] = new
    return out


def translate(ask, g: Gaps, langs: list[str], only_used: bool, saved=lambda done, n, total: None) -> dict[str, dict[str, str]]:
    """ask(Prompt) -> Antwort. saved wird nach jeder Portion gerufen, damit beim Abbrechen nichts verloren geht."""
    done: dict[str, dict[str, str]] = {}
    total, n = sum(g.count(x, only_used=only_used) for x in langs), 0
    for lang in langs:
        by: dict[str, list[str]] = {}
        for k in g.keys(lang, only_used=only_used):          # derselbe Satz nur einmal
            by.setdefault(g.texts[k], []).append(k)
        for part in parcels(list(by)):
            got = read(ask(prompt(part, lang)), part)
            for t in part if len(part) > 1 else ():          # was nicht stimmte, noch einmal einzeln
                if t not in got:
                    got |= read(ask(prompt([t], lang)), [t])
            for t, new in got.items():
                done.setdefault(lang, {}).update({k: new for k in by[t]})
            n += sum(len(by[t]) for t in part)
            saved(done, n, total)
    return done


# --------------------------------------------------------------------------
# Fenster
# --------------------------------------------------------------------------

class Window(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app, self.case, self.gaps, self.on = app, app.case_id(), Gaps(), {}
        self.title("Sprachlücken")
        places.remember(app, self, "langgaps", (int(760 * app.scale), int(460 * app.scale)))
        self.minsize(int(600 * app.scale), int(340 * app.scale))
        self.transient(app)
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        self.var_head = tk.StringVar(self, "Lese die Texte aller Sprachen …")
        app._wrapped(ttk.Label(f, textvariable=self.var_head, style="Head.TLabel")).pack(fill="x")
        ttk.Label(f, text="Klick auf ☑ nimmt eine Sprache heraus oder dazu.", style="Muted.TLabel").pack(anchor="w", pady=(2, 6))
        row = ttk.Frame(f)
        row.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn_file = ttk.Button(row, text="📄 Datei mit den Lücken", command=self.save, state="disabled")
        self.btn_file.pack(side="left")
        self.btn_ai = aibutton.Button(row, app, "ollama", other="Lücken übersetzen", text="🖥  Lücken übersetzen (lokal)", command=self.ask, state="disabled")
        self.btn_ai.pack(side="left", padx=8)
        self.badge = ttk.Label(row, text="", style="Badge.TLabel")
        self.badge.pack(side="left")
        ttk.Button(row, text="Schließen", command=self.destroy).pack(side="right")
        self.var_info = tk.StringVar(self, "Beide Knöpfe legen eine Datei an und hängen sie an den Bugreport. Die Mod bleibt, wie sie ist.")
        app._wrapped(ttk.Label(f, textvariable=self.var_info, style="Muted.TLabel")).pack(side="bottom", fill="x", pady=(6, 0))
        self.var_used = tk.BooleanVar(self, False)
        self.chk = ttk.Checkbutton(f, text="nur Texte, die das Skript nennt", variable=self.var_used, command=self.show)
        self.chk.pack(side="bottom", anchor="w", pady=(6, 0))
        self.tree = app._tree(f, (("on", "Dabei", 60, False), ("lang", "Sprache", 230, True), ("have", "vorhanden", 100, False), ("en", "noch englisch", 120, False), ("gone", "fehlt", 80, False)))
        self.tree.bind("<ButtonRelease-1>", self._click)
        self.tree.bind("<space>", lambda e: self.toggle(self.tree.selection()))
        self.bind("<Escape>", lambda e: self.destroy())
        self.raw = tk.Text(self)                             # was die KI gerade schreibt, bleibt unsichtbar
        app.apply_theme()
        self._load()
        self._look()

    def _load(self):
        app = self.app
        said, title, (mod, game) = app._case_text(), app.report_page.vars["title"].get().strip(), app._paths()

        def work():
            try:
                app._ensure_index(mod, game)
                s = app.search
                s._load_files()
                precheck.chain._index(s)
                g = collect(s, app.index, precheck.languages_of(s, game), said, precheck.asked(s, app.index, said, title))
                app.q.put(("callback", lambda: self.winfo_exists() and self.take(g)))
            except Exception as exc:  # noqa: BLE001
                text = f"Die Texte ließen sich nicht lesen: {exc}"
                app.q.put(("callback", lambda: self.winfo_exists() and self.var_head.set(text)))
        threading.Thread(target=work, daemon=True).start()

    def take(self, g: Gaps):
        self.gaps = g
        if not g.texts:
            self.var_head.set("In diesem Fall ist kein Event und kein Schlüssel genannt, zu dem es Texte gibt.")
            return
        self.var_head.set(f"{len(g.texts)} Texte zu {g.about}, {len(g.used)} davon nennt das Skript")
        for lang in g.open:
            self.on[lang] = bool(g.count(lang))
            self.tree.insert("", "end", iid=lang)
        self.show()

    def show(self):
        g, used = self.gaps, self.var_used.get()
        total = len(g.used) if used else len(g.texts)
        for lang in g.open:
            self.tree.item(lang, values=("☑" if self.on[lang] else "☐", tr(loclang.name(lang)), total - g.count(lang, only_used=used), g.count(lang, ENGLISH, used), g.count(lang, MISSING, used)))
        n = self.total()
        self.btn_ai.configure(text=f"🖥  {n} Lücken übersetzen (lokal)")

    def total(self) -> int:
        return sum(self.gaps.count(x, only_used=self.var_used.get()) for x in self.langs())

    def langs(self) -> list[str]:
        return [x for x in self.gaps.open if self.on.get(x)]

    def _click(self, e):
        if self.tree.identify_region(e.x, e.y) == "cell" and self.tree.table.column_at(e.x) == "on" and (i := self.tree.identify_row(e.y)):
            self.toggle([i])

    def toggle(self, ids):
        for i in ids:
            self.on[i] = not self.on[i]
        self.show()
        return "break"

    def _look(self):
        if self.winfo_exists():
            idle = not self.app._busy and self.total() > 0
            for b in (self.btn_file, self.btn_ai):
                b.configure(state="normal" if idle else "disabled")
            self.after(300, self._look)

    # ---------- Datei ----------
    def _path(self) -> Path:
        about = re.sub(r"[^\w.\-]+", "_", self.gaps.about)[:40].strip("_.")
        return self.app.app_dir / "bugreports" / "_anhang" / f"{PREFIX}{about}_{time.strftime('%Y-%m-%d_%H%M%S')}.txt"

    def _attach(self, path: Path):
        """An den Bugreport des Falls, für den das Fenster aufging. Eine ältere Fassung ersetzt sie dort, die Datei selbst bleibt."""
        app = self.app
        with caseflow.at(app, self.case) as place:
            if place.gone:
                return
            r = app.report_page
            r.files = [p for p in r.files if not p.name.startswith(PREFIX)] + [path]
            r.preview()
            if not place.other:
                app.save_case()

    def save(self):
        path = self._path()
        try:
            n = write(path, self.gaps, self.langs(), self.var_used.get(), self.app.version)
        except OSError as exc:
            self.var_info.set(f"Die Datei ließ sich nicht schreiben: {exc}")
            return
        self._attach(path)
        self.var_info.set(f"{n} Lücken gespeichert und an den Bugreport gehängt: {path.name}")

    def requests(self) -> int:
        """So viele Anfragen werden es höchstens: jede Portion einmal, was nicht stimmte, noch einmal einzeln."""
        n = 0
        for x in self.langs():
            for part in parcels(list(dict.fromkeys(self.gaps.texts[k] for k in self.gaps.keys(x, only_used=self.var_used.get())))):
                n += 1 + (len(part) if len(part) > 1 else 0)
        return max(1, n)

    def ask(self):
        app = self.app
        if app._busy or not self.total():
            return
        engine = ais.pick(app, ais.LOCAL)
        if not app.engine_ready(engine):
            self.var_info.set(ais.missing(engine))
            return
        if not app.may_ask(engine, self.requests() if not ais.local(engine) else 1):
            return
        path, g, langs, used, version, model = self._path(), self.gaps, self.langs(), self.var_used.get(), app.version, app.model()
        state = {"n": 0}

        def saved(done, n, total):
            write(path, g, langs, used, version, done, model)
            state["n"] = sum(map(len, done.values()))
            app.q.put(("info", f"Übersetze Lücken … {n}/{total}"))

        def finish(stopped: bool):
            if path.is_file():
                self._attach(path)
            text = (f"{'Angehalten. ' if stopped else ''}{state['n']} Lücken übersetzt, {sum(g.count(x, only_used=used) for x in langs) - state['n']} sind leer. Bitte gegenlesen, sie sind an den Bugreport gehängt: {path.name}"
                    if path.is_file() else "Es kam keine brauchbare Übersetzung.")
            app.var_info.set(text)
            if self.winfo_exists():
                self.badge.configure(text="")
                self.var_info.set(text)

        def job(complete) -> str:
            try:
                translate(lambda pr: complete(engine, pr), g, langs, used, saved)
            except Exception:
                app.q.put(("callback", lambda: finish(True)))      # abgebrochen oder Ollama ist weg: Was da ist, bleibt
                raise
            return ""
        app._ai_case, app._extra_dirs = "", []
        app.run_ai(engine, "", self.raw, self.badge, lambda _: finish(False), job=job, apart=True)
        self.var_info.set("Die KI übersetzt in kleinen Portionen. „Abbrechen“ hält an, Fertiges bleibt in der Datei.")

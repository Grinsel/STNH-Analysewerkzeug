"""
Sprache der Oberfläche: Deutsch, britisches Englisch, Finnisch.

Im Programm stehen überall die deutschen Texte. Dieses Modul übersetzt sie erst beim Anzeigen – anhand von
sprachen.json: {"deutscher Text": {"en": "…", "fi": "…"}}. {} steht für eingesetzte Werte (Zahlen, Namen).
Wer eine Übersetzung verbessern will, ändert nur sprachen.json. Fehlt ein Eintrag, erscheint der deutsche Text.

Neue Sprache: eine Zeile in LANGUAGES und die Texte unter ihrem Kürzel in sprachen.json. Die Auswahl oben rechts, die Flagge
und die Antwortsprache der KI ergeben sich daraus.
"""
from __future__ import annotations

import json
import re
import tkinter as tk
import weakref
from pathlib import Path
from tkinter import ttk

# Kürzel -> (Name in der eigenen Sprache, Anweisung an die KI, Seitenverhältnis der Flagge, Streifen von oben nach unten).
# Flaggen, die nicht nur aus Querstreifen bestehen, zeichnet _flag_colour (Streifen = None).
LANGUAGES = {
    "de": ("Deutsch", "auf Deutsch", 5 / 3, ("#000000", "#dd0000", "#ffce00")),
    "en": ("English (UK)", "auf Englisch (britische Schreibweise)", 2.0, None),
    "fi": ("Suomi", "auf Finnisch", 18 / 11, None),
}
LANGS = {code: entry[0] for code, entry in LANGUAGES.items()}
TABLE_FILE = Path(__file__).resolve().parent / "sprachen.json"
current = "de"

_table: dict[str, dict[str, str]] = {}
_templates: list[tuple[str, re.Pattern, str]] = []       # (fester Anfang, Muster, deutscher Schlüssel)
_cache: dict[tuple[str, str], str] = {}
_shown: "weakref.WeakKeyDictionary[tk.Misc, str]" = weakref.WeakKeyDictionary()     # Widget -> deutscher Text
_shadows: "weakref.WeakKeyDictionary[tk.Misc, tuple]" = weakref.WeakKeyDictionary()  # Label -> (Variable, Anzeige)
_tabs: list[tuple] = []          # (Notebook, Reiter, deutscher Text)
_heads: list[tuple] = []         # (Treeview, Spalte, deutscher Text)
_titles: "weakref.WeakKeyDictionary[tk.Misc, str]" = weakref.WeakKeyDictionary()


def load() -> None:
    global _table
    try:
        _table = json.loads(TABLE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        _table = {}
    _templates.clear()
    _cache.clear()
    for de in _table:
        if "{}" in de:
            rx = re.compile("(.*?)".join(re.escape(p) for p in de.split("{}")), re.S)
            _templates.append((de.split("{}")[0], rx, de))
    _templates.sort(key=lambda t: -len(t[2].replace("{}", "")))      # genauestes Muster zuerst


def num(value: float, digits: int | None = 1) -> str:
    """Zahl zum Anzeigen: Deutsch und Finnisch mit Komma, Englisch mit Punkt. digits=None: nur so viele Stellen wie nötig. Nicht für Dateien und nicht fürs Bug-Forum."""
    text = f"{value:g}" if digits is None else f"{value:.{digits}f}"
    return text if current == "en" else text.replace(".", ",")


def _fill(target: str, values: list[str]) -> str:
    """{} der Reihe nach, {0} {1} … für andere Reihenfolge."""
    it = iter(values)
    return re.sub(r"\{(\d?)\}", lambda m: values[int(m.group(1))] if m.group(1) else next(it, ""), target)


def tr(text, depth: int = 0) -> str:
    """Deutscher Text -> gewählte Sprache."""
    if current == "de" or not isinstance(text, str) or not re.search(r"[^\W\d_]{2}", text) or len(text) > 6000:
        return text
    key = (current, text)
    if key in _cache:
        return _cache[key]
    out = _translate(text, depth)
    if len(_cache) > 5000:
        _cache.clear()
    _cache[key] = out
    return out


def _translate(text: str, depth: int) -> str:
    core = text.strip()
    a = text.index(core)
    pre, post = text[:a], text[a + len(core):]
    hit = _table.get(core, {}).get(current)
    if hit:
        return pre + hit + post
    if core.endswith(":") and (hit := _table.get(core[:-1], {}).get(current)):
        return pre + hit + ":" + post
    m = re.fullmatch(r"(.+?)( \(\d+\))", core, re.S)               # Zähler, z. B. „DE fehlt (4487)“
    if m and (hit := _table.get(m.group(1), {}).get(current)):
        return pre + hit + m.group(2) + post
    if depth > 4:
        return text
    for start, rx, de in _templates:
        if core.startswith(start) and (m := rx.fullmatch(core)) and _table[de].get(current):
            return pre + _fill(_table[de][current], [tr(g, depth + 1) for g in m.groups()]) + post
    for sep in (" · ", "\n"):                                       # zusammengesetzte Meldungen
        if sep in core:
            return pre + sep.join(tr(p, depth + 1) for p in core.split(sep)) + post
    return text


# --------------------------------------------------------------------------
# Anbindung an Tk: jeder text= / title= / message= läuft durch tr()
# --------------------------------------------------------------------------

def install() -> None:
    """Einmal vor dem Aufbau der Oberfläche aufrufen."""
    if getattr(tk.Misc, "_stnh_lang", False):
        return
    tk.Misc._stnh_lang = True
    load()
    options, heading, add, wm_title = tk.Misc._options, ttk.Treeview.heading, ttk.Notebook.add, tk.Wm.wm_title

    def new_options(self, cnf, kw=None):
        cnf = tk._cnfmerge((cnf, kw)) if kw else tk._cnfmerge(cnf)
        if isinstance(cnf, dict):
            cnf = dict(cnf)
            if isinstance(cnf.get("text"), str) and isinstance(self, (ttk.Widget, tk.Label, tk.Button)):
                _shown[self] = cnf["text"]
                cnf["text"] = tr(cnf["text"])
            for k in ("title", "message", "detail"):               # Meldungsfenster und Dateidialoge
                if isinstance(cnf.get(k), str):
                    cnf[k] = tr(cnf[k])
            if isinstance(self, ttk.Label) and isinstance(cnf.get("textvariable"), tk.StringVar):
                cnf["textvariable"] = _shadow(self, cnf["textvariable"])
        return options(self, cnf)

    def new_heading(self, column, option=None, **kw):
        if isinstance(kw.get("text"), str):
            _heads.append((self, column, kw["text"]))
            kw["text"] = tr(kw["text"])
        return heading(self, column, option, **kw)

    def new_add(self, child, **kw):
        if isinstance(kw.get("text"), str):
            _tabs.append((self, child, kw["text"]))
            kw["text"] = tr(kw["text"])
        return add(self, child, **kw)

    def new_title(self, string=None):
        if isinstance(string, str):
            _titles[self] = string
            string = tr(string)
        return wm_title(self, string)

    tk.Misc._options = new_options
    ttk.Treeview.heading = new_heading
    ttk.Notebook.add = new_add
    tk.Wm.wm_title = tk.Wm.title = new_title


def _shadow(widget, var: tk.StringVar) -> tk.StringVar:
    """Label zeigt eine übersetzte Kopie; die eigentliche Variable bleibt deutsch (Protokoll, Programmlogik)."""
    view = tk.StringVar(widget, value=tr(var.get()))
    var.trace_add("write", lambda *_: view.set(tr(var.get())))
    _shadows[widget] = (var, view)
    return view


def switch(code: str) -> None:
    """Sprache wechseln und alles Sichtbare neu beschriften."""
    global current
    current = code if code in LANGS else "de"
    for w, de in list(_shown.items()):
        try:
            w.tk.call(w._w, "configure", "-text", tr(de))
        except tk.TclError:
            pass
    for var, view in list(_shadows.values()):
        try:
            view.set(tr(var.get()))
        except tk.TclError:
            pass
    for tree, col, de in list(_heads):
        try:
            tree.tk.call(tree._w, "heading", col, "-text", tr(de))
        except tk.TclError:
            pass
    for nb, child, de in list(_tabs):
        try:
            nb.tk.call(nb._w, "tab", child._w, "-text", tr(de))
        except tk.TclError:
            pass
    for w, de in list(_titles.items()):
        try:
            w.tk.call("wm", "title", w._w, tr(de))
        except tk.TclError:
            pass


# --------------------------------------------------------------------------
# Antwortsprache der KI
# --------------------------------------------------------------------------

ANSWER_IN = {code: entry[1] for code, entry in LANGUAGES.items()}


def answer_note() -> str:
    """Zusatz für KI-Aufträge. Überschriften bleiben deutsch, weil das Werkzeug daran die Abschnitte erkennt."""
    if current == "de":
        return ""
    return (f"\n\nSPRACHE: Schreibe alle Erklärungen {ANSWER_IN[current]}. Unverändert deutsch bleiben nur die "
            "vorgegebenen Überschriften und Kennwörter (### Belege fehlen, ### Ursache, ### Lösung, ### Textänderungen, ### Dateien, "
            "PRÜFLISTE:, URTEIL: BESTÄTIGT/TEILWEISE/WIDERLEGT, BEGRÜNDUNG:, KORREKTUR:, KORRIGIERTE ANALYSE, DATEI:). "
            "Die Abschnitte ### Kurzfassung (English) und ### Discord (English) bleiben Englisch.")


# --------------------------------------------------------------------------
# Flaggen (gezeichnet – Windows zeigt Flaggen-Emojis nur als Buchstaben)
# --------------------------------------------------------------------------

def _flag_colour(code: str, x: float, y: float) -> tuple[int, int, int]:
    """Farbe an der Stelle x, y (0…1)."""
    stripes = LANGUAGES[code][3]
    if stripes:
        c = stripes[min(int(y * len(stripes)), len(stripes) - 1)]
        return int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)
    if code == "fi":                                                 # 18 : 11, Kreuz 5-3-10 / 4-3-4
        return (0, 47, 108) if 5 / 18 <= x < 8 / 18 or 4 / 11 <= y < 7 / 11 else (255, 255, 255)
    blue, white, red = (1, 33, 105), (255, 255, 255), (200, 16, 46)
    u, v = x * 60 - 30, y * 30 - 15                                  # Union Jack im Raster 60 x 30
    if abs(u) < 3 or abs(v) < 3:
        return red
    if abs(u) < 5 or abs(v) < 5:
        return white
    d1, d2 = (u - 2 * v) / 5 ** 0.5, (u + 2 * v) / 5 ** 0.5          # Abstand zu den Diagonalen
    # Rote Diagonalen sind windmühlenartig versetzt
    if (u < 0 and 0 < -d1 * 1 < 2 or u > 0 and 0 < d1 < 2) and u * v > 0:
        return red
    if (u < 0 and 0 < d2 < 2 or u > 0 and 0 < -d2 < 2) and u * v < 0:
        return red
    return white if min(abs(d1), abs(d2)) < 3 else blue


def flag(master, code: str, height: int) -> tk.PhotoImage:
    ratio = LANGUAGES[code][2]
    w, h, n = round(height * ratio), height, 4
    img = tk.PhotoImage(master=master, width=w, height=h)
    rows = []
    for j in range(h):
        row = []
        for i in range(w):
            if i in (0, w - 1) or j in (0, h - 1):
                row.append("#8a8a8a")
                continue
            px = [_flag_colour(code, (i + (a + .5) / n) / w, (j + (b + .5) / n) / h) for a in range(n) for b in range(n)]
            row.append("#%02x%02x%02x" % tuple(sum(p[k] for p in px) // len(px) for k in range(3)))
        rows.append("{" + " ".join(row) + "}")
    img.put(" ".join(rows))
    return img


class Picker(ttk.Menubutton):
    """Aufklappbare Sprachauswahl mit Flaggen."""

    def __init__(self, parent, flags: dict[str, tk.PhotoImage], choose, colours):
        """flags: Kürzel -> Bild; choose(Kürzel) wechselt die Sprache; colours() liefert die Farben des Themas."""
        super().__init__(parent, compound="left", width=max(map(len, LANGS.values())))
        self._flags, self._colours = flags, colours
        self.menu = tk.Menu(self, tearoff=False, postcommand=self._paint)
        for code, name in LANGS.items():
            self.menu.add_command(label="  " + name, image=flags[code], compound="left", command=lambda c=code: choose(c))
        self.configure(menu=self.menu)
        self.show()

    def _paint(self):
        p = self._colours()
        self.menu.configure(bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"], borderwidth=1)

    def show(self):
        """Aktuelle Sprache auf dem Knopf."""
        self.configure(text="  " + LANGS[current], image=self._flags[current])

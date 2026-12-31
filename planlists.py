"""
Die Listen im Testplan: Jeder Punkt gehört zu genau einer, und nur die Punkte der angehakten stehen in der Tabelle. Abhaken blendet nur aus.

  Lists   Listen anlegen, finden, aufräumen und einen Testplan von früher aufteilen (gehört zu testplan.Plan)
  bring   Datei in den Ordner „testplaene“ holen, ohne dort etwas zu überschreiben
  Panel   „Meine Listen“ zum Aufklappen: eine Zeile je Liste, dazu die Dateien im Ordner, die noch nicht geladen sind
"""
from __future__ import annotations

import base64
import hashlib
import os
import re
import shutil
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import flow
import look
import online
import tables
import touch
from lang import tr
from tips import Tip, tip

FILE, PLAN, NEWS, OWN, OLD = "file", "plan", "news", "own", "old"
FOLDER, ASIDE = "testplaene", "_alt"             # ASIDE: darin liegt, was ein neuer Stand derselben Datei abgelöst hat
KINDS = (FILE, PLAN, NEWS, OWN, OLD)
NAMES = {OWN: "Eigene Punkte", OLD: "Bisherige Liste"}
ENDS = (".txt", ".md")
ARROW = re.compile(r"\S.* → \S.*")
CHANGED = re.compile(r".+ \([^()]+, [^()]+\)")   # so heißt ein Punkt aus „Mod-Versionen“


def nice(file: str) -> str:
    """„Undine_Beta_f97c0bb9.txt“ -> „Undine Beta f97c0bb9“"""
    return " ".join(Path(file).stem.replace("_", " ").split()) or file


def plan_name(head: str, no: str) -> str:
    return f"#{no} {re.sub(r'^Plan [0-9]+: ', '', head)}".strip()


class Lists:
    """points, lists: Punkte und Listen. Eine Liste hat id, name, kind, key (Dateiname, Nummer des Plans, Vergleich), mark (Prüfsumme der Datei beim Einlesen), on und texts."""
    points: list[dict]
    lists: list[dict]

    def find(self, kind: str, key: str = "") -> dict | None:
        return next((x for x in self.lists if x["kind"] == kind and x["key"].lower() == key.lower()), None)

    def make(self, kind: str, key: str = "", name: str = "") -> dict:
        """Diese Liste, neu oder schon da. Sie ist danach angehakt: Wer etwas einliest, soll es nicht suchen."""
        got = self.find(kind, key)
        if not got:
            got = {"id": str(1 + max((int(x["id"]) for x in self.lists if x["id"].isdigit()), default=0)), "name": self.free(name or NAMES.get(kind, "") or key), "kind": kind, "key": key, "mark": "", "on": True, "texts": {}}
            self.lists.append(got)
        got["on"] = True
        return got

    def free(self, name: str, but: dict | None = None) -> str:
        """Zwei Listen mit demselben Namen könnte niemand unterscheiden."""
        used, n, out = {x["name"].lower() for x in self.lists if x is not but}, 1, name
        while out.lower() in used:
            n += 1
            out = f"{name} ({n})"
        return out

    def home(self, p: dict) -> dict:
        """Wohin ein Punkt gehört, bei dem es niemand gesagt hat."""
        return self.make(PLAN, p["plan"], plan_name(p.get("head", ""), p["plan"])) if p.get("plan") else self.make(OWN)

    def of(self, p: dict) -> dict | None:
        return next((x for x in self.lists if x["id"] == p["list"]), None)

    def inside(self, x: dict) -> list[dict]:
        return [p for p in self.points if p["list"] == x["id"]]

    def shown(self) -> list[dict]:
        return [x for x in self.lists if x["on"]]

    def active(self) -> list[dict]:
        """Punkte der angehakten Listen."""
        on = {x["id"] for x in self.shown()}
        return [p for p in self.points if p["list"] in on]

    def tidy(self) -> None:
        """Leere Listen verschwinden, außer es steht noch freier Text darin. Den Text einer Datei hat ja die Datei."""
        full = {p["list"] for p in self.points}
        self.lists[:] = [x for x in self.lists if x["id"] in full or x["texts"] and x["kind"] != FILE]

    def drop(self, x: dict) -> None:
        self.points[:] = [p for p in self.points if p["list"] != x["id"]]
        self.lists.remove(x)

    def sort_out(self, texts: dict[str, str]) -> None:
        """Ein Testplan von früher, alles in einer Liste. Verloren geht nichts, jeder Punkt bekommt nur seinen Platz."""
        for p in self.points:
            head = p["head"]
            if p["plan"]:
                x = self.home(p)
            elif not p["no"] and ARROW.fullmatch(head) and CHANGED.fullmatch(p["title"]):
                x = self.make(NEWS, head, head)
            else:
                x = self.make(OLD if head else OWN)
                p["before"] = "1"                            # liest man seine Datei noch einmal ein, zieht er mit Stand und Notiz dorthin um
            p["list"] = x["id"]
        for head, text in texts.items():
            at = next((p["list"] for p in self.points if p["head"] == head), None)
            (next(x for x in self.lists if x["id"] == at) if at else self.make(OLD))["texts"][head] = text


# --------------------------------------------------------------------------
# Ordner
# --------------------------------------------------------------------------

_marks: dict[Path, tuple] = {}


def mark(f: Path) -> str:
    """Prüfsumme, nur neu gerechnet, wenn sich an der Datei etwas getan hat. Leer, wenn sie fehlt."""
    try:
        st = f.stat()
        now = st.st_mtime_ns, st.st_size
        if _marks.get(f, ((), ""))[0] != now:
            _marks[f] = now, hashlib.sha1(f.read_bytes()).hexdigest()
        return _marks[f][1]
    except OSError:
        return ""


def files(folder: Path) -> list[Path]:
    try:
        return sorted((f for f in folder.iterdir() if f.suffix.lower() in ENDS and f.is_file()), key=lambda f: f.name.lower())
    except OSError:
        return []


def bring(folder: Path, f: Path, ask) -> Path | None:
    """Kopie von f im Ordner, das Original bleibt. ask(Name): Es gibt dort schon eine andere Datei mit diesem Namen. True = neuer Stand derselben Liste, die alte Datei
    kommt nach „_alt“. False = eigene Liste unter anderem Namen. None = doch nicht."""
    if f.resolve().parent == folder.resolve():
        return f
    folder.mkdir(exist_ok=True)
    to = folder / f.name
    if to.exists():
        if mark(to) == mark(f):
            return to
        same = ask(f.name)
        if same is None:
            return None
        if same:
            aside = folder / ASIDE
            aside.mkdir(exist_ok=True)
            shutil.copy2(to, unused(aside / f"{to.stem}_{time.strftime('%Y%m%d_%H%M%S')}{to.suffix}"))
        else:
            to = unused(to)
    shutil.copyfile(f, to)
    return to


def unused(f: Path) -> Path:
    n, out = 1, f
    while out.exists():
        n += 1
        out = f.with_name(f"{f.stem} ({n}){f.suffix}")
    return out


# --------------------------------------------------------------------------
# Meine Listen
# --------------------------------------------------------------------------

def tick(img: tk.PhotoImage, size: int, on: str, ink: str) -> None:
    """Haken in ein gefülltes Kästchen, mit weichen Kanten."""
    a, b, c = ((x * size, y * size) for x, y in ((.24, .52), (.43, .71), (.77, .31)))
    back, front, half = look.rgb(on), look.rgb(ink), max(.8, size * .055)

    def far(x, y, p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        t = min(1, max(0, ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy)))
        return ((x - p[0] - t * dx) ** 2 + (y - p[1] - t * dy) ** 2) ** .5
    for y in range(size):
        for x in range(size):
            part = min(1, max(0, half + .5 - min(far(x + .5, y + .5, a, b), far(x + .5, y + .5, b, c))))
            if part:
                img.put("#%02x%02x%02x" % look.mix(back, front, part), (x, y))


class Panel(ttk.Frame):
    """win: testplan.Window. Sie liegt über der Tabelle und bleibt beim Anhaken offen. Zu geht sie mit „Fertig“, Esc oder einem Klick daneben."""
    MANY = 8                                     # ab so vielen Listen gibt es ein Suchfeld

    def __init__(self, parent, win):
        super().__init__(parent, padding=2, style="Grip.TFrame")      # der Rand hebt sie von der Tabelle darunter ab
        self.win, self.app, self.open, self.at = win, win.app, False, None
        app, s = win.app, win.app.scale
        self._boxes, self._look, self._seen, self._named = {}, None, (), ""
        f = ttk.Frame(self, padding=8)
        f.pack(fill="both", expand=True)
        top = ttk.Frame(f)
        top.pack(fill="x", pady=(0, 6))
        tip(ttk.Button(top, text="Keine", command=lambda: self.all(False)), "Nimmt alle Haken weg. Gelöscht wird nichts.").pack(side="right")
        tip(ttk.Button(top, text="Alle", command=lambda: self.all(True)), "Setzt bei allen Listen den Haken.").pack(side="right", padx=6)
        ttk.Label(top, text="Meine Listen", style="Head.TLabel").pack(side="left")
        self.var = tk.StringVar(self)
        self.find = tip(ttk.Entry(top, textvariable=self.var, width=18), "Zeigt nur Listen, in deren Namen das vorkommt.")
        self.find.log_name = "Liste suchen"
        self.var.trace_add("write", lambda *_: self.fill())
        self.bar = ttk.Frame(f)
        self.bar.pack(side="bottom", fill="x", pady=(4, 0))
        ttk.Button(self.bar, text="Aus Datei …", command=win.choose_file).pack(side="left", padx=(0, 6))
        tip(ttk.Button(self.bar, text="📂 Ordner öffnen", command=self.open_folder), "Testlisten als .txt oder .md, die hier liegen, stehen von selbst in der Übersicht.").pack(side="left", padx=(0, 6))
        win.btn_plans = tip(ttk.Button(self.bar, text="🌐 Pläne der Entwickler …", command=lambda: online.Plans(win)), "Holt offene Testpläne von der Seite des Berichte-Repos, nur lesend.")
        win.btn_plans.pack(side="left", padx=(0, 6))
        self.btn_more = ttk.Menubutton(self.bar, text="Liste")
        self.btn_more.menu = tables.new_menu(self.btn_more)
        self.btn_more.menu.configure(postcommand=lambda: self.fill_menu(self.btn_more.menu))
        self.btn_more.configure(menu=self.btn_more.menu)
        tip(self.btn_more, "Die markierte Liste umbenennen oder entfernen.").pack(side="left")
        tip(ttk.Button(self.bar, text="Fertig", style="Accent.TButton", command=self.shut), "Klappt die Auswahl zu. Die Haken gelten sofort und bleiben gemerkt.").pack(side="right")
        flow.Wrap(self.bar, s)
        self.tree = app._tree(f, (("name", "Liste", 200, True), ("n", "Geprüft", 118, False)), sort=False, wide=False, name="plan-lists")
        self.tree.configure(show="tree", selectmode="browse", style="Lists.Treeview", height=3)
        self.tree.column("#0", width=int(46 * s), minwidth=int(46 * s), stretch=False)
        self.tree.log_ids = True                             # Namen von Listen sind getippter Text
        self.swipe = touch.Swipe(self.tree, s, self.tapped)
        self.tree.bind("<space>", lambda e: self.toggle(self.one()) or "break")
        self.tree.bind("<Return>", lambda e: self.toggle(self.one()) or "break")
        self.tree.bind("<Button-3>", self.popup)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.look_more())
        self._tip = Tip(self.tree, "")                       # lange Namen stehen ganz darin
        self.tree.bind("<Motion>", self._over, add="+")
        win.bind("<ButtonPress-1>", self._beside, add="+")

    # ---------- Auf und zu ----------
    def show(self, below: tk.Misc):
        self.open, self.at = True, below
        self.fill()
        self.follow()
        self.lift()
        self.tree.focus_set()

    def shut(self):
        self.open = False
        self.place_forget()

    def follow(self):
        """So breit wie nötig, höchstens so groß wie das Fenster. Danach rollt die Liste."""
        if not self.open:
            return
        s, win = self.app.scale, self.win
        x, y = self.at.winfo_rootx() - win.winfo_rootx(), self.at.winfo_rooty() - win.winfo_rooty() + self.at.winfo_height() + int(4 * s)
        row = int(ttk.Style(self).lookup("Lists.Treeview", "rowheight") or 52)
        self.tree.configure(height=max(2, min(self.rows(), 9, max(2, (win.winfo_height() - y - self.winfo_reqheight() + int(str(self.tree.cget("height"))) * row - int(12 * s)) // row))))
        self.update_idletasks()
        self.place(x=x, y=y, width=min(int(640 * s), win.winfo_width() - x - int(12 * s)), height=min(self.winfo_reqheight(), win.winfo_height() - y - int(8 * s)))

    def _beside(self, e):
        """Ein Klick daneben klappt zu. Der auf den Knopf darüber tut das schon selbst."""
        if self.open and isinstance(e.widget, tk.Misc) and e.widget.winfo_toplevel() is self.win and not str(e.widget).startswith(str(self)) and e.widget is not self.at:
            self.shut()

    def _over(self, e):
        row = self.tree.identify_row(e.y)
        name = self.tree.set(row, "name") if row else ""
        if name != self._named:
            self._named = name
            self._tip.hide()
            self._tip.text = name
            if name:
                self._tip._wait()

    def all(self, on: bool):
        self.win.keep_note()
        for x in self.win.plan.lists:
            x["on"] = on
        if self.win.save():
            self.win.fill()

    @property
    def folder(self) -> Path:
        return self.win.plan.file.parent / FOLDER

    # ---------- Zeilen ----------
    def fresh(self) -> list[Path]:
        """Dateien im Ordner, die zu keiner Liste gehören."""
        return [f for f in files(self.folder) if not self.win.plan.find(FILE, f.name)]

    def newer(self, x: dict) -> bool:
        return x["kind"] == FILE and (now := mark(self.folder / x["key"])) not in ("", x["mark"])

    def about(self, x: dict, points: list[dict]) -> str:
        """Woher die Liste kommt."""
        empires = {p["empire"] for p in points}
        if x["kind"] == FILE:
            return f"{tr('Datei')} · {next(iter(empires)) if len(empires) == 1 and any(empires) else x['key']}"
        return tr({PLAN: "Plan der Entwickler", NEWS: "aus „Mod-Versionen“", OWN: "nur für dich", OLD: "aus der Zeit vor den Listen"}[x["kind"]])

    def signature(self) -> tuple:
        """Woran sich zeigt, ob sich im Ordner etwas getan hat."""
        return tuple((f.name, mark(f)) for f in files(self.folder))

    def fill(self) -> None:
        t, plan = self.tree, self.win.plan
        chosen, at, want = t.selection(), t.yview()[0], self.var.get().strip().lower()
        many = len(plan.lists) + len(self.fresh()) >= self.MANY or bool(want)
        self.find.pack(side="left", fill="x", expand=True, padx=(12, 12)) if many else self.find.pack_forget()
        self._seen = self.signature()
        t.delete(*t.get_children())
        self.paint()
        for x in plan.lists:
            if want and want not in tr(x["name"]).lower():
                continue
            points = plan.inside(x)
            done = sum(p["state"] not in self.win.TODO for p in points)
            t.insert("", "end", iid=x["id"], image=self._boxes[x["on"]], tags=("on" if x["on"] else "off",),
                     values=(f"{tr(x['name'])}\n{self.about(x, points)}", "↻ " + tr("neuer Stand") if self.newer(x) else tr(f"{done} von {len(points)}")))
        for f in self.fresh():
            if want and want not in f.name.lower():
                continue
            t.insert("", "end", iid="file:" + f.name, image=self._boxes[False], tags=("off",), values=(f"{f.name}\n{tr('noch nicht geladen')}", tr("neu")))
        t.selection_set([i for i in chosen if t.exists(i)])
        t.yview_moveto(at)
        self.look_more()

    def paint(self) -> None:
        """Kästchen in den Farben von jetzt."""
        p, size = self.app.pal, int(24 * self.app.scale)
        if self._look != (now := (p["sel"], p["selfg"], p["field"], p["muted"], self.app.look.form)):
            self._look, line = now, max(1, round(self.app.scale * 1.5))
            radius = round(size / 5) if self.app.look.form == look.ROUND else 0
            for on, fill, edge in ((True, p["sel"], p["sel"]), (False, p["field"], p["muted"])):
                self._boxes[on] = tk.PhotoImage(master=self, data=base64.b64encode(look.box(size, size, radius, line, fill, edge)))
            tick(self._boxes[True], size, p["sel"], p["selfg"])
        self.tree.tag_configure("off", foreground=p["muted"])
        self.tree.tag_configure("on", foreground=p["fg"])
        for i in self.tree.get_children():
            self.tree.item(i, image=self._boxes["on" in self.tree.item(i, "tags")])

    def look_again(self) -> None:
        """Zurück im Fenster: Liegt inzwischen eine neue Datei im Ordner?"""
        if self.signature() != self._seen:
            self.win.fill()

    def rows(self) -> int:
        return len(self.tree.get_children())

    # ---------- Bedienen ----------
    def one(self) -> str:
        return next(iter(self.tree.selection()), "")

    def tapped(self, x: int, y: int) -> None:
        """Ein Tipp irgendwo auf die Zeile setzt den Haken. Bei „neuer Stand“ liest er die Datei ein."""
        if row := self.tree.identify_row(y):
            got = self.list_of(row)
            if got and self.tree.identify_column(x) == "#2" and self.newer(got):
                self.win.read_file(self.folder / got["key"])
            else:
                self.toggle(row)

    def list_of(self, row: str) -> dict | None:
        return next((x for x in self.win.plan.lists if x["id"] == row), None)

    def toggle(self, row: str) -> None:
        if row.startswith("file:"):
            self.win.read_file(self.folder / row[5:])
        elif x := self.list_of(row):
            self.win.keep_note()
            x["on"] = not x["on"]
            if self.win.save():
                self.win.fill()

    def look_more(self) -> None:
        self.btn_more.configure(state="normal" if self.list_of(self.one()) else "disabled")

    def fill_menu(self, m: tk.Menu) -> None:
        m.delete(0, "end")
        if x := self.list_of(self.one()):
            if x["kind"] == FILE and mark(self.folder / x["key"]):
                m.add_command(label=tr("Datei neu einlesen"), command=lambda: self.win.read_file(self.folder / x["key"]))
            m.add_command(label=tr("Umbenennen …"), command=lambda: self.win.rename_list(x))
            m.add_command(label=tr("Entfernen …"), command=lambda: self.win.remove_list(x))

    def popup(self, e):
        if (row := self.tree.identify_row(e.y)) and self.list_of(row):
            self.tree.selection_set(row)
            m = tables.new_menu(self.tree)
            self.fill_menu(m)
            m.tk_popup(e.x_root, e.y_root)
        return "break"

    def open_folder(self) -> None:
        try:
            self.folder.mkdir(exist_ok=True)
            if sys.platform == "win32":
                os.startfile(str(self.folder))
        except OSError as exc:
            self.win.var_info.set(f"Der Ordner ließ sich nicht öffnen: {exc}")


def clash(win):
    """Frage für bring."""
    return lambda name: messagebox.askyesnocancel("Testplan", f"Im Ordner „testplaene“ liegt schon „{name}“ mit anderem Inhalt. Ist das ein neuer Stand derselben Liste?\n\n"
                                                  "Ja: Stand und Notizen bleiben, die alte Datei liegt danach in „_alt“.\nNein: Es wird eine eigene Liste unter anderem Namen.", parent=win)

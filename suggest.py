"""
Vorschläge an das STNH-Team, zum Beispiel zur Balance. Kein Fehler, darum ohne Spielstand, Log und Schritte zum Nachstellen.

  Ein Vorschlag sammelt Punkte über mehrere Tage: Wie ist es jetzt? Was schlage ich vor? Warum?
  Daraus wird ein einziger Beitrag. Er geht in den Kanal der Fassung, zu der der Vorschlag gehört (Beta oder öffentlich).
  vorschlaege/<Kennung>.json, eigener Ordner, damit Fehlersuche und Bugreport nichts davon merken.
"""
from __future__ import annotations

import json
import re
import shutil
import threading
import time
import tkinter as tk
import webbrowser
from dataclasses import asdict, dataclass, field
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import bars
import cases as cs
import devtalk
import online
import outlets
import panes
import pasted
import places
import report as rp
import savediff
import scanner
import stepkeys
from lang import tr
from tips import tip

FORM = online.HOST + "/stnh-reports/new.html"      # Formular des Berichte-Repos
CHANNELS = {"beta": ("stnh_beta_suggestions", "https://discord.com/channels/265897918752489472/1094567094059814912"),
            "public": ("stnh_suggestions", "https://discord.com/channels/265897918752489472/322387354591428608")}
KINDS = {"beta": "Vorschlag (Beta)", "public": "Vorschlag (öffentlich)"}
PARTS = (("now", "Wie ist es jetzt?", "Now"), ("idea", "Was schlage ich vor?", "Suggestion"), ("why", "Warum?", "Why"))


@dataclass
class Point:
    now: str = ""
    idea: str = ""
    why: str = ""
    use: bool = True            # kommt in den Beitrag

    @property
    def empty(self) -> bool:
        return not (self.now.strip() or self.idea.strip() or self.why.strip())


@dataclass
class Suggestion:
    title: str = ""
    edition: str = "beta"       # bleibt, auch wenn man das Werkzeug danach umschaltet
    mod_version: str = ""
    game_version: str = ""
    status: str = "Entwurf"
    link: str = ""
    case: str = ""              # Kennung des Falls, aus dem er entstanden ist
    talk: list[dict] = field(default_factory=list)      # Antworten der Entwickler aus dem Berichte-Repo, siehe devtalk.clean
    points: list[Point] = field(default_factory=list)

    @property
    def empty(self) -> bool:
        return not self.title.strip() and all(p.empty for p in self.points)

    def used(self) -> list[Point]:
        return [p for p in self.points if p.use and not p.empty]

    def text(self, boxed: bool = False) -> str:
        """Der Beitrag auf Englisch, Titel als erste Zeile: So passt er in ein Forum und in einen normalen Kanal. boxed: Texte als Kasten."""
        head = [f"**{self.title.strip()}**"] if self.title.strip() else []
        info = [f"**{n}:** {v}" for n, v in (("Mod Version", self.mod_version), ("Mod Edition", rp.EDITIONS.get(self.edition, "")),
                                             ("Game Version", self.game_version)) if v]
        out, points = head + info, self.used()
        for n, p in enumerate(points, 1):
            out += ["", f"__**{n}.**__"] if len(points) > 1 else [""]
            for key, _, label in PARTS:
                if text := getattr(p, key).strip():
                    out += [f"**{label}**", rp.box(text)] if boxed else [f"**{label}:** {text}"]
        return cs.private("\n".join(out))

    def hints(self) -> list[str]:
        """Was noch fehlt. Leer = kann raus."""
        out = [] if self.title.strip() else ["Titel fehlt"]
        if not any(p.idea.strip() for p in self.used()):
            out.append("Noch kein Vorschlag im Beitrag")
        if left := rp.german_left(self.text()):
            out += ["Noch deutsch, der Kanal ist englisch. Texte aus dem Spiel in Anführungszeichen dürfen bleiben:"] + [f"    {x}" for x in left[:3]]
        return out


def read(f: Path) -> Suggestion | None:
    try:
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        known = Suggestion.__dataclass_fields__
        s = Suggestion(**{k: v for k, v in d.items() if k in known and k != "points"})
        s.points = [Point(**{k: v for k, v in p.items() if k in Point.__dataclass_fields__}) for p in d.get("points", [])]
        s.talk = devtalk.clean(s.talk)
        s.edition = s.edition if s.edition in CHANNELS else "beta"
        return s
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def write(f: Path, s: Suggestion) -> None:
    f.parent.mkdir(parents=True, exist_ok=True)
    new = f.with_suffix(".tmp")
    new.write_text(json.dumps(asdict(s), ensure_ascii=False, indent=1), encoding="utf-8")
    new.replace(f)


def answered(app, f: Path, x: dict) -> bool:
    """Antwort zu einem eigenen Vorschlag festhalten. Ist er gerade offen, kommt sie dort hinein, sonst überschriebe das nächste Speichern sie."""
    win = getattr(app, "_suggestion", None)
    if win and win.winfo_exists() and win.file == f:
        win.s.talk.append(x)
        win.save()
        win.show_talk()
        return True
    s = read(f)
    if not s:
        return False
    s.talk.append(x)
    try:
        write(f, s)
    except OSError:
        return False
    return True


def find(folder: Path, name: str) -> Path | None:
    """Vorschlag mit dieser Kennung, auch im Archiv."""
    return next((f for f in (Path(folder) / f"{name}.json", Path(folder) / "_archiv" / f"{name}.json") if f.is_file()), None) if name else None


def new_file(folder: Path) -> Path:
    f = Path(folder) / f"{cs.new_id(folder)}v.json"                      # v: nie dieselbe Kennung wie ein Fall
    while f.exists():
        f = f.with_name(f.stem + "v.json")
    return f


def listed(folder: Path) -> list[cs.Case]:
    """Alle Vorschläge für die Übersicht „Meldungen“."""
    files = list(Path(folder).glob("*.json")) + list((Path(folder) / "_archiv").glob("*.json"))
    return [cs.Case(f.stem, s.title or tr("Vorschlag"), s.status, s.link, file=f, since=s.mod_version, edition=s.edition, kind="suggestion")
            for f in sorted(files, reverse=True) if (s := read(f))]


def resource_names(st: savediff.State, index) -> dict[str, str]:
    """Englische Namen der Rohstoffe, wie dieses Reich sie sieht. Manche heißen je nach Regierung anders: sr_crew sind „Trained
    Officers“, bei den Undine (auth_psionic_consensus) gilt der Text sr_crew_psionic_consensus, also „Bio-Forms“."""
    texts = index.entries.get("english", {}) if index else {}
    own = st.sets.get("Ethiken und Staatsprinzipien", set()) | set(st.values.get("Regierung", {}).values())
    kinds = sorted({re.sub(r"^(?:auth|ethic|gov|civic|origin)_", "", x) for x in own})
    out = {}
    for res in st.budget:
        e = next((texts[k] for k in [f"{res}_{x}" for x in kinds] + [res] if k in texts), None)
        if e:
            text = re.sub(r"\$([^$|]+)[^$]*\$", lambda m: texts[m.group(1)].text if m.group(1) in texts else "", e.text)
            out[res] = rp.clean_game_text(text)
    return {k: v for k, v in out.items() if v}


def income_lines(st: savediff.State, names: dict[str, str] | None = None) -> list[tuple[str, str]]:
    """(Rohstoff, englische Zeile) aus dem letzten vollen Monat des Spielstands, größte Beträge zuerst."""
    def label(r: str) -> str:
        name = (names or {}).get(r, "")
        return r if not name else name if name.lower().replace(" ", "_") == r else f"{name} ({r})"
    year = st.date.split(".")[0]
    fmt = lambda x: f"{x:+.1f}".replace(".0", "")
    rows = sorted(((r, i, o, t) for r, (i, o, t) in st.budget.items() if i or o or t), key=lambda x: -max(x[1], x[2]))
    return [(r, f"{label(r)}: {fmt(i - o + t)} per month (income {fmt(i)[1:]}, expenses {fmt(o)[1:]}"
             + (f", trade {fmt(t)}" if t else "") + f"; year {year})") for r, i, o, t in rows]


class Window(tk.Toplevel, stepkeys.StepKeys):
    """Ein Vorschlag. Jede Änderung wird von selbst gespeichert."""

    def open_case(self):
        app = self.app
        c = next((c for c in app.known_cases if c.id == self.s.case), None)
        if c is None:
            app.var_info.set("Den Fall dazu gibt es nicht mehr.")
        elif c.id == app.case_id(create=False):
            app.main.select(app.page_rep)
        elif app.locked:
            app.var_info.set(app.why_busy())
        else:
            app.open_case_file(c.file)
        app.lift()

    LAST = "Letzter Schritt – danach unten den Link eintragen"

    def __init__(self, app, folder: Path, file: Path | None = None):
        super().__init__(app)
        self.app, self.folder = app, Path(folder)
        self.init_keys(app)
        self._parts: list[str] = []
        self._step = 0
        self.file = file
        self.s = (read(file) if file else None) or Suggestion(edition=app.edition, mod_version=rp.mod_hash(app.version),
                                                              game_version=rp.game_version(Path(app.cfg["game_root"])))
        self.s.points = self.s.points or [Point()]
        self.cur, self._job, self._fill = -1, None, False      # noch gehören die leeren Felder zu keinem Punkt, sonst überschrieben sie den ersten
        self.title("Vorschlag")
        places.remember(app, self, "suggestion", (int(1040 * app.scale), int(640 * app.scale)))
        self.minsize(int(760 * app.scale), int(480 * app.scale))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)

        where, url = CHANNELS[self.s.edition]
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text=KINDS[self.s.edition], style="Head.TLabel").pack(side="left")
        ttk.Label(top, text=f"geht nach {where}", style="Muted.TLabel").pack(side="left", padx=10)
        if outlets.discord():
            ttk.Button(top, text="↗ Kanal in Discord öffnen", command=lambda: app.report_page.show_post(url)).pack(side="right")
        else:                                                # ein Vorschlag geht dort über das Formular der Seite
            tip(ttk.Button(top, text="🌐 Kopieren und Formular öffnen", style="Accent.TButton", command=self.to_form), "Öffnet das Formular des Berichte-Repos im Browser. Dort „Suggestion“ wählen, einfügen und selbst abschicken.").pack(side="right")
        if self.s.case:
            tip(ttk.Button(top, text="↗ Fall dazu", command=self.open_case), "Aus diesem Fall ist der Vorschlag entstanden.").pack(side="right", padx=(0, 6))
        self.btn_talk = ttk.Button(top, command=lambda: pasted.Answers(app, [{"by": x["who"], "date": x["date"], "text": x["q"]} for x in self.s.talk], self.s.title, "Antworten der Entwickler"))      # erst zu sehen, wenn es welche gibt
        self.show_talk()
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(8, 0))
        self.vars = {k: tk.StringVar(self, getattr(self.s, k)) for k in ("title", "mod_version", "game_version", "link")}
        for key, text, width in (("title", "Kurzer Titel", 40), ("mod_version", "Mod-Version", 12), ("game_version", "Spielversion", 9)):
            ttk.Label(row, text=text + ":").pack(side="left", padx=(0, 4))
            ttk.Entry(row, textvariable=self.vars[key], width=width).pack(side="left", fill="x", expand=key == "title", padx=(0, 12))

        bottom = ttk.Frame(f)
        bottom.pack(side="bottom", fill="x", pady=(8, 0))
        self.btns = ttk.Frame(bottom)
        self.btns.pack(side="left")
        ttk.Button(bottom, text="Schließen", command=self.close).pack(side="right")
        ttk.Entry(bottom, textvariable=self.vars["link"], width=34).pack(side="right", padx=(4, 12))
        ttk.Label(bottom, text="Link zum Beitrag:" if outlets.discord() else "Link zum Bericht:").pack(side="right")

        self.lbl_next = ttk.Label(f, style="Head.TLabel", justify="left", wraplength=int(980 * app.scale))

        pan = ttk.PanedWindow(f, orient="horizontal")
        panes.Panes(pan, app.scale)
        pan.pack(fill="both", expand=True, pady=(10, 0))
        left, right = ttk.Frame(pan, padding=(0, 0, 8, 0)), ttk.Frame(pan, padding=(8, 0, 0, 0))
        pan.add(left, weight=1)
        pan.add(right, weight=1)
        nav = ttk.Frame(left)
        nav.pack(fill="x")
        tip(ttk.Button(nav, text="◀", width=3, command=lambda: self.go(self.cur - 1)), "Punkt davor.").pack(side="left")
        self.var_no = tk.StringVar(self)
        ttk.Label(nav, textvariable=self.var_no).pack(side="left", padx=6)
        tip(ttk.Button(nav, text="▶", width=3, command=lambda: self.go(self.cur + 1)), "Nächster Punkt.").pack(side="left")
        ttk.Button(nav, text="＋ Punkt", command=self.add).pack(side="left", padx=6)
        tip(ttk.Button(nav, text="✕", style="Stop.TButton", width=3, command=self.drop), "Diesen Punkt löschen.").pack(side="right")
        self.var_use = tk.BooleanVar(self, True)
        ttk.Checkbutton(nav, text="im Beitrag", variable=self.var_use, command=self.changed).pack(side="right", padx=8)
        self.txt: dict[str, tk.Text] = {}
        for key, label, _ in PARTS:
            line = ttk.Frame(left)
            line.pack(fill="x", pady=(8, 2))
            ttk.Label(line, text=label, style="Head.TLabel").pack(side="left")
            if key == "now":
                self.btn_save = ttk.Button(line, text="📊 Einnahmen aus Spielstand …", command=self.pick_save)
                self.btn_save.pack(side="right")
            t = self.txt[key] = app._textbox(left, height=4, mono=False)
            t.configure(width=30)
            t.master.pack(fill="both", expand=True)
            t.bind("<<Modified>>", self._typed)
        self.lbl_hint = ttk.Label(right, style="Muted.TLabel", justify="left", wraplength=int(440 * app.scale))
        line = ttk.Frame(right)
        line.pack(fill="x")
        ttk.Label(line, text="So sieht der Beitrag aus", style="Head.TLabel").pack(side="left")
        self.var_boxed = tk.BooleanVar(self, bool(app.cfg.get("suggest_boxed", True)))
        ttk.Checkbutton(line, text="Texte als Kasten", variable=self.var_boxed,
                        command=lambda: (app.set_option("suggest_boxed", self.var_boxed.get()), self.show())).pack(side="right")
        keys = ttk.Frame(right)
        keys.pack(side="bottom", fill="x", pady=(6, 0))
        ttk.Checkbutton(keys, text=f"⌨ Mit Taste {self.hotkey_name}", variable=self.var_hotkey, command=self._toggle_hotkey).pack(side="right")
        ttk.Button(keys, text="↺ von vorn", command=self.reset_steps).pack(side="right", padx=4)
        self.btn_step = ttk.Button(keys, command=self.next_step)       # zuletzt: In schmalen Fenstern gibt er Platz ab
        self.btn_step.pack(side="left", fill="x", expand=True)
        if not outlets.discord():
            keys.pack_forget()
        self.lbl_hint.pack(anchor="w", pady=(2, 4))
        self.prev = app._textbox(right, height=10)
        self.prev.configure(width=30)
        self.prev.master.pack(fill="both", expand=True)
        for v in self.vars.values():
            v.trace_add("write", lambda *_: self.changed())
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        self.bind("<Destroy>", self._forget)
        app.apply_theme()
        self.go(0)

    # ---------- Punkte ----------
    def go(self, i: int):
        self._take()
        self.cur = max(0, min(i, len(self.s.points) - 1))
        p = self.s.points[self.cur]
        self._fill = True
        for key, t in self.txt.items():
            self.app._set_text(t, getattr(p, key))
            t.edit_modified(False)
        self.var_use.set(p.use)
        self._fill = False
        self.show()

    def add(self):
        self._take()
        self.s.points.append(Point())
        self.go(len(self.s.points) - 1)

    def drop(self):
        self._take()
        if not self.s.points[self.cur].empty and not messagebox.askyesno(
                "Vorschlag", "Diesen Punkt löschen? Ohne Haken bei „im Beitrag“ bliebe er nur aus dem Beitrag heraus.", parent=self, default="no"):
            return
        self.s.points.pop(self.cur)
        self.s.points = self.s.points or [Point()]
        i, self.cur = self.cur, -1                          # die Felder gehören zu keinem Punkt mehr
        self.go(i)
        self.save()

    def _take(self):
        """Felder in den Vorschlag übernehmen."""
        for k, v in self.vars.items():
            setattr(self.s, k, v.get().strip() if k != "title" else v.get())
        if 0 <= self.cur < len(self.s.points) and not self._fill:
            p = self.s.points[self.cur]
            for key, t in self.txt.items():
                setattr(p, key, t.get("1.0", "end-1c").strip())
            p.use = bool(self.var_use.get())

    def _typed(self, e):
        if e.widget.edit_modified():
            e.widget.edit_modified(False)
            if not self._fill:
                self.changed()

    def changed(self):
        self._take()
        self.show()
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(800, self.save)

    # ---------- Anzeige ----------
    def show(self):
        self.var_no.set(f"Punkt {self.cur + 1} von {len(self.s.points)}")
        text, hints = self.s.text(bool(self.var_boxed.get())), self.s.hints()
        self.app._set_text(self.prev, text)
        self.lbl_hint.configure(text="\n".join(tr(h) for h in hints) if hints else "✓ Kann raus.",
                                foreground=self.app.pal["warn" if hints else "ok"])
        parts = rp.split_message(text)
        if parts != self._parts:                             # etwas geändert: Die Schritte beginnen neu
            self._parts, self._step = parts, 0
        self._step_label()
        for w in self.btns.winfo_children():
            w.destroy()
        for n, part in enumerate(parts, 1):
            ttk.Button(self.btns, text="📋 Beitrag kopieren" if len(parts) == 1 else f"📋 Nachricht {n}", style="Accent.TButton",
                       command=lambda p=part, last=n == len(parts): self.copy_post(p, last)).pack(side="left", padx=(0, 6))
        ttk.Button(self.btns, text="📋 Titel kopieren", command=lambda: self.app.copy_str(cs.private(self.s.title.strip()))).pack(side="left")

    # ---------- Titel und Beitrag nacheinander ----------
    def show_talk(self):
        self.btn_talk.configure(text=f"💬 Antworten ({len(self.s.talk)})")
        self.btn_talk.pack(side="right", padx=(0, 6)) if self.s.talk else self.btn_talk.pack_forget()

    def steps(self) -> list[tuple[str, str]]:
        return [("Titel", cs.private(self.s.title.strip()))] * bool(self.s.title.strip()) + [
            ("Beitrag" if len(self._parts) == 1 else f"Nachricht {n}", part) for n, part in enumerate(self._parts, 1)]

    def _step_label(self):
        steps = self.steps()
        self.btn_step.configure(text=f"▶ Schritt {self._step + 1}/{len(steps)} – kopieren: {steps[self._step][0]}" if self._step < len(steps) else
                                "✓ Alles kopiert – jetzt den Link zum Beitrag eintragen")

    def reset_steps(self):
        self._step = 0
        self._step_label()

    def next_step(self):
        self._take()
        self.show()                                          # sofort nehmen, was gerade getippt wurde
        steps = self.steps()
        if self._step >= len(steps):
            if self.var_hotkey.get():                        # fertig: die Taste wieder freigeben
                self.hotkey_off()
            self.reset_steps()
            return
        label, text = steps[self._step]
        self.app.copy_str(text)
        self.app.var_info.set(f"Kopiert: {label} – jetzt in Discord einfügen (Strg + V).")
        self._step += 1
        self._step_label()
        self._show_bubble(label, steps[self._step][0] if self._step < len(steps) else "")

    def to_form(self):
        """Ohne Discord: alles kopieren und das Formular im Browser zeigen. Abgeschickt wird erst dort, von Hand."""
        self._take()
        self.show()
        self.app.copy_str("\n\n".join(text for _, text in self.steps()))
        webbrowser.open(FORM)
        self.app.var_info.set("Kopiert. Im Browser „Suggestion“ wählen, den Text einfügen (Strg + V) und selbst abschicken.")

    def copy_post(self, text: str, last: bool):
        """Kopieren und sagen, wie es in Discord weitergeht. Der Thread ist ein Vorschlag, kein Muss."""
        self.app.copy_str(text)
        if not outlets.discord():
            self.app.var_info.set("Kopiert.")
            return
        self.lbl_next.configure(text="Kopiert. In Discord einfügen und senden, danach hier weiter mit der nächsten Nachricht." if not last else
                                "Kopiert. So geht es weiter: 1. In Discord einfügen und senden.  2. Rechtsklick auf den Beitrag → Thread erstellen. "
                                "Das muss nicht sein, aber so lässt sich der Vorschlag besser verfolgen.  3. Unten den Link eintragen.")
        self.lbl_next.pack(side="bottom", anchor="w", pady=(8, 0))

    # ---------- Zahlen aus dem Spielstand ----------
    def pick_save(self):
        newest = rp.newest_saves(self.app.save_root, 1)
        f = filedialog.askopenfilename(parent=self, initialdir=str(newest[0].parent if newest else self.app.save_root),
                                       filetypes=[("Spielstand", "*.sav")])
        if not f:
            return
        self.btn_save.configure(state="disabled")
        self.app.var_info.set("Lese Spielstände …")
        index, mod, game = self.app.index, Path(self.app.cfg["mod_root"]), Path(self.app.cfg["game_root"])

        def work():
            try:
                st = savediff.load(Path(f))
                names = resource_names(st, index or scanner.build_loc_index(mod, game if game.is_dir() else None))
                rows, err = income_lines(st, names), ""
            except Exception as exc:  # noqa: BLE001
                rows, err = [], str(exc)
            self.app.q.put(("callback", lambda: self.winfo_exists() and self._offer(rows, err)))
        threading.Thread(target=work, daemon=True).start()

    def _offer(self, rows: list[tuple[str, str]], err: str = ""):
        self.btn_save.configure(state="normal")
        if not rows:
            self.app.var_info.set(f"Spielstand nicht lesbar: {err}" if err else "Im Spielstand stehen keine Einnahmen.")
            return
        self.app.var_info.set("Bitte die Rohstoffe wählen, die in den Vorschlag sollen.")
        self.picker = IncomePicker(self, [line for _, line in rows])

    def insert(self, lines: list[str]):
        t = self.txt["now"]
        t.insert("end", ("\n" if t.get("1.0", "end-1c").strip() else "") + "\n".join(lines))

    # ---------- Speichern ----------
    def save(self):
        """Leeres wird nicht angelegt."""
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        self._take()
        s = self.s
        if s.link and not cs.DISCORD_LINK.fullmatch(s.link) and not cs.REPORT_LINK.fullmatch(s.link):
            self.app.var_info.set("Das ist kein Link zu einem Discord-Beitrag (https://discord.com/channels/…) – nicht gespeichert.")
            s.link = ""
        elif s.link and s.status in cs.UNSENT:
            s.status = "gemeldet"
        if s.empty and not self.file:
            return
        if not self.file:
            self.file = new_file(self.folder)
        write(self.file, s)
        self.app.cases_page.fill()

    def close(self):
        self.save()
        if self.file and self.app.mode == "anfaenger":
            self.app.var_info.set("Vorschlag gespeichert. Du findest ihn unter „Mehr Funktionen …“ im Reiter „Meldungen“.")
        self.destroy()

    def _forget(self, e):
        if e.widget is self:
            self.hotkey_off()
            mine = {str(t) for t in (*self.txt.values(), self.prev)}
            self.app.texts[:] = [t for t in self.app.texts if str(t) not in mine]


class IncomePicker(tk.Toplevel):
    """Rohstoffe zum Ankreuzen: Klick wählt aus oder ab, mehrere gehen auf einmal."""

    def __init__(self, win: Window, lines: list[str]):
        super().__init__(win)
        self.win, self.lines, p = win, lines, win.app.pal
        self.title("Einnahmen aus Spielstand")
        self.geometry(f"{int(640 * win.app.scale)}x{int(480 * win.app.scale)}+{win.winfo_rootx() + 40}+{win.winfo_rooty() + 60}")
        self.transient(win)
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="Anklicken wählt aus, noch ein Klick wählt ab. Mehrere gehen auf einmal.", style="Muted.TLabel").pack(anchor="w", pady=(0, 6))
        row = ttk.Frame(f)
        row.pack(side="bottom", fill="x", pady=(8, 0))
        self.btn = ttk.Button(row, text="Einfügen", style="Accent.TButton", command=self.take, state="disabled")
        self.btn.pack(side="left")
        ttk.Button(row, text="Abbrechen", style="Stop.TButton", command=self.destroy).pack(side="right")
        self.lst = tk.Listbox(f, selectmode="multiple", relief="flat", highlightthickness=0, activestyle="none", bg=p["field"], fg=p["fg"],
                              selectbackground=p["sel"], selectforeground=p["selfg"], font=("Segoe UI", 10))
        bars.upright(self.lst)
        self.lst.insert("end", *lines)
        self.lst.bind("<<ListboxSelect>>", lambda e: self.count())
        self.bind("<Escape>", lambda e: self.destroy())
        self.configure(bg=p["bg"])
        win.app._dark_titlebar(self)
        self.lst.focus_set()

    def count(self):
        n = len(self.lst.curselection())
        self.btn.configure(text=f"Einfügen ({n})" if n else "Einfügen", state="normal" if n else "disabled")

    def take(self):
        self.win.insert([self.lines[i] for i in self.lst.curselection()])
        self.destroy()


def move(files: list[Path], archive: bool) -> list[Path]:
    """Ins Archiv oder zurück. Ergebnis: neue Orte."""
    out = []
    for f in files:
        to = f.parent / "_archiv" if archive else f.parent.parent
        to.mkdir(parents=True, exist_ok=True)
        try:
            out.append(Path(shutil.move(str(f), str(to / f.name))))
        except OSError:
            pass
    return out

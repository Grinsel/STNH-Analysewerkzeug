"""
„Antwort einfügen“: Analyse einer KI im Browser (ChatGPT, Gemini und andere) von Hand in den Fall holen.

  tidy     Überschriften so schreiben, wie das Werkzeug sie kennt. Beim Kopieren aus dem Browser gehen die ### oft verloren
  Window   Text, von welcher KI er stammt, und ob noch jemand gegenprüfen soll
  Answers  die letzte Antwort jeder KI zu diesem Fall, zum Nachlesen

Der Text ist Inhalt. Er läuft durch dieselbe Prüfung ohne KI wie eine lokale Analyse (App.analyse_bug), und die prüfende KI erfährt, dass er von außen kommt.
"""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import messagebox, ttk

import cases as cs
import places
from lang import tr

HEADS = ("Belege fehlen", "Ursache", "Lösung", "Textänderungen", "Dateien", "Kurzfassung (English)", "Discord (English)")
KNOWN = {h.lower(): h for h in HEADS} | {"kurzfassung": HEADS[5], "discord": HEADS[6]}
HEAD = re.compile(r"^[ \t]{0,9}(?:\#{1,6}[ \t]{0,9})?\*{0,3}[ \t]{0,9}(" + "|".join(re.escape(h) for h in KNOWN) + r")[ \t]{0,9}:?[ \t]{0,9}\*{0,3}[ \t]{0,9}:?[ \t]{0,9}$", re.I | re.M)      # überall begrenzt: Ein Text aus lauter Leerzeichen hielte sonst alles auf
WHO = ("ChatGPT", "Gemini")
OWN = ("lokal", "claude", "früher")              # so heißen Antworten, die das Werkzeug selbst geholt hat
AIS = ("chatgpt", "chat gpt", "gpt", "openai", "gemini", "google", "claude", "copilot", "bing", "grok", "deepseek", "mistral", "le chat", "perplexity", "llama", "meta", "qwen", "kimi", "phi", "gemma", "andere ki", "lokal", "ollama", "ki", "ai")
LEAST, MOST = 20, 60000                          # Zeichen
NO_HEADS = "Die erwarteten Überschriften fehlen (### Ursache, ### Lösung). Der Text ist trotzdem gespeichert, nur manches lässt sich so nicht prüfen oder übernehmen."


def tidy(text: str) -> tuple[str, bool]:
    """(Text, sind die Überschriften da?)"""
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f\ufeff\u200b]", "", "\n".join(text.splitlines())).strip()
    if m := re.fullmatch(r"```\w*\n(.*?)\n?```", text, re.S):      # alles in einem Codeblock
        text = m.group(1).strip()
    text = HEAD.sub(lambda m: "### " + KNOWN[m.group(1).lower()], text)
    return text, re.search(r"^### (?:Ursache|Belege fehlen)$", text, re.M) is not None


def source(name: str) -> str:
    """Name der KI für den Fall. Ein eigener darf nicht aussehen wie eine Antwort, die das Werkzeug selbst geholt hat."""
    name = " ".join(name.split())[:40] or "andere KI"
    return f"{name} (eingefügt)" if name.lower() in OWN else name


def from_human(name: str, developers, reported: bool, heads: bool) -> bool:
    """Könnte das ein Entwickler geschrieben haben? Nur eine Vermutung, darum wird gefragt."""
    low = " ".join(name.lower().split())
    if not low:
        return reported and not heads
    if any(re.match(re.escape(a) + r"(?![a-zäöü])", low) for a in AIS):      # „GPT-5“ ja, „Kim“ nicht
        return False
    return low in {str(d).lower() for d in developers} or reported or not heads


def restored(answers: list[dict]) -> tuple[str, str]:
    """(Text für „KI-Analyse“, die Analyse darin) aus der letzten noch vorhandenen Antwort."""
    text = str(answers[-1].get("text") or "").strip() if answers else ""
    parts = [p for p in re.split(r"^═══.*═══[ \t]*$", text, flags=re.M) if re.search(r"^#+\s*Ursache", p, re.M)]
    return text, parts[-1].strip() if parts else text


class Window(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app, self.case = app, app.case_id()
        self.review = ("nein", *(x for x in app.REVIEWERS if x != "automatisch"))
        s = app.scale
        self.sure = False                                    # der Tester sagt: Das ist von einer KI
        self.title("KI-Antwort einfügen")
        places.remember(app, self, "paste", (int(760 * s), int(620 * s)))
        self.minsize(int(520 * s), int(360 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Hier die ganze Antwort aus dem Browser einfügen (Strg + V). Sie wird gespeichert wie eine Analyse und ohne KI geprüft. Steht im Fall schon eine Analyse, bleibt auch sie erhalten.")).pack(fill="x", pady=(0, 8))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(0, 8))
        ttk.Label(row, text="Stammt von:").pack(side="left", padx=(0, 6))
        self.var_who = tk.StringVar(self, app.cfg.get("paste_from") if app.cfg.get("paste_from") in (*WHO, "") else WHO[0])
        for name in (*WHO, ""):
            ttk.Radiobutton(row, text=name or "andere:", value=name, variable=self.var_who, command=self.look).pack(side="left", padx=(0, 8))
        self.var_name = tk.StringVar(self)
        self.ent = ttk.Entry(row, textvariable=self.var_name, width=18)
        self.ent.pack(side="left")
        self.var_name.trace_add("write", lambda *_: hasattr(self, "txt") and self.look())
        self.ent.bind("<FocusIn>", lambda e: (self.var_who.set(""), self.look()))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="Übernehmen", style="Accent.TButton", command=self.take)
        self.btn.pack(side="right")
        ttk.Button(low, text="Abbrechen", style="Stop.TButton", command=self.close).pack(side="right", padx=8)
        ttk.Label(low, text="Danach gegenprüfen:").pack(side="left", padx=(0, 6))
        self.cmb = ttk.Combobox(low, state="readonly", width=10, values=[tr(x) for x in self.review])
        self.cmb.current(0)
        self.cmb.pack(side="left")
        self.lbl = app._wrapped(ttk.Label(f, style="Muted.TLabel"))
        self.lbl.pack(side="bottom", fill="x", pady=(6, 0))
        self.human = ttk.Frame(f)                            # kommt und geht
        app._wrapped(ttk.Label(self.human, text="Ist das von einem Entwickler? Dann gehört es in den Verlauf mit Entwicklern, nicht in die Analyse.", foreground=app.pal["warn"])).pack(fill="x", pady=(0, 4))
        ttk.Button(self.human, text="💬 Ja, in den Verlauf mit Entwicklern", style="Accent.TButton", command=self.to_talk).pack(side="left")
        ttk.Button(self.human, text="Nein, das ist von einer KI", command=self.is_ai).pack(side="left", padx=8)
        self.txt = app._textbox(f, height=14, mono=False)
        self.txt.master.pack(fill="both", expand=True)
        self.txt.bind("<<Modified>>", lambda e: (self.txt.edit_modified(False), self.look()))
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        kept = app.cfg.get("paste_draft")
        if isinstance(kept, dict) and kept.get("case") == self.case:
            self.txt.insert("1.0", str(kept.get("text") or ""))
        self.bind("<Escape>", lambda e: self.close())
        self.protocol("WM_DELETE_WINDOW", self.close)
        app.apply_theme()
        self.look()
        self.txt.focus_set()

    @property
    def text(self) -> str:
        return self.txt.get("1.0", "end-1c").strip()

    @property
    def asks(self) -> bool:
        """Steht die Frage nach dem Entwickler gerade da?"""
        app = self.app
        r = app.report_page
        return bool(self.text) and not self.sure and from_human(self.var_who.get() or self.var_name.get(), app.cfg.get("zustaendig", {}).values(), bool(r.link) or r.status not in cs.UNSENT, tidy(self.text)[1])

    def is_ai(self):
        self.sure = True
        self.look()

    def to_talk(self):
        """Text und Namen in den Verlauf des Falls, nichts muss neu eingefügt werden."""
        if self.app.talk_from(self.case, self.var_who.get() or self.var_name.get(), self.text):
            self.done()

    def look(self):
        n = len(self.text)
        if self.asks and not self.human.winfo_manager():
            self.human.pack(side="bottom", fill="x", pady=(8, 0), after=self.lbl)
        elif not self.asks:
            self.human.pack_forget()
        self.btn.configure(state="normal" if LEAST <= n <= MOST and not self.app.working and not self.asks else "disabled")
        self.lbl.configure(text="Gerade läuft noch etwas. Übernehmen geht danach." if self.app.working else f"Zu lang: höchstens {MOST} Zeichen, hier sind es {n}." if n > MOST else
                           "" if not n else "Bitte zuerst die Frage unten beantworten." if self.asks else NO_HEADS if not tidy(self.text)[1] else "Die Überschriften sind da.")

    def take(self):
        app = self.app
        if app.case_id(create=False) != self.case:
            self.lbl.configure(text="Inzwischen ist ein anderer Fall offen. Bitte zuerst den Fall öffnen, zu dem die Antwort gehört.")
            return
        self.look()
        if str(self.btn.cget("state")) == "disabled":
            return
        app.set_option("paste_from", self.var_who.get())
        if app.analyse_bug("paste", review=("", *self.review[1:])[self.cmb.current()], pasted=(source(self.var_who.get() or self.var_name.get()), self.text)):
            self.done()

    def done(self):
        self.app.set_option("paste_draft", {})
        self.destroy()

    def keep(self):
        """Das Werkzeug geht zu: Eingefügtes steht beim nächsten Mal wieder da."""
        self.app.cfg["paste_draft"] = {"case": self.case, "text": self.text} if self.text else {}

    def close(self):
        if self.text and not messagebox.askyesno("KI-Antwort einfügen", "Den eingefügten Text verwerfen?", parent=self, default="no"):
            return
        self.done()


class Answers(tk.Toplevel):
    """Nur zum Lesen."""

    def __init__(self, app, answers: list[dict], title: str, head: str = "Antworten der KIs"):
        super().__init__(app)
        s = app.scale
        self.answers = answers
        self.title(f"{tr(head)}: {title[:60]}")
        places.remember(app, self, "answers", (int(760 * s), int(620 * s)))
        self.minsize(int(420 * s), int(300 * s))
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.cmb = ttk.Combobox(f, state="readonly", values=[self.name(x) for x in answers])
        self.cmb.pack(fill="x", pady=(0, 8))
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.show())
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Button(low, text="Schließen", command=self.destroy).pack(side="right")
        self.txt = app._textbox(f, height=16, mono=False)
        self.txt.master.pack(fill="both", expand=True)
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.bind("<Escape>", lambda e: self.destroy())
        app.apply_theme()
        self.cmb.current(len(answers) - 1)
        self.show()

    @staticmethod
    def name(x: dict) -> str:
        return " · ".join(str(v) for v in (tr(str(x.get("by") or "?")), x.get("model"), x.get("date")) if v)

    def show(self):
        t = self.txt
        t.configure(state="normal")
        t.delete("1.0", "end")
        t.insert("1.0", str(self.answers[self.cmb.current()].get("text") or ""))
        t.configure(state="disabled")

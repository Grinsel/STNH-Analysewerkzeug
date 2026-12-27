"""Fenster „Problem mit A.R.G.U.S. melden“. Der Inhalt entsteht in trouble.py. Hinaus geht nur, was in der Vorschau steht, und nur auf Klick."""
from __future__ import annotations

import sys
import threading
import time
import tkinter as tk
import webbrowser
import zipfile
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import checkup
import cloud
import crash
import pasted
import places
import trouble
import winhelp
from lang import tr

DRAFT = "trouble_draft"
FIELDS = (("want", "Was wolltest du tun?"), ("got", "Was ist passiert?"), ("hoped", "Was hättest du erwartet?"))
EXTRAS = (("case", "Den offenen Fall mitgeben"), ("ask", "Die letzte Anfrage an eine KI mit der Antwort"))


class Window(tk.Toplevel):
    def __init__(self, app, version: str, kind: str = ""):
        super().__init__(app)
        self.app, self.version, s = app, version, app.scale
        self.checks, self.by_hand, self.pictures, self._job = "", False, [], None
        self.title("Problem mit A.R.G.U.S. melden")
        places.remember(app, self, "trouble", (int(900 * s), int(720 * s)))
        self.minsize(int(640 * s), int(520 * s))
        kept = app.cfg.get(DRAFT)
        kept = kept if isinstance(kept, dict) else {}
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Für Fehler im Werkzeug, nicht in der Mod. Nichts wird von selbst verschickt. Unten steht alles, was hinausgeht, du kannst es ändern.")).pack(fill="x", pady=(0, 6))
        row = ttk.Frame(f)
        row.pack(fill="x")
        ttk.Label(row, text="Was für ein Problem?").pack(side="left")
        self.cmb = ttk.Combobox(row, state="readonly", width=22, values=[tr(x) for x in trouble.KINDS.values()])
        self.cmb.current(list(trouble.KINDS).index(kind or (kept.get("kind") if kept.get("kind") in trouble.KINDS else "error")))
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.changed())
        self.cmb.pack(side="left", padx=8)
        self.boxes: dict[str, tk.Text] = {}
        for key, label in FIELDS:
            ttk.Label(f, text=label).pack(anchor="w", pady=(6, 1))
            t = self.boxes[key] = app._textbox(f, height=2, mono=False)
            t.master.pack(fill="x")
            t.insert("1.0", str(kept.get(key) or ""))
            t.bind("<KeyRelease>", lambda e: self.changed(), add="+")
            t.bind("<<Paste>>", lambda e: self.after_idle(self.changed), add="+")
            t.bind("<Destroy>", lambda e, t=t: t in app.texts and app.texts.remove(t))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(8, 0))
        self.extra: dict[str, tk.BooleanVar] = {}
        for key, label in EXTRAS:
            self.extra[key] = tk.BooleanVar(self, False)     # immer erst aus
            ttk.Checkbutton(row, text=label, variable=self.extra[key], command=self.changed, state="normal" if self._has(key) else "disabled").pack(side="left", padx=(0, 12))
        self.btn_pic = ttk.Button(row, text="🖼 Bild dazu …", style="Small.TButton", command=self.add_picture)
        self.btn_pic.pack(side="left")
        app._wrapped(ttk.Label(f, style="Muted.TLabel", text="Bei einem falschen Ergebnis der KI bitte die Anfrage mitgeben: Ohne sie lässt sich der Fehler kaum nachvollziehen. Sie enthält deinen Fall und Ausschnitte der Mod.")).pack(fill="x", pady=(2, 6))
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(low, text="📋 Kopieren", style="Accent.TButton", command=self.copy).pack(side="right")
        ttk.Button(low, text="💾 Speichern …", command=self.save).pack(side="right", padx=6)
        ttk.Button(low, text="↗ Auf GitHub melden …", command=self.github).pack(side="right")
        self.btn_old = ttk.Button(low, text="🗑 Alte Einträge löschen", command=self.clear, state="normal" if crash.old_logs(app.app_dir) else "disabled")
        self.btn_old.pack(side="left")
        self.lbl = app._wrapped(ttk.Label(f, style="Muted.TLabel"))
        self.lbl.pack(side="bottom", fill="x", pady=(6, 0))
        head = ttk.Frame(f)
        head.pack(fill="x")
        ttk.Label(head, text="Das geht hinaus", style="Head.TLabel").pack(side="left")
        self.btn_new = ttk.Button(head, text="↺ Neu zusammenstellen", style="Small.TButton", command=lambda: self.fill(True))      # nur nach eigenen Änderungen
        self.txt = app._textbox(f, height=10)
        self.txt.master.pack(fill="both", expand=True)
        self.txt.bind("<KeyRelease>", lambda e: self._edited(), add="+")
        self.txt.bind("<<Paste>>", lambda e: self.after_idle(self._edited), add="+")
        self.txt.bind("<Destroy>", lambda e: self.txt in app.texts and app.texts.remove(self.txt))
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        self.fill()
        self._check()
        self.boxes["want"].focus_set()

    # ---------- Inhalt ----------
    def _has(self, key: str) -> bool:
        return self.app.has_content() if key == "case" else bool(self.app._last_ask)

    def _check(self):
        """Einrichtung prüfen, im Hintergrund. Sie fragt keine bezahlte KI."""
        app = self.app
        words = app.spell.words
        s = checkup.Setup(dict(app.cfg), app.cmb_model.get().strip(), app.app_dir, app.CASES, app.version_now(), app.engine_ready("claude"), [(p.name, cloud.ready(p.id)) for p in cloud.PROVIDERS.values()], app.spell.on, sorted(words.books) if words else [])

        def work():
            text = "\n".join(r.text() for r in checkup.rows(s))
            app.q.put(("callback", lambda: self.winfo_exists() and (setattr(self, "checks", text), self.fill())))
        threading.Thread(target=work, daemon=True).start()

    def typed(self) -> dict[str, str]:
        return {k: t.get("1.0", "end-1c").strip() for k, t in self.boxes.items()}

    def parts(self) -> dict[str, str]:
        app, now, kind = self.app, self.typed(), list(trouble.KINDS)[max(0, self.cmb.current())]
        system = app.report_page.system_here()
        newest = crash.last_entries(app.app_dir / "debug" / "fehler.log", 1, trouble.MOST)
        edition = f"Mod {app.version_now() or '?'} ({app.edition})"
        out = {"Version": f"{self.version}\n{system or 'unbekannt'} · Python {sys.version.split()[0]} · Tk {app.tk.call('info', 'patchlevel')}\n{edition}", "Kind of problem": f"{kind} ({trouble.KINDS[kind]})",
               "What I wanted to do": now["want"], "What happened": now["got"], "What I expected": now["hoped"], "Fingerprint": trouble.mark_of(newest) if kind in ("error", "crash") else "",
               "Error report": crash.build(app.app_dir, self.version, system, str(app.tk.call("info", "patchlevel"))), "Setup check": self.checks or "(läuft noch)", "Settings": trouble.settings(app.cfg | {"mode": app.mode}),
               "AI": "\n".join(f"{name}: {n}" for name, n in app._ai_used.items()) or "in diesem Lauf keine benutzt", "Last steps": trouble.steps(app.activity.since(0)[0])}
        if self.extra["case"].get():
            out["Open case"] = self._case()
        if self.extra["ask"].get() and (a := app._last_ask):
            out["Last AI request"] = f"{a['by']} {a['model']}, {a['role']}\n\n===== Anfrage =====\n{a['prompt'][:20000]}\n\n===== Antwort =====\n{a['answer'][:12000]}"
        return out

    def _case(self) -> str:
        """Ohne den Verlauf mit Entwicklern, ohne Anhänge und ohne Link."""
        d = self.app.case_data()
        rep = d.get("bugreport", {})
        rows = [("Titel", rep.get("vars", {}).get("title")), ("Beschreibung", d.get("desc")), ("Auftrag", d.get("task")), ("Suchbegriffe", d.get("terms")), ("Status", d.get("status")), ("Analyse", d.get("analysis")),
                *((k, v) for k, v in rep.get("txt", {}).items())]
        return "\n\n".join(f"{name}:\n{str(v).strip()[:8000]}" for name, v in rows if str(v or "").strip())

    def _own(self) -> dict:
        """Was in diesem Fall nie hinausgeht: eingestellte Adressen, hinterlegte Schlüssel, Namen aus dem Verlauf mit Entwicklern."""
        app = self.app
        devs = {str(x.get("who") or "").strip() for x in app._dialog} | {str(x) for x in (app.cfg.get("zustaendig") or {}).values() if " " in str(x) or any(c.isdigit() or c == "-" for c in str(x))}
        return {"names": [*trouble.me(), *(n for n in devs if len(n) > 2)], "addresses": [str(app.cfg.get(k) or "") for k in ("ollama_url", "vision_url")], "secrets": [cloud.key(p) or "" for p in cloud.PROVIDERS.values()]}

    def changed(self):
        self.keep()
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(400, self.fill)

    def fill(self, anyway: bool = False):
        """Vorschau neu, außer der Tester hat selbst darin geschrieben."""
        self._job = None
        if self.by_hand and not anyway:
            self.btn_new.pack(side="right")
            return
        self.by_hand = False
        self.btn_new.pack_forget()
        top = self.txt.yview()[0]
        self.app._set_text(self.txt, trouble.scrub(trouble.build(self.parts()), **self._own()))
        self.txt.yview_moveto(top)
        self.tell()

    def _edited(self):
        self.by_hand = True
        self.btn_new.pack(side="right")

    def tell(self, text: str = ""):
        n = len(self.text)
        self.lbl.configure(text=text or (f"{n} Zeichen" + (f", {len(self.pictures)} Bild(er). Mit Bildern bitte „Speichern“, das ergibt ein Zip." if self.pictures else "")))

    @property
    def text(self) -> str:
        return self.txt.get("1.0", "end-1c")

    # ---------- Hinaus ----------
    def ready(self) -> bool:
        """Zum Schluss noch einmal nachsehen, auch in dem, was von Hand dazukam."""
        found = trouble.leaks(self.text, **self._own())
        return not found or messagebox.askyesno("Bitte noch einmal ansehen", "Im Text steht noch:\n\n" + "\n".join(f"• {tr(x)}" for x in found) + "\n\nTrotzdem weiter?", parent=self, icon="warning", default="no")

    def copy(self) -> bool:
        if not self.ready():
            return False
        self.app.copy_str(self.text)
        self.tell("Kopiert. Du kannst den Text jetzt weitergeben, zum Beispiel an Spock.")
        return True

    def add_picture(self):
        """Aus der Zwischenablage, sonst aus einer Datei."""
        folder = self.app.app_dir / "debug" / "bilder"
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / f"problem_{time.strftime('%Y%m%d_%H%M%S')}.png"
        if not winhelp.clipboard_image(f):
            chosen = filedialog.askopenfilename(parent=self, title="Bild wählen", filetypes=[("Bilder", "*.png *.jpg *.jpeg *.webp *.bmp")])
            if not chosen:
                return
            f = Path(chosen)
        self.pictures.append(f)
        self.tell(f"Bild {len(self.pictures)} ist dabei. Bitte selbst nachsehen, ob darauf Namen zu lesen sind. Mit Bildern bitte „Speichern“, das ergibt ein Zip.")

    def save(self):
        if not self.ready():
            return
        ending = ".zip" if self.pictures else ".md"
        f = filedialog.asksaveasfilename(parent=self, defaultextension=ending, filetypes=[("Zip" if self.pictures else "Text", f"*{ending}")], initialfile=f"argus_problem_{time.strftime('%Y-%m-%d_%H%M')}{ending}")
        if not f:
            return
        try:
            if self.pictures:
                with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
                    z.writestr("bericht.md", self.text)
                    for n, p in enumerate(self.pictures, 1):
                        z.write(p, f"bild_{n}{p.suffix.lower()}")      # der alte Name kann etwas verraten
            else:
                Path(f).write_text(self.text, encoding="utf-8")
        except OSError as exc:
            self.tell(f"Nicht gespeichert: {exc}")
            return
        self.tell("Gespeichert.")

    def github(self):
        """Nur das Formular öffnen. Den Text fügt der Tester selbst ein und schickt ihn selbst ab."""
        if not messagebox.askyesno("Auf GitHub melden", "Der Bericht ist dort öffentlich, jeder kann ihn lesen. Du brauchst ein Konto bei GitHub.\n\nDer Text wird kopiert, dann öffnet sich das Formular im Browser. "
                                   "Dort alles markieren (Strg + A), einfügen (Strg + V) und selbst abschicken.\n\nWeiter?", parent=self, default="no"):
            return
        if self.copy():
            webbrowser.open(trouble.ISSUE)

    def clear(self):
        if self.app._clear_crash_logs(self):
            self.btn_old.configure(state="disabled")
            self.fill()

    # ---------- Nichts geht verloren ----------
    def keep(self):
        now = self.typed()
        self.app.cfg[DRAFT] = now | {"kind": list(trouble.KINDS)[max(0, self.cmb.current())]} if any(now.values()) else {}

    def close(self):
        self.keep()
        self.app.set_option(DRAFT, self.app.cfg[DRAFT])
        self.destroy()


def show(app, version: str, kind: str = "") -> Window:
    win = next((w for w in app.winfo_children() if isinstance(w, Window)), None)
    if win:
        win.lift()
        win.focus_set()
        return win
    return Window(app, version, kind)


def used_name(name: str) -> str:
    """Bei eingefügten Antworten nur bekannte Namen: Dort kann jemand etwas anderes hineingeschrieben haben."""
    known = pasted.from_human(name, (), True, False) is False and name.strip()
    return f"{name.strip()[:30] if known else 'andere KI'}, eingefügt"

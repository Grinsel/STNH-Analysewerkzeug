"""
Anfänger-Modus: ein Fenster, vier Schritte, ohne KI.

  1 Was ist passiert?   2 Gefunden   3 Bericht prüfen   4 Nach Discord
  Danach „✓ Bericht abschließen“ und die Liste der eigenen Meldungen (myreports.py)

Der Ablauf benutzt dieselben Felder wie die Reiter Fehlersuche und Bugreport. Beim Wechsel der Stufe bleibt der Fall erhalten.
"""
from __future__ import annotations

import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, ttk

import bugsearch
import cases as cs
import devtalk
import flow
import followup
import locate
import modpanel
import myreports
import nature
import newversion
import outlets
import postlink
import refuse
import report as rp
import settings
import tellrepo
import whichmod
import whose
from lang import tr
from tips import tip

EXAMPLE = "https://discord.com/channels/265897918752489472/1234567890123456789"      # so eine Nummer hat dort kein Beitrag
UNSENT = "Dieser Bericht ist noch nicht gemeldet. Trag den Link zu deinem Beitrag ein, oder melde ohne Discord nur ins Berichte-Repo."
STEPS = ("Was ist passiert?", "Das wurde gefunden", "Bericht prüfen", "Nach Discord")
SHOP = f"https://steamcommunity.com/sharedfiles/filedetails/?id={whichmod.SHOP}"


class BeginnerPage(ttk.Frame):
    def __init__(self, app):
        super().__init__(app, padding=(24, 14))
        self.app, self.step, self._clock = app, 0, None
        self._offered = ""                              # Fall, zu dem die Vorschau fürs Berichte-Repo schon einmal aufging
        self._events: list[tuple[str, str]] = []
        self._searched = ""                             # Eingaben der letzten Suche
        self._shown = ("", "")                          # was der offene Fall schon enthält (Beschreibung, Text aus dem Spiel)
        r, s = app.report_page, app.scale

        head = ttk.Frame(self)
        head.pack(fill="x")
        ttk.Label(head, text="Fehler melden", style="Title.TLabel").pack(side="left")
        ttk.Button(head, text="Mehr Funktionen …", command=lambda: app.set_mode("fortgeschritten")).pack(side="right")
        self.btn_list = ttk.Button(head, text="📋 Meine Meldungen", command=self.show_list)
        self.btn_list.pack(side="right", padx=(0, 6))
        self.btn_newer = ttk.Button(head, style="SmallNew.TButton", command=lambda: newversion.show(app))      # nur mit einer neuen Version
        self.var_steps = tk.StringVar()
        self.lbl_steps = ttk.Label(self, textvariable=self.var_steps, style="Head.TLabel")
        self.lbl_steps.pack(anchor="w", pady=(8, 10))

        nav = self.nav = ttk.Frame(self)
        nav.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn_back = ttk.Button(nav, text="◀ Zurück", command=lambda: self.go(self.step - 1))
        self.btn_back.pack(side="left")
        self.btn_next = ttk.Button(nav, text="Weiter ▶", style="Accent.TButton", command=self.next)
        self.btn_next.pack(side="right")
        ttk.Button(nav, text="＋ Neuer Bericht", command=self.new).pack(side="right", padx=8)
        ttk.Button(nav, text="💡 Neuer Vorschlag", command=app.new_suggestion).pack(side="right")
        self.btn_discard = ttk.Button(nav, text="🗑 Verwerfen", style="Stop.TButton", command=self.discard)
        self.btn_discard.pack(side="left", padx=(8, 0))
        app._wrapped(ttk.Label(nav, textvariable=app.var_info, style="Muted.TLabel")).pack(side="left", fill="x", expand=True, padx=14)      # bricht um, statt am Rand abgeschnitten zu sein
        self.needs: dict[str, tuple] = {}                    # Name -> (Überschrift, Feld): Dort steht, warum es nicht weitergeht
        self._needed = self._said = ""

        self.scroll = flow.Scroll(self, s)                   # im kleinen Fenster ist der erste Schritt höher als der Platz
        self.scroll.pack(fill="both", expand=True)
        body = self.body = self.scroll.body
        self.pages = [ttk.Frame(body) for _ in STEPS]
        self.list_page = myreports.Page(body, app, self.new, self.enter)
        wrap = int(1000 * s)

        # --- 0 Einrichtung, nur wenn etwas fehlt
        self.box_setup = ttk.Frame(body)
        self.row_edition = ttk.Frame(self.box_setup)         # nur beim ersten Start, wenn beide Fassungen da sind
        ttk.Label(self.row_edition, text="Welche Fassung der Mod spielst du?", style="Head.TLabel").pack(side="left", padx=(0, 10))
        for ed, text in settings.EDITIONS.items():
            ttk.Button(self.row_edition, text=text, command=lambda e=ed: self._edition(e)).pack(side="left", padx=4)
        self.needs["edition"] = self.row_edition.winfo_children()[0], self.row_edition.winfo_children()[1]
        self.lbl_missing = ttk.Label(self.box_setup, style="Head.TLabel", text="Es fehlt noch etwas")
        self.lbl_anyway = ttk.Label(self.box_setup, style="Muted.TLabel", wraplength=wrap, justify="left", text="Ist die Mod nicht auf diesem Rechner? Dann schreib einfach weiter, melden geht auch so.")
        self._setup_rows = []
        row = ttk.Frame(self.box_setup)                      # nach einem Ordner fragt es hier nie
        ttk.Label(row, wraplength=wrap, justify="left", text="STNH ist auf diesem PC nicht zu finden. Abonniere die Mod im Steam-Workshop und warte, bis Steam sie geladen hat.").pack(anchor="w")
        ways = ttk.Frame(row)
        ways.pack(anchor="w", pady=(4, 0))
        tip(ttk.Button(ways, text="↗ Im Steam-Workshop ansehen", command=lambda: webbrowser.open(SHOP)), "Öffnet die Seite der Mod im Browser.").pack(side="left")
        tip(ttk.Button(ways, text="↻ Noch einmal suchen", command=lambda: modpanel.at_start(app)), "Sieht noch einmal nach, ob STNH jetzt da ist.").pack(side="left", padx=8)
        self._setup_rows.append((app.var_mod, row))
        row = ttk.Frame(self.box_setup)
        ttk.Label(row, wraplength=wrap, justify="left", text="Stellaris ist auf diesem PC nicht zu finden. Melden geht trotzdem.").pack(anchor="w")
        self._setup_rows.append((app.var_game, row))
        self.unclear: list[str] = []                         # Ordner der Mod, von denen nicht feststeht, was sie sind, und sonst keiner (modpanel.settle)
        self.row_which = ttk.Frame(self.box_setup)
        ttk.Label(self.row_which, text="Woher hast du deine Fassung von STNH?", style="Head.TLabel").pack(anchor="w", pady=(0, 6))
        for text, kind, hint in (("Aus dem Steam-Workshop", whichmod.PUBLIC, "Die Fassung, die jeder im Workshop abonnieren kann."), ("Beta vom Team", whichmod.BETA, "Die Testfassung, zu der dich das Team eingeladen hat.")):
            tip(ttk.Button(self.row_which, text=text, style="Accent.TButton", command=lambda k=kind: self._which(k)), hint).pack(side="left", padx=(0, 8), ipadx=int(20 * s), ipady=int(8 * s))

        # --- 1 Was ist passiert?
        p = self.pages[0]
        ttk.Label(p, style="Muted.TLabel", wraplength=wrap, justify="left",
                  text="Bitte auf Englisch schreiben, das Forum ist englisch. Texte aus dem Spiel in Anführungszeichen dürfen in deiner "
                       "Sprache bleiben.").pack(anchor="w", pady=(0, 8))
        self.needs["title"] = self._field(p, "Kurzer Titel", r.vars["title"], "z. B. Event window shows no empire name")
        head = ttk.Label(p, text="Was ist passiert, und was hättest du erwartet?", style="Head.TLabel")
        head.pack(anchor="w", pady=(8, 2))
        self.txt = app._textbox(p, height=5, mono=False)     # wächst mit dem Fenster
        self.txt.master.pack(fill="both", expand=True)
        self.needs["text"] = head, self.txt
        self.txt.bind("<KeyRelease>", lambda e: self._needed == "text" and self._fine(), add="+")
        r.vars["title"].trace_add("write", lambda *_: self._needed == "title" and self._fine())
        row = ttk.Frame(p)
        row.pack(fill="x", pady=(8, 0))
        ttk.Label(row, text="Gespielt im", style="Head.TLabel").pack(side="left", padx=(0, 8))
        r.mode_box(row).pack(side="left")
        ttk.Label(row, text="Art des Fehlers", style="Head.TLabel").pack(side="left", padx=(24, 8))
        r.kind_box(row).pack(side="left")
        self.lbl_mode = ttk.Label(p, style="Muted.TLabel", text="„Gespielt im“ ließ sich nicht erraten, bitte auswählen.")      # nur, solange nichts gewählt ist
        self.row_mode = row
        r.vars["game_mode"].trace_add("write", lambda *_: self._show_console())
        self.var_game_text = tk.StringVar()
        self._field(p, "Event-ID oder Text aus dem Spiel", self.var_game_text, "z. B. STH_borg.1007 oder die Überschrift des Fensters")
        self.lbl_console = ttk.Label(p, style="Muted.TLabel", wraplength=wrap, justify="left")
        self.lbl_console.pack(anchor="w")
        self._field(p, "Letzte Aktion (was hast du kurz vorher getan?)", r.vars["recent_action"], "z. B. Conquered the last Borg planet")
        row = ttk.Frame(p)
        row.pack(fill="x", pady=(10, 0))
        ttk.Button(row, text="📋 Bild aus Zwischenablage", command=app.image_from_clipboard).pack(side="left")
        ttk.Button(row, text="🖼 Datei …", command=self._pick_image).pack(side="left", padx=6)
        self.var_shot = tk.StringVar()
        ttk.Label(row, textvariable=self.var_shot, style="Muted.TLabel").pack(side="left", padx=6)
        self.btn_drop = tip(ttk.Button(row, text="✕", width=3, command=self._drop_image), "Letztes Bild entfernen.")
        ttk.Label(p, style="Muted.TLabel", text="Screenshot: im Spiel Win + Shift + S, Bereich wählen, dann hier den linken Knopf.").pack(
            anchor="w", pady=(2, 0))

        # --- 2 Gefunden
        p = self.pages[1]
        self.lbl_found = ttk.Label(p, justify="left", wraplength=wrap)
        self.lbl_found.pack(anchor="w")
        self.box_events = ttk.Frame(p)
        ttk.Label(self.box_events, text="Passt eines dieser Events? Dann anklicken.", style="Head.TLabel").pack(anchor="w", pady=(12, 2))
        self.lst = tk.Listbox(self.box_events, height=6, relief="flat", highlightthickness=0, exportselection=False)
        self.lst.pack(fill="x")
        self.lst.bind("<<ListboxSelect>>", lambda e: self._choose())
        app.texts_extra.append(self.lst)
        self.row_own = ttk.Frame(p)                          # nur ohne die Mod auf diesem Rechner: Fassung und Versionen von Hand
        ttk.Label(self.row_own, text="Welche Fassung der Mod spielst du?", style="Head.TLabel").grid(row=0, column=0, sticky="w", pady=3)
        self.cmb_own = ttk.Combobox(self.row_own, state="readonly", width=40)
        self.cmb_own.bind("<<ComboboxSelected>>", lambda e: self._own_edition())
        self.needs["own"] = self.row_own.winfo_children()[0], self.cmb_own
        for n, (key, text, hint) in enumerate((("mod_version", "Mod-Version:", "Sie steht im Hauptmenü des Spiels."), ("game_version", "Spielversion:", "z. B. v4.6.2, sie steht im Startprogramm und im Hauptmenü.")), 1):
            name = ttk.Label(self.row_own, text=text, style="Head.TLabel")
            name.grid(row=n, column=0, sticky="w", pady=3)
            ent = ttk.Entry(self.row_own, textvariable=r.vars[key], width=20)
            ent.grid(row=n, column=1, sticky="w", padx=10)
            ttk.Label(self.row_own, text=hint, style="Muted.TLabel").grid(row=n, column=2, sticky="w")
            self.needs[key] = name, ent
        self.cmb_own.grid(row=0, column=1, columnspan=2, sticky="w", padx=10)
        r.vars["mod_version"].trace_add("write", lambda *_: self._needed == "mod_version" and self._fine())
        ttk.Button(p, text="Anderen Spielstand wählen …", command=self._pick_save).pack(anchor="w", pady=(14, 0))

        # --- 3 Bericht prüfen
        p = self.pages[2]
        row = ttk.Frame(p)
        row.pack(fill="x")
        for key, text, w in (("empire", "Reich", 24), ("year", "Jahr", 8)):
            ttk.Label(row, text=text + ":").pack(side="left", padx=(0, 4))
            e = ttk.Entry(row, textvariable=r.vars[key], width=w)
            e.pack(side="left", padx=(0, 14))
            if key == "empire":
                r.realms.attach(e, r.vars[key])
        ttk.Label(row, text="Karte:").pack(side="left", padx=(0, 4))
        ttk.Combobox(row, textvariable=r.vars["map"], values=r.MAPS, width=24).pack(side="left")
        self.row_version = ttk.Frame(p)                      # nur, wenn das Werkzeug sie nicht lesen konnte
        ttk.Label(self.row_version, text="Mod-Version:").pack(side="left", padx=(0, 4))
        self.cmb_version = ttk.Combobox(self.row_version, textvariable=r.vars["mod_version"], width=14)
        self.cmb_version.pack(side="left")
        ttk.Label(self.row_version, text="Bitte eintragen, sie ließ sich nicht lesen. Sie steht im Hauptmenü des Spiels.", style="Muted.TLabel").pack(side="left", padx=8)
        row = self.row_system = ttk.Frame(p)
        row.pack(fill="x", pady=(8, 0))
        ttk.Label(row, text="Betriebssystem:").pack(side="left", padx=(0, 4))
        self.cmb_system = ttk.Combobox(row, textvariable=r.vars["system"], width=30)
        self.cmb_system.pack(side="left")
        ttk.Label(row, text="Stellaris von:").pack(side="left", padx=(14, 4))
        ttk.Combobox(row, textvariable=r.vars["store"], values=locate.STORES, width=26).pack(side="left")
        row = ttk.Frame(p)
        row.pack(fill="x", pady=(8, 0))
        r.hw_box(row).pack(side="left", padx=(0, 8))
        ttk.Label(row, text="Grafikkarte:").pack(side="left", padx=(0, 4))
        self.cmb_gpu = ttk.Combobox(row, textvariable=r.vars["gpu"], width=60)
        self.cmb_gpu.pack(side="left")
        self.cmb_gpu.bind("<<ComboboxSelected>>", lambda e: r._chosen("gpu"))
        ttk.Label(row, text="Arbeitsspeicher:").pack(side="left", padx=(14, 4))
        ttk.Entry(row, textvariable=r.vars["ram"], width=8).pack(side="left")
        r.crash_row(p, row)
        r.var_hw.trace_add("write", lambda *_: app.mode == "anfaenger" and self.step == 2 and self.after_idle(self._show_report))
        self.lbl_light = ttk.Label(p, style="Head.TLabel")
        self.lbl_light.pack(anchor="w", pady=(10, 0))
        self.lbl_check = ttk.Label(p, style="Muted.TLabel", justify="left", wraplength=wrap)
        self.lbl_check.pack(anchor="w")
        self.row_nature = nature.Row(self.lbl_check.master, app, lambda what: self._show_report())      # kommt und geht
        ttk.Label(p, text="So sieht der Beitrag aus", style="Head.TLabel").pack(anchor="w", pady=(10, 2))
        self.txt_prev = app._textbox(p, height=8)
        self.txt_prev.master.pack(fill="both", expand=True)
        for key in ("empire", "year", "map", "mod_version", "system", "store", "gpu", "ram"):
            r.vars[key].trace_add("write", lambda *_: app.mode == "anfaenger" and self.step == 2 and self._show_report())

        # --- 4 Nach Discord
        p = self.pages[3]
        self.lbl_where = ttk.Label(p, justify="left", wraplength=wrap)
        self.lbl_where.pack(anchor="w")
        row = ttk.Frame(p)
        row.pack(anchor="w", pady=(10, 0))
        self.btn_forum = ttk.Button(row, text="↗ stnh_bugs_forum in Discord öffnen", command=r.open_forum)     # Name je Fassung, siehe _show_where
        self.btn_forum.pack(side="left")
        postlink.both_ways(app, self.btn_forum, r.forum_link)
        self.with_forum = [self.lbl_where, row]              # alles, was es nur mit Discord gibt
        ttk.Button(row, text="↗ Einladung zum Discord-Server", command=lambda: webbrowser.open(rp.INVITE)).pack(side="left", padx=8)
        row = ttk.Frame(p)
        row.pack(fill="x", pady=14)
        self.btn_step = ttk.Button(row, style="Accent.TButton", command=r.next_step)
        self.btn_step.pack(side="left", fill="x", expand=True, ipady=8)
        ttk.Button(row, text="↺ von vorn", command=r.reset_steps).pack(side="left", padx=8)
        key = ttk.Checkbutton(p, text=f"⌨ Mit Taste {r.hotkey_name}", variable=r.var_hotkey, command=r._toggle_hotkey)
        key.pack(anchor="w")
        ask = ttk.Label(p, text="Fertig? Dann hier den Link zum Beitrag eintragen (in Discord: Rechtsklick auf den Beitrag → Link kopieren).",
                  wraplength=wrap, justify="left")
        ask.pack(anchor="w", pady=(18, 2))
        self.with_forum += [row, key, ask]
        row = ttk.Frame(p)
        row.pack(fill="x")
        ent = ttk.Entry(row, textvariable=r.var_link)
        ent.pack(side="left", fill="x", expand=True)
        self.ent_link = ent
        ent.bind("<Return>", lambda e: self.complete())      # wie „✓ Bericht abschließen“
        ent.bind("<FocusOut>", lambda e: (r.link_entered(), self._show_link()))
        self.lbl_link = ttk.Label(p, justify="left", wraplength=wrap)      # direkt am Feld: Was fehlt, und wie sieht ein richtiger aus?
        self.lbl_link.pack(anchor="w", pady=(2, 0))
        self.with_forum += [row, self.lbl_link]
        spot = ttk.Frame(p)                                  # Platz für die Frage. Bleibt auch ohne Discord stehen, die Zeilen darüber nicht
        spot.pack(fill="x")
        self.row_whose = whose.Row(p, app, spot, wrap=wrap, corrected=ent.focus_set)
        r.var_link.trace_add("write", lambda *_: self.lbl_link.configure(text=""))
        self.chk_repo = ttk.Checkbutton(p, text=tellrepo.TOO, variable=app.var_repo_too, command=lambda: app.set_repo_too(app.var_repo_too.get()))
        self.chk_repo.pack(anchor="w", pady=(10, 0))
        ttk.Label(p, text=tellrepo.ABOUT, style="Muted.TLabel", wraplength=wrap, justify="left").pack(anchor="w", padx=(24, 0))
        self.btn_tell = ttk.Button(p, text="🌐 Ohne Discord: nur ins Berichte-Repo melden …", command=lambda: tellrepo.show(app))
        self.btn_tell.pack(anchor="w", pady=(8, 0))
        self.with_forum.append(self.chk_repo)
        app.outlets.add(*self.with_forum)
        self.lbl_done = ttk.Label(p, style="Head.TLabel")
        self.lbl_done.pack(anchor="w", pady=8)
        self.row_talk = ttk.Frame(p)                         # kommt erst, wenn der Fall gemeldet ist
        ttk.Label(self.row_talk, text="Antwort der Entwickler", style="Head.TLabel").pack(side="left")
        self.btn_talk = ttk.Button(self.row_talk, text=devtalk.button(0), command=app.dev_talk)
        self.btn_talk.pack(side="left", padx=8)
        self.lbl_talk = ttk.Label(self.row_talk, style="Muted.TLabel")
        self.lbl_talk.pack(side="left")
        app.var_image.trace_add("write", lambda *_: self._show_shot())
        self.long = [(w, 24 if "24" in str(w.pack_info().get("padx")) else 0) if w.winfo_manager() else (w, 0) for p in self.pages for w in p.winfo_children() if isinstance(w, ttk.Label) and str(w.cget("wraplength")) == str(wrap)]
        self._wide = 0
        body.bind("<Configure>", lambda e: self._wrap(min(wrap, e.width)))

    def _wrap(self, wide: int):
        """Lange Sätze brechen auch im schmalen Fenster um."""
        if wide > 200 and wide != self._wide:
            self._wide = wide
            for w, left in self.long:
                w.configure(wraplength=wide - left - 4)

    # ---------- Bausteine ----------
    @staticmethod
    def _field(p, label: str, var: tk.StringVar, hint: str):
        head = ttk.Label(p, text=label, style="Head.TLabel")
        head.pack(anchor="w", pady=(8, 2))
        e = ttk.Entry(p, textvariable=var)
        e.pack(fill="x")
        ttk.Label(p, text=hint, style="Muted.TLabel").pack(anchor="w")
        return head, e

    # ---------- Warum geht es nicht weiter? ----------
    def _need(self, name: str, text: str):
        """Der Grund steht neben der Überschrift des Feldes, sie ist gefärbt, und die Schreibmarke steht im Feld."""
        self._fine()
        head, field = self.needs[name]
        self._needed, self._said = name, str(head.cget("text"))
        self.app.activity.note("Meldung", text)
        head.configure(text=f"⚠ {tr(self._said)}   {tr(text)}", foreground=self.app.pal["warn"])
        field.focus_set()

    def _fine(self):
        """Das Feld ist ausgefüllt, der Hinweis ist weg."""
        if self._needed:
            self.needs[self._needed][0].configure(text=self._said, foreground="")
        self._needed = ""

    def _which(self, kind: str):
        """Eine Antwort genügt für den Ordner, der im Launcher eingeschaltet ist, sonst für den neuesten."""
        if self.unclear and self.app.set_mods({self.unclear[0]: kind}):
            self.unclear = []
        self.go(self.step)

    def _edition(self, ed: str):
        if self.app.set_edition(ed):
            self.app.var_info.set("Ändern kannst du das jederzeit unter ⚙ Einstellungen.")
            self.go(0)

    def _pick_image(self):
        for f in filedialog.askopenfilenames(filetypes=[("Bilder", "*.png *.jpg *.jpeg *.webp")]):
            self.app.set_image(Path(f), auto_read=False)

    def _drop_image(self):
        """Zuletzt angehängtes Bild wieder herausnehmen, auch aus dem Bericht."""
        app, r = self.app, self.app.report_page
        if app.images:
            img = app.images[-1]
            app.show_image(img)
            if img in r.shots:
                i = r.shots.index(img)
                r.shots.pop(i)
                r.lst_shots.delete(i)
            app.clear_image()

    def _show_shot(self):
        imgs = self.app.images
        self.var_shot.set(f"✓ {imgs[0].name}" if len(imgs) == 1 else f"✓ {len(imgs)} Bilder" if imgs else "")
        if imgs:
            self.btn_drop.pack(side="left")
        else:
            self.btn_drop.pack_forget()

    def _show_console(self):
        """Wie man an die Event-ID kommt. Im Mehrspieler ist die Konsole immer aus."""
        self.lbl_mode.pack_forget() if self.app.report_page.vars["game_mode"].get() else self.lbl_mode.pack(anchor="w", after=self.row_mode)
        self.lbl_console.configure(text="Im Mehrspieler gibt es keine Konsole und darum keine Event-ID. Ein Text aus dem Fenster genügt, "
                                        "das error.log hängt das Werkzeug von selbst an." if self.app.report_page.multiplayer else
                                   "Event-ID anzeigen: im Spiel die Konsole öffnen (Taste über Tab), debugtooltip eingeben, mit der Maus über das "
                                   "Fenster fahren.")

    def _guess_mode(self):
        """Vor der Suche ist noch kein Spielstand angehängt. Darum zählt die zuletzt gespielte Partie."""
        r = self.app.report_page
        if not r.vars["game_mode"].get() and not r.saves and not self.app.has_content():
            for f in rp.newest_saves(self.app.save_root, 1):
                r.guess_mode(rp.read_save(f))
        self._show_console()

    @property
    def has_mod(self) -> bool:
        return settings.folder_ok(self.app.var_mod.get(), "localisation")

    def _own_edition(self):
        r = self.app.report_page
        r.edition = list(settings.EDITIONS)[self.cmb_own.current()]
        if self._needed == "own":
            self._fine()
        r.preview()

    # ---------- Ablauf ----------
    def missing(self) -> list:
        """Zeilen der Einrichtung, deren Ordner nicht stimmt. Melden geht auch ohne sie, dann fehlt nur, was das Werkzeug dort nachschlägt."""
        out = []
        for var, row in self._setup_rows:
            sub = "localisation" if var is self.app.var_mod else "common"
            if not (Path(var.get() or "?") / sub).is_dir():
                out.append(row)
        return out

    def enter(self):
        """Beim Wechsel in den Anfänger-Modus: mit dem offenen Fall weitermachen."""
        app = self.app
        own = bugsearch.split_task(app.txt_desc.get("1.0", "end").strip())[0].split("— Aus Screenshot gelesen —")[0]
        text = app.report_page.txt["problem"].get("1.0", "end").strip() or own.strip()
        app._set_text(self.txt, text)
        self.var_game_text.set(app.report_page.vars["recent_event"].get())
        self._shown = self._typed()
        self._searched = ""
        self._guess_mode()
        self._show_shot()
        self.go(0)
        self._tick()

    def go(self, step: int):
        self._fine()
        self.list_page.pack_forget()
        if not self.nav.winfo_manager():
            self.nav.pack(side="bottom", fill="x", pady=(10, 0), before=self.scroll)
        self.btn_list.configure(text="📋 Meine Meldungen", command=self.show_list)
        if step != self.step and self.app.var_info.get() in (UNSENT, tr(UNSENT)):      # gilt nur für den letzten Schritt
            self.app.var_info.set("")
        self.step = max(0, min(step, len(STEPS) - 1))
        self.scroll.canvas.yview_moveto(0)
        for p in self.pages:
            p.pack_forget()
        self.box_setup.pack_forget()
        missing = self.missing()
        ask = self.app.cfg.get("ask_edition")
        if (missing or ask) and self.step == 0:
            for row in (self.row_edition, self.row_which, self.lbl_missing, self.lbl_anyway, *(row for _, row in self._setup_rows)):
                row.pack_forget()
            if ask:
                self.row_edition.pack(anchor="w", pady=2)
            which = bool(self.unclear) and not self.has_mod
            if which:                                        # sie ist ja da, es fehlt nur eine Antwort
                self.row_which.pack(anchor="w", pady=2)
                missing = [r for r in missing if r is not self._setup_rows[0][1]]
            if missing:
                self.lbl_missing.pack(anchor="w")
            for row in missing:
                row.pack(anchor="w", pady=2)
            if not self.has_mod and not which:
                self.lbl_anyway.pack(anchor="w", pady=(2, 0))
            self.box_setup.pack(fill="x", pady=(0, 14))
        self.pages[self.step].pack(fill="both", expand=True)
        if self.step == 2:
            r = self.app.report_page
            self.cmb_version.configure(values=r.combos["mod_version"].cget("values"))
            if r.vars["mod_version"].get().strip():          # beim Tippen bleibt das Feld stehen, es entscheidet der Stand beim Betreten
                self.row_version.pack_forget()
            else:
                self.row_version.pack(fill="x", pady=(8, 0), before=self.row_system)
            self._show_report()
        if self.step == 3:
            self.lbl_link.configure(text="")
            self._show_where()
        self._label()

    def show_newer(self, version: str):
        self.btn_newer.configure(text=f"⬆ Neue Version {version}")
        self.btn_newer.pack(side="right", padx=(0, 6)) if version else self.btn_newer.pack_forget()

    def show_outlets(self):
        """Ohne Discord ist das Melden im Berichte-Repo der Hauptknopf."""
        self.btn_tell.configure(style="TButton" if outlets.discord() else "Accent.TButton")
        self._label()

    def sent_off(self) -> bool:
        """Ist der Bericht draußen? Ohne Discord zählt der Bericht im Repo, ein Beitrag von früher auch."""
        app = self.app
        page = app.report_page
        link = page._saved_link
        if page.link != link:                                # getippt, aber kein Link zu einem Beitrag
            return False
        return app.reported and (outlets.discord() or bool(cs.DISCORD_LINK.fullmatch(link)) or bool(followup.issue(app, link, app._report)))

    def _show_where(self):
        """Schritte für Discord mit dem richtigen Forum."""
        public = self.app.report_page.public
        self.lbl_where.configure(text=("1. In Discord stnh_bugs_forum öffnen.\n" if public else "1. In Discord stnh-beta-forum öffnen.\n")
                                 + "2. Den Knopf drücken, in Discord mit Strg + V einfügen, wieder den Knopf drücken. "
                                   "Er sagt immer, was gerade kopiert ist.\n3. Zuerst kommen Suchwörter: Gibt es den Fehler schon, dort "
                                   "antworten statt neu melden.")
        self.btn_forum.configure(text="↗ stnh_bugs_forum in Discord öffnen" if public else "↗ stnh-beta-forum in Discord öffnen")

    def _label(self):
        if self.listed:
            self.var_steps.set(tr("Meine Meldungen"))
            return
        self.var_steps.set("   ".join(("● " if i == self.step else "○ ") + f"{i + 1}. {tr(s)}" for i, s in enumerate(STEPS)))
        self.btn_back.configure(state="normal" if self.step else "disabled")
        self.btn_next.configure(state="disabled" if self.app._busy else "normal", text="✓ Bericht abschließen" if self.step == 3 else "Weiter ▶")

    # ---------- Die eigene Liste ----------
    @property
    def listed(self) -> bool:
        return bool(self.list_page.winfo_manager())

    def show_list(self, done: str = ""):
        """Statt der vier Schritte. Der offene Bericht bleibt, der Knopf oben führt zu ihm zurück."""
        self.keep_typed()
        self.app.report_page.link_entered()
        self.app.keep_case()
        for p in (*self.pages, self.box_setup, self.nav):
            p.pack_forget()
        self.list_page.pack(fill="both", expand=True)
        self.list_page.fill(done)
        self.btn_list.configure(text="◀ Zurück zum Bericht", command=lambda: self.go(self.step))
        self._label()
        self.app.area_bar.later()                            # auch wer über „✓ Bericht abschließen“ kommt, steht jetzt bei „Meldungen“

    def complete(self):
        """Der Bericht ist draußen: zur Liste, und die Felder sind leer für den nächsten."""
        app = self.app
        app.report_page.link_entered()
        self.row_whose.look()
        if not self.sent_off() or self.row_whose.shown and app._belongs != whose.OTHER:
            if outlets.discord():
                self._show_link(done=True)
            refuse.why(app, UNSENT)
            return
        case = app.case_id()
        if self._offered != case and self.finish():          # einmal je Bericht die Vorschau fürs Berichte-Repo, danach geht es von selbst weiter
            self._offered = case
            win = app._tellrepo
            win.bind("<Destroy>", lambda e: e.widget is win and app.after_idle(lambda: self._go_on(case)), add="+")
            return
        app.save_case()
        self._blank()
        self.step = 0
        self.show_list(case)

    def _go_on(self, case: str):
        """Die Vorschau ist zu, gemeldet oder nicht."""
        app = self.app
        if app.mode == "anfaenger" and not self.listed and self.step == 3 and app.case_id(create=False) == case and app.report_page._saved_link:      # über „Zum Feld für den Link“ kam man vielleicht zum Berichtigen zurück
            self.complete()

    def discard(self):
        """Den angefangenen Bericht auf null zurück. Ein gemeldeter bleibt."""
        self.keep_typed()
        if not any(self._typed()) and not self.app.has_content():
            refuse.why(self.app, "Es ist kein Fall offen, den man verwerfen könnte.")
            return
        self.app.discard_case()
        if not self.app.has_content():
            self._empty()
            self.go(0)

    def _tick(self):
        """Zustand nachführen, solange der Anfänger-Modus sichtbar ist (Suche fertig, Schritt-Knopf, Sperrzeit)."""
        if self._clock:                                      # ein zweites Betreten startet keine zweite Uhr
            self.after_cancel(self._clock)
            self._clock = None
        if self.app.mode != "anfaenger":
            return
        r = self.app.report_page
        self._label()
        no = followup.issue(self.app, r._saved_link, self.app._report) if r._saved_link else 0
        self.btn_step.configure(text=r.btn_step.cget("text"), state=str(r.btn_step.cget("state")), style="TButton" if r._saved_link else "Accent.TButton")      # schon gemeldet: nicht mehr der nächste Schritt
        self.btn_tell.configure(state="disabled" if no else "normal")      # er steht schon dort
        self.row_whose.look()
        alien = bool(self.row_whose.shown)
        self.lbl_done.configure(text="" if alien and self.app._belongs != whose.OTHER else f"✓ Dein Fall gehört zu Bericht Nr. {no}." if alien else f"✓ Gemeldet, danke! Er steht auch im Berichte-Repo, Nr. {no}." if no else "✓ Gemeldet, danke! Der Fall ist gespeichert." if r._saved_link else "")
        if self.app.reported != bool(self.row_talk.winfo_manager()):
            self.row_talk.pack(anchor="w") if self.app.reported else self.row_talk.pack_forget()
        self.btn_talk.configure(text=devtalk.button(len(self.app._dialog)))
        self.lbl_talk.configure(text=devtalk.standing(self.app._dialog, r.status, self.app.reported))
        self._clock = self.after(300, self._tick)

    def finish(self) -> bool:
        """Nach Discord: Link sichern und, wenn gewünscht, die Vorschau fürs Berichte-Repo zeigen. Ergebnis: Ist sie offen?"""
        return self._show_link(done=True) and tellrepo.after_forum(self.app)

    def _show_link(self, done: bool = False) -> bool:
        """Stimmt der Link? Sonst steht am Feld, was fehlt. done: Es wurde auf „Bericht abschließen“ geklickt, dann zählt auch ein leeres Feld."""
        link = self.app.report_page.link
        fine = bool(cs.DISCORD_LINK.fullmatch(link) or cs.REPORT_LINK.fullmatch(link))
        said = ("" if fine or not link and not done else
                "Der Link zu deinem Beitrag fehlt noch. In Discord: Rechtsklick auf den Beitrag → Link kopieren, dann hier einfügen." if not link else
                "Das ist eine Einladung zum Server, kein Link zu deinem Beitrag. In Discord: Rechtsklick auf den Beitrag → Link kopieren." if "discord.gg/" in link or "/invite/" in link else
                "Das ist kein Link zu einem Beitrag in Discord. In Discord: Rechtsklick auf den Beitrag → Link kopieren.")
        self.lbl_link.configure(text=f"⚠ {tr(said)}\n{tr('So sieht ein richtiger aus:')} {EXAMPLE}" if said else "", foreground=self.app.pal["warn"])
        return fine

    def next(self):
        app = self.app
        if app.hindered():
            return
        self._fine()
        if self.step == 0:
            app.ask_what_it_is()
            text, title = self.txt.get("1.0", "end").strip(), app.report_page.vars["title"].get().strip()
            if app.cfg.get("ask_edition"):
                self._need("edition", "Bitte hier auswählen.")
                return
            if not title:
                self._need("title", "Bitte hier einen Titel eintragen.")
                return
            if not text:
                self._need("text", "Bitte hier beschreiben, was passiert ist.")
                return
            self._to_app(text)
            self.go(1)
            if not self.has_mod:                         # nichts zum Durchsuchen da
                self._facts()
                self._show_found()
                return
            if self._searched != self._inputs():
                self._search()
            return
        if self.step == 3:
            self.complete()
            return
        if self.step == 1:
            r = app.report_page
            if not self.has_mod:
                if not r.edition:
                    self._need("own", "Bitte hier auswählen.")
                    return
                if not r.vars["mod_version"].get().strip():
                    self._need("mod_version", "Bitte hier eintragen.")
                    return
            app.save_case()
        self.go(self.step + 1)

    def _inputs(self) -> str:
        return self.app.txt_desc.get("1.0", "end").strip()

    def _typed(self) -> tuple[str, str]:
        return self.txt.get("1.0", "end").strip(), self.var_game_text.get().strip()

    @staticmethod
    def _quote(text: str, game: str) -> tuple[str, str]:
        """Zusatz mit dem Text aus dem Spiel: (für die Beschreibung, für das Problem im Bericht)."""
        if not game or game in text:
            return "", ""
        if bugsearch.find_event_ids(game):
            return f"\n{game}", ""                      # Event-IDs haben im Bericht ihr eigenes Feld
        said = f"\nText in game: “{game.strip('„“”\" ')}”"
        return said, said

    def _to_app(self, text: str, leaving: bool = False):
        """Eingaben in die Felder der Reiter schreiben. Felder, an denen hier nichts geändert wurde, behalten ihren Text."""
        app, r = self.app, self.app.report_page
        (old_text, old_game), self._shown = self._shown, self._typed()
        game = self._shown[1]
        for n, field in enumerate((app.txt_desc, r.txt["problem"])):
            now = field.get("1.0", "end").strip()
            if text != old_text or not now:
                app._set_text(field, (text + self._quote(text, game)[n]).strip())
            elif game != old_game:                       # nur den Zusatz tauschen, der Rest ist nicht von hier
                now = f"\n{now}".removesuffix(self._quote(old_text, old_game)[n]).strip()
                app._set_text(field, (now + self._quote(now, game)[n]).strip())
        if game != old_game or not leaving:
            r.vars["recent_event"].set(next(iter(bugsearch.find_event_ids(game)), ""))
        for img in app.images:
            r.add_shot(img)
        r.preview()

    def _search(self):
        app, r = self.app, self.app.report_page
        self._searched = self._inputs()
        self._events = []
        self.box_events.pack_forget()
        self.lbl_found.configure(text="Suche läuft … Beim ersten Mal dauert das etwas länger.")
        r.vars["what_where"].set("")
        self._facts()
        app.var_terms.set("")                           # Suchbegriffe neu aus der Beschreibung ziehen
        app.start_bug_search()

    def _facts(self):
        """Was der Rechner ohne Suche weiß: Versionen, Log, letzter Spielstand."""
        app, r = self.app, self.app.report_page
        r.fill_auto()
        r.refresh_logs()
        if not r.saves and rp.newest_saves(app.save_root, 1):
            r.add_newest_save()

    def found(self, hits: list):
        """Vom Werkzeug aufgerufen, wenn die Suche fertig ist."""
        app, r = self.app, self.app.report_page
        app.report_page.fill_auto()
        defs = getattr(app.search, "event_defs", None) or {}
        event = r.vars["recent_event"].get()
        self._events = [] if event in defs else cs.event_candidates(hits, lambda n: n in defs)
        if event in defs:
            self._set_event(event)
        elif not event:
            objects = [h for h in hits if h.art == "Objekt"]
            if objects:
                r.vars["what_where"].set(f"{objects[0].key} ({objects[0].file}, line {objects[0].line})")
        self._show_found()

    def _set_event(self, event: str):
        app, r = self.app, self.app.report_page
        rel, no = app.search.event_defs[event]
        r.vars["recent_event"].set(event)
        r.vars["what_where"].set(f"Event {event} ({rel}, line {no})")

    def _choose(self):
        sel = self.lst.curselection()
        if not sel:
            return
        r = self.app.report_page
        if sel[0] < len(self._events):
            self._set_event(self._events[sel[0]][0])
        else:
            r.vars["recent_event"].set("")
            r.vars["what_where"].set("")
        self._show_found()

    def _show_found(self):
        app, r = self.app, self.app.report_page
        yes, no = "✓ ", "○ "
        event, save = r.vars["recent_event"].get(), r.saves[-1] if r.saves else None
        info = rp.read_save(save) if save else None
        log = r._log_path()
        lines = [yes + tr(f"Event: {event}") if event else no + tr("Kein Event sicher erkannt. Das ist nicht schlimm."),
                 yes + tr(f"Spielstand: {info.path.name} – {info.empire}, {info.date}") if info else no + tr("Kein Spielstand gefunden"),
                 yes + tr(f"Mod-Version: {r.vars['mod_version'].get()}") if r.vars["mod_version"].get() else no + tr("Mod-Version unbekannt"),
                 yes + tr(f"Spielversion: {r.vars['game_version'].get()}") if r.vars["game_version"].get() else no + tr("Spielversion unbekannt"),
                 yes + tr("error.log kommt in den Anhang") if log else no + tr("Kein error.log gefunden"),
                 yes + tr("Screenshot kommt in den Anhang") if r.shots else no + tr("Kein Screenshot")]
        if self.has_mod and app.edition == locate.PUBLIC and app.misfit():
            lines.append(tr(app.misfit()))
        self.row_own.pack_forget()
        if not self.has_mod:
            lines = [tr("Die Mod ist nicht auf diesem Rechner. Dein Bericht geht trotzdem, nur sucht das Werkzeug die betroffene Stelle nicht heraus. Gib bitte an, womit du gespielt hast."), ""] + lines[:2] + lines[4:]
            self.cmb_own.configure(values=[tr(x) for x in settings.EDITIONS.values()])
            self.cmb_own.set(tr(settings.EDITIONS.get(r.edition, "")))
            self.row_own.pack(anchor="w", pady=(12, 0), after=self.lbl_found)
        if early := cs.earlier_text(r._earlier()):
            lines += ["", "⚠ " + tr(early)]
        self.lbl_found.configure(text="\n".join(lines))
        self.box_events.pack_forget()
        if self._events:
            self.lst.delete(0, "end")
            for e, text in self._events:
                self.lst.insert("end", f"{e}  {'– ' + text if text else ''}")
            self.lst.insert("end", tr("keines davon"))
            if event in dict(self._events):
                self.lst.selection_set([e for e, _ in self._events].index(event))
            self.box_events.pack(fill="x", after=self.lbl_found)

    def _pick_save(self):
        r = self.app.report_page
        f = filedialog.askopenfilename(initialdir=str(self.app.save_root), filetypes=[("Spielstand", "*.sav")])
        if f:
            r.saves.clear()
            r.lst_saves.delete(0, "end")
            if r._auto_mode:
                r.vars["game_mode"].set("")
            for k in ("empire", "year"):                # gehören zum alten Spielstand
                r.vars[k].set("")
            r.add_save(Path(f))
            self._show_found()

    def _show_report(self):
        r = self.app.report_page
        self.cmb_system.configure(values=r.combos["system"].cget("values"))
        r.preview()
        self.cmb_gpu.configure(values=r.combos["gpu"].cget("values"))
        self.lbl_light.configure(text=r.lbl_light.cget("text"), foreground=r.lbl_light.cget("foreground"))
        self.lbl_check.configure(text=r.lbl_check.cget("text"))
        self.row_nature.show(r.status in cs.UNSENT and nature.wanted(self.app), after=self.lbl_check)
        self.app._set_text(self.txt_prev, f"{r.var_full_title.get()}\n\n{r.txt_prev.get('1.0', 'end').strip()}")

    def relabel(self):
        """Nach einem Sprachwechsel zusammengesetzte Texte neu bauen."""
        self._label()
        if self.listed:
            self.list_page.fill()
        elif self.step == 1 and not self.app._busy:
            self._show_found()
        elif self.step == 2:
            self._show_report()

    def keep_typed(self):
        """Getipptes übernehmen, bevor der Anfänger-Modus verlassen wird. Ohne Änderung bleibt alles, wie es ist."""
        if any(self._typed()) and self._typed() != self._shown:
            self._to_app(self._typed()[0], leaving=True)

    def new(self):
        self._blank()
        self.go(0)

    def _blank(self):
        self.keep_typed()
        self.app.new_case()
        self._empty()

    def _empty(self):
        """Die Felder dieser Seiten. Der Fall dahinter ist schon ein neuer."""
        self.app._set_text(self.txt, "")
        self.var_game_text.set("")
        self._shown = ("", "")
        self._searched = ""
        self.app.report_page.reset_steps()
        self._guess_mode()

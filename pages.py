"""Reiter „Bugreport“ und „Testmod“ der Oberfläche."""
from __future__ import annotations

import flow
import json
import os
import re
import sys
import threading
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import font as tkfont
from tkinter import ttk, filedialog, messagebox

import bugsearch
import casefiles
import casereport
import cases as cs
import chain
import cleansave
import devtalk
import digest
import editors
import english
import fieldgrid
import followup
import gamecrash
import guard
import hardware
import kinds
import level
import locate
import loclang
import modnews
import nature
import newgame
import outlets
import postlink
import panes
import proof
import places
import aibutton
import ais
import logs
import osinfo
import pullcase

import realms
import report as rp
import refuse
import retested
import role
import scanner
import settings
import scriptedit
import sides
import stepkeys
import signin
import statuspush
import steps
import tables
import tags
import tellrepo
import testmod as tm
import vanilla
import versions as vs
import vanished
import whatnext
import whose
import winhelp
from lang import tr
from tips import tip

tr_ = tr                    # in ReportPage.__init__ heißt ein Rahmen „tr“



# ==========================================================================
# Bugreport
# ==========================================================================
PC = "Rechner"                                   # Block, der sich zuklappen lässt


class ReportPage(stepkeys.StepKeys):
    # Oberfläche durchgehend deutsch – der Forumsbeitrag wird erst am Ende übersetzt
    FIELDS = [("title", "Titel (kurz)"), ("title_en", "Titel im Forum (englisch)"), ("mod_version", "Mod-Version"), ("game_version", "Spielversion"),
              ("save_start_version", "Spielstand begonnen mit"), ("empire", "Reich"), ("year", "Jahr"),
              ("map", "Karte"), ("what_where", "Was / Wo"), ("recent_action", "Letzte Aktion"),
              ("recent_event", "Letztes Event"), ("area", "Zuständig"), ("system", "Betriebssystem"), ("store", "Stellaris von"),
              ("game_mode", "Gespielt im"), ("gpu", "Grafikkarte"), ("ram", "Arbeitsspeicher")]
    # Aufteilung: Block -> (Feld, Spalten von dreien)
    BLOCKS = (("Fall", (("title", 3), ("title_en", 3), ("kind", 1), ("tags", 2))),
              ("Wo und wann", (("what_where", 2), ("area", 1), ("recent_action", 2), ("recent_event", 1))),
              ("Partie", (("empire", 1), ("year", 1), ("map", 1), ("mod_version", 1), ("game_version", 1), ("save_start_version", 1))),
              (PC, (("system", 1), ("store", 1), ("game_mode", 1), ("gpu", 2), ("ram", 1))))
    COMBOS = ("mod_version", "save_start_version", "area", "map", "system", "store", "gpu")
    MAPS = ["1400+ Map", "1400+ Map with borders", "3K Map"]       # frei überschreibbar
    HINTS = {
        "title": "kurz, z. B. Borg-Ende-Event zeigt keinen Reichsnamen (so steht er in deinen Listen)",
        "title_en": "leer = der Titel darüber. Das Forum ist englisch",
        "empire": "Name deines Reichs",
        "map": "wählen oder eintragen",
        "year": "Spieljahr",
        "what_where": "Wo im Spiel? z. B. Event nach Borg-Ende",
        "area": "wer ist zuständig?",
        "recent_action": "z. B. letzten Borg-Planeten erobert",
        "recent_event": "z. B. STH_borg.1007",
        "system": "auf welchem PC wurde gespielt?",
    }

    def __init__(self, app, page: ttk.Frame):
        self.app = app
        self.saves: list[Path] = []
        self.shots: list[Path] = []
        self.shots_own = False                          # hat der Tester die Liste hier selbst geändert? Dann kommt nichts mehr von selbst dazu
        self.save_links: dict[Path, str] = {}           # angehakt: dieser Spielstand wird nicht hochgeladen, der Beitrag verweist auf den Link
        self.known_saves: dict[Path, tuple[cs.Case, str]] = {}      # Spielstand -> gemeldeter Fall mit demselben Inhalt und sein Link
        self.vars: dict[str, tk.StringVar] = {}
        self._parts: list[str] = []
        self._system: str | None = None
        self._store: tuple[str, str] | None = None      # (Spielordner, Laden)
        self.edition = ""                               # Fassung der Mod, gehört zum Fall
        self.tags: list[str] | None = None              # Tags fürs Forum, None = noch nicht entschieden, dann gilt der Vorschlag
        self._mode_boxes: list[ttk.Combobox] = []       # Auswahl Einzelspieler/Mehrspieler, hier und im Anfänger-Modus
        self._auto_mode = False                         # aus dem Spielstand vorbelegt, nicht selbst gewählt
        self.auto: dict[str, str] = {}                  # von selbst eingetragen: Feld -> Wert, siehe typed()
        self.var_hw = tk.BooleanVar(value=False)        # Grafikkarte und Arbeitsspeicher im Bericht
        self.hw_own: bool | None = None                 # selbst angehakt oder abgewählt, None = richtet sich nach dem Fehler
        self._hw_filled = False                         # nur einmal je Fall: Wer ein Feld leert, bekommt es nicht wieder gefüllt
        self._hw_here: tuple[list[str], str] | None = None
        self._idea = ""                                 # Kurzfassung, die die KI vorgeschlagen hat (schon englisch)
        pan = ttk.PanedWindow(page, orient="horizontal")
        panes.Panes(pan, app.scale, wide=360)               # darunter wären Knöpfe auf beiden Seiten abgeschnitten
        pan.pack(fill="both", expand=True)
        self.scroll = flow.Scroll(pan, app.scale, (0, 0, 8, 0))      # im kleinen Fenster passen die Felder nicht alle untereinander
        left = self.scroll.body
        right = ttk.Frame(pan, padding=(8, 0, 0, 0))
        pan.add(self.scroll, weight=1)
        pan.add(right, weight=1)

        # --- Kopfdaten
        sheet = self.sheet = fieldgrid.Sheet(left, app.scale)
        sheet.pack(fill="x")
        self.kind = ""                                  # Schlüssel aus kinds.NAMES, gehört zum Fall
        self.unfolded = False
        self._kind_boxes: list[ttk.Combobox] = []
        self._shown: set[str] = set()
        self.combos: dict[str, ttk.Combobox] = {}
        self.entries: dict[str, ttk.Entry] = {}
        labels = dict(self.FIELDS)
        for name, keys in self.BLOCKS:
            head = sheet.block(name)
            if name == "Fall":
                self.btn_fold = ttk.Button(head, style="Small.TButton", command=self._fold)
            if name == PC:
                self.btn_pc = tip(ttk.Button(head, style="Small.TButton", command=self._fold_pc), "Zugeklappt geht alles genauso mit.")
                self.btn_pc.pack(side="right")
                self.lbl_pc = app._wrapped(ttk.Label(head, style="Muted.TLabel"))
                self.lbl_pc.pack(side="left", fill="x", expand=True, padx=8)
            for key, span in keys:
                if key == "kind":
                    self.kind_box(sheet.cell(key, "Art des Fehlers", span).body).pack(fill="x")
                    continue
                if key == "tags":
                    line = sheet.cell(key, "Tags", span, least=round(150 * app.scale)).body
                    tip(ttk.Button(line, text="🏷 Ändern …", style="Small.TButton", command=self.pick_tags), "Welche Tags der Beitrag im Forum bekommt.").pack(side="right", padx=(6, 0))
                    self.lbl_tags = app._wrapped(ttk.Label(line, text="–"))
                    self.lbl_tags.pack(side="left", fill="x", expand=True)
                    continue
                cell = sheet.cell(key, labels[key], span)
                if key == "gpu":
                    self.hw_box(cell.head).pack(side="right")
                fr = cell.body
                keep = ("map",) if app.edition == locate.PUBLIC else ("save_start_version", "map")
                v = app.var_title if key == "title" else tk.StringVar(value=app.cfg.get(f"rep_{key}", "") if key in keep else "")      # der Titel steht auch in der Fehlersuche
                self.vars[key] = v
                self.auto[key] = v.get()
                if key == "game_mode":
                    self.mode_box(fr).pack(fill="x")
                    v.trace_add("write", lambda *_: self._mode_shown())
                    continue
                if key in self.COMBOS:
                    w = ttk.Combobox(fr, textvariable=v, width=12)
                    self.combos[key] = w
                    w.bind("<<ComboboxSelected>>", lambda e, k=key: self._chosen(k))
                else:
                    w = ttk.Entry(fr, textvariable=v, width=12)
                if key == "empire":
                    self.realms = realms.Names(app)
                    self.realm_box = self.realms.attach(w, v)
                self.entries[key] = w
                w.pack(fill="x")
                v.trace_add("write", lambda *_: self.preview())
                if key in self.HINTS:
                    self._placeholder(w, v, self.HINTS[key])
        self.lbl_title = ttk.Label(left, style="Muted.TLabel")
        self.lbl_title.pack(anchor="w")

        # --- Anhänge
        att = ttk.Frame(left)
        att.pack(fill="x", pady=(8, 0))
        sv = ttk.Frame(att)
        sv.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ttk.Label(sv, text="Spielstände", style="Head.TLabel").pack(anchor="w")
        self.lst_saves = tk.Listbox(sv, height=3, relief="flat", highlightthickness=0)
        self.lst_saves.pack(fill="x")
        b = ttk.Frame(sv)
        b.pack(fill="x", pady=2)
        ttk.Button(b, text="Neuester", command=self.add_newest_save).pack(side="left")
        ttk.Button(b, text="Wählen …", command=self.pick_saves).pack(side="left", padx=4)
        tip(ttk.Button(b, text="✕", width=3, command=lambda: self._remove(self.lst_saves, self.saves)), "Markierte Spielstände entfernen.").pack(side="left")
        sh = ttk.Frame(att)
        sh.pack(side="left", fill="both", expand=True)
        ttk.Label(sh, text="Screenshots", style="Head.TLabel").pack(anchor="w")
        self.lst_shots = tk.Listbox(sh, height=3, relief="flat", highlightthickness=0)
        self.lst_shots.pack(fill="x")
        b = ttk.Frame(sh)
        b.pack(fill="x", pady=2)
        ttk.Button(b, text="Dateien …", command=self.pick_shots).pack(side="left")
        ttk.Button(b, text="Aus Fehlersuche", command=self.shot_from_bug).pack(side="left", padx=4)
        tip(ttk.Button(b, text="✕", width=3, command=lambda: self._remove(self.lst_shots, self.shots)), "Markierte Bilder entfernen.").pack(side="left")
        self._att_row, self.var_upload = att, tk.BooleanVar(value=False)
        self.chk_upload = ttk.Checkbutton(left, variable=self.var_upload, command=self._link_saves)      # nur zu sehen, wenn es etwas zu verweisen gibt
        self.lbl_upload = app._wrapped(ttk.Label(left, style="Muted.TLabel", text="Im verlinkten Spielstand können noch Spielernamen stehen. Dort kann das Werkzeug sie nicht herausnehmen."))
        lg = ttk.Frame(left)
        lg.pack(fill="x", pady=(4, 0))
        self.var_log = tk.BooleanVar(value=True)
        ttk.Checkbutton(lg, text="error.log anhängen:", variable=self.var_log,
                        command=self.preview).pack(side="left")
        self.cmb_log = ttk.Combobox(lg, state="readonly", width=40)
        self.cmb_log.pack(side="left", padx=4)
        self.cmb_log.bind("<<ComboboxSelected>>", lambda e: self.preview())
        self.var_glog = tk.BooleanVar(value=True)
        ttk.Checkbutton(lg, text="game.log-Auszug", variable=self.var_glog, command=self.preview).pack(
            side="left", padx=(10, 0))
        self.var_glog_info = tk.StringVar()
        ttk.Label(lg, textvariable=self.var_glog_info, style="Muted.TLabel").pack(side="left", padx=4)
        self._glog_cache: tuple = ((), 0.0, "")
        self.var_no_crash = tk.BooleanVar(value=False)
        self._crash_rows: list[tuple] = []              # hier und im Anfänger-Modus
        self.crash_row(left, lg)
        self.app.texts_extra = getattr(self.app, "texts_extra", []) + [self.lst_saves, self.lst_shots]
        self.files: list[Path] = []
        self.var_files = tk.StringVar()
        ttk.Label(left, textvariable=self.var_files, style="Muted.TLabel").pack(anchor="w")

        # --- Freitexte
        self.row_english = ttk.Frame(left)                   # nur zu sehen, wenn keine KI übersetzt
        self.row_english.pack(fill="x")
        self.lbl_english = app._wrapped(ttk.Label(self.row_english, style="Head.TLabel", text="Bitte auf Englisch schreiben oder selbst übersetzen, das Forum ist englisch. Texte aus dem Spiel in Anführungszeichen dürfen bleiben."))
        self.txt = {}
        for key, label in (("summary", "Kurzfassung / Frage an die Entwickler (steht immer ganz oben im Beitrag)"),
                           ("problem", "Problem"), ("cause", "Mögliche Ursache"), ("fix", "Lösungsvorschlag")):
            head = ttk.Frame(left)
            head.pack(fill="x", pady=(6, 0))
            lbl = ttk.Label(head, text=label, style="Head.TLabel")
            if key == "summary":                             # der längste Text, auf Finnisch zu breit für eine Zeile
                app._wrapped(lbl).pack(side="left", fill="x", expand=True)
            else:
                lbl.pack(side="left")
            if key == "problem":
                whole = tip(ttk.Button(head, text="Σ Aus dem ganzen Fall …", command=lambda: digest.to_report(app)),
                            "Eine KI fasst alle Runden zu Titel, Problem, Ursache, Lösung und Zuständigkeit zusammen, mit Vorschau.")
                whole.pack(side="right")
                app.shelf.add(whole)
            t = app._textbox(left, height=2, mono=(key == "fix"))      # Mindesthöhe, bei Platz wachsen sie
            t.master.pack(fill="both", expand=key != "summary")
            t.bind("<KeyRelease>", lambda e: self.preview())
            self.txt[key] = t
        self.var_tested = tk.BooleanVar(value=False)
        chk = ttk.Frame(left)
        chk.pack(fill="x")
        ttk.Checkbutton(chk, text="Lösung in der Testmod getestet", variable=self.var_tested,
                        command=self.preview).pack(side="left")
        self.var_boxed = tk.BooleanVar(value=bool(app.cfg.get("report_boxed", True)))
        ttk.Checkbutton(chk, text="Problem und Ursache als Kasten", variable=self.var_boxed,
                        command=lambda: (app.cfg.update(report_boxed=self.var_boxed.get()), self.preview())).pack(
            side="left", padx=12)
        self.var_short = tk.BooleanVar(value=bool(app.cfg.get("report_short", True)))
        ttk.Checkbutton(chk, text="Langer Bericht: kurzer Beitrag, Rest als Datei", variable=self.var_short,
                        command=lambda: (app.cfg.update(report_short=self.var_short.get()), self.preview())).pack(
            side="left")
        bt = ttk.Frame(left)
        bt.pack(fill="x", pady=6)
        ttk.Button(bt, text="⇦ Aus Fehlersuche übernehmen", command=self.from_bugsearch).pack(side="left")
        self.btn_tr = aibutton.Button(bt, app, "ollama", other="Felder ins Englische", text="🌐 Felder ins Englische (lokal)", command=lambda: self.translate())
        self.btn_tr.pack(side="left", padx=6)
        self.more_tr = aibutton.More(bt, app, self.btn_tr, "Felder ins Englische", lambda engine: self.translate(engine=engine))
        self.more_tr.pack(side="left", padx=(0, 6))
        self.btn_undo_tr = ttk.Button(bt, text="↶ Deutsch zurück", command=self.undo_translation, state="disabled")
        self.btn_undo_tr.pack(side="left")
        app.shelf.add(self.btn_tr, self.more_tr, self.btn_undo_tr)
        self._before_tr: dict | None = None
        ttk.Button(bt, text="Leeren", command=self.clear_clicked).pack(side="right")

        # --- Vorschau / Ausgabe
        # Der Beitrag behält immer LINES Zeilen. Wird es eng, rollt der Teil darüber. Die Knöpfe zum Melden stehen darunter und sind immer zu sehen
        frame, self.more = right, flow.Scroll(right, app.scale)
        self.more.pack(fill="x")
        right = self.more.body
        post = ttk.Frame(frame)
        self.lbl_light = ttk.Label(right, text="", style="Head.TLabel")          # Ampel: was fehlt noch?
        self.lbl_light.pack(anchor="w")
        said = ttk.Frame(right)                              # eigener Rahmen: Der Hinweis darunter darf kommen und gehen
        said.pack(fill="x")
        self.lbl_check = app._wrapped(ttk.Label(said, text="", style="Muted.TLabel"))
        self.lbl_check.pack(fill="x")
        self.row_nature = nature.Row(said, app, lambda what: None)      # kommt und geht mit preview()
        ttk.Label(right, text="Forum-Titel", style="Head.TLabel").pack(anchor="w", pady=(6, 0))
        tr = ttk.Frame(right)
        tr.pack(fill="x")
        self.var_full_title = tk.StringVar()
        ttk.Entry(tr, textvariable=self.var_full_title, state="readonly").pack(side="left", fill="x", expand=True)
        tip(ttk.Button(tr, text="📋", width=3, command=lambda: app.may_send() and app.copy_str(self.var_full_title.get())), "Titel kopieren.").pack(side="left", padx=4)
        find = ttk.Label(right, text="Suchwörter für die Duplikat-Suche im Forum", style="Muted.TLabel")
        find.pack(anchor="w", pady=(6, 0))
        sr = ttk.Frame(right)
        sr.pack(fill="x")
        self.var_search = tk.StringVar()
        ttk.Entry(sr, textvariable=self.var_search, state="readonly").pack(side="left", fill="x", expand=True)
        tip(ttk.Button(sr, text="📋", width=3, command=lambda: app.copy_str(self.var_search.get())), "Suchwörter kopieren.").pack(side="left", padx=4)
        hr = ttk.Frame(post)
        hr.loose = True                                      # der Knopf „↗ Forum“ kommt und geht
        hr.pack(fill="x", pady=(8, 2))
        ttk.Label(hr, text="Beitrag (Discord-Markdown)", style="Head.TLabel").pack(side="left")
        self.lbl_parts = ttk.Label(hr, text="", style="Muted.TLabel")
        self.lbl_parts.pack(side="left", padx=10)
        tip(ttk.Button(hr, text="⧉", width=3, command=lambda: places.mirror(app, self.txt_prev, "own_preview", "Beitrag (Discord-Markdown)")),
            "Diesen Text im eigenen Fenster zeigen, z. B. auf dem zweiten Monitor.").pack(side="right")
        self.part_btns = ttk.Frame(post)               # eigene Zeile, bricht bei vielen Nachrichten um
        self.part_btns.pack(fill="x", pady=(0, 4))
        self._part_buttons = []
        post.bind("<Configure>", lambda e: self._flow_parts(e.width - 8), add="+")
        post.pack(fill="x")
        st = ttk.Frame(frame)
        self._step, self._packing = 0, False
        self.btn_step = ttk.Button(st, text="", style="Accent.TButton", command=self.next_step)
        self.btn_step.pack(side="left", fill="x", expand=True)
        ttk.Button(st, text="↺ von vorn", command=self.reset_steps).pack(side="left", padx=4)
        self.btn_forum = ttk.Button(hr, text="↗ Forum", command=self.open_forum)
        self.btn_forum.pack(side="right")
        self._wait = 0                                  # Sekunden bis zum Ende der Forumssperre
        self.init_keys(app)
        ttk.Checkbutton(st, text=f"⌨ Mit Taste {self.hotkey_name}", variable=self.var_hotkey,
                        command=self._toggle_hotkey).pack(side="left", padx=4)
        app.outlets.add(find, sr, self.btn_forum, self.lbl_parts, self.part_btns, st)
        cs_row = ttk.Frame(right)
        cs_row.pack(fill="x", pady=(0, 4))
        ttk.Label(cs_row, text="Status des Falls:").pack(side="left")
        self.cmb_status = ttk.Combobox(cs_row, state="readonly", width=38, height=len(cs.STATUS) + 1, values=self.states())
        self.tip_status = tip(self.cmb_status, "")._tip
        self.cmb_status.pack(side="left", padx=4)
        self.cmb_status.bind("<<ComboboxSelected>>", lambda e: self._status_chosen(self.cmb_status.current()))
        app.btns_talk.append(tip(ttk.Button(cs_row, text=devtalk.button(0), command=app.dev_talk), "Verlauf mit dem Entwickler: festhalten, prüfen und beantworten."))
        app.btns_talk[-1].pack(side="left", padx=(4, 0))
        lbl = ttk.Label(cs_row, text="Link zum Beitrag:")
        lbl.pack(side="left", padx=(8, 0))
        self.var_link = tk.StringVar()
        ent = ttk.Entry(cs_row, textvariable=self.var_link)
        ent.pack(side="left", fill="x", expand=True, padx=4)
        self.ent_link = ent
        ent.bind("<Return>", lambda e: tellrepo.after_forum(app))
        ent.bind("<FocusOut>", lambda e: self.link_entered())
        there = tip(ttk.Button(cs_row, text="↗", width=3, command=self.open_link), "Beitrag in Discord öffnen.")
        there.pack(side="left")
        app.outlets.add(lbl, ent, there)
        postlink.both_ways(app, there, lambda: self.link)
        postlink.both_ways(app, self.btn_forum, self.forum_link)
        about = ttk.Frame(right)                             # eigener Rahmen: Die Reihen darin dürfen kommen und gehen
        about.pack(fill="x", pady=(0, 4))
        fresh = ttk.Frame(about)
        fresh.pack(fill="x")
        tip(ttk.Checkbutton(fresh, text="Braucht ein neues Spiel", variable=app.var_new_game), "Die Korrektur wirkt nicht in einem laufenden Spielstand, zum Beispiel bei Änderungen an der Karte.").pack(side="left")
        too = tip(ttk.Checkbutton(fresh, text="Auch ins Berichte-Repo", variable=app.var_repo_too, command=lambda: app.set_repo_too(app.var_repo_too.get())), "Nach dem Eintragen des Links mit Enter öffnet sich die Vorschau. Gemeldet wird erst dort.")
        too.pack(side="right")
        app.outlets.add(too)
        self.lbl_new_game = app._wrapped(ttk.Label(fresh, style="Muted.TLabel"))
        self.lbl_new_game.pack(side="left", fill="x", expand=True, padx=8)
        for v in (app.var_new_game, self.vars["save_start_version"]):
            v.trace_add("write", lambda *_: self.show_new_game())
        self.row_proof = ttk.Frame(about)                    # kommt und geht
        self.row_proof.loose = True
        self.lbl_proof = app._wrapped(ttk.Label(self.row_proof))
        self.lbl_proof.pack(fill="x")
        ways = ttk.Frame(self.row_proof)
        ways.pack(fill="x", pady=(2, 4))
        for text, command in (("☁ Von Claude prüfen", self._to_claude), ("👁 Im Spiel gesehen", lambda: app.prove(proof.SEEN)), ("Verwerfen …", app.discard_case)):
            b = ttk.Button(ways, text=text, style="SmallStop.TButton" if command == app.discard_case else "Small.TButton", command=command)
            b.pack(side="left", padx=(0, 6))
            if command == self._to_claude:
                app.shelf.add(b)
        self.btn_anyway = ttk.Button(ways, text="Trotzdem melden …", style="Small.TButton", command=self._anyway)
        self.btn_anyway.pack(side="left")
        flow.Wrap(ways, app.scale)
        self._row_fresh = fresh
        self._repo_shown: tuple = ()
        self._may: bool | None = None                        # darf der Tester im Repo etwas ändern? None = noch nicht nachgesehen
        self.row_repo = ttk.Frame(about)                     # kommt, sobald ein Beitrag in Discord eingetragen ist
        self.row_repo.loose = True
        self.lbl_repo = app._wrapped(ttk.Label(self.row_repo))
        self.btn_repo = ttk.Button(self.row_repo, text="🌐 Vorschau und melden …", style="Small.TButton", command=lambda: tellrepo.show(app))
        self.btns_there = [ttk.Button(self.row_repo, text=text, style="Small.TButton", command=command) for text, command in (("↗ Bericht", self.open_report), ("↗ Forum", self.open_link))]
        postlink.both_ways(app, self.btns_there[1], lambda: self.link)
        postlink.both_ways(app, self.btns_there[0], self.report_link)
        self.btn_status = ttk.Button(self.row_repo, text=statuspush.BUTTON, style="Small.TButton", command=self.push_status)      # nur, wenn dort ein anderer Status steht
        self.lbl_repo.pack(side="left", fill="x", expand=True)
        self.row_whose = whose.Row(about, app, fresh, corrected=self.ent_link.focus_set)
        self.row_whose.loose = True
        self.btn_undo = ttk.Button(self.row_repo, text="Vom Bericht lösen …", style="Small.TButton", command=lambda: whose.undo(app))
        self.row_after = ttk.Frame(about)                    # kommt mit dem Melden
        self.btn_add = tip(ttk.Button(self.row_after, command=lambda: followup.show(app, app.case_id(create=False))), "Neues zu diesem Fall festhalten und weitergeben, ohne den Bericht zu ändern.")
        self.btn_add.pack(side="left")
        tip(ttk.Button(self.row_after, text=retested.BUTTON, command=lambda: retested.show(app, app.case_id(create=False))), "Ergebnis eines Nachtests festhalten, ohne KI. Der Status ändert sich mit.").pack(side="left", padx=(6, 0))
        self.lbl_add = app._wrapped(ttk.Label(self.row_after, style="Muted.TLabel"))
        self.lbl_add.pack(side="left", fill="x", expand=True, padx=8)
        self.status, self._saved_link = cs.STATUS[0], ""
        self.show_status()
        self.txt_prev = app._textbox(frame, height=16)
        self.txt_prev.master.pack(fill="both", expand=True)
        st.pack(fill="x", pady=(4, 0))
        out = ttk.Frame(frame)
        out.pack(fill="x", pady=(4, 0))
        self.btn_pack = tip(ttk.Button(out, text="📦  Paket-Ordner erstellen und öffnen", style="Accent.TButton", command=self.package),
            "Der Ordner enthält den Text und alle Anhänge.")
        self.btn_pack.pack(side="left", fill="x", expand=True)
        self.btn_out = tip(ttk.Button(out, text="🌐  Ins Berichte-Repo melden …", command=lambda: tellrepo.show(app)), "Öffentlich auf GitHub, zuerst mit einer Vorschau. Der Weg nach Discord bleibt daneben.")
        self.btn_out.pack(side="left", fill="x", expand=True, padx=(6, 0))
        how = app._wrapped(ttk.Label(right, style="Muted.TLabel",
                  text="Ablauf im Forum: Suchwörter in „Search and Create Post“ einfügen (Duplikate prüfen) → "
                       "Titel einfügen → Nachricht 1 einfügen → Anhänge einfügen (Strg + V) → "
                       "Tags anklicken, der letzte Schritt nennt sie → weitere Nachrichten als Antwort."))
        how.pack(fill="x", pady=4)
        app.outlets.add(how)
        high = self.LINES * tkfont.Font(font=self.txt_prev.cget("font")).metrics("linespace") + round(20 * app.scale)
        flow.stack(frame, high)
        self.right_ = frame
        for w in (frame, right, *right.pack_slaves(), post, st, out):      # auch die Teile selbst: Der rollbare Rahmen ist wenigstens so hoch wie sein Platz und merkt nicht, wenn sie weniger brauchen
            w.bind("<Configure>", lambda e: self._share_soon(), add="+")
        self.refresh_logs()

    LINES = 8                                                # so viele Zeilen des Beitrags sind immer zu sehen
    _sharing, _high = None, 0

    def _share_soon(self):
        if self._sharing is None:
            self._sharing = self.app.after_idle(self._share)

    def _share(self):
        """Der rollbare Teil bekommt, was der Beitrag und die Knöpfe übrig lassen, höchstens so viel, wie er braucht."""
        self._sharing = None
        f, need = self.right_, self.more.body.winfo_reqheight()
        if f.winfo_height() <= 1:
            return
        # Mit Rollbalken ist der Inhalt schmaler und darum etwas höher als ohne. Ohne Spielraum käme und ginge der Balken ohne Ende
        self._high = need = self._high if need < self._high < need + 40 * self.app.scale else need
        def pads(w):                                         # Tk liefert eine Zahl, ein Paar oder Text
            p = w.grid_info()["pady"]
            return [int(str(x)) for x in f.tk.splitlist(p if isinstance(p, tuple) else str(p))]
        rest = sum(w.winfo_reqheight() + (sum(p) if len(p := pads(w)) > 1 else 2 * p[0]) for w in f.grid_slaves() if w not in (self.more, self.txt_prev.master))
        least = int(str(f.grid_rowconfigure(self.txt_prev.master.grid_info()["row"])["minsize"]))
        high = max(round(60 * self.app.scale), min(need, f.winfo_height() - rest - least))
        if int(float(str(self.more.canvas.cget("height")))) != high:
            self.more.canvas.configure(height=high)

    def show_level(self):
        self.lbl_english.pack_forget() if self.app.expert else self.lbl_english.pack(fill="x", pady=(8, 0))
        self.preview()

    # ---------- Tags ----------
    def tag_proposal(self) -> list[str]:
        app = self.app
        files = [h.file for h in getattr(app, "bug_hits", []) if h.art in ("Event", "Objekt")][:12]
        return tags.suggest(tags.names(app.cfg), self.kind, files, self.vars["recent_event"].get().strip(), self.vars["what_where"].get().strip(),
                            self.txt["cause"].get("1.0", "end"))

    def chosen_tags(self) -> list[str]:
        """Was gilt: die eigene Wahl, sonst der Vorschlag."""
        return self.tag_proposal() if self.tags is None else self.tags

    def show_tags(self):
        now = self.chosen_tags()
        self.lbl_tags.configure(text=tags.label(now, self.tags is not None) + (f"  ⚠ {tr_(tags.warning(now))}" if tags.warning(now) else ""))

    def pick_tags(self) -> tags.Picker:
        def changed(name, on):
            now = list(on) if name is None else [t for t in self.chosen_tags() if t != name] + [name] * on
            order = tags.names(self.app.cfg)
            self.tags = sorted(now, key=lambda t: order.index(t) if t in order else 99)
            self.preview()
            self.app.save_case()
            return self.tags
        return tags.Picker(self.app, self.chosen_tags(), [], changed, "Tags für diesen Beitrag", self.tag_proposal(),
                           done=lambda: self.tags is None and self.chosen_tags() and changed(None, self.chosen_tags()))

    @property
    def LAST(self) -> str:
        return f"Letzter Schritt – danach diese Tags anklicken: {tags.with_open(self.chosen_tags())}"

    # ---------- Fehlerart ----------
    def kind_box(self, parent) -> ttk.Combobox:
        box = ttk.Combobox(parent, state="readonly", width=14)
        box.bind("<<ComboboxSelected>>", lambda e: self.set_kind(list(kinds.NAMES)[box.current()]))
        self._kind_boxes.append(box)
        return box

    def set_kind(self, kind: str):
        self.kind, self.unfolded = kind if kind in kinds.NAMES else "", False
        self._show_cells(fresh=True)
        self.preview()

    def _fold(self):
        self.unfolded = not self.unfolded
        self._show_cells(fresh=True)

    def pc_missing(self) -> list[str]:
        """Was im Block „Rechner“ fehlt. Grafikkarte nur, wenn sie in den Bericht soll."""
        need = [k for k in ("system", "game_mode") if k in self._shown] + ["gpu"] * self.var_hw.get()
        return [k for k in need if not self.vars[k].get().strip()]

    def _fold_pc(self):
        self.app.set_option("fold_pc", PC not in self.sheet.closed)
        self._show_pc(asked=True)

    def _show_pc(self, asked: bool = False):
        """Zugeklappt, wenn der Tester das will und nichts fehlt. Solange er in einem der Felder ist, bleibt der Block, wie er ist."""
        gone, focus = self.pc_missing(), self.app.focus_get_safe()
        inside = any(focus is not None and str(focus).startswith(str(self.sheet.cells[k][0])) for b, keys in self.BLOCKS if b == PC for k, _ in keys)
        closed = bool(self.app.cfg.get("fold_pc")) and not gone
        if asked or not inside or not closed:
            self.sheet.fold(PC, closed)
        closed = PC in self.sheet.closed
        said = [tr(self.GAME_MODES.get(self.vars[k].get(), "")) if k == "game_mode" else self.vars[k].get().split(",")[0].strip() for k in ("system", "store", "game_mode", *(("gpu", "ram") if self.var_hw.get() else ()))]
        text = " · ".join(x for x in said if x) if closed else tr("Hier fehlt noch etwas, darum ist es offen.") if gone and self.app.cfg.get("fold_pc") else ""
        if text != self.lbl_pc.cget("text"):
            self.lbl_pc.configure(text=text)
        self.btn_pc.configure(text="▸ Aufklappen" if closed else "▾ Zuklappen", state="disabled" if gone and not closed and self.app.cfg.get("fold_pc") else "normal")

    def _show_cells(self, fresh: bool = False):
        """Nur die nötigen Felder zeigen. fresh=False: höchstens etwas dazu, damit beim Tippen nichts verschwindet."""
        every = set(self.vars)
        want = kinds.shown(self.kind, set(self.typed()), every, self.unfolded)
        want |= set() if fresh else self._shown
        for box in self._kind_boxes:
            box.configure(values=[tr(x) for x in kinds.NAMES.values()])
            box.set(tr(kinds.NAMES[self.kind]))
        hidden = len(every - want)
        self.btn_fold.configure(text=f"▸ Weitere Felder ({hidden})" if hidden else "▾ Weniger Felder")
        if self.kind and (hidden or self.unfolded):
            self.btn_fold.pack(side="right")
        else:
            self.btn_fold.pack_forget()
        if want == self._shown:
            return
        self._shown = want
        self.sheet.show(want | {"kind", "tags"})
        self._show_pc()

    # ---------- Grafikkarte und Arbeitsspeicher ----------
    def hw_box(self, parent) -> ttk.Checkbutton:
        return tip(ttk.Checkbutton(parent, text="In den Bericht:", variable=self.var_hw, command=self._hw_clicked),
                   "Bei Abstürzen und Grafikfehlern von selbst angehakt.")

    def _hw_clicked(self):
        self.hw_own = self.var_hw.get()
        self.preview()

    def _hw_look(self):
        """Vor jeder Vorschau: Haken nach dem Fehler setzen und die Angaben dieses PCs eintragen. Gelesen wird erst, wenn es gebraucht wird."""
        if self.hw_own is None:
            said = (self.vars["title"].get(), self.vars["title_en"].get(), self.vars["what_where"].get(), self.txt["problem"].get("1.0", "end"), self.app.txt_desc.get("1.0", "end"))
            want = casereport.wants_hardware(self.kind, None, said)
            if want != self.var_hw.get():
                self.var_hw.set(want)
        if not self.var_hw.get() or self._hw_filled:
            return
        self._hw_filled = True                          # zuerst: Das Eintragen ruft die Vorschau wieder auf
        if self._hw_here is None:
            self._hw_here = hardware.cards(), hardware.memory()
        cards, ram = self._hw_here
        self.combos["gpu"].configure(values=cards)
        # Welche von mehreren Karten das Spiel benutzt, ist nicht sicher: Es gilt die zuletzt gewählte, sonst bleibt das Feld leer
        gpu = cards[0] if len(cards) == 1 else next((c for c in cards if c.split(",")[0] == self.app.cfg.get("gpu")), "")
        for k, v in (("gpu", gpu), ("ram", ram)):
            if v and not self.vars[k].get():
                self.auto[k] = v
                self.vars[k].set(v)

    # ---------- Einzelspieler oder Mehrspieler ----------
    GAME_MODES = {"single": "Einzelspieler", "multi": "Mehrspieler"}

    def mode_box(self, parent) -> ttk.Combobox:
        """Auswahl der Spielart. Gespeichert wird „single“ oder „multi“, angezeigt wird das Wort der gewählten Sprache."""
        box = ttk.Combobox(parent, state="readonly", width=14)
        box.bind("<<ComboboxSelected>>", lambda e: self._mode_chosen(box))
        self._mode_boxes.append(box)
        return box

    def _mode_chosen(self, box: ttk.Combobox):
        self._auto_mode = False
        self.vars["game_mode"].set(list(self.GAME_MODES)[box.current()])

    def _mode_shown(self):
        """Nach jeder Änderung und nach einem Sprachwechsel."""
        mode = self.vars["game_mode"].get()
        for box in self._mode_boxes:
            box.configure(values=[tr(x) for x in self.GAME_MODES.values()])
            box.set(tr(self.GAME_MODES.get(mode, "")))
        self.preview()

    def guess_mode(self, info: rp.SaveInfo):
        """Vorbelegen aus dem Spielstand. Was selbst gewählt ist, bleibt."""
        if info.game_mode and (self._auto_mode or not self.vars["game_mode"].get()):
            self.vars["game_mode"].set(info.game_mode)
            self.auto["game_mode"] = info.game_mode
            self._auto_mode = True

    @property
    def multiplayer(self) -> bool:
        return self.vars["game_mode"].get() == "multi"

    # ---------- Hilfen ----------
    def edit_title(self):
        """Eingabe in den Titel, alles markiert: Tippen ersetzt ihn, die Pfeiltasten ändern ihn."""
        e = self.entries["title"]
        e.focus_set()
        e.selection_range(0, "end")
        e.icursor("end")

    @staticmethod
    def _placeholder(w, var: tk.StringVar, text: str):
        """Grauer Hinweistext im leeren Feld – verschwindet beim Hineinklicken, wird nie Teil des Werts."""
        lbl = ttk.Label(w, text=text, style="Hint.TLabel", cursor="xterm")

        def upd(*_):
            try:
                focused = w.focus_get() is w
            except (KeyError, tk.TclError):
                focused = False
            if var.get() or focused:
                lbl.place_forget()
            else:
                lbl.place(x=max(5, w._root().look.radius + 2), rely=0.5, anchor="w")      # nicht auf die runde Ecke
        var.trace_add("write", upd)
        w.bind("<FocusIn>", upd, add="+")
        w.bind("<FocusOut>", upd, add="+")
        lbl.bind("<Button-1>", lambda e: (w.focus_set(), upd()))
        lbl.bind("<<ThemeChanged>>", upd)
        w.after_idle(upd)
        return lbl

    def _remove(self, lst: tk.Listbox, items: list):
        self.shots_own = self.shots_own or items is self.shots and bool(lst.curselection())
        for i in reversed(lst.curselection()):
            lst.delete(i)
            items.pop(i)
        self.look_for_uploads()
        self.preview()
        self.app.sync_files()

    def refresh_logs(self):
        d = Path(self.app.cfg.get("log_dir", ""))
        opts = []
        if (d / "error.log").is_file():
            opts.append("error.log (" + tr("aktuell") + ")")
        if (d / "backup").is_dir():
            opts += [f"backup/{p.name}" for p in sorted((d / "backup").glob("error_*.log"), reverse=True)[:15]]
        self.cmb_log.configure(values=opts)
        if opts and not self.cmb_log.get():
            self.cmb_log.set(opts[0])

    # ---------- Absturzbericht von Stellaris ----------
    def crash_row(self, parent, after) -> ttk.Frame:
        """Zu sehen nur, wenn es um einen Absturz oder Grafikfehler geht oder schon einer angehängt ist."""
        row = ttk.Frame(parent)
        ttk.Button(row, text="💥 Stellaris-Absturz anhängen …", command=self.pick_crash).pack(side="left")
        lbl = ttk.Label(row)
        drop = tip(ttk.Button(row, text="✕", width=3, command=self.drop_crash), "Absturzbericht aus diesem Fall entfernen.")
        chk = ttk.Checkbutton(row, text="Es gibt keinen Absturzbericht", variable=self.var_no_crash, command=self._crash_changed)
        self._crash_rows.append((row, after, lbl, drop, chk))
        return row

    def crash_need(self) -> str:
        """must = Absturz, may = könnte helfen, leer = geht es hier nicht darum."""
        if any(t.casefold().startswith("crash") for t in self.chosen_tags()) or self.kind == "crash" and self.tags is None:
            return "must"
        return "may" if self.var_hw.get() or self.kind == "graphics" or gamecrash.attached(self.files) else ""

    def _show_crash(self):
        need, have = self.crash_need(), gamecrash.attached(self.files)
        for row, after, lbl, drop, chk in self._crash_rows:
            if not need:
                row.pack_forget()
                continue
            for w in (lbl, drop, chk):
                w.pack_forget()
            if have:
                lbl.configure(text="✓ " + ", ".join(time.strftime("%d.%m.%Y, %H:%M", time.localtime(gamecrash.when(p.name))) for p in have))
                lbl.pack(side="left", padx=(8, 4))
                drop.pack(side="left")
            elif need == "must" or self.var_no_crash.get():
                chk.pack(side="left", padx=8)
            if not row.winfo_manager():
                row.pack(fill="x", pady=(4, 0), after=after)

    def _crash_changed(self):
        self.preview()
        if self.app.mode == "anfaenger" and self.app.beginner.step == 2:
            self.app.beginner._show_report()

    def pick_crash(self):
        found = gamecrash.listed(Path(self.app.cfg.get("log_dir") or "?"))
        if not found:
            self._tell("Stellaris-Absturz", "Es gibt keinen Absturzbericht von Stellaris. Gesucht wurde im Ordner „crashes“ neben dem Ordner „logs“.")
            return None
        times = []
        for p in self.saves:
            try:
                times.append(self._own_copy(p).stat().st_mtime)
            except OSError:
                pass
        return gamecrash.Window(self.app, found, times)

    def add_crash(self, path: Path):
        """Je Fall einer: Ein anderer ersetzt den bisherigen."""
        self.files = [p for p in self.files if not gamecrash.attached([p])] + [path]
        self.var_no_crash.set(False)
        self._crash_changed()

    def drop_crash(self):
        self.files = [p for p in self.files if not gamecrash.attached([p])]
        self._crash_changed()
        self.app.save_case()

    def use_log(self, path: Path):
        """Dieses error.log anhängen (Fall aus dem Reiter Log-Fehler)."""
        self.refresh_logs()
        want = f"backup/{path.name}" if path.parent.name == "backup" else "error.log"
        self.cmb_log.set(next((v for v in self.cmb_log.cget("values") if str(v).startswith(want)), self.cmb_log.get()))
        self.var_log.set(True)

    def _log_needles(self) -> list[str]:
        app = self.app
        desc = app.txt_desc.get("1.0", "end")
        needles = bugsearch.find_event_ids(desc + " " + self.vars["recent_event"].get())
        needles += [h.key for h in getattr(app, "bug_hits", []) if h.art in ("Event", "Objekt")]
        return list(dict.fromkeys(needles))

    def _game_log_excerpt(self) -> str:
        """Zwischengespeichert: game.log ist groß, die Vorschau wird bei jedem Tastendruck neu gebaut."""
        if not self.var_glog.get():
            self.var_glog_info.set("")
            return ""
        d = Path(self.app.cfg.get("log_dir", ""))
        needles = tuple(self._log_needles())
        try:
            mt = (d / "game.log").stat().st_mtime
        except OSError:
            mt = 0.0
        if self._glog_cache[:2] != (needles, mt):
            text = logs.game_log_excerpt(d, list(needles)) if needles else ""
            self._glog_cache = (needles, mt, text)
        text = self._glog_cache[2]
        n = sum(1 for l in text.splitlines() if l and not l.startswith(("=====", "…")))
        self.var_glog_info.set(f"({n} Zeilen)" if text else "(keine passenden Zeilen)" if needles
                               else "(kein Event im Fall)")
        return text

    # ---------- Derselbe Spielstand in einem gemeldeten Fall ----------
    def _own_copy(self, p: Path) -> Path:
        """Die Kopie im Fallordner: der Stand beim Anhängen. Autosaves überschreibt das Spiel."""
        case = self.app.case_id(create=False)
        return self.app.files.copies(case).get(str(p), p) if case else p

    def look_for_uploads(self):
        """Steckt ein angehängter Spielstand schon in einem Beitrag? Verglichen wird der Inhalt."""
        app, own = self.app, self.app.case_id(create=False)
        reported = {c.id: c for c in app.known_cases if c.id != own and not c.kind and c.status not in cs.UNSENT and cs.DISCORD_LINK.fullmatch(c.link)
                    and (not c.edition or c.edition == (self.edition or app.edition))}          # das Beta-Forum sieht nicht jeder
        self.known_saves = {}
        for p in self.saves if reported else []:
            if c := next((reported[i] for i in app.files.cases_with(self._own_copy(p)) if i in reported), None):
                self.known_saves[p] = (c, self._first_post(c, p))
        self.save_links = {p: link for p, link in self.save_links.items() if p in self.saves}
        self._show_uploads()

    def _first_post(self, c: cs.Case, p: Path) -> str:
        """Verweist jener Fall selbst schon weiter, zählt der Beitrag, in dem die Datei wirklich hängt."""
        try:
            links = json.loads(c.file.read_text(encoding="utf-8"))["bugreport"].get("save_links") or {}
            for src, link in links.items():
                if cs.DISCORD_LINK.fullmatch(link) and casefiles.same(self.app.files.copies(c.id).get(src, Path(src)), self._own_copy(p)):
                    return link
        except (OSError, ValueError, KeyError, AttributeError, TypeError):
            pass
        return c.link

    def _show_uploads(self):
        if not self.known_saves and not self.save_links:
            self.chk_upload.pack_forget()
            self.lbl_upload.pack_forget()
            return
        titles = list(dict.fromkeys(c.title[:50] for c, _ in self.known_saves.values()))
        self.chk_upload.configure(text=f"Nicht hochladen, nur verlinken: Derselbe Spielstand hängt schon an „{titles[0]}“" if titles else
                                  "Nicht hochladen, nur verlinken: Derselbe Spielstand hängt schon an einem Beitrag")
        self.var_upload.set(bool(self.save_links))
        self.chk_upload.pack(fill="x", pady=(2, 0), after=self._att_row)
        if self.save_links:
            self.lbl_upload.pack(fill="x", padx=(24, 0), after=self.chk_upload)
        else:
            self.lbl_upload.pack_forget()

    def _link_saves(self):
        self.save_links = ({p: link for p, (_, link) in self.known_saves.items()} or self.save_links) if self.var_upload.get() else {}
        self.app.save_case()
        self.preview()
        self._show_uploads()

    def _log_path(self) -> Path | None:
        if not self.var_log.get() or not self.cmb_log.get():
            return None
        d = Path(self.app.cfg.get("log_dir", ""))
        sel = self.cmb_log.get()
        return d / "error.log" if sel.startswith("error.log") else d / sel

    def add_save(self, p: Path):
        if p in self.saves:
            return
        info = rp.read_save(p)
        self.saves.append(p)
        self.lst_saves.insert("end", f"{p.name}  ·  {info.empire}  ·  {info.date}  ·  {info.size_mb} MB")
        if not self.vars["empire"].get():
            self.vars["empire"].set(info.realm)
            self.auto["empire"] = info.realm
        if not self.vars["year"].get():
            self.vars["year"].set(info.year)
            self.auto["year"] = info.year
        self.guess_mode(info)
        if not self.vars["game_version"].get() and info.version:
            self.vars["game_version"].set(info.version.split()[-1])
            self.auto["game_version"] = info.version.split()[-1]
        self.look_for_uploads()
        copy = self.app.files.base in p.parents         # im Fallordner fehlen die älteren Spielstände der Kampagne
        if not copy and (not self.vars["save_start_version"].get() or getattr(self, "_auto_start", False)):
            start = vs.version_at(Path(self.app.var_mod.get()), vs.campaign_start_time(p))
            if self.app.edition == locate.PUBLIC:       # Steam merkt sich nicht, wann welche Version da war
                if self.app.mode != "anfaenger":
                    self.app.var_info.set("„Spielstand begonnen mit“ lässt sich bei der öffentlichen Fassung nicht ermitteln. "
                                          "Wenn du es weißt, trag es bitte ein.")
            elif start:
                self.vars["save_start_version"].set(start)
                self.auto["save_start_version"] = start
                self._auto_start = True
                self.app.var_info.set(f"Savegame-Start-Version {start} (Kampagne begonnen um "
                                      f"{vs.fmt(vs.campaign_start_time(p))}, laut Git-Verlauf)")
            elif not vs.reflog(Path(self.app.var_mod.get())):
                self.app.var_info.set("Im Mod-Ordner steht nicht, wann welche Version da war. Bitte „Spielstand begonnen mit“ von Hand wählen.")
            else:
                self.app.var_info.set("Startversion unbekannt (Kampagne älter als dein Klon) – bitte von Hand.")
        self.app.sync_files()
        self.preview()

    def add_newest_save(self):
        newest = rp.newest_saves(self.app.save_root, 1)
        if newest:
            self.add_save(newest[0])
        else:
            messagebox.showinfo("Spielstand", f"Keine Spielstände gefunden in\n{self.app.save_root}")

    def pick_saves(self):
        for p in filedialog.askopenfilenames(initialdir=str(self.app.save_root), filetypes=[("Spielstand", "*.sav")]):
            self.add_save(Path(p))

    def add_shot(self, p: Path):
        if p.is_file() and p not in self.shots:
            self.shots.append(p)
            self.lst_shots.insert("end", p.name)
            self.preview()
            self.app.sync_files()

    def pick_shots(self):
        for p in filedialog.askopenfilenames(filetypes=[("Bilder", "*.png *.jpg *.jpeg *.webp")]):
            self.shots_own = True
            self.add_shot(Path(p))

    def shot_from_bug(self):
        for img in self.app.images:
            self.add_shot(img)
        if not self.app.images:
            messagebox.showinfo("Screenshot", "In der Fehlersuche ist kein Bild angehängt.")

    def bring_shots(self):
        """Bilder der Fehlersuche kommen von selbst, auch später angehängte, bis jemand die Liste hier selbst ändert. So kommt Entferntes nicht wieder.
        Gemeldetes bleibt, wie es ist."""
        before = len(self.shots)
        if self.shots_own or self.status not in cs.UNSENT or self.app.batch:
            return
        for img in list(self.app.images):
            self.add_shot(img)
        if n := len(self.shots) - before:
            self.app.var_info.set("1 Bild aus der Fehlersuche übernommen. ✕ nimmt es nur aus dem Bericht." if n == 1 else
                                  f"{n} Bilder aus der Fehlersuche übernommen. ✕ nimmt sie nur aus dem Bericht.")

    def typed(self) -> dict[str, str]:
        """Felder mit eigenem Inhalt. Was das Werkzeug von selbst eingetragen hat, zählt nicht."""
        return {k: v.get().strip() for k, v in self.vars.items() if v.get().strip() and v.get() != self.auto.get(k)}

    def clear_clicked(self):
        """Der Stand davor bleibt gespeichert, bis wieder etwas eingetragen wird."""
        self.app.autosave.flush()
        own = self.shots_own or bool(self.shots)
        self.clear()
        self.shots_own = own                            # derselbe Fall: Geleertes füllt sich nicht von selbst wieder
        self.app.autosave.mark()

    def clear(self):
        for k, v in self.vars.items():
            if k not in ("save_start_version", "map", "mod_version", "game_version"):
                v.set("")
        for t in self.txt.values():
            t.delete("1.0", "end")
        self.saves.clear(); self.lst_saves.delete(0, "end")
        self.save_links, self.known_saves = {}, {}
        self._show_uploads()
        self.shots.clear(); self.lst_shots.delete(0, "end")
        self.shots_own = False
        self.var_tested.set(False)
        self.files.clear()
        self.var_no_crash.set(False)
        self._auto_start = self._auto_mode = self._hw_filled = False
        self.hw_own = None
        self.edition = ""
        self.kind, self.unfolded, self.tags = "", False, None
        self.auto = {k: v.get() for k, v in self.vars.items() if v.get()}       # bleibt vom vorigen Bericht stehen
        self._show_cells(fresh=True)
        self.preview()

    def system_here(self) -> str:
        """Betriebssystem dieses PCs, einmal ermittelt."""
        if self._system is None:
            game = Path(self.app.var_game.get())
            self._system = osinfo.detect(game if game.is_dir() else None)
        return self._system

    def store_here(self) -> str:
        """Laden, aus dem Stellaris stammt, einmal je Spielordner ermittelt."""
        game = self.app.var_game.get()
        if self._store is None or self._store[0] != game:
            logs = Path(self.app.cfg.get("log_dir") or "?")
            self._store = game, locate.store(Path(game) if game else None, logs.parent if logs.is_dir() else None)
        return self._store[1]

    def _chosen(self, key: str):
        if key == "mod_version":
            self.edition = self.app.edition             # die Liste zeigt die Versionen der eingestellten Fassung
        elif key == "gpu":
            self.app.set_option("gpu", self.vars["gpu"].get().split(",")[0])
        self.preview()

    def fill_auto(self):
        """Versionen automatisch eintragen."""
        app = self.app
        if not self.vars["mod_version"].get():
            if settings.folder_ok(app.var_mod.get(), "localisation"):      # ohne die Mod auf diesem Rechner wählt der Tester die Fassung selbst
                self.edition = app.edition
            self.vars["mod_version"].set(rp.mod_hash(app.version))
            self.auto["mod_version"] = self.vars["mod_version"].get()
        elif not self.edition and app.version and self.vars["mod_version"].get() == rp.mod_hash(app.version):
            self.edition = app.edition                  # Fall aus einer älteren Version des Werkzeugs
        if not self.vars["game_version"].get():
            self.vars["game_version"].set(rp.game_version(Path(app.var_game.get())))
            self.auto["game_version"] = self.vars["game_version"].get()
        here = self.system_here()
        if not self.vars["system"].get():
            self.vars["system"].set(here)
            self.auto["system"] = here
        self.combos["system"].configure(values=list(dict.fromkeys([x for x in (here, *osinfo.CHOICES) if x])))
        if not self.vars["store"].get() and (shop := self.store_here()):
            self.vars["store"].set(shop)
            self.auto["store"] = shop
        self.combos["store"].configure(values=locate.STORES)
        versions = vs.recent_versions(Path(app.var_mod.get()), 6)
        vals = [h for h, _ in versions]
        self.combos["mod_version"].configure(values=vals)
        self.combos["save_start_version"].configure(values=vals)
        self._version_dates = dict(versions)
        areas = app.cfg.get("zustaendig", {})
        self.combos["area"].configure(values=[f"{k} ({v})" for k, v in areas.items()] + ["unknown"])
        self.combos["map"].configure(values=self.MAPS)

    # ---------- Speichern / Laden (Fälle) ----------
    def export(self) -> dict:
        return {"vars": {k: v.get() for k, v in self.vars.items()}, "edition": self.edition, "hardware": self.hw_own, "kind": self.kind, **({} if self.tags is None else {"tags": self.tags}),
                **({"no_crash": True} if self.var_no_crash.get() else {}),
                "txt": {k: t.get("1.0", "end").strip() for k, t in self.txt.items()},
                "tested": self.var_tested.get(), "saves": [str(p) for p in self.saves], "save_links": {str(p): link for p, link in self.save_links.items() if p in self.saves},
                "shots": [str(p) for p in self.shots], "shots_own": self.shots_own, "files": [str(p) for p in self.files],
                "german": self._before_tr or {}}

    def import_(self, d: dict, images: list[str] | None = None, fixed: bool = False):
        """images: Bilder der Fehlersuche, wie sie im Fall stehen. fixed: schon gemeldet, dann bleibt leer, was leer ist (siehe casereport.py)."""
        self.clear()
        self.auto = {}
        german = d.get("german")
        self.keep_german({("title_en" if k == "title" else k): ("" if k == "title" else v) for k, v in german.items()} if isinstance(german, dict) else None)
        self.edition = d.get("edition", "") if d.get("edition", "") in rp.EDITIONS else ""
        self.hw_own = d["hardware"] if isinstance(d.get("hardware"), bool) else None
        self.var_hw.set(bool(self.hw_own))                  # sonst gälte noch der Haken des vorigen Falls. Ohne eigene Wahl entscheidet gleich _hw_look
        self._hw_filled = fixed or any(d.get("vars", {}).get(k) for k in ("gpu", "ram"))      # der PC, auf dem gespielt wurde
        self.tags = cs.tags_of(d)
        for k, v in d.get("vars", {}).items():
            if k in self.vars:
                self.vars[k].set(v)
        for k, v in zip(("title", "title_en"), cs.titles(d)):       # vor 1.83.0 gab es nur einen
            self.vars[k].set(v)
        for k, v in d.get("txt", {}).items():
            if k in self.txt:
                self._set(self.txt[k], v)
        self.var_tested.set(bool(d.get("tested")))
        for p in d.get("saves", []):
            if (f := self.app.kept(p)).is_file():
                self.add_save(f)
                links = d.get("save_links")
                if isinstance(links, dict) and cs.DISCORD_LINK.fullmatch(str(links.get(p, ""))):
                    self.save_links[f] = links[p]
        if fixed:                                            # ein Spielstand füllt sonst Reich, Jahr und Spielart nach
            for k, v in ({k: "" for k in self.vars} | {k: v for k, v in d.get("vars", {}).items() if k in self.vars} | dict(zip(("title", "title_en"), cs.titles(d)))).items():
                if self.vars[k].get() != v:
                    self.vars[k].set(v)
        self._show_uploads()
        for p in d.get("shots", []):
            self.add_shot(self.app.kept(p))
        self.shots_own = cs.shots_own(d, images or [])
        self.files = [Path(p) for p in d.get("files", []) if guard.there(p)]
        self.var_no_crash.set(d.get("no_crash") is True)
        self.set_kind(d.get("kind", ""))

    # ---------- Übernahme aus der Fehlersuche ----------
    def from_bugsearch(self):
        app = self.app
        self.fill_auto()
        desc = bugsearch.split_task(app.txt_desc.get("1.0", "end").strip())[0]
        own = desc.split("— Aus Screenshot gelesen —")[0].strip()
        m = re.search(r"^TITEL:\s*(.+)$", desc, re.M)
        ev = re.search(r"^EVENT-ID:\s*([A-Za-z]\w*\.\d+)", desc, re.M)
        if ev:
            self.vars["recent_event"].set(ev.group(1))
        if not self.vars["title"].get().strip() and (title := bugsearch.guess_title(desc, app.var_terms.get())):       # nie nur ein Datum
            self.vars["title"].set(title)
            self.auto["title"] = title
        if m and not self.vars["what_where"].get():
            self.vars["what_where"].set(f"Fenster „{m.group(1).strip(' .')}“")
        self._set(self.txt["problem"], own or self._problem_from_screen(desc))
        facts = getattr(app, "_bug_facts", []) or []
        fact_txt = ("Gesicherter Befund (automatischer Abgleich, keine KI):\n" +
                    "\n".join(f"- {f}" for f in facts)) if facts else ""
        if not app.expert:                                   # der Befund ist deutsch, und hier übersetzt ihn niemand. Er bleibt unter „Fundstellen“
            fact_txt = ""
        if fact_txt:
            self._set(self.txt["cause"], fact_txt)
        analysis = getattr(app, "_last_bug_analysis", "")
        if analysis:
            de, en = app_split(analysis)
            cause = re.search(r"#+\s*Ursache\s*(.*?)(?=^#+\s|\Z)", de, re.S | re.M)
            fix = re.search(r"#+\s*Lösung\s*(.*?)(?=^#+\s|\Z)", de, re.S | re.M)
            note = {"TEILWEISE": "\n(Cross-check: only partially confirmed – root cause still open.)",
                    "KORRIGIERT": "\n(Corrected by a second AI, not yet tested in game.)",
                    "WIDERLEGT": "\n(Cross-check: REFUTED – do not report as is.)"}.get(
                getattr(app, "_verdict", ""), "")
            self._set(self.txt["cause"], "\n\n".join(x for x in (fact_txt, (cause.group(1).strip() if cause
                                                                           else de.strip()) + note) if x))
            if fix:
                self._set(self.txt["fix"], fix.group(1).strip())
            # Kurzfassung der KI nur als Vorschlag in ein leeres Feld, nie bei widerlegter Analyse
            idea = bugsearch.summary_of(analysis)
            if idea and getattr(app, "_verdict", "") != "WIDERLEGT" and self.txt["summary"].get("1.0", "end").strip() in ("", self._idea):
                self._idea = idea
                self._set(self.txt["summary"], idea)
        for img in app.images:
            self.add_shot(img)
        if not self.saves and not self._text_issue():       # für einen falschen Text braucht niemand den Spielstand
            self.add_newest_save()
        if not self.vars["area"].get():
            files = [h.file for h in getattr(app, "bug_hits", [])[:8]]
            self.vars["area"].set(rp.guess_area(files, app.cfg.get("zustaendig", {})))
        self.preview()
        self._step = 0
        app.jlog("Bugreport aus Fehlersuche übernommen", files={"bugreport_entwurf.json": json.dumps(
            self.export(), ensure_ascii=False, indent=1)})
        app.save_case()
        if english.model(app) and ais.local(ais.pick(app, ais.LOCAL)):      # eine KI, die etwas kostet, fragt nie von selbst
            self.translate(own_title="title_en" in self.typed())    # Forum ist englisch -> gleich übersetzen

    @staticmethod
    def _problem_from_screen(desc: str) -> str:
        """Kurze Problembeschreibung aus dem vom Bildmodell gelesenen Block statt des ganzen Rohtextes."""
        def field(name: str) -> str:
            m = re.search(rf"^{name}:\s*(.*?)(?=^[A-ZÄÖÜ\-]{{4,}}:|\Z)", desc, re.S | re.M)
            v = m.group(1).strip() if m else ""
            return "" if v.lower().strip(" .") in ("keine", "none", "") else v
        title, text, odd, key = field("TITEL"), field("TEXT"), field("AUFFÄLLIG"), field("SCHLÜSSEL")
        if not (title or text or odd):
            return desc
        out = []
        if title:
            out.append(f"Fenster „{title}“" + (f" (Schlüssel {key})" if key else "") + ":")
        if odd:
            out.append(odd)
        if text:
            out.append(f"Angezeigter Text: „{text if len(text) <= 300 else text[:300] + ' …'}“")
        return "\n".join(out)

    @staticmethod
    def _set(t: tk.Text, s: str):
        t.delete("1.0", "end")
        t.insert("1.0", s)

    # ---------- Übersetzen (lokal) ----------
    def keep_german(self, fields: dict | None):
        """Fassung vor der Übersetzung. Sie gehört zum Fall, sonst holte der Knopf den Text eines anderen zurück."""
        self._before_tr = fields or None
        self.btn_undo_tr.configure(state="normal" if fields else "disabled")

    def undo_translation(self):
        """Stellt die Felder wieder her, wie sie vor der letzten Übersetzung waren."""
        if self._before_tr:
            for k, v in self._before_tr.items():
                if k in self.txt:
                    self._set(self.txt[k], v)
                else:
                    self.vars[k].set(v)
            self.keep_german(None)
            self.app.var_info.set("Deutsche Fassung wiederhergestellt.")
            self.preview()

    def translate(self, own_title: bool = False, engine: str = ""):
        """Der Titel bleibt, wie er ist, seine Übersetzung kommt in das Feld für das Forum.
        engine: diese KI, leer = die übliche. own_title: Dort steht schon etwas Getipptes, das wird nicht ungefragt ersetzt. Beim Klick auf „🌐 Felder ins Englische“ schon."""
        app = self.app
        if app._beside and app.hindered() or not level.asked(app, "🌐 Felder ins Englische (lokal)"):      # die lokale KI arbeitet schon
            return
        raw = {k: self.vars[k].get() for k in ("title", "what_where", "recent_action", "map") if k != "title" or not own_title}
        raw.update({k: self.txt[k].get("1.0", "end").strip() for k in ("summary", "problem", "cause", "fix")})
        if "title" in raw:
            raw["title_en"] = self.vars["title_en"].get()    # nur gemerkt, für „Deutsch zurück“
        store: list[str] = []
        marks: dict[str, list[str]] = {}
        fields = {}
        for k, v in raw.items():
            masked = english.mask(v, store)
            if not english.worth(masked) or v.strip() in (*self.MAPS, self._idea):
                continue                       # nur Code/Spieltext oder feste Auswahl -> bleibt wie es ist
            if k == "title_en":
                continue
            fields[k] = masked
            marks[k] = english.marks(masked)
        if not fields:
            refuse.why(app, "Nichts zu übersetzen – Code und Spieltexte in „…“ bleiben bewusst deutsch.")
            return
        engine = engine or ais.pick(app, ais.LOCAL)
        if engine and not ais.local(engine):
            case, busy = app.case_id(), app._busy
            if busy:
                app.hindered()
                return
            self.btn_tr.configure(state="disabled")
            free = lambda: self.btn_tr.configure(state="normal")
            if not english.far(app, engine, fields, lambda out: app.q.put(("for_case", (case, "translated", (out, raw, marks, store)))), free):
                free()
            return
        model = app.model()
        case = app.case_id()                       # dorthin kommt die Übersetzung, auch wenn dann ein anderer Fall offen ist
        self.btn_tr.configure(state="disabled")
        app.var_info.set(f"Übersetze Bugreport mit {model} …")

        def work():
            try:
                out = english.ask(app.cfg, model, app._abilities.get(model, ()), fields)
                app.q.put(("for_case", (case, "translated", (out, raw, marks, store))))
            except Exception as exc:  # noqa: BLE001
                err = str(exc)        # exc gibt es nach dem except-Block nicht mehr
                app.q.put(("callback", lambda: self._translation_failed(err)))
        threading.Thread(target=work, daemon=True).start()

    def _translation_failed(self, err: str):
        self.btn_tr.configure(state="normal")
        if self.app.batch:                                  # dort wartet niemand auf einen Klick
            self.app.var_info.set(f"Übersetzen fehlgeschlagen: {err}")
        else:
            messagebox.showerror("Übersetzen", f"Fehlgeschlagen: {err}")

    def _apply_translation(self, out: dict, raw: dict, marks: dict, store: list):
        """raw: die Felder, wie sie beim Start waren. Was seitdem geändert wurde, bleibt stehen."""
        skipped, now = [], {k: t.get("1.0", "end").strip() for k, t in self.txt.items()} | {k: v.get() for k, v in self.vars.items()}
        for k, tokens in marks.items():
            if now[k] != raw[k] or k == "title" and now["title_en"] != raw["title_en"]:
                skipped.append(k)
                continue
            val = english.unmask(out.get(k), tokens, store)
            if not val:                        # nichts geliefert oder geschützte Teile verändert -> Original behalten
                skipped.append(k)
                continue
            if k in self.txt:
                self._set(self.txt[k], val)
            else:
                self.vars["title_en" if k == "title" else k].set(val)
        self.btn_tr.configure(state="normal")
        self.keep_german({k: now[k] for k in raw if k != "title"})
        self.app.jlog("Bugreport übersetzt", meta={"nicht übersetzt": ", ".join(skipped)},
                      files={"uebersetzung_antwort.json": json.dumps(out, ensure_ascii=False, indent=1)})
        names = dict(self.FIELDS) | {"summary": "Kurzfassung", "problem": "Problem", "cause": "Ursache", "fix": "Lösung"}
        self.app.var_info.set("Bugreport übersetzt – Code und Spieltexte in „…“ unverändert. Bitte gegenlesen."
                              + (f" Nicht übersetzt (bitte von Hand): {', '.join(names.get(k, k) for k in skipped)}"
                                 if skipped else ""))
        self.preview()
        self.app.save_case()

    # ---------- Vorschau und Paket ----------
    def build(self) -> rp.Report:
        v = {k: var.get().strip() for k, var in self.vars.items()}
        for k in ("save_start_version", "map"):
            if k == "map" or self.app.edition == locate.BETA:
                self.app.cfg[f"rep_{k}"] = v[k]
        log = self._log_path()
        ex = self._game_log_excerpt()
        excerpts = {"game_log_excerpt.txt": ex} if ex else {}
        saves = {p: self._own_copy(p) for p in self.saves}      # hochgeladen wird der Stand beim Anhängen, nicht ein inzwischen überschriebener Autosave
        texts = {k: t.get("1.0", "end") for k, t in self.txt.items()}
        return casereport.compose(v, texts, self.var_hw.get(), edition=self.edition, excerpts=excerpts, boxed=self.var_boxed.get(), short=self.var_short.get(),
                         fix_tested=self.var_tested.get(), saves=list(saves.values()), save_links={saves[p]: link for p, link in self.save_links.items() if p in saves}, screenshots=list(self.shots),
                         logs=[log] if log else [], files=list(self.files),
                         unproven=self.app.unproven, guessed=self._guessed(cs.private(texts["cause"])), no_crash=self.var_no_crash.get() and self.crash_need() == "must" and not gamecrash.attached(self.files))

    def _text_issue(self) -> bool:
        """Reiner Textfehler? Eine gewählte Fehlerart geht vor."""
        app = self.app
        return self.kind == "text" if self.kind else chain.is_text_issue(app.txt_desc.get("1.0", "end"), app.var_task.get(), app._bug_ctx_text)

    def preview(self):
        self._show_cells()
        self._hw_look()
        self._show_pc()
        self.show_tags()
        self._show_crash()
        r = self.build()
        self.var_full_title.set(r.full_title())
        n = len(r.title.strip()) + len(f"[{r.mod_version}] - ")
        title = f"Titel: {n}/{rp.TITLE_LIMIT} Zeichen"
        self.lbl_title.configure(text=title)
        self.var_search.set(r.search_words())
        self._parts = r.parts()
        import dataclasses
        left = rp.german_left(dataclasses.replace(r, boxed=False).body() + "\n" + r.title)   # Kasten nicht prüfen-blind
        p = self.app.pal
        needs = set(kinds.NEEDS[self.kind])
        if not self.kind and self._text_issue():
            needs.discard("save")                       # ein falscher Text steht in der Mod, dafür braucht niemand den Spielstand
        about = cs.case_names({"desc": self.app.txt_desc.get("1.0", "end"), "terms": self.app.var_terms.get(), "bugreport": {"vars": {k: v.get() for k, v in self.vars.items()}}})
        there = self.app.repo.like(set(about), self.link) if self.status in cs.UNSENT else None      # vor dem Melden: Kennt das Berichte-Repo es schon?
        light, notes = cs.checklist(r, left, self._earlier(), self.app.mode == "anfaenger", self.var_hw.get(), needs,
                                   self.crash_need() == "must" and not gamecrash.attached(self.files) and not self.var_no_crash.get(), self.app.expert)
        if there:
            notes, light = [*notes, f"Das Berichte-Repo kennt dazu schon Nr. {there['no']}: {there['title'][:80]} ({pullcase.REPO}/issues/{there['no']})"], "gelb" if light == "grün" else light
        head, colour = {"rot": ("● Noch nicht melden", "bad"), "gelb": ("● Kann raus, besser wäre mehr", "warn"),
                        "grün": ("● Vollständig, kann gemeldet werden", "ok")}[light]
        self.lbl_light.configure(text=head, foreground=p[colour])
        self.lbl_check.configure(text="\n".join(notes))
        self.row_nature.show(self.status in cs.UNSENT and nature.wanted(self.app), after=self.lbl_check)
        self.var_files.set("Weitere Anhänge: " + ", ".join(f.name for f in self.files) if self.files else "")
        if self.vars["save_start_version"].get() and self.vars["mod_version"].get() and \
                self.vars["save_start_version"].get() != self.vars["mod_version"].get():
            self.lbl_title.configure(text=title + " · Hinweis: Spielstand mit älterer Mod-Version begonnen")
        sep = "\n\n" + "─" * 30 + " nächste Nachricht " + "─" * 30 + "\n\n"
        self._set(self.txt_prev, sep.join(self._parts))
        for w in self.part_btns.winfo_children():
            w.destroy()
        self._part_buttons = []
        for i, part in enumerate(self._parts, 1):
            b = ttk.Button(self.part_btns, text=self._part_label(i),
                           command=lambda p=part, n=i: self.copy_part(p, n))
            self._part_buttons.append(b)
        self.lbl_parts.configure(text=f"{len(self._parts)} Nachrichten, Grenze {rp.DISCORD_LIMIT} Zeichen je Nachricht"
                                 if len(self._parts) > 1 else
                                 f"gekürzt – voller Bericht als {rp.DETAILS} im Anhang" if r.is_short() and r.summary.strip() else
                                 "gekürzt – bitte das Feld „Kurzfassung“ ausfüllen" if r.is_short() else "")
        self._flow_parts()
        self._update_step_label()

    @property
    def public(self) -> bool:
        """Gehört dieser Bericht ins öffentliche Forum?"""
        return (self.edition or self.app.edition) == locate.PUBLIC

    def open_forum(self):
        """Das Forum für Fehler, passend zur Fassung dieses Berichts."""
        self.show_post(self.forum_link())

    # ---------- Status und frühere Fälle ----------
    def _earlier(self) -> list:
        app = self.app
        case = {"desc": app.txt_desc.get("1.0", "end"), "terms": app.var_terms.get(), "bugreport": self.export(),
                "hits": [vars(h) for h in app.bug_hits], "log_ids": app._log_ids}
        return cs.earlier(cs.case_names(case), app.known_cases, app.case_id(create=False))

    def show_status(self):
        for box in self._mode_boxes:                    # Wörter in der gewählten Sprache
            box.configure(values=[tr(x) for x in self.GAME_MODES.values()])
            box.set(tr(self.GAME_MODES.get(self.vars["game_mode"].get(), "")))
        self.cmb_status.configure(values=self.states())
        self.cmb_status.set(cs.with_forum(self.status) if self.status else "")
        self.tip_status.text = cs.in_forum(self.status) or cs.forum_list()
        self.show_proof()

    def load_status(self, status: str, link: str):
        """Aus einem gespeicherten Fall. Alte Fälle haben keinen Status und bekommen auch keinen untergeschoben."""
        self.status, self._saved_link = status if status in cs.STATUS else "", link
        self.var_link.set(link)
        self.show_status()

    def report_link(self) -> str:
        no = followup.issue(self.app, self._saved_link, self.app._report)
        return f"{pullcase.REPO}/issues/{no}" if no else ""

    def open_report(self):
        if no := followup.issue(self.app, self._saved_link, self.app._report):
            postlink.report(self.app, no)

    def push_status(self):
        app = self.app
        if there := statuspush.pending(app, app.case_id(create=False), self.status, followup.issue(app, self._saved_link, app._report)):
            statuspush.show(app, there)

    def _allowed(self, may: bool):
        self._may = may
        self.show_repo()

    def ask_rights_again(self):
        """Eben hat sich jemand angemeldet."""
        self._may = None

    def show_repo(self):
        """Neben dem Beitrag in Discord: Steht der Fall auch im Berichte-Repo? Von selbst geht kein Fenster auf."""
        app = self.app
        forum = cs.DISCORD_LINK.fullmatch(self._saved_link) is not None
        no = followup.issue(app, self._saved_link, app._report) if self.status not in cs.UNSENT else 0
        on, lost = self.status not in cs.UNSENT and (forum or bool(no) or not outlets.discord()), vanished.gone(app, no)      # auch ohne Beitrag in Discord
        there = statuspush.pending(app, app.case_id(create=False), self.status, no)
        if there and self._may is None:                      # still nachsehen, ohne Rechte dort gibt es den Knopf nicht
            self._may = False
            statuspush.rights(app, signin.Account(), self._allowed)
        there = there if self._may else None
        self.row_whose.look()
        if (now := (on, forum, no, lost, there and there.theirs)) == self._repo_shown:
            return
        self._repo_shown = now
        for b in (self.btn_repo, self.btn_status, self.btn_undo, *self.btns_there):
            b.pack_forget()
        if not on:
            self.row_repo.pack_forget()
            return
        self.lbl_repo.configure(foreground=app.pal["warn"] if lost else "", text=f"⚠ {tr(f'Bericht Nr. {no} ist im Berichte-Repo gelöscht. Dorthin geht nichts mehr hinaus.')}" if lost else
                                followup.join(f"✓ Im Berichte-Repo (Nr. {no})" if no and not (forum and outlets.discord()) else f"✓ Im Forum und im Repo (Nr. {no})" if no else "Steht im Forum. Auch ins Berichte-Repo?", f"Im Repo steht „{tr(there.theirs)}“." if there else ""))
        report, post = self.btns_there
        for b in (*[report] * (not lost), *[post] * forum, self.btn_undo, *[self.btn_status] * bool(there)) if no else (self.btn_repo,):
            b.pack(side="right", padx=(6, 0))
        self.row_repo.pack(fill="x", pady=(4, 0), after=self._row_fresh)

    def show_after(self):
        """Was nach dem Melden weitergeht. Im Entwurf fehlt es: Neues gehört dort in den Bericht selbst."""
        self.show_repo()
        app, on = self.app, self.app.reported
        if on != bool(self.row_after.winfo_manager()):
            self.row_after.pack(fill="x", pady=(4, 0), after=self._row_fresh) if on else self.row_after.pack_forget()
        n = followup.count(app._adds, self._saved_link)
        text = tr(followup.button(n["adds"]))
        if self.btn_add.cget("text") != text:
            self.btn_add.configure(text=text)
        said = followup.unsent(n)
        if self.lbl_add.cget("text") != said:
            self.lbl_add.configure(text=said)

    # ---------- Unbestätigter Verdacht ----------
    def show_proof(self):
        app = self.app
        if not app.unproven:
            self.row_proof.pack_forget()
            return
        self.lbl_proof.configure(text=f"⚠ {tr(proof.SIGN)}. " + tr("Diesen Fund hat noch niemand bestätigt. Kopieren, Melden und „bereit“ sind bis dahin gesperrt." if app.held else "Du meldest ihn trotzdem. Ganz oben im Bericht steht, dass es ein unbestätigter Verdacht ist."),
                                 foreground=app.pal["warn"])
        self.btn_anyway.configure(state="normal" if app.held else "disabled")
        self.row_proof.pack(fill="x", pady=(4, 0), after=self._row_fresh)

    def _to_claude(self):
        app = self.app
        app.main.select(app.page_bug)
        app.var_review.set(True)
        far = ais.strong(app)
        if not far or ais.get(far).name not in app.REVIEWERS:
            refuse.why(app, ais.missing(far or ais.CLAUDE))
            return
        app.cmb_reviewer.current(app.REVIEWERS.index(ais.get(far).name))
        app._save_review_cfg()
        app.var_info.set(ais.say("Prüfer ist jetzt Claude. „Lokal analysieren“ starten: Bestätigt Claude die Ursache, ist der Fund bestätigt. Vor der Anfrage wirst du gefragt.", far))

    def _anyway(self):
        if messagebox.askyesno("Trotzdem melden", "Diesen Fund hat noch niemand bestätigt. Viele Funde der lokalen KI stimmen nicht, und die Entwickler müssten ihn umsonst prüfen.\n\n"
                               "Trotzdem melden? Ganz oben im Bericht steht dann, dass es ein unbestätigter Verdacht ist.", icon="warning", default="no"):
            self.app.prove(proof.ANYWAY)

    def _guessed(self, cause: str) -> bool:
        """Stammt die Ursache im Bericht aus einer Analyse, die niemand bestätigt hat?"""
        return casereport.guessed(cause, self.app._last_bug_analysis, self.app._result)

    def show_new_game(self):
        self.lbl_new_game.configure(text=newgame.advice(self.app.var_new_game.get(), self.vars["save_start_version"].get().strip(), rp.mod_hash(self.app.version)))

    @staticmethod
    def states() -> list[str]:
        """Alle Status, darunter die Meldung, die gar kein Fehler ist."""
        return [*(cs.with_forum(x) for x in cs.STATUS), "💡 " + tr("Kein Fehler, ein Vorschlag") + " …"]

    def _status_chosen(self, n: int):
        if n < len(cs.STATUS):
            self.set_status(cs.STATUS[n])
            return
        import digest
        self.show_status()                                   # der Status selbst ändert sich erst, wenn der Vorschlag angelegt ist
        digest.as_kind(self.app)

    def set_status(self, status: str):
        if status == "bereit" and not self.app.may_send():
            self.show_status()
            return
        self.status = status
        self.show_status()
        self.app.jlog("Status geändert", meta={"Status": status, "Link": self.link})
        self.app.save_case()
        self.app.glance_box.show(self.app.glance_box.data)   # ist er gemeldet, gilt ein anderer Rat
        self.app.var_info.set(f"Status des Falls: {status}")
        self.show_repo()

    @property
    def link(self) -> str:
        return self.var_link.get().strip()

    def link_entered(self):
        """Mit dem Link zum Beitrag ist der Fall gemeldet."""
        if self.link == self._saved_link:
            return
        if self.link and not cs.DISCORD_LINK.fullmatch(self.link) and not cs.REPORT_LINK.fullmatch(self.link):
            refuse.why(self.app, "Das ist kein Link zu einem Discord-Beitrag (https://discord.com/channels/…) – nicht gespeichert.")
            return
        app = self.app
        if app._belongs == whose.OTHER or not self.link and self._saved_link == app._report:      # diese Zuordnung kam nur vom alten Link
            app._report, app._sent, app._belongs = "", False, ""
        self._saved_link = self.link
        if self.link and self.tags is None and self.status in cs.UNSENT:
            self.tags = self.chosen_tags()              # mit diesen Tags steht er jetzt im Forum
        self.set_status("gemeldet" if self.link and self.status in cs.UNSENT else self.status)

    def open_link(self):
        self.show_post(self.link)

    def show_post(self, link: str, browser: bool | None = None, write: bool = False):
        """Beitrag in der Discord-App zeigen, ohne App im Browser. browser: None = wie in den Einstellungen. write: Dort soll gleich etwas geschrieben werden, ein Bericht geht dann auf GitHub auf."""
        if cs.DISCORD_LINK.fullmatch(link):
            app = self.app
            wanted = app.cfg.get(outlets.PLACE) == outlets.BROWSER if browser is None else browser
            why = "so gewählt" if wanted else winhelp.open_in_discord(link)
            if not why:
                app.activity.note("Discord", "Beitrag an die App übergeben")      # nie der Link
                refuse.tell(app, "Geöffnet in Discord. Ist dort nichts zu sehen, nimm den Browser. Den gibt es auch mit einem Rechtsklick auf den Knopf.", "↗ Im Browser öffnen", lambda: self.show_post(link, True))
                return
            fine = webbrowser.open(link)
            app.activity.note("Discord", f"Beitrag im Browser ({why}): {'geöffnet' if fine else 'ging nicht'}")
            if fine:
                app.var_info.set("Beitrag im Browser geöffnet.")
            else:
                refuse.why(app, "Der Browser ließ sich nicht öffnen.")
        elif no := postlink.number(link):
            postlink.report(self.app, no, write)
        else:
            refuse.why(self.app, "Kein Link zum Beitrag eingetragen. In Discord: Rechtsklick auf den Beitrag → Link kopieren.")

    def forum_link(self) -> str:
        return rp.FORUMS["public" if self.public else "beta"]

    def _part_label(self, i: int) -> str:
        return f"📋 {'Nachricht ' if len(self._parts) <= 6 else ''}{i} ({rp.msg_len(self._parts[i - 1])}/{rp.DISCORD_LIMIT})"

    def _flow_parts(self, width: int = 0):
        """Nachrichten-Knöpfe nebeneinander, bei zu wenig Platz in weiteren Zeilen."""
        width = width or self.part_btns.winfo_width()
        if width < 50 or not self._part_buttons:
            width = max(width, 700)
        x = row = col = 0
        for b in self._part_buttons:
            w = b.winfo_reqwidth() + 4
            if col and x + w > width:
                x, row, col = 0, row + 1, 0
            b.grid(row=row, column=0, sticky="w", padx=(x, 0), pady=1)
            x, col = x + w, col + 1

    # ---------- Schritt für Schritt ins Forum ----------
    def _steps(self) -> list[tuple[str, object]]:
        steps: list[tuple[str, object]] = [("Suchwörter (Duplikate prüfen)", self.var_search.get()),
                                           ("Titel", self.var_full_title.get())]
        for i, part in enumerate(self._parts, 1):
            steps.append((f"Nachricht {i}" + (" (erster Beitrag)" if i == 1 else " (als Antwort)"), part))
            if i == 1:
                steps.append(("Anhänge in die Zwischenablage legen", self.copy_attachments))
        return steps

    def _update_step_label(self):
        before = str(self.btn_step.cget("text"))
        self._write_step_label()
        if str(self.btn_step.cget("text")) != before:
            flow.free(self.btn_step.master)                  # der neue Text kann breiter sein

    def _write_step_label(self):
        steps, wait = self._steps(), self._wait
        if self._packing:
            self.btn_step.configure(text="⏳ Stelle die Anhänge zusammen …", state="disabled")
            return
        if self._step >= len(steps):
            self.btn_step.configure(text=f"✓ Alles kopiert – Tags anklicken: {tags.with_open(self.chosen_tags())}. Dann unten den Link eintragen", state="normal")
            return
        label = steps[self._step][0]
        verb = "" if callable(steps[self._step][1]) else "kopieren: "
        txt = f"▶ Schritt {self._step + 1}/{len(steps)} – {verb}{label}"
        self.btn_step.configure(text=(f"⏳ {wait} s Sperre im Forum – dann " + txt[2:]) if wait else txt,
                                state="disabled" if wait else "normal")

    def reset_steps(self):
        self._step = 0
        self._update_step_label()

    def next_step(self):
        if not self.app.may_send():
            return
        if self._wait or self._packing:                  # per Taste erreichbar, auch wenn der Knopf gesperrt ist
            return
        steps = self._steps()
        if self._step >= len(steps):
            if self.var_hotkey.get():                    # fertig: die Taste wieder freigeben
                self.hotkey_off()
            self.reset_steps()
            return
        label, what = steps[self._step]
        self._note = ""
        if callable(what):
            at = self._step

            def after(ok: bool):
                if ok and self._step == at:              # inzwischen „von vorn“: dabei bleibt es
                    self._advance(label)
                else:
                    self._show_bubble("", label)
            what(after)
            return
        self.app.copy_str(what)
        self.app.var_info.set(f"Kopiert: {label} – jetzt in Discord einfügen (Strg + V).")
        self._advance(label)

    def _advance(self, label: str):
        steps = self._steps()
        self._step += 1
        # Ab der zweiten Nachricht gilt die Sperre (Slowmode) des Forums
        nxt = steps[self._step][0] if self._step < len(steps) else ""
        wait = int(self.app.cfg.get("discord_slowmode_s", 6)) if nxt.startswith("Nachricht") and \
            not nxt.startswith("Nachricht 1") else 0

        def tick(left):
            self._wait = max(left, 0)
            self._update_step_label()
            self._show_bubble(label, nxt)
            if left > 0:
                self.app.after(1000, lambda: tick(left - 1))
        tick(wait)

    def copy_part(self, part: str, n: int):
        """Kopiert Nachricht n; die nächste wird erst nach der Sperrzeit des Forums freigegeben."""
        if not self.app.may_send():
            return
        self.app.copy_str(part)
        wait = int(self.app.cfg.get("discord_slowmode_s", 6))
        if n < len(self._part_buttons) and wait > 0:
            nxt = self._part_buttons[n]
            nxt.configure(state="disabled")

            def tick(left):
                if not nxt.winfo_exists():
                    return
                if left <= 0:
                    nxt.configure(state="normal", text=self._part_label(n + 1))
                    return
                nxt.configure(text=f"⏳ {left} s")
                self.app.after(1000, lambda: tick(left - 1))
            tick(wait)

    def copy_attachments(self, then=lambda ok: None):
        """Paket erstellen und alle Dateien daraus in die Zwischenablage legen. then(hat es geklappt?) kommt danach."""
        self._make_package(lambda made: then(bool(made) and self._copy_files(*made)))

    def _copy_files(self, folder: Path, r: rp.Report, big: list[str]) -> bool:
        files = rp.attachments(folder)
        if not files:
            self.app.var_info.set("Keine Anhänge in diesem Bericht – weiter mit dem nächsten Schritt.")
            return True
        if not winhelp.copy_files(files[:rp.MAX_FILES], self.app.winfo_id()):
            self.app.var_info.set("Zwischenablage nicht verfügbar – Dateien bitte aus dem Ordner ziehen.")
            self._open(folder)
            return True
        self.app.var_info.set(f"{min(len(files), rp.MAX_FILES)} Anhänge kopiert – jetzt in Discord einfügen (Strg + V).")
        if big or len(files) > rp.MAX_FILES:
            self._open(folder)
            self._tell("Anhänge", "\n\n".join(
                ([f"Discord nimmt {rp.MAX_FILES} Dateien je Nachricht. Die übrigen {len(files) - rp.MAX_FILES} bitte aus "
                  "dem Ordner nachreichen."] if len(files) > rp.MAX_FILES else []) + ([self._big_note(big)] if big else [])))
        return True

    @staticmethod
    def _open(folder: Path):
        if sys.platform == "win32":
            os.startfile(str(folder))

    def _big_note(self, big: list[str]) -> str:
        limit = float(self.app.cfg.get("discord_upload_mb", 50))
        return (f"Hinweis: {', '.join(big)} ist größer als {limit:g} MB (Grenze in einstellungen.json: "
                "discord_upload_mb) – Discord könnte das ablehnen.")

    def _make_package(self, then=lambda made: None):
        """then((Ordner, Bericht, zu große Dateien)). then(None), wenn der Titel fehlt, der Fund unbestätigt ist oder etwas schiefging.
        Läuft im Hintergrund: Spielstände sind groß, und ihre Kopien enthalten keine Spielernamen."""
        app = self.app
        if self._packing:
            return
        if not app.may_send():
            then(None)
            return
        r = self.build()
        if not r.title.strip():
            self._tell("Bugreport", "Bitte zuerst einen Titel eingeben.")
            then(None)
            return
        app.save_cfg()
        app.save_case()
        case, limit = app.case_id(create=False), float(app.cfg.get("discord_upload_mb", 50))
        self._packing = True
        self._update_step_label()
        app.var_info.set("Stelle das Paket zusammen und nehme Spielernamen heraus …")

        def work():
            left: list[Path] = []
            try:
                folder = rp.make_package(r, app.app_dir / "bugreports", cs.clean_file, left)
                big = [p.name for p in rp.attachments(folder) if p.stat().st_size > limit * 1_048_576]
                got, why = (folder, cs.still_named(folder), big), ""
            except OSError as exc:
                got, why = None, str(exc)
            app.q.put(("callback", lambda: self._packed(case, r, got, left, why, then)))
        threading.Thread(target=work, daemon=True).start()

    def _packed(self, case: str, r: rp.Report, got: tuple | None, left: list[Path], why: str, then):
        self._packing = False
        self._update_step_label()
        if got is None:
            self._tell("Bugreport", f"Das ging nicht: {why}")
            then(None)
            return
        folder, named, big = got
        self.app.var_info.set(f"Bugreport-Paket: {folder}")
        if self.app.case_id(create=False) != case:       # inzwischen ist ein anderer Fall offen: nichts kopieren, der Ordner liegt bereit
            return
        self.app.jlog("Bugreport-Paket erstellt", meta={"Ordner": str(folder), "Nachrichten": len(r.parts())},
                      files={"forum_titel.txt": r.full_title(),
                             "forum_beitrag.md": ("\n\n----- nächste Nachricht -----\n\n").join(r.parts())})
        if left:
            self._not_clean(left)
        if named:
            self._tell("Bugreport", f"Bitte vor dem Senden prüfen: Dein Benutzername steht noch in {', '.join(named)}.\n\nEs kann auch ein gewöhnliches Wort sein. Das Werkzeug ändert diese Dateien nicht.")
        then((folder, r, big))

    def _not_clean(self, left: list[Path]):
        """Diese Spielstände sind nicht im Paket. Mit aktiver Taste nur ein Hinweis, sonst mit dem Weg zur Seite."""
        text = f"Nicht im Paket: {', '.join(p.name for p in left)}. Das Werkzeug konnte die Spielernamen nicht sicher herausnehmen."
        if self.var_hotkey.get():
            self._tell("Bugreport", text)
        elif messagebox.askyesno("Bugreport", followup.join(text, "Eine Seite im Browser kann es versuchen, die Datei bleibt dabei auf deinem PC. Danach hängst du sie selbst an. Seite und Ordner jetzt öffnen?")):
            webbrowser.open(cleansave.PAGE)
            self._open(left[0].parent)

    def package(self):
        self._make_package(lambda made: made and self._show_package(*made))

    def _show_package(self, folder: Path, r: rp.Report, big: list[str]):
        msg = f"Paket erstellt:\n{folder}"
        if big and outlets.discord():
            msg += "\n\n" + self._big_note(big)
        if len(r.parts()) > 1 and outlets.discord():
            msg += (f"\n\nDer Beitrag hat {len(r.parts())} Nachrichten. Das Forum hat eine Sperre von 5 s: "
                    "der Knopf für die nächste Nachricht wird nach dem Kopieren kurz gesperrt.")
        messagebox.showinfo("Bugreport", msg)
        self._open(folder)


def app_split(text: str) -> tuple[str, str]:
    m = re.search(r"^#+\s*Discord.*$", text, re.M | re.I)
    return (text, "") if not m else (text[:m.start()], text[m.end():])


# ==========================================================================
# Testmod
# ==========================================================================
class TestmodPage:
    RESULT_LABEL = {"ok": "✓ funktioniert", "fail": "✗ geht nicht", "changed": "⚠ nach Test geändert", "": "– ungetestet"}

    HEADS = {1: "1. Datei oder Text holen", 2: "2. Ändern", 3: "3. Im Spiel testen", 4: "4. Ergebnis eintragen", 5: "5. In den Bugreport"}
    UNTOUCHED = "noch unverändert"
    UPDATED = "Original geändert (Update!)"

    def __init__(self, app, page: ttk.Frame):
        self.app = app
        self._sugg: list[tuple[str, str, str]] = []
        self._shown_for = None                               # für welchen Fall steht der passende Unterreiter schon vorn?
        top = ttk.Frame(page)
        top.pack(fill="x")
        self.var_state = tk.StringVar()
        ttk.Label(top, textvariable=self.var_state, style="Head.TLabel").pack(side="left")
        ttk.Button(top, text="Testmod einrichten", command=self.setup).pack(side="right")
        self.lbl_how = app._wrapped(ttk.Label(page, style="Muted.TLabel"))
        self.lbl_how.pack(fill="x", pady=(4, 8))
        self.lbl_old = app._wrapped(ttk.Label(page))         # kommt und geht

        pan = self._pan = ttk.PanedWindow(page, orient="horizontal")
        panes.Panes(pan, app.scale)
        pan.pack(fill="both", expand=True)
        self.nb = ttk.Notebook(pan)
        right = ttk.Frame(pan, padding=(12, 0, 0, 0))
        pan.add(self.nb, weight=1)
        pan.add(right, weight=1)
        files, texts = ttk.Frame(self.nb, padding=(0, 8, 8, 0)), ttk.Frame(self.nb, padding=(0, 8, 8, 0))
        self.nb.add(files, text="Skriptdateien")
        self.nb.add(texts, text="Texte")
        self.heads = [steps.Heads(self.HEADS) for _ in range(3)]      # die ersten beiden Schritte gibt es in jedem Unterreiter
        h_files, h_texts, h_right = self.heads

        # --- Dateien
        h_files.add(files, 1).pack(fill="x")
        b = ttk.Frame(files)
        b.pack(fill="x", pady=(4, 2))
        ttk.Label(b, text="Aus dem Fall:").pack(side="left")
        self.cmb_files = ttk.Combobox(b, width=40)
        self.cmb_files.pack(side="left", padx=4, fill="x", expand=True)
        b = ttk.Frame(files)
        b.pack(fill="x", pady=(0, 10))
        ttk.Button(b, text="✎ Kopie anlegen und bearbeiten", style="Accent.TButton", command=self.add_case_file).pack(side="left")
        ttk.Button(b, text="Andere Datei …", command=self.add_file).pack(side="left", padx=6)
        h_files.add(files, 2).pack(fill="x")
        self.lbl_files = app._wrapped(ttk.Label(files, style="Muted.TLabel", text="Noch keine Datei in der Testmod. Hol zuerst eine Kopie, die Beta selbst bleibt unverändert."))
        self.lbl_files.pack(fill="x", pady=2)
        self.tree = app._tree(files, [("rel", "Datei", 330, True), ("state", "Status", 150, False),
                                      ("test", "Test", 150, False), ("note", "Notiz", 200, True)], name="changes")
        self.tree.configure(height=2)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show_diff())
        b2 = self.row_files = ttk.Frame(files)
        b2.pack(fill="x", pady=2)
        ttk.Button(b2, text="✎ Bearbeiten", command=self.open_file).pack(side="left")
        ttk.Button(b2, text="Datei herausnehmen", command=self.remove).pack(side="left", padx=4)
        flow.stack(files, round(18 * app.scale))

        # --- Texte
        h_texts.add(texts, 1).pack(fill="x")
        self.var_sugg_info = tk.StringVar()
        app._wrapped(ttk.Label(texts, textvariable=self.var_sugg_info, style="Muted.TLabel")).pack(fill="x", pady=2)
        self.lst_sugg = tk.Listbox(texts, height=2, relief="flat", highlightthickness=0, selectmode="extended", exportselection=False)
        self.lst_sugg.pack(fill="both", expand=True)
        sb = self.row_sugg = ttk.Frame(texts)
        sb.pack(fill="x", pady=(2, 10))
        ttk.Button(sb, text="In die Felder laden", command=self.sugg_to_fields).pack(side="left")
        ttk.Button(sb, text="Markierte als Textkorrektur speichern", command=self.sugg_save).pack(side="left", padx=4)
        h_texts.add(texts, 2).pack(fill="x")
        g = ttk.Frame(texts)
        g.pack(fill="x", pady=(4, 0))
        self.var_key, self.var_de, self.var_en = tk.StringVar(), tk.StringVar(), tk.StringVar()      # var_de: die Sprache neben Englisch, welche es auch ist
        self.lbl_lang: ttk.Label | None = None
        ttk.Label(g, text="Schlüssel:").grid(row=0, column=0, sticky="w")
        self.cmb_key = ttk.Combobox(g, textvariable=self.var_key)
        self.cmb_key.grid(row=0, column=1, sticky="ew", pady=1)
        self.cmb_key.bind("<<ComboboxSelected>>", lambda e: self.load_loc(quiet=True))
        for r, (lbl, var) in enumerate(((loclang.name(app.text_lang), self.var_de), ("Englisch", self.var_en)), 1):
            name = ttk.Label(g, text=lbl + ":")
            name.grid(row=r, column=0, sticky="w")
            self.lbl_lang = name if var is self.var_de else self.lbl_lang      # dieselbe Sprache wie in „Texte & Vorschau“
            ttk.Entry(g, textvariable=var).grid(row=r, column=1, sticky="ew", pady=1)
        g.columnconfigure(1, weight=1)
        lb = ttk.Frame(texts)
        lb.pack(fill="x", pady=4)
        ttk.Button(lb, text="Original aus STNH laden", command=self.load_loc).pack(side="left")
        ttk.Button(lb, text="Textkorrektur speichern", style="Accent.TButton", command=self.save_loc).pack(side="left", padx=6)
        self.var_src = tk.StringVar(value="")
        app._wrapped(ttk.Label(texts, textvariable=self.var_src, style="Muted.TLabel")).pack(fill="x")
        self.lbl_loc = app._wrapped(ttk.Label(texts, style="Muted.TLabel", text="Noch keine Textkorrektur in der Testmod."))
        self.lbl_loc.pack(fill="x", pady=(8, 2))
        self.lst_loc = tk.Listbox(texts, height=2, relief="flat", highlightthickness=0, selectmode="extended", exportselection=False)
        self.lst_loc.pack(fill="both", expand=True, pady=(8, 0))
        self.lst_loc.bind("<<ListboxSelect>>", lambda e: self._loc_pick())
        b3 = self.row_loc = ttk.Frame(texts)
        b3.pack(fill="x", pady=2)
        ttk.Button(b3, text="Text herausnehmen", command=self.remove_loc).pack(side="left")
        flow.stack(texts, round(18 * app.scale))
        self.app.texts_extra = getattr(self.app, "texts_extra", []) + [self.lst_loc, self.lst_sugg]

        # --- Rechts: Test, Ergebnis, Bugreport
        h_right.add(right, 3).pack(fill="x")
        self.lbl_test = app._wrapped(ttk.Label(right))
        self.lbl_test.pack(fill="x", pady=(4, 10))
        h_right.add(right, 4).pack(fill="x")
        rb = ttk.Frame(right)
        rb.pack(fill="x", pady=(4, 0))
        self.btn_ok = ttk.Button(rb, text="✓ funktioniert", command=lambda: self.mark("ok"))
        self.btn_ok.pack(side="left")
        ttk.Button(rb, text="✗ funktioniert nicht", command=lambda: self.mark("fail")).pack(side="left", padx=4)
        ttk.Button(rb, text="↺ ungetestet", command=lambda: self.mark("")).pack(side="left")
        self.lbl_mark = app._wrapped(ttk.Label(right, style="Muted.TLabel"))
        self.lbl_mark.pack(fill="x", pady=(2, 10))
        h_right.add(right, 5).pack(fill="x")
        rp_ = ttk.Frame(right)
        rp_.pack(fill="x", pady=(4, 0))
        ttk.Button(rp_, text="→ Bugreport (getestete Lösung)", style="Accent.TButton",
                   command=self.to_report).pack(side="left")
        self.var_fails = tk.BooleanVar(value=bool(app.cfg.get("report_failed_attempts", True)))
        ttk.Checkbutton(rp_, text="Fehlversuche kurz erwähnen", variable=self.var_fails,
                        command=lambda: app.cfg.update(report_failed_attempts=self.var_fails.get())).pack(
            side="left", padx=8)
        app._wrapped(ttk.Label(right, style="Muted.TLabel", wraplength=600, justify="left",
                  text="Ohne Markierung kommen alle Änderungen dieses Falls mit „✓ funktioniert“ in den Bericht. "
                       "Fehlversuche (✗) erscheinen als eine Zeile „Tried without success“ – das erspart den "
                       "Entwicklern, dasselbe noch einmal zu probieren.")).pack(fill="x", pady=(2, 0))

        app._wrapped(ttk.Label(right, text="Lösung laut KI-Analyse (Skriptänderungen selbst in die Kopie eintragen)",
                               style="Head.TLabel")).pack(fill="x", pady=(10, 0))
        self.txt_sol = app._textbox(right, height=8)
        self.txt_sol.tag_configure("bold", font=("Consolas", 10, "bold"))
        self.txt_sol.master.pack(fill="both", expand=True)
        ttk.Label(right, text="Unterschied zum Original", style="Head.TLabel").pack(anchor="w", pady=(10, 0))
        self.txt_diff = app._textbox(right)
        self.txt_diff.master.pack(fill="both", expand=True)
        flow.stack(right, round(36 * app.scale))             # wird es eng, geben die beiden Textfelder nach
        self.show_edition()
        self.refresh()

    @staticmethod
    def _room(w: tk.Misc, on: bool):
        """Einen leeren Bereich ganz weglassen: Auch seine Zeile gibt den Platz frei."""
        n = w.row_ = int(w.grid_info()["row"]) if w.winfo_manager() else w.row_
        if on:
            w.grid()
        else:
            w.grid_remove()
        if grows := isinstance(w, tk.Listbox) or getattr(w, "holds_table", False):
            w.master.rowconfigure(n, weight=int(on and grows), minsize=round(18 * float(w.winfo_toplevel().scale)) if on else 0)

    @property
    def tm(self) -> tm.TestMod:
        return tm.TestMod(Path(self.app.var_mod.get()))

    def _case(self) -> str:
        return self.app.case_id(create=False)

    # ---------- Anzeige ----------
    def refresh(self):
        t, kept = self.tm, self.tree.selection()
        self._seen = self._stand()
        self.var_state.set(f"Testmod: {t.root}" if t.exists else "Testmod noch nicht eingerichtet")
        self.tree.delete(*self.tree.get_children())
        self.lst_loc.delete(0, "end")
        if t.exists:
            for s in t.status():
                res = t.result("file", s["rel"])
                tag = "FEHLT_BEIDE" if "geändert" in s["state"] or "fehlt" in s["state"] else ""
                self.tree.insert("", "end", iid=s["rel"], tags=(tag,),
                                 values=(s["rel"], tr(s["state"]), tr(self.RESULT_LABEL.get(res, res)), s.get("note", "")))
            self.tree.selection_set([i for i in kept if self.tree.exists(i)])
            for key, langs in t.loc_entries().items():
                res = t.result("loc", key)
                mark = {"ok": "✓", "fail": "✗"}.get(res, "–")
                self.lst_loc.insert("end", f"{mark} {key}  –  " + " | ".join(
                    f"{loclang.code(l)}: {v[:60]}" for l, v in langs.items()))
        self.refresh_suggestions()
        table = self.tree.master
        table.holds_table = True
        full, texts = bool(self.tree.get_children()), self.lst_loc.size() > 0
        for w, on in ((self.lbl_files, not full), (table, full), (self.row_files, full), (self.lbl_loc, not texts), (self.lst_loc, texts), (self.row_loc, texts), (self.lst_sugg, bool(self._sugg)), (self.row_sugg, bool(self._sugg))):
            self._room(w, on)
        self.show_old()
        self.show_step()

    def _stand(self) -> tuple:
        """Woran man sieht, dass draußen etwas geändert wurde."""
        t = self.tm
        return tuple((x["rel"], x["state"], t.result("file", x["rel"])) for x in t.status()) if t.exists else ()

    def look_again(self):
        """Das Werkzeug kommt wieder nach vorn, vielleicht hat ein Editor inzwischen gespeichert."""
        if self._stand() != getattr(self, "_seen", ()):
            self.refresh()
            self.show_diff()
        else:
            self.show_step()

    # ---------- Wie weit bin ich? ----------
    def mine(self) -> tuple[list[str], list[str]]:
        """(Dateien, Schlüssel) in der Testmod, die zum offenen Fall gehören. Ohne Fall alle."""
        t, case = self.tm, self._case()
        if not t.exists:
            return [], []
        here = lambda kind, i: not case or t.meta(kind, i).get("case", "") in ("", case)
        return [x["rel"] for x in t.status() if here("file", x["rel"])], [k for k in t.loc_entries() if here("loc", k)]

    def next_step(self) -> int:
        t, (rels, keys) = self.tm, self.mine()
        if not rels and not keys:
            return 1
        states = {x["rel"]: x["state"] for x in t.status()}
        done = [r for r in rels if states.get(r) != self.UNTOUCHED]
        if not done and not keys:
            return 2
        if all(t.result("file", r) in ("ok", "fail") for r in done) and all(t.result("loc", k) in ("ok", "fail") for k in keys):
            return 5
        return 4 if self._played(done, keys) else 3

    def _played(self, rels: list[str], keys: list[str]) -> bool:
        """Lief das Spiel seit der letzten Änderung? Beim Start legt Stellaris sein error.log neu an."""
        t = self.tm
        try:
            log = (Path(self.app.cfg["log_dir"]) / "error.log").stat().st_mtime
            changed = [(t.root / r).stat().st_mtime for r in rels] + ([f.stat().st_mtime for f in (t.root / "localisation").rglob("*.yml")] if keys else [])
        except (OSError, KeyError):
            return False
        return bool(changed) and log > max(changed)

    def show_step(self):
        step = self.next_step()
        for h in self.heads:
            h.show(step)
        self.show_test()
        self._look_mark()

    def show_test(self):
        """Was ist im Spiel zu tun?"""
        app = self.app
        r = getattr(app, "report_page", None)
        begun = r.vars["save_start_version"].get().strip() if r else ""
        more = newgame.advice(app.var_new_game.get(), begun, rp.mod_hash(app.version))
        self.lbl_test.configure(text=tr("Stellaris beenden, im Launcher die Playlist „STNH Test“ wählen und das Spiel neu starten. Ein laufendes Spiel merkt von der Änderung nichts.") + ("\n⚠ " + tr(more) if more else ""))

    def show_old(self):
        """Die Testmod ersetzt ganze Dateien. Nach einem Update ist das vielleicht die alte Fassung."""
        old = [x["rel"] for x in self.tm.status() if x["state"] == self.UPDATED] if self.tm.exists else []
        self.lbl_old.configure(text=f"⚠ Veraltet: {', '.join(old[:3])}{' …' if len(old) > 3 else ''}. Das Original hat sich mit einem Update geändert, die Testmod ersetzt es noch durch deine ältere Kopie. "
                               "Bitte herausnehmen, neu holen und deine Änderung noch einmal eintragen." if old else "", foreground=self.app.pal["bad"])
        if old:
            self.lbl_old.pack(fill="x", pady=(0, 8), before=self._pan)
        else:
            self.lbl_old.pack_forget()

    def _untouched(self) -> list[str]:
        """Markierte Dateien, in denen noch nichts geändert ist. Ohne Markierung die des Falls."""
        states = {x["rel"]: x["state"] for x in self.tm.status()} if self.tm.exists else {}
        return [r for r in (self.tree.selection() or ([] if self.lst_loc.curselection() else self.mine()[0])) if states.get(r) == self.UNTOUCHED]

    def _look_mark(self):
        """„funktioniert“ gibt es erst, wenn etwas geändert ist."""
        none = self._untouched()
        chosen = self.tree.selection() or self.mine()[0]
        block = bool(none) and len(none) == len(chosen) and (bool(self.tree.selection()) or not self.mine()[1])
        self.btn_ok.configure(state="disabled" if block else "normal")
        self.lbl_mark.configure(text="In der Kopie ist noch nichts geändert. Ein Test damit sagt nichts über deine Lösung." if block else "Gilt für die markierten Dateien und Texte.")

    def refresh_suggestions(self):
        """Vorschläge aus der letzten KI-Analyse und Dateien/Schlüssel aus den Treffern des Falls."""
        app = self.app
        analysis = getattr(app, "_last_bug_analysis", "") or ""
        self._sugg, files = bugsearch.parse_suggestions(analysis)
        self._sugg_warn = {}
        self.lst_sugg.delete(0, "end")
        for i, (lang, key, text) in enumerate(self._sugg):
            missing = self._unsaved_targets(text)
            if missing:
                self._sugg_warn[i] = missing
            self.lst_sugg.insert("end", ("⚠ " if missing else "") +
                                 f"{loclang.code(lang)}  {key}:  {text[:110]}")
        warn = sorted({n for m in self._sugg_warn.values() for n in m})
        if warn:
            self.var_sugg_info.set("⚠ event_target:" + ", ".join(warn) + " wird nirgends gespeichert – der Text "
                                   "bliebe leer. Erst die Skriptänderung (rechts) in die Kopie eintragen.")
        elif analysis and not self._sugg:
            self.var_sugg_info.set("Die Analyse enthält keine Textänderungen.")
        elif not analysis:
            self.var_sugg_info.set("Noch keine KI-Analyse in diesem Fall.")
        else:
            self.var_sugg_info.set(f"{len(self._sugg)} Vorschlag/Vorschläge")
        devtalk.rich(self.txt_sol, self.solution())
        hits = getattr(app, "bug_hits", [])
        for h in hits:
            if h.art in ("Skript", "Event", "Objekt") and h.file.split("/")[0] in ("common", "events", "interface") \
                    and h.file not in files:
                files.append(h.file)
        mod = Path(app.var_mod.get())
        self.cmb_files.configure(values=[f for f in files if (mod / f).is_file()])
        if not self.cmb_files.get() and self.cmb_files.cget("values"):
            self.cmb_files.current(0)
        keys = [k for _, k, _ in self._sugg]
        texts = [h for h in hits if h.art == "Text"]
        objs = [h.key.lower() for h in hits if h.art in ("Event", "Objekt")]
        own = [h.key for h in texts if any(h.key.lower().startswith(o) for o in objs)]
        keys += own                                               # Texte des Events / Objekts
        keys += [h.key for h in texts if h.key not in own][:3]   # dazu die besten Texttreffer
        keys += list(self.tm.loc_entries()) if self.tm.exists else []
        self.cmb_key.configure(values=list(dict.fromkeys(keys)))
        about = (self._case(), bool(analysis), bool(self.cmb_files.cget("values")))
        if about != self._shown_for:                         # vorn steht der Unterreiter, zu dem der Fall etwas hat
            self._shown_for = about
            rels, own_keys = self.mine() if self._case() else ([], [])
            self.nb.select(0 if rels else 1 if own_keys or self._sugg else 0)

    def solution(self) -> str:
        """Der Abschnitt „Lösung“ der letzten Analyse, mit Markdown."""
        m = re.search(r"^#+\s*Lösung\s*(.*?)(?=^#+\s*(?:Textänderungen|Discord)|\Z)", getattr(self.app, "_last_bug_analysis", "") or "", re.S | re.M)
        return m.group(1).strip() if m else ""

    def _unsaved_targets(self, text: str) -> list[str]:
        """event_target:NAME im Text, aber nirgends save_(global_)event_target_as = NAME (Mod + Testmod)."""
        names = set(re.findall(r"event_target:([A-Za-z0-9_]+)", text))
        if not names:
            return []
        search = getattr(self.app, "search", None)
        files = getattr(search, "_files", None) if search else None
        if files is None:
            return []                                   # ohne geladene Mod-Dateien keine sichere Aussage
        found = set()
        rx = re.compile(r"save_(?:global_)?event_target_as\s*=\s*\"?(" + "|".join(map(re.escape, names)) + r")\b")
        for _, lines in files:
            for line in lines:
                if "event_target_as" in line:
                    found |= set(rx.findall(line))
        root = self.tm.root
        if root.is_dir():
            for p in root.rglob("*.txt"):
                try:
                    found |= set(rx.findall(p.read_text(encoding="utf-8-sig", errors="replace")))
                except OSError:
                    pass
        return sorted(names - found)

    # ---------- Einrichten / Dateien ----------
    def show_edition(self):
        """Ablauf mit den Namen aus dem Launcher."""
        self.lbl_how.configure(text="Playlist „STNH Test“ im Launcher: Star Trek: New Horizons, darunter STNH Testfixes public. Die öffentliche Fassung bleibt unverändert."
                               if self.app.edition == locate.PUBLIC else
                               "Playlist „STNH Test“ im Launcher: New Horizons Beta Testing, darunter STNH Testfixes. Die STNH-Beta bleibt unverändert.")

    def setup(self):
        from report import game_version
        t = self.tm
        if t.linked:
            messagebox.showerror("Testmod", f"Der Ordner der Testmod zeigt auf die Mod selbst:\n{t.root}\n\nJede Korrektur würde dort in die Mod schreiben. Bitte die Verknüpfung entfernen.")
            return
        if t.exists and not messagebox.askyesno("Testmod", "Die Testmod existiert schon. Beschreibung neu schreiben?"):
            return
        t.setup(game_version(Path(self.app.var_game.get())))
        self.refresh()
        messagebox.showinfo("Testmod", f"Angelegt:\n{t.root}\n{t.mods_dir / (t.folder + '.mod')}\n\n"
                                       "Jetzt im Paradox-Launcher eine Playlist „STNH Test“ anlegen:\n"
                                       f"1. {t.base_mod_name}\n2. {t.name}")

    def _ensure(self) -> bool:
        if not self.tm.exists or self.tm.linked:
            self.setup()
        return self.tm.exists and not self.tm.linked

    def _take_file(self, p: Path):
        t = self.tm
        try:
            p.resolve().relative_to(t.mod_root.resolve())
        except ValueError:
            messagebox.showerror("Testmod", "Bitte eine Datei aus dem STNH-Ordner wählen.")
            return
        note = self.app.var_terms.get()[:60] if hasattr(self.app, "var_terms") else ""
        target = t.add_file(p, note, case=self.app.case_id())
        self.app.jlog("Testmod: Datei übernommen", meta={"Datei": str(target)})
        self.refresh()
        self.app.var_info.set(f"Kopie zum Ändern angelegt: {target}")
        self._edit(target.relative_to(t.root).as_posix())

    def add_case_file(self):
        rel = self.cmb_files.get().strip()
        if rel and self._ensure():
            self._take_file(self.tm.mod_root / rel)

    def add_file(self):
        if not self._ensure():
            return
        p = filedialog.askopenfilename(initialdir=str(self.tm.mod_root), title="STNH-Datei zum Ändern wählen")
        if p:
            self._take_file(Path(p))

    def _selected(self) -> str | None:
        sel = self.tree.selection()
        return sel[0] if sel else None

    @staticmethod
    def _open(path: Path):
        if sys.platform == "win32":
            os.startfile(str(path))

    def line_of(self, rel: str) -> int:
        """Zeile, um die es im Fall in dieser Datei geht. 0 = der Fall nennt keine."""
        said = getattr(self.app, "_last_bug_analysis", "") or ""
        if m := re.search(re.escape(rel) + r"[`*\s]*(?::|,?\s*(?:Zeilen?|lines?)\s*)(\d{1,6})\b", said.replace("\\", "/"), re.I):
            return int(m[1])
        return next((h.line for h in getattr(self.app, "bug_hits", []) if h.file == rel and h.art in ("Event", "Objekt", "Skript") and h.line), 0)

    def _edit(self, rel: str):
        """Die Kopie in der Testmod öffnen, nie das Original."""
        p = self.tm.place(self.tm.root, rel)
        if not guard.is_text(p):                             # ein Programm würde sonst starten, dann lieber der Ordner
            self._open(p.parent)
            return
        exe = str(self.app.cfg.get("editor") or "")
        if exe == editors.OWN and p.suffix.lower() in scriptedit.ENDINGS:
            try:
                scriptedit.show(self.app, self.tm, rel, self.line_of(rel), self.look_again)
            except (OSError, ValueError) as exc:
                messagebox.showerror("Testmod", f"Die Datei lässt sich nicht öffnen: {exc}")
            return
        if exe in (editors.WINDOWS, editors.OWN):
            self._open(p)
            return
        try:
            editors.run(exe, p, self.line_of(rel))
        except OSError:
            if messagebox.askyesno("Editor für die Testmod", f"{editors.name(exe)} lässt sich nicht starten:\n{exe}\n\nDie Datei mit dem Standard von Windows öffnen? Einen anderen Editor wählst du unter ⚙ Einstellungen, „Allgemein“."):
                self._open(p)

    def open_file(self):
        rel = self._selected()
        if rel:
            self._edit(rel)

    def show_diff(self):
        rel = self._selected()
        self._look_mark()
        if rel:
            d = self.tm.diff(rel)
            self.txt_diff.delete("1.0", "end")
            self.txt_diff.insert("1.0", d or tr("(noch keine Änderung gegenüber dem Original)"))

    def remove(self):
        rel = self._selected()
        if rel and messagebox.askyesno("Testmod", f"{rel} aus der Testmod nehmen?\n(Die Datei wird ins Archiv "
                                                  "des Werkzeugs verschoben, nicht gelöscht.)"):
            self.tm.remove_file(rel, self.app.app_dir / "testmod_archiv")
            self.app.jlog("Testmod: Datei herausgenommen", meta={"Datei": rel})
            self.refresh()

    # ---------- Texte ----------
    def show_lang(self):
        """In „Texte & Vorschau“ steht jetzt eine andere Sprache neben Englisch."""
        self.lbl_lang.configure(text=loclang.name(self.app.text_lang) + ":")
        key = self.var_key.get().strip()
        self.var_de.set(self.tm.loc_entries().get(key, {}).get(self.app.text_lang, "") if key and self.tm.exists else "")

    def _sel_keys(self) -> list[str]:
        keys = list(self.tm.loc_entries())
        return [keys[i] for i in self.lst_loc.curselection() if i < len(keys)]

    def _loc_pick(self):
        """Markierte Textkorrektur in die Eingabefelder holen (zum Nachbessern)."""
        sel = self._sel_keys()
        self._look_mark()
        if len(sel) == 1:
            langs = self.tm.loc_entries()[sel[0]]
            self.var_key.set(sel[0])
            self.var_de.set(langs.get(self.app.text_lang, ""))
            self.var_en.set(langs.get("english", ""))
            self.var_src.set("In den Feldern: deine Korrektur aus der Testmod")

    def _index(self):
        app = self.app
        if app.index is None:
            import scanner
            app.var_info.set("Lese Lokalisierung …")
            app.update_idletasks()
            app.index = scanner.build_loc_index(Path(app.var_mod.get()), Path(app.var_game.get()))
        return app.with_texts(app.index)

    def load_loc(self, quiet: bool = False):
        """Holt den Text des Schlüssels aus der STNH-Beta (nie aus der Testmod)."""
        key = self.var_key.get().strip()
        if not key:
            return
        idx = self._index()
        de = idx.entries.get(self.app.text_lang, {}).get(key)
        en = idx.entries.get("english", {}).get(key)
        if not de and not en:
            similar = self._similar_keys(key)
            self.var_de.set("")                       # keine alten Texte unter falschem Schlüssel stehen lassen
            self.var_en.set("")
            self.var_src.set("Schlüssel gibt es in STNH nicht – Felder geleert")
            if not quiet:
                messagebox.showinfo(
                    "Textkorrektur", f"„{key}“ gibt es in STNH nicht.\n\n"
                    + (f"Ähnliche vorhandene Schlüssel (Tippfehler?):\n  " + "\n  ".join(similar) + "\n\n"
                       if similar else "")
                    + "Ist es ein neuer Schlüssel (z. B. für eine geänderte Event-Datei), Texte eintragen und "
                      "„Textkorrektur speichern“ – vorher fragt das Werkzeug noch einmal nach.")
            return
        self.var_de.set(de.text if de else "")
        self.var_en.set(en.text if en else "")
        self.var_src.set("In den Feldern: Original aus STNH (öffentliche Fassung, ohne Testmod)" if self.app.edition == locate.PUBLIC else
                         "In den Feldern: Original aus STNH (Beta-Stand, ohne Testmod)")

    def _similar_keys(self, key: str) -> list[str]:
        import difflib
        idx = self._index()
        pool = set(idx.entries.get("english", {})) | set(idx.entries.get(self.app.text_lang, {}))
        stem = key.rsplit(".", 1)[0] if "." in key else key.rsplit("_", 1)[0]
        near = sorted(k for k in pool if k.startswith(stem))[:6]
        return near or difflib.get_close_matches(key, pool, n=4, cutoff=0.8)

    def _key_used_by(self, key: str) -> list[str]:
        """Skriptdateien (Testmod zuerst, dann STNH), die den Schlüssel benutzen."""
        out = []
        rx = re.compile(r"(?<![\w.])" + re.escape(key) + r"(?![\w.])")
        root = self.tm.root
        if root.is_dir():
            for p in root.rglob("*.txt"):
                try:
                    if rx.search(p.read_text(encoding="utf-8-sig", errors="replace")):
                        out.append("Testmod: " + p.relative_to(root).as_posix())
                except OSError:
                    pass
        search = getattr(self.app, "search", None)
        for rel, lines in (getattr(search, "_files", None) or []):
            if any(key in l and rx.search(l) for l in lines):
                out.append("STNH: " + rel)
        return out

    def confirm_new(self, key: str) -> bool:
        """Neue Schlüssel nie ohne Rückfrage anlegen."""
        used = self._key_used_by(key)
        similar = self._similar_keys(key)
        msg = f"„{key}“ gibt es in STNH nicht. Neu anlegen?\n\n"
        if used:
            msg += "Benutzt von:\n  " + "\n  ".join(used[:5])
        else:
            msg += ("⚠ Kein Skript benutzt diesen Schlüssel bisher – im Spiel würde er nicht erscheinen.\n"
                    "Erst die Event-Datei in der Testmod ändern, dann den Text anlegen.")
        if similar:
            msg += "\n\nÄhnliche vorhandene Schlüssel (Tippfehler?):\n  " + "\n  ".join(similar)
        return messagebox.askyesno("Neuer Schlüssel", msg)

    def save_loc(self):
        key = self.var_key.get().strip()
        if not key or not (self.var_de.get().strip() or self.var_en.get().strip()):
            messagebox.showinfo("Textkorrektur", "Schlüssel und mindestens einen Text eingeben.")
            return
        idx = self._index()
        is_new = key not in idx.entries.get(self.app.text_lang, {}) and key not in idx.entries.get("english", {}) \
            and key not in (self.tm.loc_entries() if self.tm.exists else {})
        if is_new and not self.confirm_new(key):
            return
        if not self._ensure():
            return
        texts = {self.app.text_lang: self.var_de.get(), "english": self.var_en.get()}
        self.tm.set_loc(key, texts, case=self.app.case_id())
        self.app.jlog("Testmod: Textkorrektur gespeichert", "\n".join(f"{loclang.code(x)}: {t}" for x, t in texts.items()),
                      meta={"Schlüssel": key})
        self.app.var_info.set(f"Textkorrektur gespeichert: {key} – Spiel neu starten zum Testen.")
        self.var_src.set("In den Feldern: deine Korrektur aus der Testmod")
        self.refresh()

    def remove_loc(self):
        keys = self._sel_keys()
        if keys and messagebox.askyesno("Testmod", "Textkorrektur(en) herausnehmen?\n" + "\n".join(keys)):
            for k in keys:
                self.tm.remove_loc(k)
            self.app.jlog("Testmod: Textkorrektur herausgenommen", meta={"Schlüssel": ", ".join(keys)})
            self.refresh()

    # ---------- Vorschläge ----------
    def _sel_sugg(self) -> list[tuple[str, str, str]]:
        return [self._sugg[i] for i in self.lst_sugg.curselection() if i < len(self._sugg)]

    def sugg_to_fields(self):
        sel = self._sel_sugg() or self._sugg[:1]
        if not sel:
            return
        key = sel[0][1]
        if other := sorted({x for x, k, _ in self._sugg if k == key} - {"english", self.app.text_lang}):
            refuse.why(self.app, f"Der Vorschlag ist in einer anderen Sprache als das Feld: {', '.join(tr(loclang.name(x)) for x in other)}. „Markierte als Textkorrektur speichern“ übernimmt ihn direkt, oder wähle diese Sprache in „Texte & Vorschau“.")
        self.var_key.set(key)
        self.var_de.set("")
        self.var_en.set("")
        self.load_loc(quiet=True)                       # Original als Grundlage, dann Vorschlag drüber
        for lang, k, text in self._sugg:
            if k == key:
                (self.var_en if lang == "english" else self.var_de if lang == self.app.text_lang else tk.StringVar()).set(text)
        self.var_src.set("In den Feldern: Vorschlag der KI (noch nicht gespeichert)")

    def sugg_save(self):
        sel = self._sel_sugg()
        if not sel:
            messagebox.showinfo("Vorschläge", "Bitte Vorschläge markieren (Strg/Umschalt für mehrere).")
            return
        idx = [i for i in self.lst_sugg.curselection() if i in getattr(self, "_sugg_warn", {})]
        if idx and not messagebox.askyesno(
                "Vorschläge", "Mindestens ein Vorschlag benutzt ein event_target, das weder STNH noch die Testmod "
                              "speichert:\n  " + ", ".join(sorted({n for i in idx for n in self._sugg_warn[i]})) +
                              "\n\nOhne die passende Skriptänderung bleibt der Text im Spiel leer. Trotzdem speichern?"):
            return
        if not self._ensure():
            return
        by_key: dict[str, dict[str, str]] = {}
        for lang, key, text in sel:
            by_key.setdefault(key, {})[lang] = text
        for key, texts in by_key.items():
            self.tm.set_loc(key, texts, case=self.app.case_id())
        self.app.jlog("Testmod: KI-Vorschläge übernommen",
                      "\n".join(f"{l} {k}: {t}" for l, k, t in sel))
        self.app.var_info.set(f"{len(by_key)} Textkorrektur(en) aus der Analyse gespeichert – Spiel neu starten.")
        self.refresh()

    # ---------- Testergebnis ----------
    def mark(self, result: str):
        rels, keys = list(self.tree.selection()), self._sel_keys()
        if not rels and not keys:
            t, case = self.tm, self._case()
            loc_keys = list(t.loc_entries())
            k = self.var_key.get().strip()
            if k in loc_keys:                      # Schlüssel steht in den Feldern -> den meinen
                keys = [k]
            else:
                cands = [("file", x["rel"]) for x in t.status()
                         if not case or t.meta("file", x["rel"]).get("case", case) == case]
                cands += [("loc", x) for x in loc_keys if not case or t.meta("loc", x).get("case", case) == case]
                if len(cands) == 1:
                    (rels if cands[0][0] == "file" else keys).append(cands[0][1])
                else:
                    messagebox.showinfo(
                        "Testergebnis", "Welche Änderung hast du getestet? Bitte anklicken:\n\n"
                        "• eine Datei unter „Skriptdateien“ oder\n"
                        "• eine Textkorrektur in der Liste unter „Texte“\n"
                        "(Strg/Umschalt für mehrere) – dann noch einmal ✓ oder ✗.")
                    return
        if result == "ok":                                   # sonst stünde ein Test ohne Änderung im Bericht
            none = {x["rel"] for x in self.tm.status() if x["state"] == self.UNTOUCHED}
            if left := [r for r in rels if r in none]:
                rels = [r for r in rels if r not in none]
                self.app.var_info.set(f"Noch unverändert und darum nicht als getestet eingetragen: {', '.join(left)}")
                if not rels and not keys:
                    return
        note = ""
        if result == "fail":
            from tkinter import simpledialog
            note = simpledialog.askstring("Testergebnis", "Was hat das Spiel gezeigt? (optional, kurz – kommt als "
                                                          "eine Zeile in den Bugreport)", parent=self.app) or ""
        case = self.app.case_id()
        for r in rels:
            self.tm.mark("file", r, result, note, case=case)
        for k in keys:
            self.tm.mark("loc", k, result, note, case=case)
        self.app.journal.note_round(case, test=f"{self.RESULT_LABEL.get(result, result)}: {', '.join(rels + keys)}"
                                    + (f" ({note})" if note else ""))
        self.app.jlog("Testergebnis", note, meta={"Ergebnis": self.RESULT_LABEL.get(result, result),
                                                  "Dateien": ", ".join(rels), "Schlüssel": ", ".join(keys)})
        self.refresh()

    # ---------- Bugreport ----------
    def _loc_block(self, keys: list[str], loc: dict) -> str:
        """Textkorrekturen als YAML-Block: Fundstelle, alter Text, neuer Text – je Sprache."""
        idx = self._index()
        lines = []
        for key in keys:
            for lang in sorted(loc.get(key, {}), key=lambda x: (x != "english", x)):
                new = loc.get(key, {}).get(lang)
                if not new:
                    continue
                old = idx.entries.get(lang, {}).get(key)
                if old:
                    lines.append(f"# {old.file}, line {old.line}")
                    lines.append(f'# before: {key}:0 "{old.text}"')
                else:
                    sib = self._sibling(key, lang)
                    lines.append(f"# NEW key – add next to {sib.key} ({sib.file}, line {sib.line})" if sib
                                 else f"# NEW key – add to localisation/{lang}/")
                lines.append(f' {key}:0 "{new}"')
        return "```yaml\n" + "\n".join(lines) + "\n```" if lines else ""

    def _sibling(self, key: str, lang: str):
        """Vorhandener Nachbarschlüssel (gleicher Anfang), neben den ein neuer Schlüssel gehört."""
        store = self._index().entries.get(lang, {})
        stem = key
        while stem:
            cut = max(stem.rfind("."), stem.rfind("_"))
            if cut <= 0:
                return None
            stem = stem[:cut]
            near = sorted(k for k in store if k.startswith(stem) and store[k].source == "mod")
            if near:
                return store[next((k for k in near if k in key), near[0])]
        return None

    def _failed_lines(self, case: str) -> list[str]:
        out = []
        for a in self.tm.attempts():
            if case and a.get("case") and a["case"] != case \
                    and a["case"] not in getattr(self, "_extra_fail_cases", set()):
                continue
            note = a.get("note") or "did not work"
            if a["kind"] == "loc":
                for lang, txt in a.get("texts", {}).items():
                    out.append(f"- `{a['id']}` ({lang}): `{txt[:150]}` → {note}")
            else:
                out.append(f"- change in `{a['id']}` → {note}")
        return out[:8]

    def to_report(self):
        t = self.tm
        if not t.exists:
            messagebox.showinfo("Testmod", "Die Testmod ist noch nicht eingerichtet.")
            return
        case = self._case()
        self._extra_fail_cases = set()
        loc = t.loc_entries()
        rels, sel_keys = list(self.tree.selection()), self._sel_keys()
        if not rels and not sel_keys:
            def in_case(kind, ident):
                c = t.meta(kind, ident).get("case", "")
                return not case or not c or c == case
            all_rels = [x["rel"] for x in t.status() if in_case("file", x["rel"])]
            all_keys = [k for k in loc if in_case("loc", k)]
            rels = [r for r in all_rels if t.result("file", r) == "ok"]
            sel_keys = [k for k in all_keys if t.result("loc", k) == "ok"]
            # ✓-Änderungen und Fehlversuche, die unter einem anderen Fall gespeichert sind (z. B. Fall neu geladen)
            other_rels = [x["rel"] for x in t.status() if x["rel"] not in all_rels and t.result("file", x["rel"]) == "ok"]
            other_keys = [k for k in loc if k not in all_keys and t.result("loc", k) == "ok"]
            other_fail = [a for a in t.attempts() if case and a.get("case") and a["case"] != case]
            self._extra_fail_cases = set()
            if other_rels or other_keys or other_fail:
                lines = [f"✓ {r}" for r in other_rels] + [f"✓ {k}" for k in other_keys] + \
                        [f"✗ {a['id']}" for a in other_fail]
                if messagebox.askyesno("Bugreport", "In der Testmod gibt es außerdem Einträge aus einem anderen "
                                                    "Fall (z. B. weil der Fall neu geladen wurde):\n\n  "
                                       + "\n  ".join(lines[:12]) + "\n\nMit in diesen Bugreport übernehmen?"):
                    rels += other_rels
                    sel_keys += other_keys
                    self._extra_fail_cases = {a["case"] for a in other_fail}
            if not rels and not sel_keys:
                if not (all_rels or all_keys):
                    messagebox.showinfo("Testmod", "In diesem Fall gibt es noch keine Änderungen in der Testmod.")
                    return
                if not messagebox.askyesno("Bugreport", "Noch nichts als „✓ funktioniert“ markiert.\n\n"
                                                        "Alle Änderungen dieses Falls als UNGETESTET übernehmen?"):
                    return
                rels, sel_keys = all_rels, all_keys
        tested = all(t.result("file", r) == "ok" for r in rels) and all(t.result("loc", k) == "ok" for k in sel_keys)
        parts = []
        for rel in rels:
            try:
                d = t.diff(rel)
            except OSError:
                d = ""
            if d:
                parts.append(f"```diff\n{d}\n```")
        if sel_keys:
            block = self._loc_block(sel_keys, loc)
            if block:
                parts.append("Localisation (tested via a `localisation/replace/` override):\n" + block)
        if self.var_fails.get():
            fails = self._failed_lines(case)
            if fails:
                parts.append("Tried without success:\n" + "\n".join(fails))
        if not parts:
            messagebox.showinfo("Testmod", "Keine Änderungen gegenüber dem Original gefunden.")
            return
        page = self.app.report_page
        new = "\n\n".join(parts)
        cur = page.txt["fix"].get("1.0", "end").strip()
        if cur and cur != new:
            ans = messagebox.askyesnocancel(
                "Bugreport", "Im Feld „Suggested fix“ steht schon etwas.\n\n"
                             "Ja = ersetzen\nNein = darunter anhängen\nAbbrechen = nichts tun")
            if ans is None:
                return
            if ans is False:
                new = cur + "\n\n" + new
        page._set(page.txt["fix"], new)
        page.var_tested.set(tested)
        page.preview()
        self.app.jlog("Testmod → Bugreport", new, meta={"getestet": "ja" if tested else "nein"})
        self.app.var_info.set(f"In den Bugreport übernommen: {len(rels)} Datei(en), {len(sel_keys)} Textkorrektur(en)"
                              + ("" if tested else " – NICHT alles als funktioniert markiert"))
        self.app.main.select(self.app.page_rep)


# ==========================================================================
# Mod-Versionen
# ==========================================================================
class NewsPage:
    """Was ist zwischen zwei Fassungen der Mod anders? Nach Definitionen, mit Bezug zu Fällen, Berichten und Testmod. Jede Seite ist frei wählbar, siehe sides.py."""

    HOW = "Liest nur, ändert nichts. Fork muss nicht offen sein, es zählen Versionen, die Fork schon geholt hat."

    def __init__(self, app, page: ttk.Frame):
        self.app = app
        self.sources: list[sides.Source] = []
        self.stands: dict[str, list[sides.Stand]] = {}
        self.at: dict[str, sides.Stand | None] = {"old": None, "new": None}      # der gewählte Stand selbst, nie seine Nummer in der Liste
        self._asking: set[str] = set()                       # Ordner, deren Verlauf gerade gelesen wird
        self._looking = 0
        self.summary = ""
        self.compared = self._asked = None                   # verglichene Seiten; Zeile, zu der gerade der letzte Commit gesucht wird
        self.changes: list[modnews.Change] = []
        self.shown: list[modnews.Change] = []
        self.pick: dict[str, tuple[ttk.Combobox, ttk.Combobox]] = {}
        self.now: dict[str, sides.Source | None] = {"old": None, "new": None}
        self.wish: dict[str, str] = {}                       # Seite -> Commit, der dort stehen soll, sobald der Verlauf gelesen ist
        self.only: tuple[str, set[str], set[str]] | None = None      # (worum es geht, Namen, Dateien): nur diese Stellen zeigen
        both = ttk.Frame(page)
        both.pack(fill="x", pady=(0, 6))
        for side, head in (("old", "A"), ("new", "B")):
            ttk.Label(both, text=head, style="Title.TLabel").pack(side="left")
            where = tip(ttk.Combobox(both, width=34), "Welche Fassung? Tippe einen Teil von Name, Version oder Datum, dann stehen nur die passenden in der Liste. Eintragen kannst du sie unter ⚙ Einstellungen, „Ordner“.")
            where.pack(side="left", padx=(4, 8))
            where.log_name, where.log_value = f"Fassung {head}", lambda w=where: f"Nr. {w.current() + 1}"      # Namen und Pfade gehören nicht ins Protokoll
            where.bind("<<ComboboxSelected>>", lambda e, side=side: self._source_chosen(side))
            where.bind("<KeyRelease>", lambda e, side=side: self._typed(side, e))
            for ev in ("<Return>", "<FocusOut>"):
                where.bind(ev, lambda e, side=side: self._entered(side))
            which = tip(ttk.Combobox(page, state="readonly", width=34), "Welcher Stand dieses Ordners? Voreingestellt ist er so, wie er jetzt daliegt.")
            which.log_name = "Stand"
            which.log_value = lambda w=which: f"Nr. {w.current() + 1}"      # im Entwicklungsstand steht dort, was andere geschrieben haben
            which.bind("<<ComboboxSelected>>", lambda e, side=side: self._stand_chosen(side))
            self.pick[side] = (where, which)
            if side == "old":
                self.btn_swap = tip(ttk.Button(both, text="⇄ Tauschen", command=self.swap), "Macht A zu B und B zu A.")
                self.btn_swap.pack(side="left", padx=(0, 8))
        self.cmb_old, self.cmb_new = self.pick["old"][1], self.pick["new"][1]
        self.btn = tip(ttk.Button(both, text="▶ A mit B vergleichen", style="Accent.TButton", command=self.run), "Liest beide Fassungen und zeigt, was in B anders ist als in A. Geändert wird nichts.")
        self.btn.pack(side="left")
        self.btn_pairs = tip(ttk.Menubutton(both, text="🕘 Zuletzt"), "Die Paare, die du zuletzt verglichen hast.")
        self.btn_pairs.menu = tables.new_menu(self.btn_pairs)
        self.btn_pairs.menu.configure(postcommand=self._fill_pairs)
        self.btn_pairs.configure(menu=self.btn_pairs.menu)
        self.btn_pairs.pack(side="left", padx=(6, 0))
        self.btn_plan = tip(ttk.Button(both, text="✅ In den Testplan übernehmen …", command=self.to_plan, state="disabled"), "")
        self.btn_plan.pack(side="right", padx=(6, 0))
        self.btn_copy = tip(ttk.Button(both, text="📋 Zusammenfassung …", command=self.copy, state="disabled"), "Kurz und auf Englisch, zum Beispiel für Discord.")
        self.btn_copy.pack(side="left", padx=6)
        flow.Wrap(both, app.scale)
        self.row_stand = ttk.Frame(page)                     # nur, wenn eine Seite einen Git-Verlauf hat
        self.heads = {}
        for side, head in (("old", "Stand von A:"), ("new", "Stand von B:")):
            self.heads[side] = ttk.Label(self.row_stand, text=head)
        self.row_tell = ttk.Frame(page)
        self.row_tell.pack(fill="x", pady=(0, 6))
        self.lbl_tell = app._wrapped(ttk.Label(self.row_tell, style="Muted.TLabel"))
        self.lbl_tell.pack(side="left", fill="x", expand=True)
        self.row_only = ttk.Frame(page)                      # nur, wenn man von einem Fall oder Bericht kommt
        tip(ttk.Button(self.row_only, text="Alles zeigen", style="Small.TButton", command=lambda: self.point("", (), ())), "Zeigt wieder alle Änderungen.").pack(side="right", padx=(8, 0))
        self.lbl_only = app._wrapped(ttk.Label(self.row_only))
        self.lbl_only.pack(side="left", fill="x", expand=True)
        self.gone = ttk.Frame(page)                          # nur, wenn es noch nichts zu vergleichen gibt
        ttk.Button(self.gone, text="⚙ Ordner eintragen …", style="Small.TButton", command=lambda: app.show_settings("folders")).pack(side="right", padx=(8, 0))
        self.lbl_gone = app._wrapped(ttk.Label(self.gone, style="Muted.TLabel"))
        self.lbl_gone.pack(side="left", fill="x", expand=True)
        top = ttk.Frame(page)
        top.pack(fill="x", pady=(0, 6))
        self.var_hits = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="nur was meine Fälle oder die Testmod betrifft", variable=self.var_hits,
                        command=self.fill).pack(side="left", padx=(0, 12))
        ttk.Label(top, text="Suche:").pack(side="left")
        self.var_search = tk.StringVar()
        ttk.Entry(top, textvariable=self.var_search, width=24).pack(side="left", padx=4)
        self.var_search.trace_add("write", lambda *_: self.fill())
        self.var_sum = tk.StringVar(value=self.HOW)
        app._wrapped(ttk.Label(page, textvariable=self.var_sum, style="Muted.TLabel")).pack(fill="x", pady=(0, 6))
        row = self._row_game = ttk.Frame(page)
        row.pack(fill="x", pady=(0, 6))
        self.lbl_need = app._wrapped(ttk.Label(page))        # kommt und geht
        b = tip(ttk.Button(row, text="🪐 Stellaris-Fassungen vergleichen …", command=lambda: vanilla.show(app)), "Was hat sich im Grundspiel geändert, und betrifft es die Mod?")
        b.pack(side="left")
        app.shelf.add(b)
        self.lbl_game = app._wrapped(ttk.Label(row))
        self.lbl_game.pack(side="left", fill="x", expand=True, padx=8)
        app.after_idle(self.remind)
        pan = ttk.PanedWindow(page, orient="horizontal")
        panes.Panes(pan, app.scale)
        pan.pack(fill="both", expand=True)
        left, right = ttk.Frame(pan, padding=(0, 0, 8, 0)), ttk.Frame(pan, padding=(8, 0, 0, 0))
        pan.add(left, weight=3)
        pan.add(right, weight=2)
        self.tree = app._tree(left, [("first", "Testen", 95, False), ("hint", "Betrifft", 300, True), ("kind", "Art", 70, False), ("name", "Name", 280, True), ("gap", "Text fehlt", 130, False),
                                     ("state", "Änderung", 110, False), ("need", "Neues Spiel?", 170, False), ("file", "Datei", 280, True)], name="versions", picks=("first", "kind", "gap", "state", "need", "hint"), count=True)
        self.tree.log_ids = True                             # Namen aus dem Entwicklungsstand kommen nicht ins Protokoll
        self.tree.table.total = lambda: len(self.changes)
        whatnext.reports(app, self.tree, lambda row: self.shown[int(row)])
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show())
        ttk.Label(right, text="Unterschied (- alt, + neu)", style="Head.TLabel").pack(anchor="w")
        self.txt = app._textbox(right)
        self.txt.master.pack(fill="both", expand=True)

    def remind(self):
        """Eine Zeile, solange die installierte Fassung von Stellaris nicht gesichert ist: Nach dem nächsten Update wäre ihr Stand weg."""
        stands = vanilla.stands(self.app)
        missing = stands.missing(self.app._paths()[1])
        self.lbl_game.configure(text=f"⚠ Gesicherte Stellaris-Stände: {vanilla.LOST}" if stands.lost else f"⚠ Stellaris {missing} ist noch nicht gesichert. Nach dem nächsten Update lässt es sich nicht mehr vergleichen." if missing else "")
        return missing

    def forget(self):
        """Vergleich gehört zu einem anderen Mod-Ordner."""
        self.sources, self.stands, self.changes, self.summary, self.now = [], {}, [], "", {"old": None, "new": None}
        self.at = {"old": None, "new": None}
        self.compared, self.only = None, None
        self.row_only.pack_forget()
        self.btn_plan.configure(state="disabled")
        self._looking += 1
        self.btn_copy.configure(state="disabled")
        for c in (*self.pick["old"], *self.pick["new"]):
            c.configure(values=[])
            c.set("")
        self.app._set_text(self.txt, "")
        self.show_need()
        self.fill()

    def show_need(self):
        """Schild über der Tabelle: Was davon wirkt erst in einem neuen Spiel?"""
        n = {level: [c for c in self.changes if c.need == level] for level in (newgame.SURE, newgame.MAYBE)}
        why = lambda got: ", ".join(dict.fromkeys(tr(c.why) for c in got))
        lines = [f"⚠ {tr(level)}: {len(got)} ({why(got)})" for level, got in n.items() if got]
        if n[newgame.MAYBE]:
            lines[-1] += ". " + tr("Das ist eine Vermutung.")
        self.lbl_need.configure(text="\n".join(lines), foreground=self.app.pal["warn"])
        if lines:
            self.lbl_need.pack(fill="x", pady=(0, 6), after=self._row_game)
        else:
            self.lbl_need.pack_forget()

    PAIRS, KEPT = "mods_pairs", 8                            # zuletzt verglichene Paare, das neueste zuerst

    def refresh(self):
        """Fassungen laden, im Hintergrund: Ein Ordner kann auf einer Platte liegen, die erst anlaufen muss."""
        app = self.app
        self._looking += 1
        now, sources = self._looking, sides.found(app.cfg)

        def work():
            got = sides.look(sources)
            app.q.put(("callback", lambda: now == self._looking and self._loaded(got)))
        threading.Thread(target=work, daemon=True).start()

    def _loaded(self, sources: list[sides.Source]):
        before = {side: (s.id, self.at[side].sha if self.at[side] else "") for side, s in self.now.items() if s}
        self.sources, self.stands, self._asking = sources, {}, set()
        for side in self.pick:
            self.pick[side][0].configure(values=[s.label() for s in sources])
        start = self._usual()
        if all(self._by(k) for k, _ in before.values()):
            start |= before
        for side in self.pick:
            key, sha = start.get(side, ("", ""))
            self._set(side, self._by(key), sha)
        self._tell()
        self._go_on()

    def _by(self, key: str) -> sides.Source | None:
        return next((s for s in self.sources if s.id == key), None)

    def pairs(self) -> list[tuple[tuple[str, str], tuple[str, str]]]:
        """[((Ordner, Commit), (Ordner, Commit))]. Bis 1.297.0 stand dort nur der Ordner. Zweimal dasselbe ist kein Paar."""
        got, out = self.app.cfg.get(self.PAIRS), []
        for p in got if isinstance(got, list) else ():
            if isinstance(p, list) and len(p) == 2:
                a, b = ((x, "") if isinstance(x, str) else tuple(x) if isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) for y in x) else None for x in p)
                if a and b and a != b:
                    out.append((a, b))
        return out

    def _usual(self) -> dict[str, tuple[str, str]]:
        """Vorgabe: das zuletzt verglichene Paar, sonst die veröffentlichte Fassung gegen das Neueste, was da ist."""
        for a, b in self.pairs():
            if self._by(a[0]) and self._by(b[0]):
                return {"old": a, "new": b}
        if not self.sources:
            return {}
        first = next((s for s in self.sources if s.key == sides.WORKSHOP), self.sources[-1])
        rest = [s for s in self.sources if s is not first]
        return {"old": (first.id, ""), "new": (rest[0].id, "")} if rest else {"old": (first.id, self.BEFORE), "new": (first.id, self.NEWEST)}

    def _fill_pairs(self):
        m, n = self.btn_pairs.menu, 0
        m.delete(0, "end")
        for a, b in self.pairs():
            x, y = self._by(a[0]), self._by(b[0])
            if x and y:
                n += 1
                m.add_command(label=f"{self._name(x, a[1])}  →  {self._name(y, b[1])}", command=lambda x=x, y=y, a=a, b=b: (self._set("old", x, a[1]), self._set("new", y, b[1]), self._tell()))
        if not n:
            m.add_command(label=tr("Noch nichts verglichen"), state="disabled")

    NEWEST, BEFORE = "neueste", "vorige"                     # statt eines Commits: der oberste und der darunter

    def _name(self, source: sides.Source, sha: str) -> str:
        stand = sha and (next((x for x in self.stands.get(source.id, ()) if x.sha == sha), None) or source.at(sha))
        return f"{source.name or tr(sides.NAMES[source.key])} · {stand.short}" if stand else source.label()

    def _set(self, side: str, source: sides.Source | None, sha: str = ""):
        where, which = self.pick[side]
        self.now[side], self.at[side] = source, None
        where.set(source.label() if source else "")
        where.configure(values=[s.label() for s in self.sources])
        which.configure(values=[tr("Ordner, wie er jetzt ist")])
        which.current(0)
        if source:
            self.wish[side] = sha
            if not source.repo:                              # ohne Verlauf gibt es nichts nachzulesen
                self.stands.setdefault(source.id, [sides.Stand(tr("Ordner, wie er jetzt ist"), "", source.version())])
            self._show_stands(side) if source.id in self.stands else self._ask_stands(source)

    def _ask_stands(self, source: sides.Source):
        """Der Git-Verlauf kommt nach, er kann groß sein. Je Ordner wird er nur einmal gelesen, das Ergebnis gilt für beide Seiten."""
        app, now = self.app, self._looking
        if source.id in self._asking:
            return
        self._asking.add(source.id)
        asked = [x for x in dict.fromkeys(self.wish.values()) if x and x not in (self.NEWEST, self.BEFORE)]

        def got(rows):
            if now != self._looking:
                return
            self._asking.discard(source.id)
            self.stands[source.id] = rows
            for side, s in self.now.items():
                if s is source:
                    self._show_stands(side)
            self._go_on()

        def work():
            rows = source.stands()
            rows[-1:-1] = [x for sha in asked if sha not in {r.sha for r in rows} and source.repo and (x := source.at(sha))]      # ein älterer, den man zuletzt verglichen hat
            app.q.put(("callback", lambda: got(rows)))
        threading.Thread(target=work, daemon=True).start()

    def _show_stands(self, side: str):
        source, which, sha = self.now[side], self.pick[side][1], self.wish.get(side, "")
        rows = self.stands[source.id]
        if sha and sha not in (self.NEWEST, self.BEFORE) and all(x.sha != sha for x in rows) and source.repo and (x := source.at(sha)):
            rows.insert(-1, x)
        which.configure(values=[x.label for x in rows])
        n = {self.NEWEST: 0, self.BEFORE: min(1, len(rows) - 1)}.get(sha)
        which.current(n if n is not None else next((n for n, x in enumerate(rows) if x.sha == sha), len(rows) - 1))
        self._stand_chosen(side)

    def _stand_chosen(self, side: str):
        rows, n = self.stands.get(self.now[side].id, []) if self.now[side] else [], self.pick[side][1].current()
        self.at[side] = rows[n] if 0 <= n < len(rows) else None
        self._tell()

    def _typed(self, side: str, e):
        """Beim Tippen bleiben nur die passenden Fassungen in der Liste."""
        if e.keysym in ("Up", "Down", "Return", "Escape", "Tab"):
            return
        where = self.pick[side][0]
        words = where.get().lower().split()
        where.configure(values=[x for s in self.sources if all(w in (x := s.label()).lower() for w in words)])

    def _entered(self, side: str):
        """Genau eine passt: die ist es. Sonst steht wieder da, was gewählt war."""
        where = self.pick[side][0]
        rows = list(where.cget("values"))
        hit = next((s for s in self.sources if s.label() == where.get()), None) or (next((s for s in self.sources if s.label() == rows[0]), None) if len(rows) == 1 else None)
        if hit and hit is not self.now[side]:
            self._set(side, hit)
            self._tell()
        elif where.get() != (label := self.now[side].label() if self.now[side] else ""):
            where.set(label)
        where.configure(values=[s.label() for s in self.sources])

    def _source_chosen(self, side: str):
        self._entered(side)

    def swap(self):
        a, b = self._chosen("old"), self._chosen("new")
        if a and b:
            self._set("old", b[0], b[1].sha)
            self._set("new", a[0], a[1].sha)
            self._tell()

    def _chosen(self, side: str) -> tuple[sides.Source, sides.Stand] | None:
        """None auch, solange der Verlauf noch gelesen wird: Verglichen wird nur, was dasteht."""
        s, at = self.now[side], self.at[side]
        return (s, at) if s and at else None

    def _time(self, side: str) -> float:
        got = self._chosen(side)
        try:
            return 0.0 if not got else self._times(got[0], got[1].sha) if got[1].sha else got[0].when
        except Exception:  # noqa: BLE001 – fremdes Repo: dann gibt es eben keinen Hinweis
            return 0.0

    def _tell(self):
        """Eine Zeile, was herauskommt. Der Stand steht nur da, wenn es mehr als einen gibt."""
        many = [side for side, s in self.now.items() if s and len(self.stands.get(s.id, ())) > 1]
        for w in self.row_stand.pack_slaves():
            w.pack_forget()
        for side in many:
            self.heads[side].pack(side="left", padx=(0, 4))
            self.pick[side][1].pack(in_=self.row_stand, side="left", padx=(0, 12))
            self.pick[side][1].lift()
        self.row_stand.pack(fill="x", pady=(0, 6), before=self.row_tell) if many else self.row_stand.pack_forget()
        alone = not self.sources or len(self.sources) == 1 and not many
        bad = [s.problem for s in self.now.values() if s and s.problem]
        self.lbl_gone.configure(text=" ".join(tr(x) for x in (["Zum Vergleichen braucht es zwei Fassungen oder eine mit Git-Verlauf."] if alone else []) + bad))
        self.gone.pack(fill="x", pady=(0, 6), before=self._row_game) if alone or bad else self.gone.pack_forget()
        late = (a := self._time("old")) and (b := self._time("new")) and a > b + 60
        self.lbl_tell.configure(text=followup.join("Zeigt, was in B anders ist als in A.", "A ist neuer als B. Vielleicht möchtest du sie tauschen." if late else ""))

    @staticmethod
    def _names(d: dict) -> set[str]:
        """Namen in der Mod, um die es in diesem Fall geht."""
        hits = d.get("hits", [])
        names = {h["key"] for h in hits if h.get("art") in ("Event", "Objekt") or h.get("text") in ("vergebene Technologie",)}
        return names | {h["key"] for h in hits if h.get("art") == "Text" and any(h["key"].startswith(n) for n in names)}

    def names_of(self, f: Path) -> set[str]:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            return self._names(d) | set(cs.case_names(d).values())
        except (OSError, ValueError, AttributeError, KeyError, TypeError):
            return set()

    def _cases(self) -> list[tuple]:
        """(Titel, Namen, Nummer im Berichte-Repo oder 0). Mit Nummer steht der Titel von dort da."""
        out = []
        titles = {v["no"]: v.get("title") for v in self.app.repo.links.values()}
        base = self.app.CASES
        for f in list(base.glob("*.json")) + list((base / "_archiv").glob("*.json")):
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            title = (cs.titles(d.get("bugreport", {}))[0] or d.get("title") or f.stem)[:60]
            names = self._names(d)
            no = followup.issue(self.app, str(d.get("link") or ""), str(d.get("report") or ""))
            title = str(titles.get(no) or title)[:60]
            if names and (title, names, no) not in out:
                out.append((title, names, no))
        return out

    def run(self):
        a, b = self._chosen("old"), self._chosen("new")
        if (not a or not b) and self._asking:
            refuse.why(self.app, "Der Git-Verlauf wird noch gelesen. Einen Moment bitte.")
            return
        if not a or not b:
            refuse.why(self.app, "Es gibt noch nichts zu vergleichen. Trage unter ⚙ Einstellungen, „Ordner“ zwei Fassungen ein.")
            return
        if a[0] is b[0] and a[1].sha == b[1].sha:
            messagebox.showinfo("Mod-Versionen", "Bitte zwei verschiedene Versionen wählen.")
            return
        app = self.app
        if app._beside and app.hindered():
            return
        mod = Path(app.var_mod.get())
        t = tm.TestMod(mod)
        testfiles = [x["rel"] for x in t.status()] if t.exists else []
        testkeys = list(t.loc_entries()) if t.exists else []
        cases, rows = self._cases(), list(app.repo.links.values())
        beta = next((s for s in self.sources if s.key == sides.BETA), None) if b[0].key == sides.DEV and a[0].key != sides.BETA else None      # die neueste
        pair = (a[0].id, a[1].sha), (b[0].id, b[1].sha)
        app.cfg[self.PAIRS] = [[list(x), list(y)] for x, y in (pair, *(p for p in self.pairs() if p != pair))][:self.KEPT]
        app.save_cfg()
        app._set_busy(True, "Vergleiche Versionen …")
        say = lambda m: app.q.put(("info", m))

        def vanilla(code: str) -> set[str]:
            index = scanner.LocIndex()
            scanner.load_loc_dir(Path(app.cfg["game_root"]), code, "vanilla", index)
            return {k.lower() for k in index.entries.get(code, {})}

        def begins() -> set[str]:
            say("Sehe nach, welche Events beim Spielstart laufen …")
            return newgame.read_start_events(b[0].root, modnews.definitions)

        def work():
            try:
                ch, files = modnews.between(a[0].side(a[1]), b[0].side(b[1]), say, begins)
                modnews.mark(ch, files, cases, testfiles, testkeys)
                reports = sides.touched(ch, rows)
                for r, hit in reports:
                    for c in hit:
                        c.reports[r["no"]] = str(r.get("title") or "")[:60] or c.reports.get(r["no"], "")
                        modnews.named(c)
                say("Sehe nach, ob neue Objekte Texte haben …")
                whatnext.gaps(ch, b[0].side(b[1]), vanilla)
                only = sides.not_yet(ch, sides.Folder(beta.root)) if beta else None
                app.q.put(("callback", lambda: self._done(ch, files, a, b, reports, only)))
            except Exception as exc:  # noqa: BLE001
                err = "Versionsvergleich fehlgeschlagen" + ("." if sides.DEV in (a[0].key, b[0].key) else f": {exc}")      # die Meldung kann Namen von dort enthalten
                app.q.put(("error", err))
        threading.Thread(target=work, daemon=True).start()

    def _times(self, source: sides.Source, sha: str) -> float:
        return source.repo.commit(sha)["time"]

    def _done(self, ch, files, a, b, reports=(), only=None):
        self.changes, self.compared = ch, (a, b)
        dev = any(s.key == sides.DEV for s, _ in (a, b))
        self.btn_plan.configure(state="disabled" if dev or not ch else "normal")
        self.btn_plan._tip.text = whatnext.WHY if dev else "Was zuerst zu testen ist, steht oben. Vorher siehst du alles und wählst aus."
        old, new = sides.title(*a), sides.title(*b)
        secret = tuple(dict.fromkeys(sides.ENGLISH[s.key] for s, _ in (a, b) if not s.public))
        self.summary = sides.summary(ch, sides.title(*a, True), sides.title(*b, True), reports, secret, only, lambda st: next((e for e, d in pullcase.STATUS.items() if d == st), "reported"))
        self.secret = secret
        self.btn_copy.configure(state="normal")
        text = modnews.report(ch, old, new)
        if reports:
            text = tr("Berichte, die eine geänderte Stelle nennen. Geändert heißt nicht behoben:") + "\n" + "\n".join(f"  #{r['no']} {r['title']} ({tr(r.get('status') or '–')}): {', '.join(dict.fromkeys(c.name for c in hit[:5]))}" for r, hit in reports[:40]) + "\n\n" + text
        n = {s: sum(c.state == s for c in ch) for s in ("neu", "geändert", "entfernt")}
        hits = sum(1 for c in ch if c.hint)
        self.var_sum.set(" ".join(tr(x) for x in (f"{old} → {new}: {len(files)} Dateien, " + ", ".join(f"{v} {k}" for k, v in n.items()) +
                         (". 1 Änderung betrifft deine Fälle, Berichte oder die Testmod (steht oben)." if hits == 1 else f". {hits} Änderungen betreffen deine Fälle, Berichte oder die Testmod (stehen oben)." if hits else
                          ". Keine Änderung betrifft direkt deine Fälle oder die Testmod."), "" if self.app.repo.when else "Berichte aus dem Berichte-Repo sind nicht dabei: Es wurde noch nie abgeglichen („Meldungen“, „Abgleichen“).") if x))
        self.show_need()
        self.fill()
        self.app._set_text(self.txt, text)
        self._say_only()
        if sides.DEV in (a[0].key, b[0].key):                # davon bleibt nichts auf der Platte, und im Protokoll steht nur, dass verglichen wurde
            self.app._set_busy(False, "Versionsvergleich mit dem Entwicklungsstand fertig.")
            return
        out = self.app.journal.base / "versionen"
        out.mkdir(parents=True, exist_ok=True)
        name = "_".join(re.sub(r"\W+", "-", x) for x in (old, new))
        (out / f"{name}.txt").write_text(text, encoding="utf-8")
        self.app._set_busy(False, f"Versionsvergleich {old} → {new} fertig (Text: debug\\versionen\\{name}.txt).")

    def copy(self):
        """Vor dem Kopieren zu sehen, denn es geht an andere. Mit Warnung, wenn eine Seite nicht öffentlich ist."""
        if self.secret and not messagebox.askyesno("Nicht öffentlich", f"Der Vergleich enthält Angaben aus einer Quelle, die nicht jeder sehen darf: {', '.join(tr(sides.NAMES[k]) for k, e in sides.ENGLISH.items() if e in self.secret)}.\n\nBitte nur dort einfügen, wo das alle wissen dürfen, nicht in einem öffentlichen Kanal. Trotzdem kopieren?", icon="warning", default="no"):
            return
        self.app._set_text(self.txt, self.summary)
        self.app.copy_str(self.summary)

    def fill(self):
        term = self.var_search.get().strip().lower()
        self.shown = [c for c in self.changes if (c.hint or not self.var_hits.get()) and self._pointed(c) and
                      (not term or term in c.name.lower() or term in c.file.lower())]
        self.shown.sort(key=whatnext.order)
        self.tree.delete(*self.tree.get_children())
        for i, c in enumerate(self.shown[:5000]):
            self.tree.insert("", "end", iid=str(i), tags=("FEHLT_BEIDE",) if c.hint else (),
                             values=(tr(whatnext.LEVELS[whatnext.level(c)]), whatnext.about(c), tr(c.kind), c.name, whatnext.gap_word(c), tr(c.state), f"{tr(c.need)} ({tr(c.why)})" if c.need else "", c.file))

    # ---------- Von einem Fall, einem Bericht oder einer Fundstelle hierher ----------
    def point(self, title: str, names=(), files=()):
        """Nur diese Stellen zeigen. Ohne title wieder alles. Gibt es noch keinen Vergleich, beginnt er mit dem zuletzt benutzten Paar."""
        self.only = (title, {n.lower() for n in names if n}, {f.replace("\\", "/").lower() for f in files if f}) if title else None
        self.fill()
        self._say_only()
        self._go_on()

    def _go_on(self):
        """Wer von einem Fall kommt, will das Ergebnis sehen, nicht erst einen Knopf suchen."""
        if self.only and self.compared is None and not self.app._busy and self._chosen("old") and self._chosen("new") and (self.now["old"].id, self.at["old"].sha) != (self.now["new"].id, self.at["new"].sha):
            self.run()

    def _pointed(self, c: modnews.Change) -> bool:
        return not self.only or sides.base(c.name).lower() in self.only[1] or c.file.lower() in self.only[2]

    def _say_only(self):
        if not self.only:
            self.row_only.pack_forget()
            return
        n = len(self.shown)
        self.lbl_only.configure(text=followup.join(f"Zu „{self.only[0][:80]}“:", "Klicke auf „▶ A mit B vergleichen“, dann stehen hier die geänderten Stellen." if self.compared is None else f"{n} Stellen sind zwischen A und B geändert. Geändert heißt nicht behoben." if n > 1 else
                                                   "1 Stelle ist zwischen A und B geändert. Geändert heißt nicht behoben." if n else "Zwischen A und B hat sich an diesen Stellen nichts geändert."))
        self.row_only.pack(fill="x", pady=(0, 6), after=self.row_tell)
        if self.shown and self.tree.get_children():
            self.tree.selection_set("0")

    def show(self):
        sel = self.tree.selection()
        if sel:
            c = self.shown[int(sel[0])]
            miss = "".join(f"⚠ {tr('Text fehlt')} ({tr(name)}): {', '.join(c.gap[code][:6])}\n" for code, name in whatnext.LANGS if code in c.gap)
            self.app._set_text(self.txt, f"{c.name}  ({tr(c.state)})\n{c.file}\n{miss}\n" + (c.diff() or tr("(kein Textunterschied)")))
            self._say_when(c)

    def _say_when(self, c: modnews.Change):
        """Letzter Commit an dieser Datei, neben dem Fenster gesucht. Steht nur hier auf dem Bildschirm."""
        self._asked = c
        source, stand = self.compared[c.state != "entfernt"] if self.compared else (None, None)
        if not source or not source.repo:
            return

        def work():
            try:
                got = whatnext.touched(source.repo, stand.sha or source.here()[1], c.file)
                text = tr("Die letzte Änderung liegt weiter zurück, als der Git-Verlauf hier reicht.") if got is None else f"{tr('Datei zuletzt geändert')}: {time.strftime('%d.%m.%Y %H:%M', time.localtime(got[1]))}, „{got[0][:120]}“"
            except Exception:  # noqa: BLE001 – fremdes Repo: dann steht es eben nicht da
                return
            self.app.q.put(("callback", lambda: self._asked is c and self.txt.insert("3.0", text + "\n")))
        threading.Thread(target=work, daemon=True).start()

    def to_plan(self):
        """Vorher ansehen und auswählen. Aus dem Entwicklungsstand nie."""
        if not self.compared or any(s.key == sides.DEV for s, _ in self.compared):
            refuse.why(self.app, whatnext.WHY)
            return
        marked = [self.shown[int(i)] for i in self.tree.selection()]
        whatnext.Take(self.app, self.changes, marked if len(marked) > 1 else [], *(sides.title(*x) for x in self.compared))

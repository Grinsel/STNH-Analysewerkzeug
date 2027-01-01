"""Reiter „Meldungen“: alle Fälle mit Status, Filter und Link zum Beitrag."""
from __future__ import annotations

import json
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont
from tkinter import messagebox, ttk

import batch
import cases as cs
import devtalk
import digest
import flow
import followup
import glance
import lang
import locate
import look
import modnews
import newgame
import proof
import aibutton
import ais
import report as rp
import merge
import pullcase
import newpoint
import postlink
import refuse
import reposync
import retest
import retested
import setupwin
import skin
import statusnow
import suggest
import tables
import tags
import triage
import uptodate
from lang import tr
from tips import CellTip, tip

ALL, NONE, AUTO = "alle", "ohne Status", "automatisch gefunden"
ARCHIVE = "Archiv"
IN_REPO, ME = "im Repo", "ich"
COLUMNS = (("status", "Status", 165), ("kind", "Art", 175), ("title", "Titel", 300), ("plan", "Einschätzung der KI", 190), ("result", "Stand der Prüfung", 165), ("adds", "Nachträge", 170), ("about", "Event / Schlüssel", 170), ("tags", "Tags", 190), ("day", "Angelegt", 100),
           ("link", "Link", 60), ("where", "Ablage", 80), ("retest", "Nachtesten", 190), ("repo", "Repo-Nr.", 80), ("who", "Von", 110), ("forum", "Titel im Forum", 260))


class CasesPage:
    def __init__(self, app, page: ttk.Frame):
        self.app = app
        self._filled: tuple = ()                             # Stand beim letzten Füllen, siehe _state
        self.shown: dict[str, cs.Case] = {}
        self._all: tuple[list, list] = ([], [])              # was ohne Filter der Spalten in der Liste stünde: ohne und mit Archiv
        self._boxes: tuple[int, str] = (0, "")               # was die beiden Auswahllisten zuletzt gezeigt haben
        self._presort: triage.Window | None = None
        top = ttk.Frame(page)
        top.pack(fill="x", pady=(0, 6))
        self.btn_post = ttk.Button(top, text="↗ Beitrag", command=self.open_link)
        self.btn_post.pack(side="right", anchor="n")
        postlink.both_ways(app, self.btn_post, lambda: sel[0].link if (sel := self._chosen()) else "")
        ttk.Button(top, text="Fall öffnen", style="Accent.TButton", command=self.open_case).pack(side="right", anchor="n", padx=6)
        find = flow.Flow(top, app.scale)
        find.pack(side="left", fill="x", expand=True)
        self.filters = (ALL, *cs.STATUS, NONE, AUTO, devtalk.ASKED, followup.OPEN, followup.TEST_OPEN)
        self.cmb = ttk.Combobox(find, state="readonly", width=20)
        self.cmb.log_name = "Status"                         # fürs Protokoll: Die Beschriftung entsteht erst danach
        self.cmb.bind("<<ComboboxSelected>>", lambda e: self.fill())
        find.add(ttk.Label(find, text="Status:"), self.cmb)
        self.cmb_tag = ttk.Combobox(find, state="readonly", width=18)
        self.cmb_tag.log_name = "Tag"
        self.cmb_tag.bind("<<ComboboxSelected>>", lambda e: self.fill())
        find.add(ttk.Label(find, text="Tag:"), self.cmb_tag)
        self.var_search = tk.StringVar()
        find.add(ttk.Label(find, text="Suche:"), ttk.Entry(find, textvariable=self.var_search, width=26))
        self.var_search.trace_add("write", lambda *_: self.fill())
        self.away_shown = False                              # Archiv bis zum nächsten Start zeigen, auch wenn es sonst ausgeblendet ist
        find.add(ttk.Button(find, text="💡 Neuer Vorschlag", command=app.new_suggestion))
        find.add(tip(ttk.Button(find, text="🌐 Fall holen …", command=lambda: pullcase.Window(app)), "Einen Fall aus dem Berichte-Repo holen, nur lesend."))
        self.btn_sync = tip(ttk.Button(find, text="🔄 Abgleichen", style="Accent.TButton", command=lambda: reposync.Window(app)), "Was ist neu im Berichte-Repo, wo ist der Status anders? Nur lesend.")
        find.add(self.btn_sync)
        # Was sich auf markierte Zeilen bezieht. Der Platz bleibt frei, damit die Tabelle nicht springt
        many = self.bar = flow.Flow(page, app.scale)
        many.pack(fill="x", pady=(0, 6))
        self.var_marked = tk.StringVar()
        self.cmb_set = ttk.Combobox(many, state="readonly", width=38, height=len(cs.STATUS))
        self.cmb_set.log_name = "Status setzen"
        self.tip_set = tip(self.cmb_set, "")._tip             # nennt die Namen aus dem Forum
        self.cmb_set.bind("<<ComboboxSelected>>", lambda e: self.set_status())
        many.add(ttk.Label(many, textvariable=self.var_marked, style="Head.TLabel"))
        many.add(ttk.Label(many, text="Status setzen:"), self.cmb_set)
        many.add(tip(ttk.Button(many, text="🏷 Tags …", command=self.pick_tags), "Tags für alle markierten Fälle setzen oder wegnehmen."))
        self.btn_talk = tip(ttk.Button(many, text=devtalk.button(0), command=self.dev_talk, state="disabled"), "Verlauf mit dem Entwickler: festhalten, prüfen und beantworten.")
        many.add(self.btn_talk)
        self.btn_add = tip(ttk.Button(many, text=followup.BUTTON, command=self.add_more, state="disabled"), "Neues zu einem gemeldeten Fall festhalten und weitergeben, ohne den Bericht zu ändern.")
        many.add(self.btn_add)
        self.btn_again = tip(ttk.Button(many, text=retested.BUTTON, command=self.tested, state="disabled"), "Ergebnis eines Nachtests festhalten, ohne KI. Der Status ändert sich mit.")
        many.add(self.btn_again)
        self.many_ai = aibutton.Pair(many, app, "🖥  Lokal analysieren", "☁  Mit Claude analysieren", self.analyse)
        self.btn_many_local, self.btn_many_claude = self.many_ai.first, tip(self.many_ai.second, "Ohne Prüfer.")
        self.model = ""                                     # leer = wie oben eingestellt
        self.cmb_model = ttk.Combobox(many, state="readonly", width=20)
        self.cmb_model.log_name = "Modell"
        self.cmb_model.bind("<<ComboboxSelected>>", lambda e: self._model_chosen())
        self.cmb_review = ttk.Combobox(many, state="readonly", width=11)
        self.cmb_review.log_name = "Prüfer"
        with_model, with_review = (ttk.Label(many, text="Modell:"), self.cmb_model), (ttk.Label(many, text="Prüfer:"), self.cmb_review)
        for w in with_model:
            w.gate = lambda: ais.used(app, ais.LOCAL)
        for w in with_review:
            w.gate = lambda: bool(ais.order(app))
        for g in ((self.btn_many_local,), with_model, with_review):
            many.add(*g)
        self.btn_triage = ttk.Button(many, text="⚖ Vorsortieren …", command=self.presort)
        self.btn_merge = ttk.Button(many, text="⧉ Zusammenlegen …", command=self.join)
        self.btn_triage.gate = lambda: bool(ais.order(app))
        for b in (self.btn_many_claude, self.many_ai.more, self.btn_triage, self.btn_merge):
            many.add(b)
        app.shelf.add(*self.many_ai.parts, *with_model, *with_review, self.btn_triage)
        many.hint = ttk.Label(many, style="Muted.TLabel", justify="left", text=self.MARK_AI)
        many.show(False)
        # Bitte nachtesten: gemeldete Fälle, deren Dateien sich seit der Meldung geändert haben
        self.hints: dict[str, retest.Hint] = {}
        self._top = many
        row = self.row_retest = ttk.Frame(page)
        row.pack(fill="x", pady=(0, 6))
        self.btn = ttk.Button(row, text="🔁 Bitte nachtesten?", command=self.run_retest)
        self.btn.pack(side="left")
        self.var_only = tk.BooleanVar(value=False)
        self.chk_only = ttk.Checkbutton(row, text="nur diese", variable=self.var_only, command=self.fill, state="disabled")
        self.chk_only.pack(side="left", padx=8)
        self.var_retest = tk.StringVar(value="Zeigt gemeldete Fälle, deren Dateien sich seit der Meldung geändert haben. Das ist keine Analyse und braucht keine KI.")
        app._wrapped(ttk.Label(row, textvariable=self.var_retest, style="Muted.TLabel")).pack(side="left", fill="x", expand=True)
        self.var_info = tk.StringVar()
        told = ttk.Frame(page)
        told.loose = True                                    # der Knopf zum Archiv kommt und geht
        told.pack(fill="x", pady=(0, 4))
        self.btn_away = ttk.Button(told, style="Small.TButton", command=self.toggle_archive)
        self.lbl_info = app._wrapped(ttk.Label(told, textvariable=self.var_info, style="Muted.TLabel"))
        self.lbl_info.pack(side="left", fill="x", expand=True)
        self.tree = app._tree(page, [(c, t, w, c in ("title", "about")) for c, t, w in COLUMNS], name="cases", left=("result",))
        t = self.tree.table
        t.own, t.refill, t.every, t.parts = self.sort_by, self.fill, lambda col: self._all[col == "where"], self._parts
        t.names = lambda col, v: v if col == "tags" or col == "who" and v != ME else tr(v)
        t.renamed = {tr(a): tr(b) for a, b in glance.WERE.items()} | glance.WERE
        t.order = {"status": cs.STATUS, "plan": (*cs.SIZES, *cs.WAYS)}
        t.offer("status", "kind", "title", "plan", "result", "adds", "tags", "where", "retest", "repo", "who")
        self.tree.table.home = ("day", True)                 # neueste oben
        self.tree.table.show(self.tree.table.home)
        self.tree.bind("<Double-1>", lambda e: self.tree.identify_row(e.y) and self.open_case())
        self.tree.bind("<Return>", lambda e: self.open_case())
        self.tree.bind("<<TreeviewSelect>>", lambda e: (self._show_hint(), self._show_bar()))
        self.tree.bind("<Button-3>", self._menu)
        self.tree.bind("<Button-1>", self._sign_clicked)
        CellTip(self.tree, "status", lambda i: "\n".join(x for x in (cs.in_forum(self.shown[i].status), retested.each(self.shown[i].tally), tr(self.NOT_YET if self._shut(self.shown[i]) else "Klick: Status ändern")) if x) if i in self.shown else "")
        CellTip(self.tree, "result", lambda i: tr("Klick: Was ist noch zu klären?") if i in self.shown and self.shown[i].level in (glance.YELLOW, glance.ORANGE) else "")
        self.skin = skin.Skin(app, self.tree, ("result", int(10 * app.scale), self._light), ("status", self._sign))
        self.var_hint = tk.StringVar()
        app._wrapped(ttk.Label(page, textvariable=self.var_hint)).pack(side="bottom", fill="x", pady=(4, 0), before=page.pack_slaves()[-1])      # vor der Tabelle: Wird es eng, gibt sie nach
        self.relabel(0)

    MARK_AI = "Fälle markieren (mehrere: Strg oder Umschalt + Klick), dann erscheinen hier Status setzen, Tags, Analysieren, Vorsortieren und Zusammenlegen."
    MARK = "Fälle markieren (mehrere: Strg oder Umschalt + Klick), dann erscheinen hier Status setzen, Tags und Zusammenlegen."

    def show_level(self):
        self.bar.hint.configure(text=self.MARK_AI if self.app.expert else self.MARK)

    def relabel(self, chosen: int | None = None):
        """Auswahllisten in der Anzeigesprache."""
        i = self.cmb.current() if chosen is None else chosen
        self.cmb.configure(values=[tr(x) for x in self.filters])
        self.cmb.current(max(i, 0))
        self._boxes = (self.cmb.current(), self._boxes[1])
        self.cmb_set.configure(values=[cs.with_forum(x) for x in cs.STATUS])
        self.tip_set.text = cs.forum_list()
        self.cmb_set.set("")
        i = self.cmb_review.current()
        self.cmb_review.configure(values=[tr(x) for x in self.REVIEWS])
        self.cmb_review.current(i if 0 <= i < len(self.REVIEWS) else int(self.REVIEWS[1] == "lokal" and not ais.ranked(self.app)))
        self.show_models()

    # ---------- Modell und Prüfer für die Reihe ----------
    @property
    def REVIEWS(self) -> tuple[str, ...]:                    # noqa: N802
        return ("ohne", *self.app.REVIEWERS)

    def ais_changed(self):
        self.cmb_review.configure(values=[tr(x) for x in self.REVIEWS])
        self.cmb_review.current(0)

    def show_models(self):
        """Vorbelegt ist das oben rechts eingestellte Modell. Eine eigene Wahl hier gilt nur für die markierten Entwürfe."""
        main = self.app.cmb_model
        self.cmb_model.configure(values=main.cget("values"))
        if self.model not in main.cget("values"):
            self.model = ""
        self.cmb_model.set(self.model or main.get())             # auch „kein Modell da“

    def _model_chosen(self):
        got = self.cmb_model.get()
        self.model = "" if got == self.app.model() else got

    # ---------- Liste ----------
    @staticmethod
    def _about(c: cs.Case) -> str:
        names = list(c.names.values())
        return ", ".join(names[:3]) + (f" (+{len(names) - 3})" if len(names) > 3 else "")

    @staticmethod
    def _kind(c: cs.Case) -> str:
        return "💡 " + suggest.KINDS.get(c.edition, "Vorschlag") if c.kind else proof.SIGN if c.unproven else AUTO if c.auto else "Fehler"

    def _state(self) -> tuple:
        """Woraus die Liste entsteht, außer den Filtern: Die melden sich selbst."""
        app = self.app
        return id(app.known_cases), cs.CaseIndex(app.SUGGESTIONS).stamp(), app.repo.changed, app.case_id(create=False), lang.current, self.archive_shown, app.expert, len(self.hints), int(time.time() // 300)

    def fill(self, again: bool = False):
        """again: Die Seite geht nur wieder auf. Hat sich nichts geändert, bleibt die Liste stehen."""
        app = self.app
        state = self._state()
        if again and state == self._filled:
            return
        self._filled = state
        self.show_models()
        ideas = suggest.listed(app.SUGGESTIONS)
        known, there = app.known_cases + ideas, {c.id for c in ideas}
        chosen = self.tree.selection()                      # bleibt markiert, z. B. beim Sortieren vor „Mit Claude analysieren“
        self.shown.clear()
        self.tree.delete(*self.tree.get_children())
        self._read_boxes()
        want = self.tree.table.filters
        rows = cs.select(known, ALL, self.var_search.get(), every=ALL)
        key = {"status": lambda c: cs.STATUS.index(s) if (s := statusnow.there(app, c) or c.status) in cs.STATUS else 99, "title": lambda c: c.title.lower(), "kind": self._kind,
               "about": lambda c: self._about(c).lower(), "day": lambda c: c.id, "link": lambda c: not c.link,
               "plan": lambda c: (cs.SIZES.index(c.size) if c.size in cs.SIZES else 9, cs.WAYS.index(c.way) if c.way in cs.WAYS else 9),
               "result": lambda c: glance.LEVELS.index(c.level) if c.level in glance.LEVELS else 9,
               "adds": lambda c: (-c.adds_open - c.tests_open, -c.adds - c.tests), "where": lambda c: c.archived, "tags": lambda c: (not c.tags, ", ".join(c.tags).lower()), "forum": lambda c: (not c.forum, c.forum.lower()), "retest": lambda c: self._hint_rank(c),
               "repo": lambda c: r["no"] if (r := app.repo.of(c)) else 10 ** 9, "who": lambda c: self._who(c).lower()}
        self._ask_hints(known)
        if self.var_only.get():
            rows = [c for c in rows if c.id in self.hints]
        self._all = [c for c in rows if self.archive_shown or not c.archived], rows
        rows = [c for c in rows if self.tree.table.passes(c)]
        away = sum(c.archived for c in rows)
        if not self.archive_shown and ARCHIVE not in want.get("where", ()):       # wer nach dem Archiv filtert, will es sehen
            rows = [c for c in rows if not c.archived]
        else:
            away = away if self.archive_shown else 0
        self._show_away(away, bool(want) or bool(self.var_search.get().strip()) or self.var_only.get())
        self._show_boxes(known)
        for col, down in reversed(self.tree.table.keys):    # erst nach der unwichtigsten Spalte, die Reihenfolge von Gleichem bleibt
            rows = sorted(rows, key=key[col], reverse=down)
        for c in rows:
            mark = "   ◀ " + tr("aktuell") if c.id == app.case_id(create=False) else ""
            self.shown[c.id] = c
            self.tree.insert("", "end", iid=c.id, values=(self._shown_status(c) + (f" → {tr('Vorschlag')}" if not c.kind and self._idea_of(c) in there else ""), tr(self._kind(c)), (devtalk.OPEN + " " if c.asked else devtalk.SIGN + " " if c.talks else "") + app.label(c) + mark, " · ".join(tr(x) for x in (c.size, c.way, "wartet auf Claude" if c.wait else "") if x), "     " + c.level_word if c.level else "", followup.standing(c.adds, c.adds_open, c.tests, c.tests_open), self._about(c), ", ".join(c.tags), c.day,
                                                          "✓" if c.link else "", (tr(ARCHIVE) if c.archived else "") + (f" → {c.into}" if c.into else ""),
                                                          self._hint_text(c), f"#{r['no']}" + " 👀" * (r.get("raw") == "seen") if (r := app.repo.of(c)) else "", tr(self._who(c)) if self._who(c) == ME else self._who(c), c.forum))
        self.tree.table.without(self._empty(known))
        self.tree.selection_set([i for i in chosen if i in self.shown])
        self.tree.table.arrow()
        self.tree.table.told()
        count = {s: sum(c.status == s for c in known) for s in cs.STATUS}
        self.var_info.set(f"{len(rows)} von {len(known)} Fällen · " + " · ".join(f"{s} ({n})" for s, n in count.items() if n or s in cs.STATUS[:3]))

    def _empty(self, known: list[cs.Case]) -> set[str]:
        """Spalten, in denen bei keinem einzigen Fall etwas steht. Ohne Fälle bleibt alles da."""
        has = {"plan": lambda c: c.size or c.way or c.wait, "result": lambda c: c.level, "adds": lambda c: c.adds or c.tests, "about": lambda c: c.names, "tags": lambda c: c.tags, "link": lambda c: c.link,
               "where": lambda c: c.archived or c.into, "retest": lambda c: c.id in self.hints, "repo": self.app.repo.of, "forum": lambda c: c.forum}
        return {col for col, of in has.items() if known and not any(of(c) for c in known)}

    def _light(self, row: str) -> str:
        """Farbe der Ampel, leer = keine."""
        return glance.colour(self.shown[row].level, self.app.dark) if row in self.shown and self.shown[row].level else ""

    def _sign(self, row: str) -> tuple | None:
        """Der Status als Schild: (Fläche, Schrift, Text)"""
        c = self.shown.get(row)
        colours = look.pill(statusnow.there(self.app, c) or c.status) if c else None
        return (*colours, self._shown_status(c) + ("" if self._shut(c) else " ▾")) if colours else None

    def _shown_status(self, c: cs.Case) -> str:
        """Hat ihn jemand im Berichte-Repo geändert, steht der von dort da."""
        return f"{statusnow.SIGN} {tr(theirs)}" if (theirs := statusnow.there(self.app, c)) else self._status(c)

    # ---------- Archiv ----------
    @property
    def archive_shown(self) -> bool:
        return self.away_shown or self.app.cfg.get("archive") == "show"

    def _who(self, c: cs.Case) -> str:
        """Von wem ist die Meldung? Der Name aus dem Repo steht nur hier in der Liste, nie im Fall."""
        return ((self.app.repo.of(c) or {}).get("who") or "–") if c.report and not c.sent and not c.belongs else "" if c.kind else ME

    news = 0                                                 # so viel Neues gab es beim letzten stillen Nachsehen

    def show_news(self, n: int):
        self.news = n
        if (page := getattr(self.app, "start_page", None)) and page.shown():
            page.fill()
        self.btn_sync.configure(text=f"🔄 Abgleichen ({n})" if n else "🔄 Abgleichen")

    def _show_away(self, n: int, searched: bool):
        """Was im Archiv liegt, wird nie verschwiegen: Der Knopf nennt die Zahl und zeigt es."""
        text = ("" if self.app.cfg.get("archive") == "show" else "Archiv wieder ausblenden" if self.away_shown else
                "" if not n else f"{n} Treffer im Archiv zeigen" if searched else f"{n} im Archiv ausgeblendet, zeigen")
        self.btn_away.configure(text=text)
        if text and not self.btn_away.winfo_manager():
            self.btn_away.pack(side="right", padx=(8, 0), before=self.lbl_info)
        elif not text:
            self.btn_away.pack_forget()

    def toggle_archive(self):
        self.away_shown = not self.away_shown
        self.fill()

    # ---------- Filter ----------
    def _parts(self, c: cs.Case, col: str) -> list[str]:
        """Werte einer Zelle zum Filtern, deutsch."""
        got = {"status": lambda: [c.status, statusnow.there(self.app, c)], "kind": lambda: [self._kind(c)] + [AUTO] * c.unproven, "title": lambda: [devtalk.ASKED] * bool(c.asked) + [devtalk.TALKED] * bool(c.talks), "plan": lambda: [c.size, c.way, "wartet auf Claude" if c.wait else ""],
               "result": lambda: [c.level_word if c.level else ""], "adds": lambda: [followup.OPEN] * bool(c.adds_open) + [followup.TEST_OPEN] * bool(c.tests_open) or [followup.GONE] * bool(c.adds + c.tests), "tags": lambda: list(c.tags), "where": lambda: [ARCHIVE if c.archived else ""], "retest": lambda: self._hint_parts(c), "repo": lambda: [IN_REPO] if self.app.repo.of(c) else [], "who": lambda: [self._who(c)]}[col]()
        return [x for x in got if x]

    QUICK = {AUTO: ("kind", AUTO), devtalk.ASKED: ("title", devtalk.ASKED), followup.OPEN: ("adds", followup.OPEN), followup.TEST_OPEN: ("adds", followup.TEST_OPEN), NONE: ("status", "")}      # was die Auswahlliste „Status“ sonst noch anbietet

    BOX = ("status", "kind", "title", "adds")                # Spalten, die diese Auswahlliste filtert

    def _read_boxes(self):
        """Die beiden Auswahllisten oben sind eine Abkürzung für die Filter der Spalten. Hat jemand dort etwas gewählt, gilt es."""
        want, i, tag = self.tree.table.filters, self.cmb.current(), self.cmb_tag.get()
        if i >= 0 and i != self._boxes[0]:
            for col in self.BOX:
                want.pop(col, None)
            if self.filters[i] != ALL:
                col, v = self.QUICK.get(self.filters[i], ("status", self.filters[i]))
                want[col] = {v}
        if tag != self._boxes[1]:
            want.pop("tags", None)
            if tag and tag != tr(ALL):
                want["tags"] = {tag}

    def _show_boxes(self, known: list[cs.Case]):
        """Und umgekehrt: Sie zeigen, was gilt. Passt es nicht in eine Zeile, steht dort „mehrere“."""
        want, several = self.tree.table.filters, tr("mehrere")
        now = [(col, v) for col in self.BOX for v in want.get(col, ())]
        at = next((i for i, x in enumerate(self.filters) if [self.QUICK.get(x, ("status", x))] == now), 0 if not any(c in want for c in self.BOX) else -1)
        if at >= 0:
            self.cmb.current(at)
        else:
            self.cmb.set(several)
        every = tr(ALL)
        values = [every, *dict.fromkeys([*tags.names(self.app.cfg), *sorted({t for c in known for t in c.tags})])]
        if list(self.cmb_tag.cget("values")) != values:
            self.cmb_tag.configure(values=values)
        mine = want.get("tags")
        self.cmb_tag.set(every if mine is None else next(iter(mine)) if len(mine) == 1 and "" not in mine else several)
        self._boxes = self.cmb.current(), self.cmb_tag.get()

    # ---------- Tags ----------
    def pick_tags(self) -> tags.Picker | None:
        """Alle markierten Fälle auf einmal. Was nur ein Teil hat, zeigt ein Strich."""
        app, sel = self.app, [c for c in self._chosen() if not c.kind]
        if not sel:
            if self.tree.selection():
                refuse.why(app, "Vorschläge haben im Forum eigene Tags, hier geht es nur um Fehler.")
            return None
        ids = [c.id for c in sel]
        now = {c.id: list(c.tags) for c in sel}
        order = tags.names(app.cfg)
        one = sel[0] if len(sel) == 1 and not sel[0].tags else None       # nur einer, noch ohne Tags: gleich mit seinem Vorschlag
        if one:
            now[one.id] = self._proposal(one)

        def write(todo: dict[str, list[str]]):
            """Fall -> seine neuen Tags"""
            failed = 0
            for c in sel:
                if c.id not in todo:
                    continue
                new = sorted(todo[c.id], key=lambda t: order.index(t) if t in order else 99)
                if c.id == app.case_id(create=False):        # offener Fall: sonst überschriebe das nächste Speichern die Wahl
                    app.report_page.tags = new
                    app.report_page.preview()
                    app.save_case()
                elif not cs.write_report(self._file(c), tags=new):
                    failed += 1
                    continue
                now[c.id] = new
            app.refresh_cases()
            self.fill()
            self.tree.selection_set([i for i in ids if i in self.shown])
            app.var_info.set(f"{failed} Fälle ließen sich nicht ändern." if failed else "1 Fall geändert." if len(todo) == 1 else f"{len(todo)} Fälle geändert.")

        def changed(name, on):
            write({c.id: [t for t in now[c.id] if t != name] + [name] * on for c in sel})
            return [t for t in dict.fromkeys(t for x in now.values() for t in x) if all(t in x for x in now.values())]
        every = [t for t in dict.fromkeys(t for x in now.values() for t in x) if all(t in x for x in now.values())]
        some = [t for t in dict.fromkeys(t for x in now.values() for t in x) if t not in every]
        if len(sel) == 1:
            return tags.Picker(app, every, some, changed, "Tags für 1 Fall", done=(lambda: now[one.id] and write({one.id: now[one.id]})) if one else None)
        return tags.Picker(app, every, some, changed, f"Tags für {len(sel)} Fälle", each=lambda: write({c.id: got for c in sel if not now[c.id] and (got := self._proposal(c))}))

    def _proposal(self, c: cs.Case) -> list[str]:
        """Vorschlag zu einem Fall aus der Liste. Beim offenen zählt, was das Fenster weiß."""
        app = self.app
        if c.id == app.case_id(create=False):
            return app.report_page.tag_proposal()
        try:
            return tags.of_case(tags.names(app.cfg), json.loads(self._file(c).read_text(encoding="utf-8")))
        except (OSError, ValueError, AttributeError):
            return []

    def _file(self, c: cs.Case) -> Path:
        """Der Fall kann inzwischen ins Archiv gekommen sein."""
        return next((x.file for x in self.app.known_cases if x.id == c.id), c.file)

    # ---------- Bitte nachtesten ----------
    def show_retest(self, on: bool):
        """Ohne Verlauf der Änderungen (öffentliche Fassung) gibt es nichts zu vergleichen."""
        if on:
            self.row_retest.pack(fill="x", pady=(0, 6), after=self._top)
        else:
            self.hints = {}
            self.var_only.set(False)
            self.row_retest.pack_forget()

    def _ask_hints(self, known: list[cs.Case]):
        """Fälle mit dem Status „bitte nachtesten“ gehören immer dazu, auch ohne Vergleich der Dateien und ohne Klick."""
        if not self.row_retest.winfo_manager():              # öffentliche Fassung
            return
        asked = {c.id: c for c in known if c.status == cs.RETEST and not c.archived and c.edition != locate.PUBLIC}
        for i, h in list(self.hints.items()):
            h.asked = i in asked
            if not (h.asked or h.direct or h.files):         # der Status ist inzwischen ein anderer
                del self.hints[i]
        for i, c in asked.items():
            if i not in self.hints:
                self.hints[i] = retest.Hint(c.since, rp.mod_hash(self.app.version), asked=True)
        if self.hints:
            self.chk_only.configure(state="normal")

    def _hint_rank(self, c: cs.Case) -> int:
        h = self.hints.get(c.id)
        return 3 if h is None else 0 if h.asked else 1 if h.direct else 2

    def _hint_parts(self, c: cs.Case) -> list[str]:
        h = self.hints.get(c.id)
        changed = "" if h is None else "selbst geändert" if h.direct else "nur die Datei geändert" if h.files else ""
        return [x for x in ("im Forum erbeten" if h and h.asked else "", changed) if x]

    def _hint_text(self, c: cs.Case) -> str:
        return ", ".join(tr(x) for x in self._hint_parts(c))

    def run_retest(self):
        app = self.app
        mod = Path(app.var_mod.get())
        if not (mod / ".git").is_dir():
            self.var_retest.set("Im Mod-Ordner gibt es keinen Git-Verlauf (.git) – Vergleich nicht möglich.")
            return
        if app._beside and app.hindered():
            return
        app.refresh_cases()
        known = [c for c in app.known_cases if c.edition != locate.PUBLIC]       # deren Versionen kennt der Verlauf der Beta nicht
        app._set_busy(True, "Prüfe gemeldete Fälle …")

        def work():
            try:
                res = retest.check(modnews.Repo(mod / ".git"), known, lambda m: app.q.put(("info", m)))
                app.q.put(("callback", lambda: self._retest_done(*res)))
            except Exception as exc:  # noqa: BLE001
                app.q.put(("error", f"Git-Verlauf nicht lesbar: {exc}"))
        threading.Thread(target=work, daemon=True).start()

    def _retest_done(self, hints: dict[str, retest.Hint], now: str, skipped: int):
        self.hints = hints
        self._ask_hints(self.app.known_cases)
        self.chk_only.configure(state="normal")
        self.var_only.set(bool(hints))
        self.var_retest.set(("1 Fall bitte" if len(hints) == 1 else f"{len(hints)} Fälle bitte ") + f" mit Version {now or '?'} nachtesten."
                            + (f" {skipped} übersprungen: Mod-Version der Meldung nicht im Git-Verlauf." if skipped else ""))
        self.app._set_busy(False, "Nachtesten: 1 Fall betroffen." if len(hints) == 1 else f"Nachtesten: {len(hints)} Fälle betroffen.")
        self.fill()

    def _show_bar(self):
        n = len(self.tree.selection())
        if n:                                                # sonst stünde kurz „0 markiert“ da
            self.var_marked.set(f"{n} markiert")
            one = self.shown.get(self.tree.selection()[0]) if n == 1 else None
            self.btn_talk.configure(text=devtalk.button(one.talks if one else 0), state="normal" if one and not one.kind else "disabled")
            self.btn_add.configure(text=followup.button(one.adds if one else 0), state="normal" if one and self._reported(one) else "disabled")
            self.btn_again.configure(state="normal" if one and self._reported(one) else "disabled")
        self.bar.show(bool(n))

    @staticmethod
    def _status(c: cs.Case) -> str:
        """Mit Zeichen davor, wenn die Korrektur erst in einem neuen Spiel wirkt oder nur einen Teil behebt."""
        return (newgame.SIGN + " " if c.new_game else "") + ("◐ " if c.status == cs.PARTLY else "") + (tr(c.status) if c.status else "–")

    def _show_hint(self):
        sel = [i for i in self.tree.selection() if i in self.hints]
        h = self.hints[sel[0]] if len(sel) == 1 else None
        self.var_hint.set("" if h is None else "Die Entwickler bitten um einen Nachtest (Pending Beta Testing). Mit „🔁 Nachgetestet …“ antworten, der Status ändert sich mit." if not h.direct + h.files else f"Geändert seit {h.since}: " + ", ".join((h.direct + h.files)[:8])
                          + (f" (+{len(h.direct + h.files) - 8})" if len(h.direct + h.files) > 8 else ""))
        c = self.shown.get(self.tree.selection()[0]) if len(self.tree.selection()) == 1 else None
        if c and c.status in retest.OPEN and (more := newgame.advice(c.new_game, c.begun, rp.mod_hash(self.app.version))):
            self.var_hint.set(" ".join(x for x in (tr(self.var_hint.get()), tr(more)) if x))

    def sort_by(self, col: str, more: bool = False):
        self.tree.table.step(col, more)
        self.fill()

    def _chosen(self) -> list[cs.Case]:
        out = [self.shown[i] for i in self.tree.selection() if i in self.shown]
        if not out:
            refuse.why(self.app, "Bitte zuerst einen Fall auswählen.")
        return out

    # ---------- Automatisch gefundene (similar.py) ----------
    def show_auto(self, ids: list[str]):
        """Neue Entwürfe zeigen und markieren."""
        self.app.main.select(self.app.page_cases)
        self.var_search.set("")
        self.var_only.set(False)
        self.tree.table.filters = {"kind": {AUTO}}
        self.fill()
        self.tree.selection_set([i for i in ids if i in self.shown])

    def auto_drafts(self) -> list[cs.Case]:
        """Nur Entwürfe: Was schon gemeldet ist, bleibt."""
        return [c for c in self.app.known_cases if c.auto and c.status == "Entwurf" and not c.archived]

    # ---------- Vorsortieren ----------
    def presort(self) -> triage.Window | None:
        """Markierte Entwürfe erst einschätzen, dann jeden auf seinem Weg analysieren (triage.py)."""
        app = self.app
        if self._presort and self._presort.winfo_exists():
            self._presort.lift()
            return self._presort
        app.report_page.link_entered()
        app.keep_case()                                     # sonst fehlte dem offenen Entwurf das zuletzt Getippte
        app.refresh_cases()
        now = {c.id: c for c in app.known_cases}
        sel = [now.get(c.id, c) for c in self._chosen()]
        if not sel or app.hindered():
            return None
        todo, skipped = batch.split(sel, "claude", app.edition)
        if not todo:
            refuse.why(app, "Keiner der markierten Fälle lässt sich so analysieren: " + ", ".join(dict.fromkeys(tr(w) for _, w in skipped)) + ".")
            return None
        self._presort = triage.Window(app, self, todo)
        return self._presort

    # ---------- Zusammenlegen ----------
    def join(self) -> merge.Window | None:
        """Markierte Entwürfe mit derselben Ursache zu einem machen, erst mit Vorschau (merge.py)."""
        app = self.app
        if app.locked or app.batch:
            refuse.why(app, "Das geht erst, wenn die laufende Arbeit fertig ist.")
            return None
        app.report_page.link_entered()
        app.keep_case()                                     # sonst fehlte dem offenen Entwurf das zuletzt Getippte
        app.refresh_cases()
        now = {c.id: c for c in app.known_cases}
        group, why = merge.fitting([now.get(i, self.shown[i]) for i in self.tree.selection() if i in self.shown])
        if why:
            refuse.why(app, why)
            return None
        return merge.Window(app, group)

    # ---------- Mehrere analysieren ----------
    def analyse(self, engine: str):
        """Markierte Entwürfe nacheinander, bei Claude erst nach einer Rückfrage."""
        app = self.app
        app.report_page.link_entered()
        app.keep_case()                                     # sonst fehlte dem offenen Entwurf das zuletzt Getippte
        app.refresh_cases()
        now = {c.id: c for c in app.known_cases}
        sel = [now.get(c.id, c) for c in self._chosen()]
        if not sel:
            refuse.why(app, "Bitte zuerst Entwürfe markieren.")
            return
        if app.hindered():
            return
        known = [c for c in sel if batch.reported(c) and not any(c is x for x, why in batch.split([c], engine, app.edition, True)[1])]
        again = bool(known) and batch.again_question(app, known)
        todo, skipped = batch.split(sel, engine, app.edition, again)
        if known and not again and not todo:                 # gerade selbst Nein gesagt
            return
        if not todo:
            refuse.why(app, "Keiner der markierten Fälle lässt sich so analysieren: " + ", ".join(dict.fromkeys(tr(w) for _, w in skipped)) + ".")
            return
        if not setupwin.need(app, engine):
            return
        review = self.REVIEWS[self.cmb_review.current()] if ais.local(engine) or ais.ranked(app) else "ohne"
        checker = "" if review in ("ohne", "lokal") else ais.boss(app) if review == "automatisch" else ais.named(review)      # wer außerhalb dieses PCs prüft
        paid = bool(checker)
        if paid and not setupwin.need(app, checker):
            return
        # „automatisch“ gibt je Fall höchstens einmal weiter
        each = max(1, int(app.cfg.get("review_rounds_claude", 1))) if paid and review != "automatisch" else 1
        far = not ais.local(engine)
        if (far or paid) and not messagebox.askyesno(ais.say("Mit Claude analysieren", engine) if far else ais.say("Claude als Prüfer", checker),
                                                     batch.question(todo, skipped, each if paid else 0, app.same_title, engine, checker), default="no"):
            return
        go = lambda steps: batch.Batch(app, todo, skipped, engine, self._analysed, "" if review == "ohne" else review, self.cmb_model.get() if ais.local(engine) else "", steps=steps)
        if ais.local(engine) and (text := batch.steps_text(todo)):
            batch.Ask(app, todo, text, go)
        else:
            go(True)

    def _analysed(self, rest: list[str], unclear: list[str]):
        """Übrige markieren, damit ein Klick weitermacht. Sind alle durch: was unklar blieb, für Claude."""
        self.fill()
        self.tree.selection_set([i for i in rest or unclear if i in self.shown])

    # ---------- Aktionen ----------
    def open_case(self):
        if (sel := self._chosen()) and not (self.app.locked and self.app.hindered()):
            if sel[0].kind:
                self.app.open_suggestion(sel[0].file)
            else:
                self.app.open_case_file(sel[0].file)

    def open_link(self):
        if sel := self._chosen():
            self.app.report_page.show_post(sel[0].link)

    def _menu(self, e):
        """Rechtsklick: gilt für alle markierten Fälle, oder für den Fall unter dem Mauszeiger."""
        row = self.tree.identify_row(e.y)
        if not row:
            return
        if row not in self.tree.selection():
            self.tree.selection_set(row)
        self.tree.focus(row)
        m = self.menu()
        m.add_separator()
        self.tree.table.add_copy(m, row, self.tree.table.column_at(e.x))
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()

    def menu(self) -> tk.Menu:
        sel, p = [self.shown[i] for i in self.tree.selection() if i in self.shown], self.app.pal
        m = tk.Menu(self.tree, tearoff=False, bg=p["field"], fg=p["fg"], activebackground=p["sel"], activeforeground=p["selfg"],
                    disabledforeground=p["muted"], relief="flat")
        one, busy = len(sel) == 1, self.app.locked
        m.add_command(label=tr("Fall öffnen"), command=self.open_case, state="normal" if one and not busy else "disabled")
        sub = tables.new_menu(m)
        statusnow.fill(self.app, sub, sel)
        m.add_cascade(label=tr(statusnow.LABEL) + (f" ({len(sel)})" if len(sel) > 1 else ""), menu=sub, state="normal" if sel and not busy else "disabled")
        m.add_command(label=tr("↗ Beitrag"), command=self.open_link, state="normal" if one and sel[0].link else "disabled")
        if one and cs.DISCORD_LINK.fullmatch(sel[0].link):
            m.add_command(label=tr("↗ Im Browser öffnen"), command=lambda: self.app.report_page.show_post(sel[0].link, True))
        if one and (no := followup.issue(self.app, sel[0].link, sel[0].report)):
            m.add_command(label=tr("↗ Bericht ansehen"), command=lambda: postlink.report(self.app, no))
            m.add_command(label=tr("↗ Auf GitHub öffnen"), command=lambda: postlink.report(self.app, no, True))
        if nos := [n for c in sel if (n := followup.issue(self.app, c.link, c.report))]:
            m.add_command(label=tr(uptodate.BUTTON) + (f" ({len(nos)})" if len(nos) > 1 else ""), command=lambda: uptodate.Window(self.app, numbers=nos) if len(nos) > 1 else self.app.compare_at(self.app.label(sel[0]), no=nos[0]))
            m.add_command(label=tr("🌐 Punkt für andere Tester …"), command=lambda: newpoint.from_case(self.app, sel[0]))
        elif one and not sel[0].kind and (names := self.app.news_page.names_of(sel[0].file)):      # mit Bericht ist es derselbe Weg wie „Noch aktuell?“
            m.add_command(label=tr(self.app.COMPARE), command=lambda: self.app.compare_at(self.app.label(sel[0]), names, version=cs.told_version(sel[0].file), case=sel[0]))
        m.add_command(label="🏷 " + tr("Tags …"), command=self.pick_tags, state="normal" if any(not c.kind for c in sel) else "disabled")
        idea = one and not sel[0].kind and suggest.find(self.app.SUGGESTIONS, self._idea_of(sel[0]))
        m.add_command(label=tr("↗ Vorschlag dazu öffnen" if idea else "💡 Vorschlag daraus machen …"), command=(lambda: self.app.open_suggestion(idea)) if idea else self.to_suggestion,
                      state="normal" if one and not sel[0].kind and not busy else "disabled")
        m.add_command(label=tr(devtalk.button(sel[0].talks if one else 0)), command=self.dev_talk, state="normal" if one and not sel[0].kind and not busy else "disabled")
        if one and self._reported(sel[0]):                   # im Entwurf gehört Neues in den Bericht selbst
            m.add_command(label=tr(followup.button(sel[0].adds)), command=self.add_more, state="disabled" if busy else "normal")
            m.add_command(label=tr(retested.BUTTON), command=self.tested, state="disabled" if busy else "normal")
        m.add_separator()
        m.add_command(label="⧉ " + tr("Zusammenlegen …") + (f" ({len(sel)})" if len(sel) > 1 else ""), command=self.join, state="normal" if len(sel) > 1 and not busy else "disabled")
        rest = [c for c in sel if not c.archived]
        m.add_command(label=tr("Ins Archiv") + (f" ({len(rest)})" if len(rest) > 1 else ""), command=lambda: self.archive(rest),
                      state="normal" if rest and not busy else "disabled")
        m.add_command(label="🗑 " + tr("Löschen …") + (f" ({len(sel)})" if len(sel) > 1 else ""), command=lambda: self.delete(sel),
                      state="normal" if sel and not busy else "disabled")
        if auto := self.auto_drafts():
            m.add_separator()
            m.add_command(label="🗑 " + tr("Alle automatisch gefundenen Entwürfe löschen …") + f" ({len(auto)})", command=lambda: self.delete(auto),
                          state="disabled" if busy else "normal")
        return m

    def _shut(self, c: cs.Case) -> bool:
        """Vor dem Melden hat ein Fall noch keinen Status zum Weiterstellen."""
        return not c.kind and c.status in ("", cs.STATUS[0])

    def _status_clicked(self, e) -> bool:
        """Ein Klick auf das Schild klappt dieselbe Auswahl auf wie der Rechtsklick. Mit Umschalt oder Strg wird markiert."""
        t = self.tree
        row = t.identify_row(e.y) if t.identify_region(e.x, e.y) == "cell" and t.table.column_at(e.x) == "status" else ""
        if row not in self.shown or e.state & 0x5:
            return False
        if self._shut(self.shown[row]):
            self.app.var_info.set(self.NOT_YET)
        elif not self.app.locked:
            t.after_idle(lambda: self.pick_status(row))      # erst nach dem Klick, der die Zeile markiert
        return True

    NOT_YET = "Der Fall ist noch nicht gemeldet. Einen Status bekommt er erst danach."

    def pick_status(self, row: str) -> tk.Menu | None:
        t = self.tree
        if row not in self.shown or not (box := t.bbox(row, "status")):
            return None
        m = self._states = tables.new_menu(t)
        statusnow.fill(self.app, m, [self.shown[row]])
        try:
            m.tk_popup(t.winfo_rootx() + box[0], t.winfo_rooty() + box[1] + box[3])
        finally:
            m.grab_release()
        return m

    def _result_clicked(self, e) -> bool:
        """„noch zu klären“ oder „Beweis fehlt noch“: Ein Klick sagt, was."""
        t = self.tree
        c = self.shown.get(t.identify_row(e.y)) if t.identify_region(e.x, e.y) == "cell" and t.table.column_at(e.x) == "result" else None
        if not c or e.state & 0x5 or c.level not in (glance.YELLOW, glance.ORANGE):
            return False
        t.after_idle(lambda: self.missing(c))
        return True

    def missing(self, c: cs.Case) -> glance.Missing:
        old = getattr(self, "_missing", None)                # ein Klick auf den nächsten Fall tauscht das Fenster aus
        if old and old.winfo_exists():
            old.destroy()
        self._missing = glance.Missing(self.app, c, lambda: (self.tree.selection_set(c.id), self.open_case()) if c.id in self.shown else None)
        return self._missing

    def _sign_clicked(self, e):
        """Das Zeichen vor dem Titel öffnet gleich den Verlauf."""
        if self._status_clicked(e) or self._result_clicked(e):
            return
        t = self.tree
        c = self.shown.get(t.identify_row(e.y)) if t.identify_region(e.x, e.y) == "cell" and t.table.column_at(e.x) == "title" else None
        if not c or not c.talks or e.state & 0x5:            # mit Umschalt oder Strg wird markiert
            return
        sign = tkfont.Font(t, font=ttk.Style(t).lookup("Treeview", "font") or "TkDefaultFont").measure((devtalk.OPEN if c.asked else devtalk.SIGN) + " ")
        if (box := t.bbox(c.id, "title")) and e.x < box[0] + sign + round(6 * self.app.scale):
            t.after_idle(lambda: (t.selection_set(c.id), self.dev_talk()))

    def dev_talk(self):
        """Fall öffnen, dann das Fenster mit seinen Rückfragen."""
        app, sel = self.app, self._chosen()
        if len(sel) == 1 and not sel[0].kind and not (app.locked and app.hindered()):
            if sel[0].id != app.case_id(create=False):
                app.open_case_file(sel[0].file)
            app.dev_talk()

    def _reported(self, c: cs.Case) -> bool:
        """Beim offenen Fall zählt, was das Fenster weiß."""
        return not c.kind and (self.app.reported if c.id == self.app.case_id(create=False) else bool(c.link) or c.status not in cs.UNSENT)

    def add_more(self) -> followup.Window | None:
        sel = self._chosen()
        return followup.show(self.app, sel[0].id) if len(sel) == 1 else None

    def tested(self) -> retested.Window | None:
        sel = self._chosen()
        return retested.show(self.app, sel[0].id) if len(sel) == 1 else None

    def _idea_of(self, c: cs.Case) -> str:
        """Kennung des Vorschlags zu diesem Fall. Beim offenen Fall zählt, was das Fenster weiß."""
        return self.app._to_suggestion if c.id == self.app.case_id(create=False) else c.suggestion

    def to_suggestion(self) -> digest.ToSuggestion | None:
        """Fall öffnen, dann dieselbe Vorschau wie „💡 Aus diesem Fall …“."""
        app, sel = self.app, self._chosen()
        if len(sel) != 1 or sel[0].kind or app.locked and app.hindered():
            return None
        if sel[0].id != app.case_id(create=False):
            app.open_case_file(sel[0].file)
            if sel[0].id != app.case_id(create=False):       # ging nicht auf, der Grund steht unten im Fenster
                return None
        return digest.to_suggestion(app)

    def archive(self, sel: list[cs.Case]):
        ideas = [c.file for c in sel if c.kind]
        self.app.close_suggestion(ideas)
        moved = suggest.move(ideas, True)
        if len(ideas) < len(sel):
            self.app.to_archive([c.file for c in sel if not c.kind])
        else:
            self.app.var_info.set(("1 Vorschlag ins Archiv verschoben." if len(moved) == 1 else f"{len(moved)} Vorschläge ins Archiv verschoben.")
                                  + ("" if self.archive_shown else " In „Meldungen“ zeigt ihn der Knopf rechts über der Tabelle." if len(moved) == 1 else " In „Meldungen“ zeigt sie der Knopf rechts über der Tabelle."))
        self.fill()

    def delete(self, sel: list[cs.Case]):
        if not messagebox.askyesno("Fälle löschen", cs.delete_question(sel, more=self.app.same_title), icon="warning", default="no"):
            return
        self.app.close_suggestion([c.file for c in sel])
        for i in self.app.delete_cases(sel):
            self.hints.pop(i, None)
        self.fill()

    def set_status(self):
        status, sel, app = cs.STATUS[self.cmb_set.current()], self._chosen(), self.app
        self.cmb_set.set("")
        self.apply_status(status, sel)

    def apply_status(self, status: str, sel: list[cs.Case]):
        """Auch von anderen Fenstern aus."""
        app, keep, failed, held = self.app, self.tree.selection(), 0, []
        if status == "bereit":                               # ein unbestätigter Verdacht wird nicht nebenbei fertig
            held = [c for c in sel if (app.held if c.id == app.case_id(create=False) else c.held)]
            sel = [c for c in sel if c not in held]
        app.close_suggestion([c.file for c in sel])
        for c in sel:
            if c.id == app.case_id(create=False):
                app.report_page.set_status(status)      # offener Fall: sonst überschriebe das nächste Speichern den Status
            else:
                failed += not cs.write_fields(c.file, status=status)
        if held and not sel:
            app.var_info.set(proof.WHY)
        if sel:
            app.refresh_cases()
            self.fill()
            self.tree.selection_set([i for i in keep if i in self.shown])
            app.var_info.set((f"Übersprungen, weil unbestätigt: {len(held)}. " if held else "") + (f"1 Fall auf „{tr(status)}“ gestellt." if len(sel) - failed == 1 else f"{len(sel) - failed} Fälle auf „{tr(status)}“ gestellt.") + (f" {failed} nicht beschreibbar." if failed else ""))

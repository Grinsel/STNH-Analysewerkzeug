"""
Aus dem Werkzeug ins Berichte-Repo melden: Vorschau, Anmeldung, Absenden (signin.py).

  body     der Bericht mit denselben Überschriften wie das Formular im Repo, sonst versteht die Seite ihn nicht. Labels setzt das Repo selbst aus dem Text
  post     anlegen, aber erst nach einem Blick in die Berichte bei GitHub selbst: Steht der Beitrag aus Discord dort schon, gibt es keinen zweiten
  Taken    unter diesem Link steht ein Bericht mit anderem Titel. Dann entscheidet der Mensch, ob er dazugehört, der Link falsch ist oder er trotzdem einen eigenen anlegt
  calm     fremde Überschriften, Befehle an das Repo und @Namen in einem Feld entschärfen
  Window   zeigt genau, was öffentlich wird. Erst ein weiterer Klick legt den Bericht an

Bilder gehen mit, wenn das Programm gh da ist und der Mensch im Repo schreiben darf (attach.py). Für alles andere steht danach im Fenster, welche Dateien noch fehlen,
mit Knöpfen für Ordner, Seite und Bericht.
"""
from __future__ import annotations

import dataclasses
import re
import tkinter as tk
import urllib.parse
import webbrowser
from tkinter import messagebox, ttk

import attach
import cases as cs
import followup
import nature
import outlets
import places
import proof
import pullcase
import report as rp
import refuse
import role
import signin
import signwin
import whose
from lang import tr
from online import NotThere

TITLE, BODY = 200, 60000                         # Zeichen, GitHub erlaubt 256 und 65536
MODES = {"single": "Singleplayer", "multi": "Multiplayer"}
CHANNEL = {"beta": "beta", "public": "release"}
CODE = re.compile(r"(```.*?```|`[^`\n]+`)", re.S)
EDGE = r"^(?:[^\S\n]|[\ufeff\u200b])*"        # jeder Leerraum am Anfang einer Zeile, auch der unsichtbare


def calm(text: str) -> str:
    out = []
    for n, part in enumerate(CODE.split("\n".join(text.splitlines()))):      # auch \u2028 und Ähnliches beginnt für die Seite eine neue Zeile
        if n % 2 == 0:                               # die ungeraden Teile sind Code
            part = re.sub(r"(?<![\w/])@(?=[A-Za-z0-9])", "@<!-- -->", part)      # @name benachrichtigte sonst jemanden, der so heißt
        out.append(part)
    text = re.sub(r"<!--(?=\s*report)", "< !--", "".join(out))
    text = re.sub(EDGE + r"#{1,6}[^\S\n]+(\S.*?)[^\S\n]*#*$", r"**\1**", text, flags=re.M)      # „### Cause“ finge sonst ein neues Feld an
    return re.sub(EDGE + r"(\**(?:status|fixed in|tags|kind|severity)\**[^\S\n]*:)", r"- \1", text, flags=re.M | re.I).strip()


def body(r: rp.Report, tags: list[str], link: str = "") -> str:
    channel = CHANNEL.get(r.edition, "")
    state = "Tested in a local patch mod." if r.fix_tested else "Not tested in-game."
    system = next((x for x in ("Windows", "Linux", "macOS") if r.system.lower().startswith(x.lower())), r.system)
    summary = ("Unconfirmed suspicion: found automatically, nobody has seen it in the game yet.\n\n" if r.unproven else "") + (r.summary.strip() or r.title.strip())
    fields = (("Mod version", r.mod_version + (f" ({channel})" if channel and r.mod_version else "")), ("Stellaris version", r.game_version.strip().lstrip("vV")), ("Tags", ", ".join(tags)), ("Summary", summary), ("Problem", r.problem),
              ("What / Where", r.what_where), ("Game mode", MODES.get(r.game_mode, "")), ("OS", system), ("Store", r.store), ("Graphics card", r.gpu), ("RAM", r.ram), ("Map", r.map), ("Empire", r.empire), ("Year", r.year), ("Recent action", r.recent_action), ("Recent event", r.recent_event),
              ("Cause", ("Assumption by an AI, not verified:\n\n" if r.guessed else "") + r.cause if r.cause.strip() else ""), ("Suggested fix", f"{state}\n\n{r.fix.strip()}" if r.fix.strip() else ""), ("Save game", "" if r.saves or r.save_links else "not available"),
              ("Mod version at the start of the save game", r.save_start_version if r.save_start_version != r.mod_version else ""), ("Discord", forum(link)))
    text = "\n\n".join(f"### {head}\n\n{t}" for head, value in fields if (t := calm(cs.private(value))))
    return text if len(text) <= BODY else text[:BODY].rstrip() + "\n\n… (shortened)"


FIELD_ALL = re.compile(r"^### +Discord[ \t]*\r?\n\s*https://\S+\s*", re.M)
FIELD = re.compile(r"^### +Discord[ \t]*\r?\n\s*(https://\S+)", re.M)       # so sucht auch der Import im Repo (tools/import_reports.py)


def forum(link: str) -> str:
    """Adresse des Beitrags in der Form, die das Repo kennt, leer bei allem anderen."""
    m = cs.DISCORD_POST.search(link) if cs.DISCORD_LINK.fullmatch(link) else None
    return "https://discord.com/channels/" + "/".join(x for x in m.groups() if x) if m else ""


def same_post(a: str, b: str) -> bool:
    """Derselbe Beitrag, auch wenn eine der beiden Adressen noch die erste Nachricht darin nennt."""
    x, y = (cs.DISCORD_POST.search(v) if cs.DISCORD_LINK.fullmatch(v) else None for v in (a, b))
    return bool(x and y) and x.groups()[:2] == y.groups()[:2] and (x[3] == y[3] or {x[3], y[3]} <= {None, x[2]})


def posted(issues: list[dict], link: str) -> int:
    """Nummer des Berichts zu diesem Beitrag, 0 = es gibt keinen."""
    return next((i["number"] for i in issues if (m := FIELD.search(str(i.get("body") or ""))) and same_post(m[1], link)), 0)


class Taken(Exception):
    """Unter dem Link steht schon ein Bericht, und nichts zeigt, dass es derselbe ist. Angelegt wurde nichts."""

    def __init__(self, issue: dict):
        user = issue.get("user")
        self.no, self.title, self.who = issue["number"], str(issue.get("title") or ""), str(user.get("login") or "") if isinstance(user, dict) else ""
        super().__init__(whose.said(self.no, self.title, self.who))


def post(account: signin.Account, head: str, text: str, link: str, issues: list[dict] | None = None) -> tuple[int, bool]:
    """(Nummer, neu angelegt?). Die veröffentlichte Seite hinkt hinterher, darum zählt die Liste von GitHub. Kommt sie nicht, wird nicht gemeldet.
    Hat der Bericht zu diesem Link einen anderen Titel, kommt Taken: Der Link kann falsch sein, und eine fremde Nummer wird nie still die eigene."""
    if forum(link):
        rows = account.issues() if issues is None else issues
        if no := posted(rows, link):
            row = next(i for i in rows if i["number"] == no)
            if not whose.alike(head, str(row.get("title") or "")):
                raise Taken(row)
            return no, False
    return account.report(head, text), True


def title(r: rp.Report) -> str:
    return "[Bug] " + " ".join(cs.private(r.title).split())[:TITLE]


def missing(r: rp.Report) -> list[str]:
    """Ohne das geht es nicht: Das sind die Pflichtfelder des Formulars."""
    return [name for name, value in (("Titel", r.title), ("Problem", r.problem), ("Mod-Version", r.mod_version)) if not value.strip()]


def named(text: str) -> bool:
    """Steht der eigene Benutzername noch irgendwo? Er kann auch ein gewöhnliches Wort sein."""
    me = cs.me()
    return len(me) > 2 and me.lower() not in cs.KEEP and re.search(rf"(?<![\w]){re.escape(me)}(?![\w])", text, re.I) is not None


FORM = pullcase.REPO + "/issues/new?template=bug_report.yml&title="
TOO = "Auch ins öffentliche Berichte-Repo melden"
ABOUT = "Dort sehen Entwickler und andere Tester alle Berichte auf einen Blick. Er steht öffentlich im Internet unter deinem GitHub-Namen. Vorher siehst du genau, was hinausgeht."


def by_hand(r: rp.Report) -> str:
    """Text für das Formular im Browser, wenn das Absenden nicht klappt: in das Feld „Problem“."""
    parts = (("", r.problem), ("Cause", r.cause), ("Suggested fix", r.fix), ("Recent action", r.recent_action), ("What / Where", r.what_where))
    return "\n\n".join((f"**{head}**\n" if head else "") + calm(cs.private(x.strip())) for head, x in parts if x.strip())


class Window(signwin.Signing, tk.Toplevel):
    def __init__(self, app, account: signin.Account | None = None, closing: bool = False):
        """closing: Der Beitrag in Discord ist fertig, das hier ist der letzte, freiwillige Schritt."""
        super().__init__(app)
        app.report_page.link_entered()
        self.app, self.case, self.account = app, app.case_id(), account or signin.Account()
        self.r = app.report_page.build()
        page = app.report_page
        self.head, self.text = title(self.r), body(self.r, page.chosen_tags(), page.link)
        self.link, self.status = page.link, page.status
        self.title("Ins Berichte-Repo melden")
        s = app.scale
        places.remember(app, self, "tellrepo", (int(820 * s), int(700 * s)))
        self.minsize(int(580 * s), int(460 * s))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.lbl_head = app._wrapped(ttk.Label(f, text="Genau das wird öffentlich, für jeden im Internet und unter deinem GitHub-Namen:", style="Head.TLabel"))
        self.lbl_head.pack(fill="x")
        self.lbl_about = app._wrapped(ttk.Label(f, text="Das Berichte-Repo liegt auf GitHub. Du brauchst dafür nur ein kostenloses Konto, niemand muss dich freischalten. Angemeldet wird im Browser, dein Passwort sieht das Werkzeug nie."))
        self.sign_line(f)
        self.line.pack(fill="x", pady=(8, 0))
        self.sign_code(f)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="🌐 Öffentlich melden", style="Accent.TButton", command=self.send)
        self.btn.pack(side="right")
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right", padx=8)
        self.btn_without = ttk.Button(low, text="Ohne Berichte-Repo fertig", command=self.without)
        if closing:
            self.btn_without.pack(side="right")
        self.btn_form = ttk.Button(low, text="↗ Formular im Browser", command=self.form)      # kommt, wenn das Absenden nicht klappt
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.may, self.cli = False, attach.Cli()
        self.choice: attach.Choice | None = None
        self.under = f
        self.taken: Taken | None = None
        self.alone = False                                   # eigener Bericht, obwohl der Link zu einem anderen gehört
        self.row_taken = ttk.Frame(f)                        # kommt, wenn unter dem Link der Bericht von jemand anderem steht
        self.lbl_taken = app._wrapped(ttk.Label(self.row_taken, foreground=app.pal["warn"]))
        self.lbl_taken.pack(fill="x")
        ways = ttk.Frame(self.row_taken)
        ways.pack(fill="x", pady=(4, 0))
        self.btns_taken = {}
        for answer, text, then in ((whose.OWN, whose.YES, ""), (whose.SAME, whose.SAME_FAULT, "Es entsteht kein eigener Bericht, dein Fall gehört zu diesem."), (whose.WRONG, whose.WRONG_LINK, "Der Link kommt aus dem Fall, und du trägst den richtigen ein."),
                                   (whose.NEW, "Nein, eigenen Bericht anlegen", "Dein Fall bekommt einen neuen Bericht, ohne diesen Link.")):
            way = ttk.Frame(ways)
            way.pack(fill="x", pady=(0, 2))
            b = self.btns_taken[answer] = ttk.Button(way, text=text, command=lambda a=answer: self.answer(a))
            b.pack(side="left", padx=(0, 8))
            lbl = app._wrapped(ttk.Label(way, text=then, style="Muted.TLabel"))
            lbl.pack(side="left", fill="x", expand=True)
            if answer == whose.OWN:
                self.lbl_yes = lbl
        self.var_status = tk.BooleanVar(self, True)          # nur zu sehen, wenn der Status schon weiter ist und der Mensch dort Rechte hat
        self.chk_status = ttk.Checkbutton(f, variable=self.var_status)
        self.lbl_warn = app._wrapped(ttk.Label(f, foreground=app.pal["warn"]))
        self.lbl_warn.pack(side="bottom", fill="x", pady=(6, 0))
        self.box = app._textbox(f, height=16, mono=False)
        self.box.master.pack(fill="both", expand=True, pady=(8, 0))
        self.box.bind("<Destroy>", lambda e: self.box in app.texts and app.texts.remove(self.box))
        self.row_nature = nature.Row(f, app, self.chosen)
        self.row_nature.show(nature.wanted(app) and not self.there(), before=self.box.master)
        app._set_text(self.box, f"{self.head}\n\n{self.text}")
        self.box.configure(state="disabled")
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.dress(self)
        self.lbl_warn.configure(text="\n".join(tr(w) for w in self.warnings()))
        self.look()
        self.ask_may()
        if (row := whose.strange(app, self.case)) and app._belongs != whose.OTHER:      # schon vom letzten Abgleich bekannt
            self.ask(Taken({"number": row["no"], "title": row.get("title"), "user": {"login": row.get("who")}}))

    def chosen(self, what: str):
        """Bei einer Frage ändert sich der Titel, bei einem Vorschlag gibt es hier nichts mehr zu melden."""
        if what == nature.BUG:
            self.row_nature.show(False)
            return
        app = self.app
        self.close()
        if what == nature.ASK:
            app.after_idle(lambda: show(app))

    @property
    def order(self) -> str:
        """Status, den der Fall schon hat und das Repo noch nicht: Dort beginnt jeder Bericht mit „Open“."""
        import reposync
        return "" if self.status in ("", "gemeldet", cs.ASKS, cs.TWIN) else reposync.SHOWN.get(self.status, "")

    def ask_may(self):
        """Still nachsehen, was dieser Mensch dort darf: einen Status setzen, Bilder anhängen. Gefragt wird nur, wenn es etwas davon gibt."""
        shots = [p for p in self.r.screenshots if p.suffix.lower() in attach.PICTURES]
        if (self.order or shots) and self.account.login and not self.busy:
            def job():
                return bool(self.order) and self.account.trusted(), bool(shots) and attach.ready(self.account, self.cli)

            def done(got, exc):
                self.may, pictures = got or (False, False)
                if pictures and not self.choice:
                    self.choice = attach.Choice(self.under, self.app, shots)
                    self.choice.pack(side="bottom", fill="x", pady=(6, 0), before=self.lbl_warn)
                    self.app.dress(self.choice)
                if self.may:
                    self.chk_status.configure(text=f"Danach als Kommentar mitgeben: Status: {self.order}")
                    self.chk_status.pack(side="bottom", anchor="w", pady=(6, 0), before=self.lbl_warn)
            self._work(job, done)

    def _signed(self, me, exc):
        super()._signed(me, exc)
        if not exc:
            self.after_idle(self.ask_may)

    def close(self):
        if self.sending:                                     # sonst käme die Nummer nirgends an, und der Fall ließe sich zweimal melden
            return
        self.closed = True
        self.destroy()

    def files(self) -> int:
        r = self.r
        return len(r.saves) + len(r.files) + len(r.screenshots) + len(r.logs) + len(r.excerpts)

    def warnings(self) -> list[str]:
        app, out = self.app, []
        if gaps := missing(self.r):
            out.append(f"Dafür fehlt noch: {', '.join(tr(x) for x in gaps)}.")
        if rp.german_left(self.text):
            out.append("⚠ Ein Teil ist noch deutsch. Das Repo ist englisch, bitte vorher ändern." if not app.expert else "⚠ Ein Teil ist noch deutsch. Das Repo ist englisch, „🌐 Felder ins Englische“ übersetzt.")
        if named(f"{self.head}\n{self.text}"):
            out.append("⚠ Dein Benutzername kommt im Text vor. Bitte nachsehen, es kann auch ein gewöhnliches Wort sein.")
        if self.there():
            out.append(f"⚠ Dieser Fall steht schon im Repo: {self.there()}")
        elif like := app.repo.like(set(cs.case_names({"desc": self.text})), app.report_page.link):
            out.append(f"⚠ Das gibt es dort vielleicht schon: Nr. {like['no']}, {like['title'][:80]} ({pullcase.REPO}/issues/{like['no']})")
        if n := self.files():
            out.append(f"{n} Anhänge gehen nicht von selbst mit. Danach steht hier, welche Dateien du noch anhängen musst.")
        return out

    def there(self) -> str:
        """Adresse, wenn dieser Fall schon im Repo steht."""
        app = self.app
        got = app.repo.links.get(app.report_page.link.rstrip("/").lower())
        return app._report or (f"{pullcase.REPO}/issues/{got['no']}" if got else "")

    def look(self):
        super().look()
        if self.account.login:
            self.lbl_about.pack_forget()
        elif not self.lbl_about.winfo_manager():
            self.lbl_about.pack(fill="x", pady=(8, 0), before=self.line)
        self.btn.configure(state="normal" if self.account.login and not self.busy and not missing(self.r) and not self.taken else "disabled")

    # ---------- Unter dem Link steht schon etwas anderes ----------
    def ask(self, taken: Taken):
        row = next((v for v in self.app.repo.links.values() if v["no"] == taken.no), {})      # GitHub nennt bei übernommenen Berichten nur den Bot, die Seite den Namen
        if row.get("bot") is True:
            taken.who = str(row.get("who") or "")
        self.taken = taken
        self.lbl_yes.configure(text=whose.after_yes(row))
        self.app.activity.note("Fall", f"Rückfrage beim Melden: Unter dem Link steht Nr. {taken.no}")
        self.lbl_taken.configure(text=f"⚠ {whose.said(taken.no, taken.title, taken.who)} {tr('Es wurde noch nichts gemeldet.')}")
        self.row_taken.pack(side="bottom", fill="x", pady=(8, 0), before=self.lbl_warn)
        self.lbl.configure(text="Noch nicht gemeldet. Bitte zuerst die Frage darüber beantworten.")
        self.look()

    def answer(self, a: str):
        """Nur NEW legt etwas an, und das ohne den Link: Er gehört zum anderen Bericht."""
        app, taken = self.app, self.taken
        if self.busy or not taken:
            return
        if a == whose.NEW:
            if not self.account.login:
                self.lbl.configure(text="Bitte zuerst anmelden.")
                return
            self.taken, self.link, self.alone = None, "", True
            self.text = body(self.r, app.report_page.chosen_tags(), "") if app.case_id(create=False) == self.case else FIELD_ALL.sub("", self.text).rstrip()
            self.row_taken.pack_forget()
            self.look()
            self.send(fresh=True)
            return
        url = f"{pullcase.REPO}/issues/{taken.no}"
        import caseflow
        with caseflow.at(app, self.case) as place:
            if not place.gone:
                if a != whose.WRONG:
                    app._report = url
                whose.settle(app, {whose.SAME: whose.OTHER, whose.OWN: whose.OWN}.get(a, whose.WRONG))
        app.refresh_cases()
        app.cases_page.fill()
        self.taken = None
        if a == whose.WRONG:
            app.var_info.set("Der Link ist aus dem Fall genommen. Gemeldet wurde nichts. Bitte den richtigen Link eintragen.")
            self.close()
            self.back()
            return
        self.row_taken.pack_forget()
        self.btn.pack_forget()                               # hier gibt es nichts mehr zu melden
        self.btn_without.pack_forget()
        self.lbl.configure(text=f"Das ist schon dein Bericht. Dein Fall gehört jetzt zu Nr. {taken.no}, es wurde kein zweiter angelegt." if a == whose.OWN else f"Es wurde kein eigener Bericht angelegt. Dein Fall gehört jetzt zu Nr. {taken.no}. Neues dazu gibst du mit „Nachmeldung …“ weiter.")

    def back(self):
        """Zum Feld für den Link, in dem Modus, der gerade offen ist."""
        app = self.app
        ent = app.beginner.ent_link if app.mode == "anfaenger" else app.report_page.ent_link
        ent.focus_set()

    # ---------- Ohne Konto, oder wenn es nicht klappt ----------
    def without(self):
        """Wer nicht will, wird nicht noch einmal gefragt. Der Beitrag in Discord genügt."""
        if self.sending:
            return
        self.app.set_repo_too(False)
        self.app.var_info.set("Fertig. Der Beitrag in Discord genügt.")
        self.close()

    def form(self):
        if role.told(self.head + "\n" + by_hand(self.r)):     # derselbe Riegel wie in signin.Account, dieser Weg geht daran vorbei
            self.lbl.configure(text=role.SECRET)
            return
        self.app.copy_str(by_hand(self.r))
        webbrowser.open(FORM + urllib.parse.quote(self.head[:200]))
        self.lbl.configure(text="Das Formular geht im Browser auf. Dein Text liegt in der Zwischenablage, füge ihn dort bei „Problem“ ein (Strg + V).")

    # ---------- Melden ----------
    def send(self, fresh: bool = False):
        """fresh: Der Mensch hat gerade gesagt, dass er trotz eines anderen Berichts einen eigenen will."""
        if self.busy or missing(self.r) or self.taken:
            return
        if self.app.case_id(create=False) == self.case and not self.app.may_send():
            self.lbl.configure(text=proof.WHY)
            return
        if not fresh and (self.there() or self.unsure) and not forum(self.link) and not messagebox.askyesno("Noch einmal melden", "Dieser Fall steht schon im Repo, oder es ist unklar, ob er angekommen ist.\n\nWirklich noch einen Bericht anlegen?", icon="warning", default="no", parent=self):
            return
        self.lbl.configure(text="Sehe nach, ob es dort schon steht, und melde …" if forum(self.link) else "Melde …")
        self.sending = True
        status = f"Status: {self.order}" if self.may and self.order and self.var_status.get() else ""

        shots = self.choice.chosen() if self.choice else None
        r = self.r if shots is None else dataclasses.replace(self.r, screenshots=shots)      # Abgewähltes geht gar nicht hinaus, auch nicht später
        base = self.app.app_dir / "bugreports"

        def job():
            try:
                no, new = post(self.account, self.head, self.text, self.link)
            except Taken as exc:
                return exc
            late, kit = [], None
            if new and status:
                try:
                    self.account.comment(no, status)
                except NotThere as exc:                      # der Bericht steht, das zählt
                    late.append(followup.join("Der Status kam nicht an.", str(exc)))
            if new and attach.names(r):
                try:
                    kit = attach.gather(r, base, no, names=self.r.pictures)
                    if shots and kit.pictures:
                        if why := self.cli.send(no, kit.pictures, self.account.key()):
                            late.append(followup.join("Die Bilder ließen sich nicht anhängen, sie stehen unten in der Liste.", why))
                        else:
                            for p in kit.pictures:
                                p.unlink(missing_ok=True)    # im Ordner liegt nur, was noch fehlt
                            kit.pictures = []
                except (OSError, NotThere) as exc:
                    late.append(followup.join("Die Dateien ließen sich nicht zusammenstellen.", str(exc)))
            return no, new, late, kit
        self._work(job, self._sent)

    def _sent(self, got, exc):
        self.sending = False
        if isinstance(got, Taken):
            self.ask(got)
            return
        no, new, late, kit = got or (0, False, [], None)
        if exc:
            self.unsure = self.unsure or isinstance(exc, signin.Unsure)
            self.lbl.configure(text=str(exc))
            if not isinstance(exc, signin.Unsure):           # sonst stünde er vielleicht zweimal da
                self.btn_form.pack(side="right", padx=(8, 0))
            return
        self.btn_form.pack_forget()
        self.btn_without.pack_forget()
        import caseflow
        app, url = self.app, f"{pullcase.REPO}/issues/{no}"
        with caseflow.at(app, self.case) as place:           # vielleicht ist inzwischen ein anderer Fall offen
            if not place.gone:
                app._report, app._sent, app._belongs = url, True, whose.OWN
                if new:
                    app._due = attach.due(no, [p.name for p in kit.files] if kit else attach.names(self.r), kit.folder if kit else None)
                page = app.report_page
                if not page.link or self.alone:      # der Link gehörte zum anderen Bericht
                    page.var_link.set(url)
                    page.link_entered()
                elif page.status in cs.UNSENT:
                    page.set_status("gemeldet")
                if not place.other:
                    app.save_case()
        app.refresh_cases()
        app.cases_page.fill()
        app.activity.note("Fall", f"ins Berichte-Repo gemeldet: Nr. {no}" if new else f"stand schon im Berichte-Repo: Nr. {no}")
        self.unsure = False
        self.chk_status.pack_forget()
        self.lbl_warn.configure(text="\n".join(late))
        if self.choice:
            self.choice.pack_forget()
        self.lbl.configure(text=f"Gemeldet als Nr. {no}. Der Link steht im Fall." if new else f"Dieser Beitrag stand dort schon als Nr. {no}. Es wurde kein zweiter Bericht angelegt, der Link steht jetzt im Fall.")
        if not new:
            return
        if kit and (kit.files or kit.left):
            self.still(url, kit)
        else:
            webbrowser.open(url)

    def still(self, url: str, kit: attach.Kit):
        """Was noch von Hand angehängt werden muss: statt der Vorschau, die ist jetzt erledigt."""
        app = self.app
        out = [f"{n}. {f.name}" + (f"   ({tr('zuerst über die Seite')})" if f.name in kit.page else "") for n, f in enumerate(kit.files, 1)] + ["", tr(attach.told(kit))]
        self.lbl_head.configure(text="Diese Dateien musst du noch anhängen:")
        self.box.configure(state="normal")                   # gesperrt nähme es den neuen Text nicht an
        app._set_text(self.box, "\n".join(out))
        self.box.configure(state="disabled")
        row = self.todo = ttk.Frame(self.box.master.master)
        ttk.Button(row, text="📂 Ordner öffnen", command=lambda: app.report_page._open(kit.folder)).pack(side="left")
        if kit.page:
            ttk.Button(row, text="↗ Spielernamen herausnehmen", command=lambda: webbrowser.open(attach.PAGE)).pack(side="left", padx=(8, 0))
        ttk.Button(row, text="↗ Bericht öffnen", command=lambda: webbrowser.open(url)).pack(side="left", padx=8)
        self.var_done = tk.BooleanVar(self, False)
        self.chk_done = ttk.Checkbutton(row, text="angehängt", variable=self.var_done, command=lambda: attach.store(app, self.case, attach.due(int(url.rpartition("/")[2]), [p.name for p in kit.files], kit.folder) | {"done": self.var_done.get()}))
        if kit.files:
            self.chk_done.pack(side="left")
        row.pack(fill="x", pady=(8, 0), before=self.box.master)


def after_forum(app) -> bool:
    """Der Link zum Beitrag in Discord ist eingetragen: jetzt die Vorschau, wenn der Tester das will. Gemeldet wird erst mit dem Klick darin. Ergebnis: Ist sie offen?"""
    page = app.report_page
    page.link_entered()
    if not outlets.discord() or not app.cfg.get("repo_too", True) or not cs.DISCORD_LINK.fullmatch(page._saved_link) or page.status in cs.UNSENT or followup.issue(app, page._saved_link, app._report) and (app._belongs == whose.OTHER or not whose.strange(app, app.case_id())):
        return False
    return show(app, closing=True) is not None


def show(app, closing: bool = False) -> Window | None:
    win = getattr(app, "_tellrepo", None)
    if win and win.winfo_exists():
        if win.busy or win.case == app.case_id(create=False):
            win.lift()
            return win
        win.close()
    if not app.has_content():
        refuse.why(app, "Bitte zuerst einen Fall öffnen oder beschreiben.")
        return None
    if not app.may_send():
        app.main.select(app.page_rep)
        return None
    win = app._tellrepo = Window(app, closing=closing)
    return win

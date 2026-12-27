"""
Aus dem Werkzeug ins Berichte-Repo melden: Vorschau, Anmeldung, Absenden (signin.py).

  body     der Bericht mit denselben Überschriften wie das Formular im Repo, sonst versteht die Seite ihn nicht. Labels setzt das Repo selbst aus dem Text
  calm     fremde Überschriften, Befehle an das Repo und @Namen in einem Feld entschärfen
  Window   zeigt genau, was öffentlich wird. Erst ein weiterer Klick legt den Bericht an

GitHub nennt keinen Weg, Dateien über die Schnittstelle anzuhängen. Danach öffnen sich darum der Bericht im Browser und der Ordner mit den fertigen Dateien.
"""
from __future__ import annotations

import re
import threading
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

import cases as cs
import places
import proof
import pullcase
import report as rp
import signin
from lang import tr
from online import NotThere

FILES = "https://spock55000.github.io/stnh-reports/files.html"      # nimmt Namen aus Spielständen und Logs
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
    return re.sub(EDGE + r"(\**(?:status|fixed in|tags)\**[^\S\n]*:)", r"- \1", text, flags=re.M | re.I).strip()


def body(r: rp.Report, tags: list[str], link: str = "") -> str:
    channel = CHANNEL.get(r.edition, "")
    state = "Tested in a local patch mod." if r.fix_tested else "Not tested in-game."
    system = next((x for x in ("Windows", "Linux", "macOS") if r.system.lower().startswith(x.lower())), r.system)
    summary = ("Unconfirmed suspicion: found automatically, nobody has seen it in the game yet.\n\n" if r.unproven else "") + (r.summary.strip() or r.title.strip())
    fields = (("Mod version", r.mod_version + (f" ({channel})" if channel and r.mod_version else "")), ("Stellaris version", r.game_version.strip().lstrip("vV")), ("Tags", ", ".join(tags)), ("Summary", summary), ("Problem", r.problem),
              ("What / Where", r.what_where), ("Game mode", MODES.get(r.game_mode, "")), ("OS", system), ("Store", r.store), ("Map", r.map), ("Empire", r.empire), ("Year", r.year), ("Recent action", r.recent_action), ("Recent event", r.recent_event),
              ("Cause", ("Assumption by an AI, not verified:\n\n" if r.guessed else "") + r.cause if r.cause.strip() else ""), ("Suggested fix", f"{state}\n\n{r.fix.strip()}" if r.fix.strip() else ""), ("Save game", "" if r.saves or r.save_links else "not available"),
              ("Mod version at the start of the save game", r.save_start_version if r.save_start_version != r.mod_version else ""), ("Discord", link if cs.DISCORD_LINK.fullmatch(link) else ""))
    text = "\n\n".join(f"### {head}\n\n{t}" for head, value in fields if (t := calm(cs.private(value))))
    return text if len(text) <= BODY else text[:BODY].rstrip() + "\n\n… (shortened)"


def title(r: rp.Report) -> str:
    return "[Bug] " + " ".join(cs.private(r.title).split())[:TITLE]


def missing(r: rp.Report) -> list[str]:
    """Ohne das geht es nicht: Das sind die Pflichtfelder des Formulars."""
    return [name for name, value in (("Titel", r.title), ("Problem", r.problem), ("Mod-Version", r.mod_version)) if not value.strip()]


def named(text: str) -> bool:
    """Steht der eigene Benutzername noch irgendwo? Er kann auch ein gewöhnliches Wort sein."""
    me = cs.me()
    return len(me) > 2 and me.lower() not in cs.KEEP and re.search(rf"(?<![\w]){re.escape(me)}(?![\w])", text, re.I) is not None


class Window(tk.Toplevel):
    def __init__(self, app, account: signin.Account | None = None):
        super().__init__(app)
        app.report_page.link_entered()
        self.app, self.case, self.account, self.busy, self.closed, self.unsure = app, app.case_id(), account or signin.Account(), False, False, False
        self.r = app.report_page.build()
        page = app.report_page
        self.head, self.text = title(self.r), body(self.r, page.chosen_tags(), page.link)
        self.title("Ins Berichte-Repo melden")
        s = app.scale
        places.remember(app, self, "tellrepo", (int(820 * s), int(700 * s)))
        self.minsize(int(580 * s), int(460 * s))
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        app._wrapped(ttk.Label(f, text="Genau das wird öffentlich, für jeden im Internet und unter deinem GitHub-Namen:", style="Head.TLabel")).pack(fill="x")
        line = ttk.Frame(f)
        line.pack(fill="x", pady=(8, 0))
        self.lbl_me = app._wrapped(ttk.Label(line))
        self.btn_sign = ttk.Button(line, command=self.sign)
        self.btn_sign.pack(side="right", anchor="n")
        self.lbl_me.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.code = ttk.Frame(f)                             # kommt nur beim Anmelden
        ttk.Label(self.code, text="Diesen Code im Browser eingeben:").pack(anchor="w")
        row = ttk.Frame(self.code)
        row.pack(fill="x")
        self.lbl_code = ttk.Label(row, font=("Consolas", 22, "bold"))
        self.lbl_code.pack(side="left")
        ttk.Button(row, text="📋 Kopieren", command=lambda: app.copy_str(str(self.lbl_code.cget("text")))).pack(side="left", padx=12)
        ttk.Button(row, text="↗ github.com/login/device", command=lambda: webbrowser.open(signin.PLACE)).pack(side="left")
        app._wrapped(ttk.Label(self.code, style="Muted.TLabel", text="Gib nie einen Code ein, den du von jemand anderem bekommen hast. Dieser hier gilt nur für dieses Fenster.")).pack(fill="x")
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        self.btn = ttk.Button(low, text="🌐 Öffentlich melden", style="Accent.TButton", command=self.send)
        self.btn.pack(side="right")
        ttk.Button(low, text="Schließen", command=self.close).pack(side="right", padx=8)
        self.lbl = app._wrapped(ttk.Label(low))
        self.lbl.pack(side="left", fill="x", expand=True)
        self.lbl_warn = app._wrapped(ttk.Label(f, foreground=app.pal["warn"]))
        self.lbl_warn.pack(side="bottom", fill="x", pady=(6, 0))
        self.box = app._textbox(f, height=16, mono=False)
        self.box.master.pack(fill="both", expand=True, pady=(8, 0))
        self.box.bind("<Destroy>", lambda e: self.box in app.texts and app.texts.remove(self.box))
        app._set_text(self.box, f"{self.head}\n\n{self.text}")
        self.box.configure(state="disabled")
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        app.apply_theme()
        self.lbl_warn.configure(text="\n".join(tr(w) for w in self.warnings()))
        self.look()

    def close(self):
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
            out.append("⚠ Ein Teil ist noch deutsch. Das Repo ist englisch, „🌐 Felder ins Englische“ übersetzt.")
        if named(f"{self.head}\n{self.text}"):
            out.append("⚠ Dein Benutzername kommt im Text vor. Bitte nachsehen, es kann auch ein gewöhnliches Wort sein.")
        if self.there():
            out.append(f"⚠ Dieser Fall steht schon im Repo: {self.there()}")
        elif like := app.repo.like(set(cs.case_names({"desc": self.text})), app.report_page.link):
            out.append(f"⚠ Das gibt es dort vielleicht schon: Nr. {like['no']}, {like['title'][:80]} ({pullcase.REPO}/issues/{like['no']})")
        if n := self.files():
            out.append(f"{n} Anhänge gehen nicht von selbst mit. Danach öffnen sich der Bericht und der Ordner mit den Dateien.")
        return out

    def there(self) -> str:
        """Adresse, wenn dieser Fall schon im Repo steht."""
        app = self.app
        got = app.repo.links.get(app.report_page.link.rstrip("/").lower())
        return app._report or (f"{pullcase.REPO}/issues/{got['no']}" if got else "")

    def look(self):
        me = self.account.login
        self.lbl_me.configure(text=f"Angemeldet als {me}." if me else "Nicht angemeldet. Das Werkzeug zeigt dir einen Code, den gibst du im Browser bei GitHub ein. Dein Passwort sieht es nie.")
        self.btn_sign.configure(text="Abmelden" if me else "Bei GitHub anmelden", state="disabled" if self.busy else "normal")
        self.btn.configure(state="normal" if me and not self.busy and not missing(self.r) else "disabled")

    def _work(self, job, done):
        self.busy = True
        self.look()

        def run():
            try:
                got, exc = job(), None
            except NotThere as e:
                got, exc = None, e

            def back():
                if self.winfo_exists():
                    self.busy = False
                    done(got, exc)
                    self.look()
            self.app.q.put(("callback", back))
        threading.Thread(target=run, daemon=True).start()

    # ---------- Anmelden ----------
    def sign(self):
        if self.account.login:
            self.account.sign_out()
            self.lbl.configure(text="Abgemeldet. Der Zugang ist von diesem PC gelöscht. Bei GitHub lässt er sich unter Settings → Applications widerrufen.")
            self.look()
            return
        self.lbl.configure(text="Hole einen Code …")
        self._work(signin.begin, self._coded)

    def _coded(self, got, exc):
        if exc:
            self.lbl.configure(text=str(exc))
            return
        self.lbl_code.configure(text=got["code"])
        self.code.pack(fill="x", pady=(8, 0), before=self.box.master)
        self.lbl.configure(text="Warte auf die Eingabe im Browser …")
        self.after_idle(lambda: self._work(lambda: self.account.finish(signin.wait(got, lambda: self.closed)), self._signed))

    def _signed(self, me, exc):
        self.code.pack_forget()
        self.lbl.configure(text=str(exc) if exc else "Angemeldet. Der Zugang liegt im Anmeldespeicher von Windows.")

    # ---------- Melden ----------
    def send(self):
        if self.busy or missing(self.r):
            return
        if self.app.case_id(create=False) == self.case and not self.app.may_send():
            self.lbl.configure(text=proof.WHY)
            return
        if (self.there() or self.unsure) and not messagebox.askyesno("Noch einmal melden", "Dieser Fall steht schon im Repo, oder es ist unklar, ob er angekommen ist.\n\nWirklich noch einen Bericht anlegen?", icon="warning", default="no", parent=self):
            return
        self.lbl.configure(text="Melde …")
        self._work(lambda: self.account.report(self.head, self.text), self._sent)

    def _sent(self, no, exc):
        if exc:
            self.unsure = self.unsure or isinstance(exc, signin.Unsure)
            self.lbl.configure(text=str(exc))
            return
        import caseflow
        app, url = self.app, f"{pullcase.REPO}/issues/{no}"
        with caseflow.at(app, self.case) as place:           # vielleicht ist inzwischen ein anderer Fall offen
            if not place.gone:
                app._report, app._sent = url, True
                page = app.report_page
                if not page.link:
                    page.var_link.set(url)
                    page.link_entered()
                elif page.status in cs.UNSENT:
                    page.set_status("gemeldet")
                if not place.other:
                    app.save_case()
        app.refresh_cases()
        app.cases_page.fill()
        app.activity.note("Fall", f"ins Berichte-Repo gemeldet: Nr. {no}")
        self.lbl_warn.configure(text="")
        text = f"Gemeldet als Nr. {no}. Der Link steht im Fall."
        if self.files():
            made = app.report_page._make_package() if app.case_id(create=False) == self.case else None
            if made:
                app.report_page._open(made[0])
            text += f" Zieh die Dateien aus dem Ordner im Browser in einen Kommentar. Spielstände und Logs vorher über {FILES} schicken, das nimmt Spielernamen heraus."
        webbrowser.open(url)
        self.lbl.configure(text=text)


def show(app) -> Window | None:
    win = getattr(app, "_tellrepo", None)
    if win and win.winfo_exists():
        if win.busy or win.case == app.case_id(create=False):
            win.lift()
            return win
        win.close()
    if not app.has_content():
        app.var_info.set("Bitte zuerst einen Fall öffnen oder beschreiben.")
        return None
    if not app.may_send():
        app.main.select(app.page_rep)
        return None
    win = app._tellrepo = Window(app)
    return win

"""Anmelden bei GitHub in einem Fenster: eine Zeile mit Stand und Knopf, darunter der Code. Für tellrepo.py und troublewin.py, die Anfragen selbst stehen in signin.py."""
from __future__ import annotations

import threading
import webbrowser
from tkinter import messagebox, ttk

import signin
from online import NotThere
from tips import tip


class Signing:
    """Zusatz für ein Fenster (tk.Toplevel). Es braucht self.app, self.lbl für Meldungen und look() für seine eigenen Knöpfe."""
    busy = closed = unsure = sending = False
    account: signin.Account
    LESS = False                                             # weniger Text, wo die Anmeldung nur ein Angebot ist

    def sign_line(self, f) -> None:
        line = self.line = ttk.Frame(f)
        self.lbl_me = self.app._wrapped(ttk.Label(line, style="Muted.TLabel" if self.LESS else "TLabel"))
        self.btn_sign = tip(ttk.Button(line, command=self.sign), "")
        self._placed = None

    def _place_sign(self, me: bool) -> None:
        """Anmelden steht rechts und gut sichtbar. Abmelden steht klein und links hinter dem Namen, weit weg von „Schließen“ und „Senden“ darunter."""
        if me == self._placed:
            return
        self._placed = me
        self.lbl_me.pack_forget()
        self.btn_sign.pack_forget()
        self.btn_sign.configure(style="Small.TButton" if me or self.LESS else "TButton")
        self.btn_sign._tip.text = "Löscht den Zugang zu GitHub von diesem PC. Deine Fälle bleiben." if me else "Zeigt dir einen Code, den du im Browser bei GitHub eingibst. Dein Passwort sieht das Werkzeug nie."
        if me:
            self.lbl_me.pack(side="left", padx=(0, 8))
            self.btn_sign.pack(side="left")
        else:
            self.btn_sign.pack(side="right", anchor="n")
            self.lbl_me.pack(side="left", fill="x", expand=True, padx=(0, 8))

    def sign_code(self, f) -> None:
        """Kommt nur beim Anmelden zum Vorschein."""
        app = self.app
        self.code = ttk.Frame(f)
        ttk.Label(self.code, text="Diesen Code im Browser eingeben:").pack(anchor="w")
        row = ttk.Frame(self.code)
        row.pack(fill="x")
        self.lbl_code = ttk.Label(row, font=("Consolas", 22, "bold"))
        self.lbl_code.pack(side="left")
        ttk.Button(row, text="📋 Kopieren", command=lambda: app.copy_str(str(self.lbl_code.cget("text")))).pack(side="left", padx=12)
        ttk.Button(row, text="↗ github.com/login/device", command=lambda: webbrowser.open(signin.PLACE)).pack(side="left")
        app._wrapped(ttk.Label(self.code, style="Muted.TLabel", text="Gib nie einen Code ein, den du von jemand anderem bekommen hast. Dieser hier gilt nur für dieses Fenster.")).pack(fill="x")

    def look(self) -> None:
        me = self.account.login
        self._place_sign(bool(me))
        self.lbl_me.configure(text=f"Angemeldet als {me}." if me else "Mit einer Anmeldung bei GitHub geht es ohne Browser." if self.LESS else
                              "Nicht angemeldet. Das Werkzeug zeigt dir einen Code, den gibst du im Browser bei GitHub ein. Dein Passwort sieht es nie.")
        self.btn_sign.configure(text="Von GitHub abmelden" if me else "Bei GitHub anmelden", state="disabled" if self.busy else "normal")

    def _work(self, job, done) -> None:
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

    def sign(self) -> None:
        if self.account.login:
            if not messagebox.askyesno("GitHub", "Von GitHub abmelden?\n\nDer Zugang wird von diesem PC gelöscht, zum Senden musst du dich dann neu anmelden. Deine Fälle bleiben.", default="no", parent=self):
                return
            self.account.sign_out()
            self.lbl.configure(text="Abgemeldet. Der Zugang ist von diesem PC gelöscht. Bei GitHub lässt er sich unter Settings → Applications widerrufen.")
            self.look()
            return
        self.lbl.configure(text="Hole einen Code …")
        self._work(signin.begin, self._coded)

    def _coded(self, got, exc) -> None:
        if exc:
            self.lbl.configure(text=str(exc))
            return
        self.lbl_code.configure(text=got["code"])
        self.code.pack(fill="x", pady=(8, 0), after=self.line)
        self.lbl.configure(text="Warte auf die Eingabe im Browser …")
        self.after_idle(lambda: self._work(lambda: self.account.finish(signin.wait(got, lambda: self.closed)), self._signed))

    def _signed(self, me, exc) -> None:
        self.code.pack_forget()
        self.app.report_page.ask_rights_again()
        self.lbl.configure(text=str(exc) if exc else "Angemeldet. Der Zugang liegt im Anmeldespeicher von Windows.")

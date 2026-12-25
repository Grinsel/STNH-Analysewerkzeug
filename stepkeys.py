"""
Einen Beitrag Schritt für Schritt nach Discord bringen, mit einer Taste, die auch wirkt, wenn Discord vorne ist.

Gemeinsam für Bugreport und Vorschlag. Wer es benutzt, liefert next_step(): nächsten Text in die Zwischenablage legen.
Eingefügt und abgeschickt wird immer vom Menschen.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

import activity
import winhelp
from lang import tr


class StepKeys:
    LAST = "Letzter Schritt"                           # was danach zu tun ist, sagt die Seite selbst

    def init_keys(self, app):
        self._wait = 0                                  # Sekunden bis zum Ende der Forumssperre
        self._hotkey: winhelp.Hotkey | None = None
        self._bubble: tk.Toplevel | None = None
        self._note = ""                                 # Hinweis im kleinen Fenster statt als Dialog hinter Discord
        self.var_hotkey = tk.BooleanVar(app, value=False)
        self.hotkey_name = str(app.cfg.get("discord_hotkey", "F8"))

    def next_step(self):
        raise NotImplementedError

    # ---------- Tastenkürzel: weiter, ohne Discord zu verlassen ----------
    def _toggle_hotkey(self):
        if not self.var_hotkey.get():
            self.hotkey_off()
            return
        app = self.app
        if app.key_owner not in (None, self):            # die Taste gehört immer nur zu einem Beitrag
            app.key_owner.hotkey_off()
        app.key_owner = self
        self._hotkey = winhelp.Hotkey(self.hotkey_name, lambda: (activity.note("Taste", f"{self.hotkey_name} (gilt überall)"), app.q.put(("callback", self.next_step))))
        if not self._hotkey.start():
            self.hotkey_off()
            messagebox.showinfo("Tastenkürzel", f"Die Taste {self.hotkey_name} ist belegt oder ungültig. Eine andere in "
                                                "einstellungen.json eintragen (discord_hotkey), z. B. Strg+Alt+N.")
            return
        app.var_info.set(f"Taste {self.hotkey_name} ist aktiv: drücken, in Discord Strg + V, wieder drücken …")

    def hotkey_off(self):
        """Taste freigeben und Hinweisfenster schließen."""
        if self._hotkey:
            self._hotkey.stop()
        if self.app.key_owner is self:
            self.app.key_owner = None
        self._hotkey = None
        self.var_hotkey.set(False)
        if self._bubble:
            self._bubble.destroy()
        self._bubble = None

    def _tell(self, title: str, text: str):
        """Hinweis für den Tester. Mit aktiver Taste kein Dialog: Er läge hinter Discord und würde die Taste blockieren."""
        if self.var_hotkey.get():
            self._note = text
            self.app.var_info.set(text.split("\n")[0])
        else:
            messagebox.showinfo(title, text)

    def _show_bubble(self, done: str, nxt: str):
        """Kleiner Hinweis über allen Fenstern: was gerade kopiert ist. Nimmt Discord nicht den Fokus."""
        if not self.var_hotkey.get():
            return
        p = self.app.pal
        if self._bubble is None:
            b = self._bubble = tk.Toplevel(self.app)
            b.overrideredirect(True)
            b.attributes("-topmost", True)
            b.configure(bg=p["accent"])
            b.lbl = tk.Label(b, justify="left", padx=14, pady=8, wraplength=int(420 * self.app.scale), bg=p["field"], fg=p["fg"])
            b.lbl.pack(padx=2, pady=2)
        then = (f"⏳ {self._wait} s warten" if self._wait else f"{self.hotkey_name}: " + tr(nxt)) if nxt else \
            tr(self.LAST) + f"  ({self.hotkey_name}: " + tr("schließen") + ")"
        lines = ([f"📋 {tr(done)}  →  {tr('Strg + V')}"] if done else []) + ([f"⚠ {tr(self._note)}"] if self._note else [])
        self._bubble.lbl.configure(text="\n".join(lines + [tr(then)]))
        self._bubble.update_idletasks()
        self._bubble.geometry(f"+{self._bubble.winfo_screenwidth() - self._bubble.winfo_reqwidth() - 24}+24")

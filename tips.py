"""Kurze Erklärung, wenn die Maus auf einem Knopf stehen bleibt, der nur ein Symbol zeigt."""
from __future__ import annotations

import tkinter as tk

from lang import tr

DELAY = 500                 # Millisekunden


class Tip:
    def __init__(self, widget: tk.Misc, text: str):
        self.widget, self.text = widget, text
        self.win: tk.Toplevel | None = None
        self._job = None
        widget.bind("<Enter>", self._wait, add="+")
        for ev in ("<Leave>", "<ButtonPress>", "<Destroy>", "<Unmap>"):
            widget.bind(ev, self.hide, add="+")

    def _wait(self, _=None):
        self.hide()
        self._job = self.widget.after(DELAY, self.show)

    def show(self):
        self._job = None
        w = self.widget
        p = w.nametowidget(".").pal                          # Farben des gewählten Designs
        win = self.win = tk.Toplevel(w)
        win.withdraw()
        win.overrideredirect(True)
        win.configure(bg=p["border"])
        tk.Label(win, text=tr(self.text), bg=p["field"], fg=p["fg"], font=("Segoe UI", 9), padx=8, pady=4, justify="left",
                 wraplength=360).pack(padx=1, pady=1)
        win.update_idletasks()
        x = min(w.winfo_rootx(), w.winfo_screenwidth() - win.winfo_reqwidth() - 4)
        y = w.winfo_rooty() + w.winfo_height() + 4
        if y + win.winfo_reqheight() > w.winfo_screenheight():      # unten kein Platz: darüber
            y = w.winfo_rooty() - win.winfo_reqheight() - 4
        # rechts oder links des Hauptbildschirms (zweiter Monitor) bleibt die Lage unter dem Knopf
        win.geometry(f"+{x if 0 <= w.winfo_rootx() < w.winfo_screenwidth() else w.winfo_rootx()}+{y}")
        win.attributes("-topmost", True)
        win.deiconify()

    def hide(self, _=None):
        if self._job:
            try:
                self.widget.after_cancel(self._job)
            except tk.TclError:
                pass
            self._job = None
        if self.win:
            self.win.destroy()
            self.win = None


def tip(widget, text: str):
    """Erklärung anhängen. Gibt den Knopf zurück, damit .pack() oder .grid() gleich folgen kann."""
    widget._tip = Tip(widget, text)
    return widget

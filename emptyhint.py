"""Hinweis mitten in einer leeren Liste: Es gibt Einträge, aber der Haken „Nur neue“ blendet sie aus."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class EmptyHint(ttk.Frame):
    """Liegt über der Liste und ist nur zu sehen, wenn sie allein wegen „Nur neue“ leer ist."""

    def __init__(self, tree: ttk.Treeview, var_new: tk.BooleanVar, refill):
        super().__init__(tree, padding=12)
        self.var_new, self.refill = var_new, refill
        self.var_text = tk.StringVar()
        ttk.Label(self, textvariable=self.var_text, justify="center").pack()
        self.button = ttk.Button(self, text="Alle zeigen", command=self.show_all)
        self.button.pack(pady=(8, 0))

    def show_all(self):
        self.var_new.set(False)
        self.refill()

    def update_for(self, shown: int, without: int):
        """shown: Einträge in der Liste, without: wie viele es ohne „Nur neue“ wären, bei sonst gleichen Filtern."""
        if shown or not without or not self.var_new.get():
            self.place_forget()
            return
        self.var_text.set(f"Nichts Neues seit der vorigen Mod-Version. „Nur neue“ blendet {without} Einträge aus.")
        self.place(relx=.5, rely=.5, anchor="center")

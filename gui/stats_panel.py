from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class StatsPanel(ttk.LabelFrame):
    """Kuvab raamatukogu statistikat."""

    def __init__(self, master: tk.Misc) -> None:
        """Loob statistika sildid."""
        super().__init__(master, text="Statistika")

        self.total_books_var = tk.StringVar()
        self.borrowed_books_var = tk.StringVar()
        self.available_books_var = tk.StringVar()

        self.columnconfigure(1, weight=1)
        self._build_widgets()

    def update_stats(self, total: int, borrowed: int, available: int) -> None:
        """Uuendab statistika väärtusi."""
        self.total_books_var.set(f"Raamatuid kokku: {total}")
        self.borrowed_books_var.set(f"Välja laenutatud: {borrowed}")
        self.available_books_var.set(f"Kohal: {available}")

    def _build_widgets(self) -> None:
        """Paigutab statistika sildid aknasse."""
        ttk.Label(self, textvariable=self.total_books_var).grid(
            row=0, column=0, sticky="w", padx=8, pady=6
        )
        ttk.Label(self, textvariable=self.borrowed_books_var).grid(
            row=1, column=0, sticky="w", padx=8, pady=6
        )
        ttk.Label(self, textvariable=self.available_books_var).grid(
            row=2, column=0, sticky="w", padx=8, pady=6
        )

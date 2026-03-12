from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from gui.form_panel import BookFormPanel
from gui.list_panel import BookListPanel
from gui.stats_panel import StatsPanel
from services.library_service import LibraryService


class LibraryApp:
    """Seob kasutajaliidese komponendid ja rakenduse tegevused."""

    def __init__(self, service: LibraryService) -> None:
        """Valmistab peaakna ja kõik alamkomponendid ette."""
        self.service = service
        self.root = tk.Tk()
        self.root.title("Raamatukogu haldur")
        self.root.geometry("1100x620")
        self.root.minsize(980, 560)

        self.form_panel = BookFormPanel(self.root)
        self.list_panel = BookListPanel(self.root)
        self.stats_panel = StatsPanel(self.root)
        self.editing_book_id: int | None = None

        self._build_layout()
        self._build_button_row()
        self.refresh_list()
        self.update_genre_filter()
        self.update_stats()

    def run(self) -> None:
        """Käivitab Tkinteri põhisilmuse."""
        self.root.mainloop()

    def add_book(self) -> None:
        """Lisab vormilt saadud andmete põhjal uue raamatu."""
        title, author, year_text, genre = self.form_panel.get_book_form_data()
        success, message = self.service.add_book(title, author, year_text, genre)

        if success:
            self.form_panel.clear_form()
            self.refresh_list()
            self.update_genre_filter()
            self.update_stats()
            messagebox.showinfo("Info", message)
            return

        messagebox.showerror("Viga", message)

    def edit_selected_book(self) -> None:
        """Täidab vormi valitud raamatu andmetega."""
        book_id = self.list_panel.get_selected_book_id()
        if book_id is None:
            messagebox.showwarning("Hoiatus", "Palun vali tabelist raamat.")
            return

        book = self.service.find_by_id(book_id)
        if book:
            self.form_panel.populate_form(book)
            self.editing_book_id = book.id

    def save_book_changes(self) -> None:
        """Salvestab muudetud raamatu andmed."""
        if self.editing_book_id is None:
            messagebox.showwarning("Hoiatus", "Kõigepealt vali raamat ja muuda andmeid.")
            return

        title, author, year_text, genre = self.form_panel.get_book_form_data()
        success, message = self.service.update_book(
            self.editing_book_id, title, author, year_text, genre
        )

        if success:
            self.form_panel.clear_form()
            self.refresh_list()
            self.update_genre_filter()
            self.update_stats()
            self.editing_book_id = None
            messagebox.showinfo("Info", message)
            return

        messagebox.showerror("Viga", message)

    def delete_selected_book(self) -> None:
        """Kustutab parajasti valitud raamatu."""
        book_id = self.list_panel.get_selected_book_id()
        if book_id is None:
            messagebox.showwarning("Hoiatus", "Palun vali tabelist raamat.")
            return

        success, message = self.service.delete_book(book_id)
        if success:
            self.refresh_list()
            self.update_genre_filter()
            self.update_stats()
            messagebox.showinfo("Info", message)
            return

        messagebox.showerror("Viga", message)

    def toggle_selected_status(self) -> None:
        """Muudab valitud raamatu staatust."""
        book_id = self.list_panel.get_selected_book_id()
        if book_id is None:
            messagebox.showwarning("Hoiatus", "Palun vali tabelist raamat.")
            return

        success, message = self.service.toggle_book_status(book_id)
        if success:
            self.refresh_list()
            self.update_stats()
            messagebox.showinfo("Info", message)
            return

        messagebox.showerror("Viga", message)

    def export_data(self) -> None:
        """Käivitab andmete ekspordi CSV-faili."""
        success, message = self.service.export_to_csv()
        if success:
            messagebox.showinfo("Eksport õnnestus", message)
        else:
            messagebox.showerror("Eksport ebaõnnestus", message)

    def refresh_list(self) -> None:
        """Värskendab tabeli sisu otsingu ja filtri järgi."""
        query = self.form_panel.get_search_query()
        status_filter = self.form_panel.get_status_filter()
        genre_filter = self.form_panel.get_genre_filter()
        books = self.service.search_books(query, status_filter, genre_filter)
        self.list_panel.populate(books)

    def update_genre_filter(self) -> None:
        """Uuendab žanrifiltri valikuid."""
        genres = self.service.get_all_genres()
        self.form_panel.update_genre_filter_options(genres)

    def update_stats(self) -> None:
        """Uuendab statistika paneeli."""
        total = self.service.get_total_books_count()
        borrowed = self.service.get_borrowed_books_count()
        available = self.service.get_available_books_count()
        self.stats_panel.update_stats(total, borrowed, available)

    def _build_layout(self) -> None:
        """Paigutab peamised paneelid aknasse."""
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        left_panel = ttk.Frame(self.root)
        left_panel.grid(row=0, column=0, sticky="ns", padx=12, pady=12)

        self.form_panel.pack(side="top", fill="x")
        self.stats_panel.pack(side="top", fill="x", pady=(12, 0))

        self.list_panel.grid(row=0, column=1, sticky="nsew", padx=(0, 12), pady=12)

    def _build_button_row(self) -> None:
        """Loob tegevusnupud ja seob need käskudega."""
        button_frame = ttk.Frame(self.form_panel)
        button_frame.grid(row=8, column=0, columnspan=2, sticky="ew", padx=8, pady=(10, 8))
        button_frame.columnconfigure((0, 1), weight=1)

        ttk.Button(button_frame, text="Lisa raamat", command=self.add_book).grid(
            row=0, column=0, sticky="ew", padx=(0, 4), pady=4
        )
        ttk.Button(button_frame, text="Värskenda vaadet", command=self.refresh_list).grid(
            row=0, column=1, sticky="ew", padx=(4, 0), pady=4
        )
        ttk.Button(button_frame, text="Muuda staatust", command=self.toggle_selected_status).grid(
            row=1, column=0, sticky="ew", padx=(0, 4), pady=4
        )
        ttk.Button(button_frame, text="Kustuta valitud", command=self.delete_selected_book).grid(
            row=1, column=1, sticky="ew", padx=(4, 0), pady=4
        )

        ttk.Button(button_frame, text="Muuda valitud", command=self.edit_selected_book).grid(
            row=2, column=0, sticky="ew", padx=(0, 4), pady=4
        )
        ttk.Button(button_frame, text="Salvesta muudatused", command=self.save_book_changes).grid(
            row=2, column=1, sticky="ew", padx=(4, 0), pady=4
        )
        ttk.Button(button_frame, text="Ekspordi CSV", command=self.export_data).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=4
        )

        self.form_panel.search_entry.bind("<KeyRelease>", lambda _event: self.refresh_list())
        self.form_panel.status_box.bind("<<ComboboxSelected>>", lambda _event: self.refresh_list())
        self.form_panel.genre_box.bind("<<ComboboxSelected>>", lambda _event: self.refresh_list())

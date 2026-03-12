from __future__ import annotations

import csv
from pathlib import Path

from models.book import Book
from services.validators import validate_book_input
from storage.json_storage import JsonStorage


type BookList = list[Book]


class LibraryService:
    """Koondab raamatute haldamise põhilise äriloogika."""

    def __init__(self, storage: JsonStorage) -> None:
        """Laeb teenuse käivitamisel olemasolevad raamatud mällu."""
        self.storage = storage
        self.books: BookList = self.storage.load_books()

    def get_all_books(self) -> BookList:
        """Tagastab kõik raamatud ID järgi sordituna."""
        return sorted(self.books, key=lambda book: book.id)

    def get_all_genres(self) -> list[str]:
        """Tagastab kõik unikaalsed žanrid."""
        genres = {book.genre for book in self.books}
        return sorted(list(genres))

    def get_total_books_count(self) -> int:
        """Tagastab raamatute koguarvu."""
        return len(self.books)

    def get_borrowed_books_count(self) -> int:
        """Tagastab laenutatud raamatute arvu."""
        return sum(1 for book in self.books if book.is_borrowed)

    def get_available_books_count(self) -> int:
        """Tagastab saadaolevate raamatute arvu."""
        return sum(1 for book in self.books if not book.is_borrowed)

    def export_to_csv(self) -> tuple[bool, str]:
        """Ekspordib raamatukogu andmed CSV-faili."""
        if not self.books:
            return False, "Raamatukogu on tühi, midagi ei eksporditud."

        try:
            export_path = Path.home() / "raamatukogu_eksport.csv"
            with export_path.open("w", newline="", encoding="utf-8") as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(["ID", "Pealkiri", "Autor", "Aasta", "Žanr", "Staatus"])
                for book in self.get_all_books():
                    writer.writerow(
                        [
                            book.id,
                            book.title,
                            book.author,
                            book.year,
                            book.genre,
                            book.status_label,
                        ]
                    )
            return True, f"Andmed on edukalt eksporditud faili:\n{export_path}"
        except OSError as e:
            return False, f"Faili kirjutamisel tekkis viga: {e}"

    def add_book(self, title: str, author: str, year_text: str, genre: str) -> tuple[bool, str]:
        """Lisab uue raamatu, kui sisend on korrektne."""
        is_valid, message = validate_book_input(title, author, year_text, genre, self.books)
        if not is_valid:
            return False, message

        new_book = Book(
            id=self._generate_id(),
            title=title.strip(),
            author=author.strip(),
            year=int(year_text.strip()),
            genre=genre.strip(),
            is_borrowed=False,
        )
        self.books.append(new_book)
        self.storage.save_books(self.books)
        return True, "Raamat lisati edukalt."

    def update_book(
        self, book_id: int, title: str, author: str, year_text: str, genre: str
    ) -> tuple[bool, str]:
        """Uuendab raamatu andmeid, kui sisend on korrektne."""
        is_valid, message = validate_book_input(
            title, author, year_text, genre, self.books, book_id
        )
        if not is_valid:
            return False, message

        book = self.find_by_id(book_id)
        if book is None:
            return False, "Valitud raamatut ei leitud."

        book.title = title.strip()
        book.author = author.strip()
        book.year = int(year_text.strip())
        book.genre = genre.strip()
        self.storage.save_books(self.books)
        return True, "Raamatu andmed on uuendatud."

    def delete_book(self, book_id: int) -> tuple[bool, str]:
        """Eemaldab raamatu tema ID põhjal."""
        for book in self.books:
            if book.id == book_id:
                self.books.remove(book)
                self.storage.save_books(self.books)
                return True, "Raamat kustutati edukalt."

        return False, "Valitud raamatut ei leitud."

    def toggle_book_status(self, book_id: int) -> tuple[bool, str]:
        """Vahetab raamatu staatuse kohal ja väljas vahel."""
        book = self.find_by_id(book_id)
        if book is None:
            return False, "Valitud raamatut ei leitud."

        book.is_borrowed = not book.is_borrowed
        self.storage.save_books(self.books)
        return True, f"Raamatu uus staatus: {book.status_label}."

    def find_by_id(self, book_id: int) -> Book | None:
        """Otsib raamatu ID järgi."""
        for book in self.books:
            if book.id == book_id:
                return book
        return None

    def search_books(self, query: str, status_filter: str = "Kõik", genre_filter: str = "Kõik") -> BookList:
        """Tagastab otsingule ja filtrile vastavad raamatud."""
        normalized_query = query.strip().casefold()
        filtered_books = self._apply_status_filter(self.books, status_filter)
        filtered_books = self._apply_genre_filter(filtered_books, genre_filter)

        if not normalized_query:
            return sorted(filtered_books, key=lambda book: book.id)

        result = [
            book
            for book in filtered_books
            if normalized_query in book.title.casefold() or normalized_query in book.author.casefold()
        ]
        return sorted(result, key=lambda book: book.id)

    def reload(self) -> None:
        """Laeb andmed failist uuesti mällu."""
        self.books = self.storage.load_books()

    def _generate_id(self) -> int:
        """Leiab järgmise vaba täisarvulise ID."""
        if not self.books:
            return 1
        return max(book.id for book in self.books) + 1

    def _apply_status_filter(self, books: BookList, status_filter: str) -> BookList:
        """Rakendab staatusefiltri raamatute nimekirjale."""
        match status_filter:
            case "Kohal":
                return [book for book in books if not book.is_borrowed]
            case "Väljas":
                return [book for book in books if book.is_borrowed]
            case _:
                return list(books)

    def _apply_genre_filter(self, books: BookList, genre_filter: str) -> BookList:
        """Rakendab žanrifiltri raamatute nimekirjale."""
        if genre_filter == "Kõik":
            return books
        return [book for book in books if book.genre == genre_filter]

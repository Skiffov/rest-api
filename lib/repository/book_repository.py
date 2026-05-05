from typing import Any
from uuid import UUID
from models.book_storage import books


async def get_all_books() -> list[dict[str, Any]]:
    return books


async def get_book_by_id(book_id: UUID) -> dict[str, Any] | None:
    for book in books:
        if book["id"] == book_id:
            return book
    return None


async def add_book(book: dict[str, Any]) -> dict[str, Any]:
    books.append(book)
    return book


async def delete_book(book_id: UUID) -> None:
    global books
    books[:] = [book for book in books if book["id"] != book_id]


async def clear_books() -> None:
    books.clear()

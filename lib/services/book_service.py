from uuid import uuid4

from repository import book_repository
from schemas.book import BookCreate


def get_books(status=None, author=None, sort_by=None):
    result = book_repository.get_all_books().copy()

    if status:
        result = [book for book in result if book["status"] == status]

    if author:
        result = [
            book for book in result
            if book["author"].lower() == author.lower()
        ]

    if sort_by == "title":
        result.sort(key=lambda book: book["title"].lower())

    if sort_by == "release_year":
        result.sort(key=lambda book: book["release_year"])

    return result


def get_book(book_id: str):
    return book_repository.get_book_by_id(book_id)


def create_book(data: dict):
    book_data = BookCreate(**data)

    book = {
        "id": str(uuid4()),
        **book_data.model_dump(),
    }

    book["status"] = book_data.status.value

    return book_repository.add_book(book)


def delete_book(book_id: str):
    book_repository.delete_book(book_id)
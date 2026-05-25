from models.book_storage import books


def get_all_books():
    return books


def get_book_by_id(book_id: str):
    for book in books:
        if book["id"] == book_id:
            return book
    return None


def add_book(book: dict):
    books.append(book)
    return book


def delete_book(book_id: str):
    books[:] = [book for book in books if book["id"] != book_id]


def clear_books():
    books.clear()
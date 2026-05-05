from uuid import UUID, uuid4
from schemas.book import BookCreate, BookStatus
from repository import book_repository


async def get_books(
    status: BookStatus | None = None,
    author: str | None = None,
    sort_by: str | None = None,
) -> list[dict]:
    books = await book_repository.get_all_books()

    result = books.copy()

    if status is not None:
        result = [book for book in result if book["status"] == status]

    if author is not None:
        result = [
            book for book in result
            if book["author"].lower() == author.lower()
        ]

    if sort_by == "title":
        result.sort(key=lambda book: book["title"].lower())
    elif sort_by == "release_year":
        result.sort(key=lambda book: book["release_year"])

    return result


async def get_book(book_id: UUID) -> dict | None:
    return await book_repository.get_book_by_id(book_id)


async def create_book(book_data: BookCreate) -> dict:
    book = {
        "id": uuid4(),
        **book_data.model_dump(),
    }
    return await book_repository.add_book(book)


async def delete_book(book_id: UUID) -> None:
    await book_repository.delete_book(book_id)
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.book import BookCreate, BookStatus
from repository import book_repository


async def get_books(
    db: AsyncSession,
    status: BookStatus | None = None,
    author: str | None = None,
    sort_by: str | None = None,
    limit: int = 10,
    offset: int = 0,
):
    return await book_repository.get_books(
        db=db,
        status=status,
        author=author,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


async def get_book(db: AsyncSession, book_id: UUID):
    return await book_repository.get_book_by_id(db, book_id)


async def create_book(db: AsyncSession, book_data: BookCreate):
    return await book_repository.create_book(db, book_data)


async def delete_book(db: AsyncSession, book_id: UUID):
    await book_repository.delete_book(db, book_id)

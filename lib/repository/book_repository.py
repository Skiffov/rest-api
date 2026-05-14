from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.book import Book
from schemas.book import BookCreate, BookStatus


async def get_books(
    db: AsyncSession,
    status: BookStatus | None = None,
    author: str | None = None,
    sort_by: str | None = None,
    limit: int = 10,
    cursor: UUID | None = None,
):
    query = select(Book)

    if status is not None:
        query = query.where(Book.status == status)

    if author is not None:
        query = query.where(Book.author.ilike(author))

    if cursor is not None:
        query = query.where(Book.id > cursor)

    if sort_by == "title":
        query = query.order_by(Book.title.asc(), Book.id.asc())
    elif sort_by == "release_year":
        query = query.order_by(Book.release_year.asc(), Book.id.asc())
    else:
        query = query.order_by(Book.id.asc())

    query = query.limit(limit)

    result = await db.execute(query)
    return result.scalars().all()


async def get_book_by_id(db: AsyncSession, book_id: UUID):
    result = await db.execute(select(Book).where(Book.id == book_id))
    return result.scalar_one_or_none()


async def create_book(db: AsyncSession, book_data: BookCreate):
    book = Book(**book_data.model_dump())

    db.add(book)
    await db.commit()
    await db.refresh(book)

    return book


async def delete_book(db: AsyncSession, book_id: UUID) -> None:
    await db.execute(delete(Book).where(Book.id == book_id))
    await db.commit()

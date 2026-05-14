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
    cursor: UUID | None = None,
):
    return await book_repository.get_books(
        db=db,
        status=status,
        author=author,
        sort_by=sort_by,
        limit=limit,
        cursor=cursor,
    )


async def get_book(db: AsyncSession, book_id: UUID):
    return await book_repository.get_book_by_id(db, book_id)


async def create_book(db: AsyncSession, book_data: BookCreate):
    return await book_repository.create_book(db, book_data)


async def delete_book(db: AsyncSession, book_id: UUID):
    await book_repository.delete_book(db, book_id)

from pydantic_mongo import PydanticObjectId

from repository import book_repository
from schemas.book import BookCreate, BookStatus


async def get_books(
    collection,
    status: BookStatus | None = None,
    author: str | None = None,
    sort_by: str | None = None,
    limit: int = 10,
    offset: int = 0,
):
    return await book_repository.get_books(
        collection=collection,
        status=status,
        author=author,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


async def get_book(collection, book_id: PydanticObjectId):
    return await book_repository.get_book_by_id(collection, book_id)


async def create_book(collection, book_data: BookCreate):
    return await book_repository.create_book(collection, book_data)


async def delete_book(collection, book_id: PydanticObjectId):
    return await book_repository.delete_book(collection, book_id)
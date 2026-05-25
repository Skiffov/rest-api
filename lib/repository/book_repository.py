from pydantic_mongo import PydanticObjectId

from schemas.book import BookCreate, BookStatus


async def get_books(
    collection,
    status: BookStatus | None = None,
    author: str | None = None,
    sort_by: str | None = None,
    limit: int = 10,
    offset: int = 0,
):
    query = {}

    if status is not None:
        query["status"] = status.value

    if author is not None:
        query["author"] = {"$regex": f"^{author}$", "$options": "i"}

    cursor = collection.find(query)

    if sort_by == "title":
        cursor = cursor.sort("title", 1)
    elif sort_by == "release_year":
        cursor = cursor.sort("release_year", 1)

    cursor = cursor.skip(offset).limit(limit)

    return await cursor.to_list(length=limit)


async def get_book_by_id(collection, book_id: PydanticObjectId):
    return await collection.find_one({"_id": book_id})


async def create_book(collection, book_data: BookCreate):
    book_dict = book_data.model_dump()
    book_dict["status"] = book_data.status.value

    result = await collection.insert_one(book_dict)

    return await collection.find_one({"_id": result.inserted_id})


async def delete_book(collection, book_id: PydanticObjectId) -> bool:
    response = await collection.delete_one({"_id": book_id})
    return response.deleted_count > 0
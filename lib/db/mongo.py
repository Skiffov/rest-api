from motor.motor_asyncio import AsyncIOMotorClient

from core.config import settings


def get_database():
    client = AsyncIOMotorClient(settings.mongo_url)
    return client[settings.mongo_db_name]


async def get_books_collection():
    db = get_database()
    return db["books"]
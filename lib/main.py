from fastapi import FastAPI
from api.books import router as books_router

app = FastAPI(title="Library API")

app.include_router(books_router)
from fastapi import FastAPI
from api.books import router as books_router
from db.database import Base
from db.session import engine

app = FastAPI(title="Library API")

app.include_router(books_router)


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

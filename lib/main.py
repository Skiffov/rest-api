from fastapi import FastAPI

from api.books import router as books_router

app = FastAPI(title="Library API MongoDB")

app.include_router(books_router)
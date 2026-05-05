from uuid import UUID
from fastapi import APIRouter, HTTPException, Query, status
from schemas.book import BookCreate, BookRead, BookStatus
from services import book_service

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/", response_model=list[BookRead], status_code=status.HTTP_200_OK)
async def get_books(
    status_filter: BookStatus | None = Query(default=None, alias="status"),
    author: str | None = None,
    sort_by: str | None = Query(default=None, pattern="^(title|release_year)$"),
):
    return await book_service.get_books(
        status=status_filter,
        author=author,
        sort_by=sort_by,
    )


@router.get("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK)
async def get_book(book_id: UUID):
    book = await book_service.get_book(book_id)

    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found",
        )

    return book


@router.post("/", response_model=BookRead, status_code=status.HTTP_201_CREATED)
async def create_book(book: BookCreate):
    return await book_service.create_book(book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: UUID):
    await book_service.delete_book(book_id)
    return None
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from schemas.book import BookCreate, BookRead, BookStatus
from services import book_service

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/", response_model=list[BookRead], status_code=status.HTTP_200_OK)
async def get_books(
    status_filter: BookStatus | None = Query(default=None, alias="status"),
    author: str | None = None,
    sort_by: str | None = Query(default=None, pattern="^(title|release_year)$"),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await book_service.get_books(
        db=db,
        status=status_filter,
        author=author,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


@router.get("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK)
async def get_book(
    book_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    book = await book_service.get_book(db, book_id)

    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found",
        )

    return book


@router.post("/", response_model=BookRead, status_code=status.HTTP_201_CREATED)
async def create_book(
    book: BookCreate,
    db: AsyncSession = Depends(get_db),
):
    return await book_service.create_book(db, book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    await book_service.delete_book(db, book_id)
    return None

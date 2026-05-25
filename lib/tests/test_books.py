import pytest
import pytest_asyncio

from httpx import ASGITransport, AsyncClient

from db.mongo import get_books_collection
from main import app


@pytest_asyncio.fixture(autouse=True)
async def clear_db():
    collection = await get_books_collection()
    await collection.delete_many({})


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


def valid_book(
    title="1984",
    author="George Orwell",
    year=1949,
    status="available",
):
    return {
        "title": title,
        "author": author,
        "description": "Test description",
        "status": status,
        "release_year": year,
    }


@pytest.mark.asyncio
async def test_create_book(client):
    response = await client.post("/books/", json=valid_book())

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "1984"
    assert "_id" in data


@pytest.mark.asyncio
async def test_get_all_books(client):
    await client.post("/books/", json=valid_book(title="Book A"))

    response = await client.get("/books/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1


@pytest.mark.asyncio
async def test_get_book_by_id(client):
    created = (
        await client.post("/books/", json=valid_book(title="Single Book"))
    ).json()

    book_id = created["_id"]

    response = await client.get(f"/books/{book_id}")

    assert response.status_code == 200
    assert response.json()["_id"] == book_id


@pytest.mark.asyncio
async def test_get_book_by_invalid_id_returns_404(client):
    response = await client.get("/books/507f1f77bcf86cd799439011")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_book_is_idempotent(client):
    created = (
        await client.post("/books/", json=valid_book(title="Delete Me"))
    ).json()

    book_id = created["_id"]

    first_response = await client.delete(f"/books/{book_id}")
    second_response = await client.delete(f"/books/{book_id}")

    assert first_response.status_code == 204
    assert second_response.status_code == 204


@pytest.mark.asyncio
async def test_filter_by_status(client):
    await client.post(
        "/books/",
        json=valid_book(title="Available Book", status="available"),
    )

    await client.post(
        "/books/",
        json=valid_book(title="Issued Book", status="issued"),
    )

    response = await client.get("/books/?status=issued")

    data = response.json()

    assert len(data) == 1
    assert data[0]["status"] == "issued"


@pytest.mark.asyncio
async def test_filter_by_author(client):
    await client.post(
        "/books/",
        json=valid_book(title="Dune", author="Frank Herbert"),
    )

    await client.post(
        "/books/",
        json=valid_book(title="1984", author="George Orwell"),
    )

    response = await client.get("/books/?author=Frank Herbert")

    data = response.json()

    assert len(data) == 1
    assert data[0]["author"] == "Frank Herbert"


@pytest.mark.asyncio
async def test_sort_by_title(client):
    await client.post("/books/", json=valid_book(title="Zoo"))
    await client.post("/books/", json=valid_book(title="Alpha"))

    response = await client.get("/books/?sort_by=title")

    titles = [book["title"] for book in response.json()]

    assert titles == ["Alpha", "Zoo"]


@pytest.mark.asyncio
async def test_sort_by_release_year(client):
    await client.post(
        "/books/",
        json=valid_book(title="New Book", year=2020),
    )

    await client.post(
        "/books/",
        json=valid_book(title="Old Book", year=1950),
    )

    response = await client.get("/books/?sort_by=release_year")

    years = [book["release_year"] for book in response.json()]

    assert years == [1950, 2020]


@pytest.mark.asyncio
async def test_limit_offset_pagination(client):
    await client.post(
        "/books/",
        json=valid_book(title="Book 1", year=2001),
    )

    await client.post(
        "/books/",
        json=valid_book(title="Book 2", year=2002),
    )

    await client.post(
        "/books/",
        json=valid_book(title="Book 3", year=2003),
    )

    response = await client.get(
        "/books/?sort_by=release_year&limit=2&offset=1"
    )

    data = response.json()

    assert len(data) == 2
    assert data[0]["title"] == "Book 2"


@pytest.mark.asyncio
async def test_validation_error(client):
    response = await client.post(
        "/books/",
        json={
            "title": "",
            "author": "",
            "description": "",
            "status": "available",
            "release_year": -1,
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_invalid_status_validation_error(client):
    response = await client.post(
        "/books/",
        json={
            "title": "Bad Book",
            "author": "Bad Author",
            "description": "Bad status",
            "status": "lost",
            "release_year": 2000,
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_invalid_sort_by_returns_422(client):
    response = await client.get("/books/?sort_by=author")

    assert response.status_code == 422
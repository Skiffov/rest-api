from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from db.session import engine
from main import app


client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_db():
    import asyncio

    async def _clear():
        async with engine.begin() as conn:
            await conn.execute(text("DELETE FROM books"))

    asyncio.run(_clear())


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


def test_create_book():
    response = client.post("/books/", json=valid_book())

    assert response.status_code == 201
    data = response.json()

    assert data["title"] == "1984"
    assert data["author"] == "George Orwell"
    assert data["status"] == "available"
    assert data["release_year"] == 1949
    assert "id" in data


def test_get_all_books():
    client.post("/books/", json=valid_book(title="Book A"))

    response = client.get("/books/")

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Book A"


def test_get_book_by_id():
    created = client.post("/books/", json=valid_book(title="Single Book")).json()
    book_id = created["id"]

    response = client.get(f"/books/{book_id}")

    assert response.status_code == 200
    assert response.json()["id"] == book_id
    assert response.json()["title"] == "Single Book"


def test_get_book_by_invalid_id_returns_404():
    response = client.get(f"/books/{uuid4()}")

    assert response.status_code == 404


def test_delete_book_is_idempotent():
    created = client.post("/books/", json=valid_book(title="Delete Me")).json()
    book_id = created["id"]

    first_response = client.delete(f"/books/{book_id}")
    second_response = client.delete(f"/books/{book_id}")

    assert first_response.status_code == 204
    assert second_response.status_code == 204


def test_filter_by_status():
    client.post("/books/", json=valid_book(title="Available Book", status="available"))
    client.post("/books/", json=valid_book(title="Issued Book", status="issued"))

    response = client.get("/books/?status=issued")

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["status"] == "issued"
    assert data[0]["title"] == "Issued Book"


def test_filter_by_author():
    client.post("/books/", json=valid_book(title="Dune", author="Frank Herbert"))
    client.post("/books/", json=valid_book(title="1984", author="George Orwell"))

    response = client.get("/books/?author=Frank Herbert")

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["author"] == "Frank Herbert"
    assert data[0]["title"] == "Dune"


def test_sort_by_title():
    client.post("/books/", json=valid_book(title="Zoo"))
    client.post("/books/", json=valid_book(title="Alpha"))

    response = client.get("/books/?sort_by=title")

    assert response.status_code == 200
    titles = [book["title"] for book in response.json()]

    assert titles == ["Alpha", "Zoo"]


def test_sort_by_release_year():
    client.post("/books/", json=valid_book(title="New Book", year=2020))
    client.post("/books/", json=valid_book(title="Old Book", year=1950))

    response = client.get("/books/?sort_by=release_year")

    assert response.status_code == 200
    years = [book["release_year"] for book in response.json()]

    assert years == [1950, 2020]


def test_cursor_pagination():
    client.post("/books/", json=valid_book(title="Book 1", year=2001))
    client.post("/books/", json=valid_book(title="Book 2", year=2002))
    client.post("/books/", json=valid_book(title="Book 3", year=2003))

    first_page = client.get("/books/?limit=2")

    assert first_page.status_code == 200
    first_data = first_page.json()

    assert len(first_data) == 2

    cursor = first_data[-1]["id"]

    second_page = client.get(f"/books/?limit=2&cursor={cursor}")

    assert second_page.status_code == 200
    second_data = second_page.json()

    assert len(second_data) == 1
    assert second_data[0]["id"] != first_data[0]["id"]
    assert second_data[0]["id"] != first_data[1]["id"]

def test_validation_error():
    response = client.post(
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


def test_invalid_status_validation_error():
    response = client.post(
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


def test_invalid_sort_by_returns_422():
    response = client.get("/books/?sort_by=author")

    assert response.status_code == 422

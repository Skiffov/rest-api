from uuid import uuid4
from fastapi.testclient import TestClient
from main import app
from models.book_storage import books

client = TestClient(app)


def setup_function():
    books.clear()


def test_create_book():
    response = client.post(
        "/books/",
        json={
            "title": "1984",
            "author": "George Orwell",
            "description": "Dystopian novel",
            "status": "available",
            "release_year": 1949,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "1984"
    assert data["author"] == "George Orwell"
    assert "id" in data


def test_get_all_books():
    client.post(
        "/books/",
        json={
            "title": "Book A",
            "author": "Author A",
            "description": "Description",
            "status": "available",
            "release_year": 2001,
        },
    )

    response = client.get("/books/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_book_by_id():
    create_response = client.post(
        "/books/",
        json={
            "title": "Book B",
            "author": "Author B",
            "description": "Description",
            "status": "issued",
            "release_year": 2010,
        },
    )

    book_id = create_response.json()["id"]
    response = client.get(f"/books/{book_id}")

    assert response.status_code == 200
    assert response.json()["id"] == book_id


def test_get_book_by_invalid_id_returns_404():
    response = client.get(f"/books/{uuid4()}")

    assert response.status_code == 404


def test_delete_book_is_idempotent():
    book_id = uuid4()

    first_response = client.delete(f"/books/{book_id}")
    second_response = client.delete(f"/books/{book_id}")

    assert first_response.status_code == 204
    assert second_response.status_code == 204


def test_filter_by_status():
    client.post(
        "/books/",
        json={
            "title": "Available Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "release_year": 2020,
        },
    )

    client.post(
        "/books/",
        json={
            "title": "Issued Book",
            "author": "Author",
            "description": "Description",
            "status": "issued",
            "release_year": 2021,
        },
    )

    response = client.get("/books/?status=available")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "available"


def test_filter_by_author():
    client.post(
        "/books/",
        json={
            "title": "Book 1",
            "author": "Frank Herbert",
            "description": "Description",
            "status": "available",
            "release_year": 1965,
        },
    )

    response = client.get("/books/?author=frank herbert")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_sort_by_title():
    client.post(
        "/books/",
        json={
            "title": "Zoo",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "release_year": 2000,
        },
    )

    client.post(
        "/books/",
        json={
            "title": "Alpha",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "release_year": 2001,
        },
    )

    response = client.get("/books/?sort_by=title")

    assert response.status_code == 200
    assert response.json()[0]["title"] == "Alpha"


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

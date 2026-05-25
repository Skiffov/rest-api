from models.book_storage import books
from app import app


def setup_function():
    books.clear()


def valid_book(
    title="1984",
    author="George Orwell",
    description="Dystopian novel",
    status="available",
    release_year=1949,
):
    return {
        "title": title,
        "author": author,
        "description": description,
        "status": status,
        "release_year": release_year,
    }


def test_create_book():
    client = app.test_client()

    response = client.post("/books", json=valid_book())

    assert response.status_code == 201

    data = response.get_json()

    assert data["title"] == "1984"
    assert data["author"] == "George Orwell"
    assert data["status"] == "available"
    assert data["release_year"] == 1949
    assert "id" in data


def test_get_all_books():
    client = app.test_client()

    client.post("/books", json=valid_book(title="Book A"))

    response = client.get("/books")

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["title"] == "Book A"


def test_get_book_by_id():
    client = app.test_client()

    created = client.post(
        "/books",
        json=valid_book(title="Single Book"),
    ).get_json()

    book_id = created["id"]

    response = client.get(f"/books/{book_id}")

    assert response.status_code == 200

    data = response.get_json()

    assert data["id"] == book_id
    assert data["title"] == "Single Book"


def test_get_book_by_unknown_id_returns_404():
    client = app.test_client()

    response = client.get("/books/unknown-id")

    assert response.status_code == 404


def test_delete_book_is_idempotent():
    client = app.test_client()

    created = client.post(
        "/books",
        json=valid_book(title="Delete Me"),
    ).get_json()

    book_id = created["id"]

    first_response = client.delete(f"/books/{book_id}")
    second_response = client.delete(f"/books/{book_id}")

    assert first_response.status_code == 204
    assert second_response.status_code == 204


def test_filter_by_status():
    client = app.test_client()

    client.post(
        "/books",
        json=valid_book(title="Available Book", status="available"),
    )

    client.post(
        "/books",
        json=valid_book(title="Issued Book", status="issued"),
    )

    response = client.get("/books?status=issued")

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["status"] == "issued"
    assert data[0]["title"] == "Issued Book"


def test_filter_by_author():
    client = app.test_client()

    client.post(
        "/books",
        json=valid_book(title="Dune", author="Frank Herbert"),
    )

    client.post(
        "/books",
        json=valid_book(title="1984", author="George Orwell"),
    )

    response = client.get("/books?author=Frank Herbert")

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["author"] == "Frank Herbert"
    assert data[0]["title"] == "Dune"


def test_sort_by_title():
    client = app.test_client()

    client.post("/books", json=valid_book(title="Zoo"))
    client.post("/books", json=valid_book(title="Alpha"))

    response = client.get("/books?sort_by=title")

    assert response.status_code == 200

    data = response.get_json()
    titles = [book["title"] for book in data]

    assert titles == ["Alpha", "Zoo"]


def test_sort_by_release_year():
    client = app.test_client()

    client.post("/books", json=valid_book(title="New Book", release_year=2020))
    client.post("/books", json=valid_book(title="Old Book", release_year=1950))

    response = client.get("/books?sort_by=release_year")

    assert response.status_code == 200

    data = response.get_json()
    years = [book["release_year"] for book in data]

    assert years == [1950, 2020]


def test_validation_error_empty_fields():
    client = app.test_client()

    response = client.post(
        "/books",
        json={
            "title": "",
            "author": "",
            "description": "",
            "status": "available",
            "release_year": 1949,
        },
    )

    assert response.status_code == 422


def test_validation_error_invalid_status():
    client = app.test_client()

    response = client.post(
        "/books",
        json={
            "title": "Bad Book",
            "author": "Bad Author",
            "description": "Bad status",
            "status": "lost",
            "release_year": 1949,
        },
    )

    assert response.status_code == 422


def test_validation_error_invalid_year():
    client = app.test_client()

    response = client.post(
        "/books",
        json={
            "title": "Bad Book",
            "author": "Bad Author",
            "description": "Bad year",
            "status": "available",
            "release_year": 20,
        },
    )

    assert response.status_code == 422
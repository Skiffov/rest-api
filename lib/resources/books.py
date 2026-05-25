from flask import request
from flask_restful import Resource
from pydantic import ValidationError

from services import book_service


class BookListResource(Resource):
    def get(self):
        """
        Get all books
        ---
        tags:
          - Books
        parameters:
          - name: status
            in: query
            type: string
            enum: [available, issued]
          - name: author
            in: query
            type: string
          - name: sort_by
            in: query
            type: string
            enum: [title, release_year]
        responses:
          200:
            description: List of books
        """
        status = request.args.get("status")
        author = request.args.get("author")
        sort_by = request.args.get("sort_by")

        books = book_service.get_books(
            status=status,
            author=author,
            sort_by=sort_by,
        )

        return books, 200

    def post(self):
        """
        Create a book
        ---
        tags:
          - Books
        parameters:
          - in: body
            name: body
            required: true
            schema:
              type: object
              required:
                - title
                - author
                - description
                - status
                - release_year
              properties:
                title:
                  type: string
                  example: "1984"
                author:
                  type: string
                  example: "George Orwell"
                description:
                  type: string
                  example: "Dystopian novel"
                status:
                  type: string
                  enum: [available, issued]
                  example: "available"
                release_year:
                  type: integer
                  example: 1949
        responses:
          201:
            description: Book created
          422:
            description: Validation error
        """
        data = request.get_json()

        try:
            book = book_service.create_book(data)
            return book, 201
        except ValidationError as error:
            return {"detail": error.errors()}, 422


class BookResource(Resource):
    def get(self, book_id):
        """
        Get book by ID
        ---
        tags:
          - Books
        parameters:
          - name: book_id
            in: path
            type: string
            required: true
        responses:
          200:
            description: Book found
          404:
            description: Book not found
        """
        book = book_service.get_book(book_id)

        if book is None:
            return {"detail": "Book not found"}, 404

        return book, 200

    def delete(self, book_id):
        """
        Delete book by ID
        ---
        tags:
          - Books
        parameters:
          - name: book_id
            in: path
            type: string
            required: true
        responses:
          204:
            description: Book deleted or already absent
        """
        book_service.delete_book(book_id)
        return "", 204
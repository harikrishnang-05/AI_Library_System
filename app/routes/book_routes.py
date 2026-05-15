from flask import Blueprint, request, jsonify
from app.models.book import Book
from app.extensions import db

book_bp = Blueprint("books", __name__, url_prefix="/api/books")


# GET ALL BOOKS
@book_bp.route("/", methods=["GET"])
def get_books():
    books = Book.query.all()

    result = []
    for b in books:
        result.append({
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "genre": b.genre,
            "description": b.description,
            "image_url": b.image_url,   # IMPORTANT (this was missing)
            "available_copies": b.available_copies
        })

    return jsonify(result), 200


# ADD NEW BOOK
@book_bp.route("/", methods=["POST"])
def add_book():
    data = request.get_json()

    if not data or not all(k in data for k in ("title", "author", "total_copies")):
        return jsonify({"error": "Missing required fields"}), 400

    new_book = Book(
        title=data["title"],
        author=data["author"],
        genre=data.get("genre"),
        description=data.get("description"),
        image_url=data.get("image_url"),  # added
        total_copies=data["total_copies"],
        available_copies=data["total_copies"]
    )

    db.session.add(new_book)
    db.session.commit()

    return jsonify({
        "message": "Book added successfully",
        "book_id": new_book.id
    }), 201


# GET SINGLE BOOK
@book_bp.route("/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = Book.query.get_or_404(book_id)

    return jsonify({
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "genre": book.genre,
        "description": book.description,
        "image_url": book.image_url,
        "available_copies": book.available_copies
    }), 200


# DELETE BOOK (ADMIN)
@book_bp.route("/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)

    db.session.delete(book)
    db.session.commit()

    return jsonify({"message": "Book deleted"}), 200
from flask import Blueprint, jsonify, request
from app.models.book import Book
from app.models.user import User
from app.models.transaction import Transaction
from app.extensions import db
from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps

admin_bp = Blueprint("admin_routes", __name__, url_prefix="/api/admin")


def get_uid():
    """Convert JWT identity string to int."""
    return int(get_jwt_identity())


def admin_required(fn):
    """Decorator: must be logged in AND have admin role."""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user = User.query.get(get_uid())
        if not user or user.role != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return fn(*args, **kwargs)
    return wrapper


# ── READ-ONLY (no auth — dashboard always loads after load_books.py) ───────────
@admin_bp.route("/stats", methods=["GET"])
def get_stats():
    return jsonify({
        "total_books":        Book.query.count(),
        "total_users":        User.query.count(),
        "total_transactions": Transaction.query.count(),
        "available_copies":   db.session.query(db.func.sum(Book.available_copies)).scalar() or 0
    })


@admin_bp.route("/books", methods=["GET"])
def get_all_books():
    books = Book.query.order_by(Book.id.desc()).all()
    return jsonify([{
        "id": b.id, "title": b.title, "author": b.author,
        "genre": b.genre or "", "description": b.description or "",
        "image_url": b.image_url or "", "isbn": b.isbn or "",
        "available_copies": b.available_copies, "total_copies": b.total_copies,
        "published_year": b.published_year, "difficulty_level": b.difficulty_level or ""
    } for b in books])


@admin_bp.route("/users", methods=["GET"])
def get_users():
    users = User.query.order_by(User.id).all()
    return jsonify([{
        "id": u.id, "name": u.name, "email": u.email,
        "role": u.role, "status": u.status or "active",
        "created_at": u.created_at.isoformat() if u.created_at else None
    } for u in users])


@admin_bp.route("/transactions", methods=["GET"])
def get_transactions():
    txns = Transaction.query.order_by(Transaction.id.desc()).all()
    return jsonify([{
        "id": t.id, "user_id": t.user_id, "book_id": t.book_id,
        "status": t.status,
        "issue_date":  t.issue_date.isoformat()  if t.issue_date  else None,
        "due_date":    t.due_date.isoformat()    if t.due_date    else None,
        "return_date": t.return_date.isoformat() if t.return_date else None
    } for t in txns])


# ── MUTATIONS — admin JWT required ─────────────────────────────────────────────
@admin_bp.route("/books", methods=["POST"])
@admin_required
def add_book():
    data = request.get_json() or {}
    if not all(k in data for k in ("title", "author")):
        return jsonify({"error": "Missing title or author"}), 400
    total = int(data.get("total_copies", 5))
    b = Book(
        title=data["title"], author=data["author"],
        genre=data.get("genre", ""), description=data.get("description", ""),
        total_copies=total, available_copies=int(data.get("available_copies", total)),
        image_url=data.get("image_url", ""), isbn=data.get("isbn", ""),
        published_year=data.get("published_year"),
        difficulty_level=data.get("difficulty_level", "")
    )
    db.session.add(b)
    db.session.commit()
    return jsonify({"message": "Book added", "id": b.id}), 201


@admin_bp.route("/books/<int:book_id>", methods=["PUT"])
@admin_required
def edit_book(book_id):
    book = Book.query.get_or_404(book_id)
    data = request.get_json() or {}
    for f in ["title", "author", "genre", "description", "image_url", "isbn", "difficulty_level"]:
        if f in data:
            setattr(book, f, data[f])
    if "total_copies"     in data: book.total_copies     = int(data["total_copies"])
    if "available_copies" in data: book.available_copies = int(data["available_copies"])
    if "published_year"   in data: book.published_year   = data["published_year"]
    db.session.commit()
    return jsonify({"message": "Book updated"})


@admin_bp.route("/books/<int:book_id>", methods=["DELETE"])
@admin_required
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    return jsonify({"message": "Book deleted"})


@admin_bp.route("/users/<int:user_id>", methods=["PUT"])
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json() or {}
    if "name"   in data: user.name = data["name"]
    if "email"  in data:
        ex = User.query.filter_by(email=data["email"]).first()
        if ex and ex.id != user_id:
            return jsonify({"error": "Email already in use"}), 409
        user.email = data["email"]
    if "role"   in data and data["role"]   in ("admin", "user"):
        user.role   = data["role"]
    if "status" in data and data["status"] in ("active", "inactive", "banned"):
        user.status = data["status"]
    db.session.commit()
    return jsonify({"message": "User updated"})


@admin_bp.route("/users/<int:user_id>", methods=["DELETE"])
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted"})

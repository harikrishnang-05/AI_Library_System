from flask import Blueprint, jsonify
from app.models.book import Book
from app.models.transaction import Transaction
from app.extensions import db
from datetime import datetime, timedelta
from flask_jwt_extended import jwt_required, get_jwt_identity

transaction_bp = Blueprint("transaction_routes", __name__, url_prefix="/api")


def get_uid():
    return int(get_jwt_identity())


@transaction_bp.route("/borrow/<int:book_id>", methods=["POST"])
@jwt_required()
def borrow_book(book_id):
    user_id = get_uid()
    book    = Book.query.get(book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404
    if book.available_copies <= 0:
        return jsonify({"error": "No copies available"}), 400
    existing = Transaction.query.filter_by(user_id=user_id, book_id=book_id, status="borrowed").first()
    if existing:
        return jsonify({"error": "You already have this book borrowed"}), 400
    t = Transaction(
        user_id=user_id, book_id=book.id,
        status="borrowed", due_date=datetime.utcnow() + timedelta(days=7)
    )
    book.available_copies -= 1
    db.session.add(t)
    db.session.commit()
    return jsonify({"message": "Book borrowed successfully"}), 200


@transaction_bp.route("/return/<int:transaction_id>", methods=["POST"])
@jwt_required()
def return_book(transaction_id):
    user_id = get_uid()
    t = Transaction.query.get(transaction_id)
    if not t:
        return jsonify({"error": "Transaction not found"}), 404
    if t.user_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403
    if t.status == "returned":
        return jsonify({"error": "Book already returned"}), 400
    book = Book.query.get(t.book_id)
    if book:
        book.available_copies += 1
    t.status      = "returned"
    t.return_date = datetime.utcnow()
    db.session.commit()
    return jsonify({"message": "Book returned successfully"}), 200


@transaction_bp.route("/my-transactions", methods=["GET"])
@jwt_required()
def my_transactions():
    user_id = get_uid()
    txns    = Transaction.query.filter_by(user_id=user_id).order_by(Transaction.id.desc()).all()
    result  = []
    for t in txns:
        book = Book.query.get(t.book_id)
        result.append({
            "id":          t.id,
            "user_id":     t.user_id,
            "book_id":     t.book_id,
            "book_title":  book.title  if book else "Unknown",
            "book_author": book.author if book else "Unknown",
            "issue_date":  t.issue_date.isoformat()  if t.issue_date  else None,
            "due_date":    t.due_date.isoformat()    if t.due_date    else None,
            "return_date": t.return_date.isoformat() if t.return_date else None,
            "status":      t.status or "borrowed",
        })
    return jsonify(result)

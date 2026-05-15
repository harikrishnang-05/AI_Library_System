from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.review import Review
from app.models.book import Book
from app.models.user import User

review_bp = Blueprint('review_api', __name__, url_prefix='/api')

@review_bp.route('/reviews/<int:book_id>', methods=['GET'])
def get_book_reviews(book_id):
    """Get all reviews for a book"""
    try:
        reviews = Review.query.filter_by(book_id=book_id).all()
        return jsonify([review.to_dict() for review in reviews])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@review_bp.route('/reviews', methods=['POST'])
@jwt_required()
def add_review():
    """Add a review for a book"""
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        book_id = data.get('book_id')
        rating = data.get('rating', 5)
        comment = data.get('comment', '')
        
        
        if not book_id:
            return jsonify({"error": "book_id is required"}), 400
        
        if rating < 1 or rating > 5:
            return jsonify({"error": "Rating must be between 1 and 5"}), 400
        
        
        book = Book.query.get(book_id)
        if not book:
            return jsonify({"error": "Book not found"}), 404
        
        
        existing_review = Review.query.filter_by(user_id=user_id, book_id=book_id).first()
        if existing_review:
            return jsonify({"error": "You already reviewed this book"}), 400
        
        
        review = Review(
            user_id=user_id,
            book_id=book_id,
            rating=rating,
            comment=comment
        )
        
        db.session.add(review)
        db.session.commit()
        
        return jsonify(review.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@review_bp.route('/reviews/<int:review_id>', methods=['PUT'])
@jwt_required()
def update_review(review_id):
    """Update a review"""
    try:
        user_id = int(get_jwt_identity())
        review = Review.query.get(review_id)
        
        if not review:
            return jsonify({"error": "Review not found"}), 404
        
        if review.user_id != user_id:
            return jsonify({"error": "Unauthorized"}), 403
        
        data = request.get_json()
        if 'rating' in data:
            review.rating = data['rating']
        if 'comment' in data:
            review.comment = data['comment']
        
        db.session.commit()
        return jsonify(review.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@review_bp.route('/reviews/<int:review_id>', methods=['DELETE'])
@jwt_required()
def delete_review(review_id):
    """Delete a review"""
    try:
        user_id = int(get_jwt_identity())
        review = Review.query.get(review_id)
        
        if not review:
            return jsonify({"error": "Review not found"}), 404
        
        if review.user_id != user_id:
            return jsonify({"error": "Unauthorized"}), 403
        
        db.session.delete(review)
        db.session.commit()
        
        return jsonify({"message": "Review deleted"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

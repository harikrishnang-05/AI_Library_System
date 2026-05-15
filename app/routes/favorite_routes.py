from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.favorite import Favorite
from app.models.book import Book

favorite_bp = Blueprint('favorite_api', __name__, url_prefix='/api')

@favorite_bp.route('/favorites', methods=['GET'])
@jwt_required()
def get_favorites():
    """Get user's favorite books"""
    try:
        user_id = int(get_jwt_identity())
        favorites = Favorite.query.filter_by(user_id=user_id).all()
        return jsonify([fav.to_dict() for fav in favorites])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@favorite_bp.route('/favorites/<int:book_id>', methods=['POST'])
@jwt_required()
def add_favorite(book_id):
    """Add a book to favorites"""
    try:
        user_id = int(get_jwt_identity())
        
        # Check if book exists
        book = Book.query.get(book_id)
        if not book:
            return jsonify({"error": "Book not found"}), 404
        
        # Check if already favorited
        existing = Favorite.query.filter_by(user_id=user_id, book_id=book_id).first()
        if existing:
            return jsonify({"error": "Already in favorites"}), 400
        
        # Create favorite
        favorite = Favorite(user_id=user_id, book_id=book_id)
        db.session.add(favorite)
        db.session.commit()
        
        return jsonify({"message": "Added to favorites", "favorite": favorite.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@favorite_bp.route('/favorites/<int:book_id>', methods=['DELETE'])
@jwt_required()
def remove_favorite(book_id):
    """Remove a book from favorites"""
    try:
        user_id = int(get_jwt_identity())
        
        favorite = Favorite.query.filter_by(user_id=user_id, book_id=book_id).first()
        if not favorite:
            return jsonify({"error": "Not in favorites"}), 404
        
        db.session.delete(favorite)
        db.session.commit()
        
        return jsonify({"message": "Removed from favorites"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@favorite_bp.route('/favorites/check/<int:book_id>', methods=['GET'])
@jwt_required()
def check_favorite(book_id):
    """Check if book is favorited by user"""
    try:
        user_id = int(get_jwt_identity())
        favorite = Favorite.query.filter_by(user_id=user_id, book_id=book_id).first()
        
        return jsonify({
            "is_favorite": favorite is not None
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

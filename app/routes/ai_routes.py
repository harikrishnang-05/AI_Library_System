from flask import Blueprint, request, jsonify
from app.models.book import Book
from app.models.ai_query import AIQuery
from app.extensions import db
from app.services.ai_service import get_ai_recommendations
from flask_jwt_extended import jwt_required, get_jwt_identity

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")


@ai_bp.route("/recommend", methods=["POST"])
def recommend_books():
    """
    Get AI-powered book recommendations based on user query.
    
    Expected JSON:
    {
        "query": "I'm looking for fantasy books"
    }
    """
    data = request.get_json()

    if not data or "query" not in data:
        return jsonify({"error": "Query is required"}), 400

    query = data.get("query", "").strip()

    if len(query) < 2:
        return jsonify({"error": "Query must be at least 2 characters"}), 400

    if len(query) > 500:
        return jsonify({"error": "Query is too long (max 500 characters)"}), 400

    try:
        # Get recommendations from AI service
        result = get_ai_recommendations(query, limit=5)

        # Try to get user ID from JWT if available
        user_id = None
        try:
            user_id = int(get_jwt_identity())
        except:
            pass

        # Store the query in database for analytics
        if user_id:
            ai_query_record = AIQuery(
                user_id=user_id,
                query_text=query,
                response=str(result.get("recommendations", []))
            )
            db.session.add(ai_query_record)
            db.session.commit()

        return jsonify({
            "success": True,
            "query": query,
            "recommendations": result.get("recommendations", []),
            "message": result.get("message", ""),
            "method": result.get("method", "keyword_search")
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to get recommendations: {str(e)}"
        }), 500


@ai_bp.route("/search", methods=["POST"])
def search_books():
    """
    Simple book search endpoint.
    
    Expected JSON:
    {
        "keyword": "fantasy"
    }
    """
    data = request.get_json()

    if not data or "keyword" not in data:
        return jsonify({"error": "Keyword is required"}), 400

    keyword = data.get("keyword", "").lower()

    try:
        books = Book.query.filter(
            (Book.title.ilike(f"%{keyword}%")) |
            (Book.author.ilike(f"%{keyword}%")) |
            (Book.genre.ilike(f"%{keyword}%"))
        ).limit(10).all()

        results = [
            {
                "id": b.id,
                "title": b.title,
                "author": b.author,
                "genre": b.genre,
                "available": b.available_copies,
                "image_url": b.image_url
            }
            for b in books
        ]

        return jsonify({
            "success": True,
            "keyword": keyword,
            "results": results,
            "count": len(results)
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@ai_bp.route("/trending", methods=["GET"])
def get_trending_books():
    """
    Get trending/most available books.
    """
    try:
        books = Book.query.filter(
            Book.available_copies > 0
        ).order_by(
            Book.available_copies.desc()
        ).limit(10).all()

        results = [
            {
                "id": b.id,
                "title": b.title,
                "author": b.author,
                "genre": b.genre,
                "available": b.available_copies,
                "total": b.total_copies,
                "image_url": b.image_url,
                "description": b.description
            }
            for b in books
        ]

        return jsonify({
            "success": True,
            "trending": results,
            "count": len(results)
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@ai_bp.route("/genres", methods=["GET"])
def get_genres():
    """
    Get all available genres.
    """
    try:
        # Get distinct genres from database
        genres = db.session.query(Book.genre).distinct().filter(
            Book.genre.isnot(None)
        ).all()

        genre_list = [g[0] for g in genres if g[0]]

        return jsonify({
            "success": True,
            "genres": genre_list,
            "count": len(genre_list)
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

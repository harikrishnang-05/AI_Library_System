from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.recommendation_engine import RecommendationEngine
from app.services.ml_recommendation_engine import get_ml_engine
from app.models.book import Book

recommendation_bp = Blueprint('recommendation', __name__, url_prefix='/api/recommendations')


@recommendation_bp.route('/content/<int:book_id>', methods=['GET'])
def content_based(book_id):
    """Get content-based recommendations for a book (ML-powered)"""
    try:
        limit = request.args.get('limit', 5, type=int)
        
        # Get book title first
        book = Book.query.get(book_id)
        if not book:
            return jsonify({"error": "Book not found"}), 404
        
       
        try:
            ml_engine = get_ml_engine()
            ml_recs = ml_engine.get_recommendations(book.title, n=limit, popularity_weight=0.0)
            
            if ml_recs:
                return jsonify({
                    "success": True,
                    "type": "content-based-ml",
                    "recommendations": ml_recs
                })
        except Exception as ml_err:
            print(f"ML Engine error: {ml_err}")
        
       
        recs = RecommendationEngine.get_content_based_recommendations(book_id, limit=limit)
        return jsonify({
            "success": True,
            "type": "content-based",
            "recommendations": recs
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@recommendation_bp.route('/collaborative', methods=['GET'])
@jwt_required()
def collaborative():
    """Get collaborative recommendations based on user history"""
    try:
        user_id = int(get_jwt_identity())
        limit = request.args.get('limit', 5, type=int)
        recs = RecommendationEngine.get_collaborative_recommendations(user_id, limit=limit)
        return jsonify({
            "success": True,
            "type": "collaborative",
            "recommendations": recs
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@recommendation_bp.route('/genre/<genre>', methods=['GET'])
def by_genre(genre):
    """Get recommendations for a specific genre (ML-powered)"""
    try:
        limit = request.args.get('limit', 5, type=int)
        
        
        try:
            ml_engine = get_ml_engine()
            ml_recs = ml_engine.get_top_books_by_genre(genre, n=limit)
            
            if ml_recs:
                return jsonify({
                    "success": True,
                    "type": "genre-based-ml",
                    "genre": genre,
                    "recommendations": ml_recs
                })
        except Exception as ml_err:
            print(f"ML Engine error: {ml_err}")
        
        
        recs = RecommendationEngine.get_genre_based_recommendations(genre, limit=limit)
        return jsonify({
            "success": True,
            "type": "genre-based",
            "genre": genre,
            "recommendations": recs
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@recommendation_bp.route('/trending', methods=['GET'])
def trending():
    """Get trending/popular books"""
    try:
        limit = request.args.get('limit', 5, type=int)
        recs = RecommendationEngine.get_popularity_recommendations(limit=limit)
        return jsonify({
            "success": True,
            "type": "popularity",
            "recommendations": recs
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@recommendation_bp.route('/hybrid', methods=['GET'])
@jwt_required(optional=True)
def hybrid():
    """Get hybrid recommendations (best of all strategies)"""
    try:
        raw = get_jwt_identity()
        user_id = int(raw) if raw else None
        limit = request.args.get('limit', 5, type=int)
        recs = RecommendationEngine.get_hybrid_recommendations(user_id, limit=limit)
        return jsonify({
            "success": True,
            "type": "hybrid",
            "recommendations": recs
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@recommendation_bp.route('/search', methods=['GET'])
def search():
    """Search and get recommendations based on query (ML-powered)"""
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({"error": "Query parameter 'q' required"}), 400
        
        limit = request.args.get('limit', 5, type=int)
        
        
        try:
            ml_engine = get_ml_engine()
            ml_results = ml_engine.search_books(query, max_results=limit)
            
            if ml_results:
                return jsonify({
                    "success": True,
                    "type": "search-based-ml",
                    "query": query,
                    "results": ml_results,
                    "recommendations": ml_results
                })
        except Exception as ml_err:
            print(f"ML Engine error: {ml_err}")
        
        
        recs = RecommendationEngine.search_similar_books(query, limit=limit)
        return jsonify({
            "success": True,
            "type": "search-based",
            "query": query,
            "recommendations": recs
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@recommendation_bp.route('/ml/title/<title>', methods=['GET'])
def ml_by_title(title):
    """Get ML-based recommendations by book title"""
    try:
        ml_engine = get_ml_engine()
        limit = request.args.get('limit', 5, type=int)
        min_rating = request.args.get('min_rating', 0.0, type=float)
        language = request.args.get('language', None)
        genre = request.args.get('genre', None)
        
        recs = ml_engine.get_recommendations(
            title,
            n=limit,
            min_rating=min_rating,
            language=language,
            genre_filter=genre,
            popularity_weight=0.3
        )
        
        return jsonify({
            "success": True,
            "type": "ml-hybrid",
            "title": title,
            "recommendations": recs
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@recommendation_bp.route('/ml/author/<author>', methods=['GET'])
def ml_by_author(author):
    """Get ML-based recommendations by author"""
    try:
        ml_engine = get_ml_engine()
        limit = request.args.get('limit', 5, type=int)
        recs = ml_engine.get_books_by_author(author, n=limit)
        
        return jsonify({
            "success": True,
            "type": "author-based",
            "author": author,
            "recommendations": recs
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

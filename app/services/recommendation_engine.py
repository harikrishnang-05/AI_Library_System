from app.extensions import db
from app.models.book import Book
from app.models.transaction import Transaction
from app.models.user import User
from sqlalchemy import func, and_
from collections import Counter
import math


class RecommendationEngine:
    """
    Multi-strategy recommendation engine for books
    """
    
    @staticmethod
    def get_content_based_recommendations(book_id, limit=5):
        """
        Recommend books similar to a given book based on content
        (genre, author, keywords)
        """
        try:
            book = Book.query.get(book_id)
            if not book:
                return []
            
            # Find books with similar genre
            similar_books = Book.query.filter(
                and_(
                    Book.id != book_id,
                    Book.genre == book.genre if book.genre else False,
                    Book.available_copies > 0
                )
            ).order_by(Book.id).limit(limit).all()
            
            # If not enough, add books by same author
            if len(similar_books) < limit:
                author_books = Book.query.filter(
                    and_(
                        Book.id != book_id,
                        Book.author == book.author,
                        Book.id.notin_([b.id for b in similar_books]),
                        Book.available_copies > 0
                    )
                ).order_by(Book.id).limit(limit - len(similar_books)).all()
                similar_books.extend(author_books)
            
            return [{
                "id": b.id,
                "title": b.title,
                "author": b.author,
                "image_url": b.image_url,
                "genre": b.genre,
                "available_copies": b.available_copies,
                "reason": f"Similar to {book.title}"
            } for b in similar_books]
        except Exception as e:
            print(f"Error in content-based recommendations: {e}")
            return []
    
    @staticmethod
    def get_collaborative_recommendations(user_id, limit=5):
        """
        Recommend books based on user's borrowing history
        """
        try:
            
            user_transactions = Transaction.query.filter_by(user_id=user_id).all()
            borrowed_book_ids = [t.book_id for t in user_transactions]
            
            if not borrowed_book_ids:
                return []
            
            
            borrowed_books = Book.query.filter(Book.id.in_(borrowed_book_ids)).all()
            genres = [b.genre for b in borrowed_books if b.genre]
            genre_counts = Counter(genres)
            
            
            similar_users_transactions = Transaction.query.filter(
                and_(
                    Transaction.book_id.in_(borrowed_book_ids),
                    Transaction.user_id != user_id
                )
            ).all()
            
            similar_user_ids = set(t.user_id for t in similar_users_transactions)
            
            
            if similar_user_ids:
                similar_user_books = Transaction.query.filter(
                    and_(
                        Transaction.user_id.in_(list(similar_user_ids)),
                        Transaction.book_id.notin_(borrowed_book_ids)
                    )
                ).all()
                
                book_ids_by_similar_users = [t.book_id for t in similar_user_books]
                book_counts = Counter(book_ids_by_similar_users)
                
                
                top_book_ids = [bid for bid, count in book_counts.most_common(limit)]
                
                recommended_books = Book.query.filter(
                    and_(
                        Book.id.in_(top_book_ids),
                        Book.available_copies > 0
                    )
                ).all()
                
                return [{
                    "id": b.id,
                    "title": b.title,
                    "author": b.author,
                    "image_url": b.image_url,
                    "genre": b.genre,
                    "available_copies": b.available_copies,
                    "reason": "Readers like you also borrowed this"
                } for b in recommended_books]
            
            return []
        except Exception as e:
            print(f"Error in collaborative recommendations: {e}")
            return []
    
    @staticmethod
    def get_genre_based_recommendations(genre, limit=5):
        """
        Get popular books from a specific genre
        """
        try:
            books = Book.query.filter(
                and_(
                    Book.genre == genre,
                    Book.available_copies > 0
                )
            ).order_by(Book.id).limit(limit).all()
            
            return [{
                "id": b.id,
                "title": b.title,
                "author": b.author,
                "image_url": b.image_url,
                "genre": b.genre,
                "available_copies": b.available_copies,
                "reason": f"Popular in {genre}"
            } for b in books]
        except Exception as e:
            print(f"Error in genre-based recommendations: {e}")
            return []
    
    @staticmethod
    def get_popularity_recommendations(limit=5):
        """
        Get most borrowed books (popularity-based)
        """
        try:
            most_borrowed = db.session.query(
                Transaction.book_id,
                func.count(Transaction.id).label('borrow_count')
            ).group_by(Transaction.book_id).order_by(
                func.count(Transaction.id).desc()
            ).limit(limit).all()
            
            book_ids = [result[0] for result in most_borrowed]
            books = Book.query.filter(Book.id.in_(book_ids)).all()
            
            return [{
                "id": b.id,
                "title": b.title,
                "author": b.author,
                "image_url": b.image_url,
                "genre": b.genre,
                "available_copies": b.available_copies,
                "reason": "Trending now"
            } for b in books]
        except Exception as e:
            print(f"Error in popularity recommendations: {e}")
            return []
    
    @staticmethod
    def get_hybrid_recommendations(user_id=None, limit=5):
        """
        Hybrid approach combining multiple recommendation strategies
        """
        recommendations = []
        
        # Get collaborative recommendations if user exists
        if user_id:
            collab_recs = RecommendationEngine.get_collaborative_recommendations(user_id, limit=limit // 2)
            recommendations.extend(collab_recs)
        
        # Fill remaining with popularity-based recommendations
        if len(recommendations) < limit:
            pop_recs = RecommendationEngine.get_popularity_recommendations(
                limit=limit - len(recommendations)
            )
            recommendations.extend(pop_recs)
        
        return recommendations[:limit]
    
    @staticmethod
    def search_similar_books(search_query, limit=5):
        """
        Search and recommend books matching query
        """
        try:
            query = f"%{search_query}%"
            
            books = Book.query.filter(
                and_(
                    Book.available_copies > 0,
                    (Book.title.ilike(query) | 
                     Book.author.ilike(query) |
                     Book.genre.ilike(query) |
                     Book.keywords.ilike(query) if Book.keywords else False)
                )
            ).limit(limit).all()
            
            return [{
                "id": b.id,
                "title": b.title,
                "author": b.author,
                "image_url": b.image_url,
                "genre": b.genre,
                "available_copies": b.available_copies,
                "reason": f"Matches '{search_query}'"
            } for b in books]
        except Exception as e:
            print(f"Error in search recommendations: {e}")
            return []

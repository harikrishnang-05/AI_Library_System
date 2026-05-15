from app.extensions import db
from datetime import datetime

class Favorite(db.Model):
    __tablename__ = "favorites"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Ensure user can't favorite same book twice
    __table_args__ = (db.UniqueConstraint('user_id', 'book_id'),)

    def to_dict(self):
        from app.models.book import Book
        book = Book.query.get(self.book_id)
        
        return {
            "id": self.id,
            "user_id": self.user_id,
            "book_id": self.book_id,
            "book_title": book.title if book else "Unknown",
            "book_author": book.author if book else "Unknown",
            "book_image": book.image_url if book else None,
            "added_at": self.added_at.isoformat()
        }

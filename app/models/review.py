from app.extensions import db
from datetime import datetime

class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    rating = db.Column(db.Integer, default=5)  # 1-5 stars
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        from app.models.user import User
        from app.models.book import Book
        user = User.query.get(self.user_id)
        book = Book.query.get(self.book_id)
        
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": user.name if user else "Anonymous",
            "book_id": self.book_id,
            "book_title": book.title if book else "Unknown",
            "rating": self.rating,
            "comment": self.comment,
            "created_at": self.created_at.isoformat()
        }

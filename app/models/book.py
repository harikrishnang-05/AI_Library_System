from app.extensions import db
from datetime import datetime

class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(200), nullable=False)

    genre = db.Column(db.String(100))
    keywords = db.Column(db.String(500))  # Comma-separated keywords
    description = db.Column(db.Text)

    difficulty_level = db.Column(db.String(50))

    total_copies = db.Column(db.Integer, default=5)
    available_copies = db.Column(db.Integer, default=5)

    image_url = db.Column(db.String(500))

    isbn = db.Column(db.String(50), unique=True)
    published_year = db.Column(db.Integer)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Helpful for debugging
    def __repr__(self):
        return f"<Book {self.title}>"
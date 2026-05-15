from app.routes.auth_routes import auth_bp
from app.routes.book_routes import book_bp
from app.routes.admin_routes import admin_bp
from app.routes.ai_routes import ai_bp
from app.routes.transaction_routes import transaction_bp
from app.routes.payment_routes import payment_bp
from app.routes.main_routes import main_bp
from app.routes.review_routes import review_bp
from app.routes.favorite_routes import favorite_bp

__all__ = [
    'auth_bp', 'book_bp', 'admin_bp', 'ai_bp', 
    'transaction_bp', 'payment_bp', 'main_bp',
    'review_bp', 'favorite_bp'
]

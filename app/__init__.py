import os
from flask import Flask
from config import app_config

from app.extensions import db, jwt

# Blueprints
from app.routes.auth_routes import auth_bp
from app.routes.book_routes import book_bp
from app.routes.transaction_routes import transaction_bp
from app.routes.admin_routes import admin_bp
from app.routes.ai_routes import ai_bp
from app.routes.main_routes import main_bp
from app.routes.payment_routes import payment_bp
from app.routes.review_routes import review_bp
from app.routes.favorite_routes import favorite_bp
from app.routes.recommendation_routes import recommendation_bp

# Admin
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from werkzeug.security import generate_password_hash

# Models
from app.models.user import User
from app.models.book import Book
from app.models.transaction import Transaction
from app.models.payment import Payment
from app.models.ai_query import AIQuery
from app.models.review import Review
from app.models.favorite import Favorite

# ML Engine
from app.ml_init import init_ml_engine


def create_app():
    base_dir = os.path.abspath(os.path.dirname(__file__))

    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, "..", "templates"),
        static_folder=os.path.join(base_dir, "..", "static")
    )

    # Load configuration
    app.config.from_object(app_config)

    # ✅ INIT EXTENSIONS
    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        db.create_all()
        ensure_configured_admin(app)
        # Initialize ML recommendation engine
        init_ml_engine(app)

    # ✅ REGISTER BLUEPRINTS
    app.register_blueprint(auth_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(transaction_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(favorite_bp)
    app.register_blueprint(recommendation_bp)

    # ✅ ADMIN PANEL - Enhanced with custom views
    admin = Admin(app, name="Library Admin", template_mode="bootstrap4")

    # Custom admin views can be added here
    admin.add_view(ModelView(User, db.session, name="Users"))
    admin.add_view(ModelView(Book, db.session, name="Books"))
    admin.add_view(ModelView(Transaction, db.session, name="Transactions"))
    admin.add_view(ModelView(Payment, db.session, name="Payments"))
    admin.add_view(ModelView(AIQuery, db.session, name="AI Queries"))
    admin.add_view(ModelView(Review, db.session, name="Reviews"))
    admin.add_view(ModelView(Favorite, db.session, name="Favorites"))

    # Add a simple index page
    @app.route("/health")
    def health():
        return {"status": "ok", "message": "AI Bookstore API is running"}

    return app


def ensure_configured_admin(app):
    email = app.config.get("ADMIN_EMAIL")
    password = app.config.get("ADMIN_PASSWORD")

    if not email or not password:
        return

    email = email.strip().lower()
    user = User.query.filter_by(email=email).first()

    if user:
        changed = False
        if user.role != "admin":
            user.role = "admin"
            changed = True
        if user.status != "active":
            user.status = "active"
            changed = True
        if changed:
            db.session.commit()
        return

    db.session.add(User(
        name="Admin",
        email=email,
        password=generate_password_hash(password),
        role="admin",
        status="active",
    ))
    db.session.commit()

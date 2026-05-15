import sys
sys.path.insert(0, '.')
from app import create_app
from app.extensions import db
from app.models.user import User
from werkzeug.security import generate_password_hash

app = create_app()
with app.app_context():
    admin = User(
        name="Admin",
        email="admin@bookstore.com",
        password=generate_password_hash("Admin@1234"),
        role="admin",
        status="active"
    )
    db.session.add(admin)
    db.session.commit()
    print("Admin created!")
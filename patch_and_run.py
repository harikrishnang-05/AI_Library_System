#!/usr/bin/env python3
"""
Run this ONCE from your AI_BOOK_STORE project folder:
    python patch_and_run.py

It creates a fresh admin account (if none exists) and prints your login details.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.extensions import db
from app.models.user import User
from werkzeug.security import generate_password_hash

ADMIN_EMAIL    = "admin@bookstore.com"
ADMIN_PASSWORD = "Admin@1234"

app = create_app()
with app.app_context():
    db.create_all()
    existing = User.query.filter_by(email=ADMIN_EMAIL).first()
    if existing:
        existing.role     = "admin"
        existing.status   = "active"
        existing.password = generate_password_hash(ADMIN_PASSWORD)
        db.session.commit()
        print(f"Updated existing user to admin.")
    else:
        admin = User(
            name     = "Admin",
            email    = ADMIN_EMAIL,
            password = generate_password_hash(ADMIN_PASSWORD),
            role     = "admin",
            status   = "active"
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin account created.")

    print(f"\n{'='*40}")
    print(f"  Admin Email   : {ADMIN_EMAIL}")
    print(f"  Admin Password: {ADMIN_PASSWORD}")
    print(f"  Admin URL     : http://localhost:5000/admin")
    print(f"{'='*40}\n")
    print("Now run:  python run.py")

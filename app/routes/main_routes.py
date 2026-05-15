from flask import Blueprint, render_template, redirect, url_for

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def home():
    return render_template("main.html")

@main_bp.route("/login")
def login_page():
    return render_template("login.html")

@main_bp.route("/register")
def register_page():
    return render_template("register.html")

@main_bp.route("/books")
def books_page():
    return render_template("books.html")

@main_bp.route("/payment")
def payment_page():
    return render_template("payment.html")

@main_bp.route("/my-books")
def my_books_page():
    return render_template("my_books.html")

@main_bp.route("/admin")
def admin():
    # Admin auth is enforced client-side (token+role check on page load)
    # and server-side on every /api/admin/* call via @jwt_required + require_admin()
    return render_template("admin.html")

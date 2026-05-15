"""
Run once from the project folder:
    python load_books.py
Imports up to 1000 books from books.csv / Books.csv into the database.
Handles the raw JSON author dicts and Python-list genre strings in the CSV.
"""
import os, re, ast
import pandas as pd
from app import create_app
from app.extensions import db
from app.models.book import Book

app = create_app()


def parse_author(raw):
    if not raw or (isinstance(raw, float)):
        return "Unknown Author"
    s = str(raw).strip()
    if s.startswith("{"):
        try:
            d = ast.literal_eval(s)
            return str(d.get("name", "Unknown"))[:200]
        except Exception:
            pass
        m = re.search(r"'name'\s*:\s*'([^']+)'", s)
        if m:
            return m.group(1)[:200]
    return s[:200]


def parse_genre(raw):
    if not raw or (isinstance(raw, float)):
        return None
    s = str(raw).strip()
    if s.startswith("["):
        try:
            lst = ast.literal_eval(s)
            if isinstance(lst, list) and lst:
                return str(lst[0])[:100]
        except Exception:
            pass
        m = re.search(r"'([^']+)'", s)
        if m:
            return m.group(1)[:100]
        return None
    return s[:100] if s else None


def clean_isbn(raw):
    if not raw or (isinstance(raw, float)):
        return None
    s = str(raw).strip().rstrip(".0")
    return None if s in ("", "nan") else s[:50]


def extract_year(raw):
    if not raw or (isinstance(raw, float)):
        return None
    m = re.search(r"\b(1[5-9]\d{2}|20\d{2})\b", str(raw))
    return int(m.group(1)) if m else None


# ── Find CSV ──────────────────────────────────────────────────────────────────
csv_file = next((f for f in ["books.csv", "Books.csv", "BOOKS.csv"] if os.path.exists(f)), None)
if not csv_file:
    print("ERROR: books.csv not found in current directory.")
    exit(1)

print(f"Reading: {csv_file}")
df = pd.read_csv(csv_file, low_memory=False)
df.columns = [c.lower().strip() for c in df.columns]   # normalise column names
df = df.dropna(subset=["title"]).drop_duplicates(subset=["title"])
print(f"Rows after dedup: {len(df)}")

# ── Import ─────────────────────────────────────────────────────────────────────
with app.app_context():
    db.create_all()

    existing = Book.query.count()
    if existing > 0:
        print(f"\nDatabase already has {existing} books.")
        print("Delete instance/bookstore.db and run again to re-import.")
        exit(0)

    added = errors = 0
    for _, row in df.head(1000).iterrows():
        try:
            isbn = clean_isbn(row.get("isbn", ""))
            # Skip duplicate ISBNs within this import run
            if isbn and Book.query.filter_by(isbn=isbn).first():
                isbn = None

            book = Book(
                title           = str(row.get("title", "Unknown"))[:200],
                author          = parse_author(row.get("author", "")),
                genre           = parse_genre(row.get("genres", row.get("genre", ""))),
                description     = str(row.get("description", ""))[:1000] if pd.notna(row.get("description", "")) else "",
                image_url       = str(row.get("imageurl", row.get("image_url", ""))).strip() or None,
                isbn            = isbn,
                published_year  = extract_year(row.get("publicationdate", row.get("published_year", ""))),
                total_copies    = 5,
                available_copies= 5,
            )
            db.session.add(book)
            added += 1
            if added % 100 == 0:
                db.session.commit()
                print(f"  {added} books imported…")
        except Exception as e:
            db.session.rollback()
            errors += 1
            if errors <= 3:
                print(f"  Row error: {e}")

    db.session.commit()
    print(f"\nDone! {added} books imported, {errors} errors.")

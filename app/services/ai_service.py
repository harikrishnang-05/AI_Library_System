import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

from app.models.book import Book

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


def format_books_for_ai(books):
    """Format books data for AI processing"""
    formatted = []
    for book in books:
        formatted.append({
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "genre": book.genre or "Unknown",
            "description": book.description or "No description",
            "available": book.available_copies
        })
    return formatted


def get_ai_recommendations(query, limit=5):
    """
    Get book recommendations using AI based on user query.
    Falls back to keyword matching if AI is not available.
    """
    try:
        books = Book.query.all()
        
        if not books:
            return {
                "recommendations": [],
                "message": "No books available",
                "method": "fallback"
            }

        
        if not GROQ_API_KEY or not HAS_REQUESTS:
            return fallback_recommendation(query, books, limit)

        
        books_data = format_books_for_ai(books)
        books_str = "\n".join([
            f"- {b['title']} by {b['author']} (Genre: {b['genre']}, Available: {b['available']})"
            for b in books_data
        ])

        
        prompt = f"""You are a helpful librarian assistant. A customer is looking for book recommendations.
        
Customer query: "{query}"

Available books:
{books_str}

Based on the customer's query, recommend the 5 most relevant books from the list.
Return ONLY a JSON array with book recommendations in this exact format:
[{{"id": book_id, "title": "Title", "author": "Author", "reason": "Why this book matches"}}, ...]

If no books match, return an empty array []."""

        try:
            response = requests.post(
                GROQ_API_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 500
                },
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                
                
                import json
                try:
                    recommendations = json.loads(ai_response)
                    
                    enhanced_recs = []
                    for rec in recommendations[:limit]:
                        book = next((b for b in books_data if b['id'] == rec.get('id')), None)
                        if book:
                            enhanced_recs.append({
                                "id": rec['id'],
                                "title": rec.get('title', book['title']),
                                "author": rec.get('author', book['author']),
                                "genre": book['genre'],
                                "description": book['description'],
                                "available": book['available'],
                                "reason": rec.get('reason', 'Matches your query')
                            })
                    
                    return {
                        "recommendations": enhanced_recs,
                        "message": f"Found {len(enhanced_recs)} relevant books",
                        "method": "ai"
                    }
                except json.JSONDecodeError:
                    
                    return fallback_recommendation(query, books, limit)
            else:
                
                return fallback_recommendation(query, books, limit)

        except Exception:
            
            return fallback_recommendation(query, books, limit)

    except Exception as e:
        print(f"AI Service Error: {str(e)}")
        return {
            "recommendations": [],
            "error": str(e),
            "method": "error"
        }


def fallback_recommendation(query, books, limit=5):
    """
    Fallback recommendation system using keyword matching.
    Returns books that match the query keywords.
    """
    query_lower = query.lower()
    query_words = set(query_lower.split())

    scored_books = []

    for book in books:
        score = 0
        
        
        if query_lower in book.title.lower():
            score += 10
        else:
            for word in query_words:
                if word in book.title.lower():
                    score += 3

        
        if query_lower in book.author.lower():
            score += 8
        else:
            for word in query_words:
                if word in book.author.lower():
                    score += 2

        
        if book.genre:
            if query_lower in book.genre.lower():
                score += 6
            else:
                for word in query_words:
                    if word in book.genre.lower():
                        score += 2

        
        if book.description and query_lower in book.description.lower():
            score += 4

        if score > 0:
            scored_books.append((book, score))

    
    scored_books.sort(key=lambda x: x[1], reverse=True)

    recommendations = []
    for book, score in scored_books[:limit]:
        recommendations.append({
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "genre": book.genre or "Unknown",
            "description": book.description or "No description",
            "available": book.available_copies,
            "reason": f"Matches '{query}'"
        })

    return {
        "recommendations": recommendations,
        "message": f"Found {len(recommendations)} matching books",
        "method": "keyword_search"
    }

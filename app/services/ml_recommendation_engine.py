import os
import json
import pickle
import numpy as np
import pandas as pd
import ast
import re
import warnings
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler

warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(BASE_DIR, '../..')


class MLRecommendationEngine:
    """
    Advanced content-based recommendation engine using TF-IDF and cosine similarity.
    Hybrid scoring blends content similarity with popularity metrics.
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MLRecommendationEngine, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize the ML recommendation engine with pre-trained artefacts."""
        if MLRecommendationEngine._initialized:
            return
        
        self.cosine_sim = None
        self.title_to_idx = None
        self.df = None
        self.tfidf_vectorizer = None
        self._artefacts_loaded = False
        
        MLRecommendationEngine._initialized = True
    
    def _ensure_loaded(self):
        """Lazy load artefacts on first use."""
        if self._artefacts_loaded:
            return
        self._load_artefacts()
        self._artefacts_loaded = True
    
    def _load_artefacts(self):
        """Load pre-trained ML artefacts or generate them from database."""
        try:
            
            cosine_path = os.path.join(PROJECT_DIR, 'cosine_sim_matrix.npy')
            title_idx_path = os.path.join(PROJECT_DIR, 'title_index.pkl')
            books_proc_path = os.path.join(PROJECT_DIR, 'books_processed.csv')
            tfidf_path = os.path.join(PROJECT_DIR, 'tfidf_vectorizer.pkl')
            
            if all(os.path.exists(p) for p in [cosine_path, title_idx_path, books_proc_path, tfidf_path]):
                print("Loading pre-trained ML artefacts...")
                self.cosine_sim = np.load(cosine_path)
                with open(title_idx_path, 'rb') as f:
                    self.title_to_idx = pickle.load(f)
                self.df = pd.read_csv(books_proc_path, index_col=0)
                self.df['genres_list'] = self.df['genres_list'].apply(json.loads)
                self.df['genre_str'] = self.df['genres_list'].apply(lambda x: ' '.join(x) if isinstance(x, list) else '')
                with open(tfidf_path, 'rb') as f:
                    self.tfidf_vectorizer = pickle.load(f)
                print(f" Loaded {len(self.df)} books from pre-trained artefacts")
                return
        except Exception as e:
            print(f"Could not load pre-trained artefacts: {e}")
            print("Generating from database...")
        
        
        self._generate_artefacts()
    
    def _generate_artefacts(self):
        """Generate ML artefacts from the existing book database."""
        from app.extensions import db
        from app.models.book import Book
        
        
        books = Book.query.all()
        if not books:
            print("  No books found in database. ML recommendations disabled.")
            return
        
        data = []
        for book in books:
            genres = book.genre.split(',') if book.genre else []
            genres = [g.strip() for g in genres]  # Clean up genre strings
            
            # Calculate popularity score based on available_copies and description length
            available_ratio = book.available_copies / max(book.total_copies, 1)
            description_score = min(len(book.description or '') / 500, 1.0)  # Normalize by 500 chars
            popularity_score = (available_ratio + description_score) / 2.0
            
            data.append({
                'id': book.id,
                'title': book.title,
                'author_name': book.author,
                'genres_list': genres,
                'genre_str': ' '.join(genres),
                'rating': 0.0,  # Database doesn't have ratings, use 0
                'ratings': book.total_copies,  # Use total_copies as proxy for ratings count
                'description': book.description or '',
                'language': 'English',
                'imageURL': book.image_url or '',
                'amazonLink': '',
                'popularity_score': popularity_score
            })
        
        self.df = pd.DataFrame(data)
        self.df = self.df.reset_index(drop=True)
        
        # Build TF-IDF matrix
        self.df['content_soup'] = (
            self.df['title'] + ' ' +
            self.df['description'].fillna('').astype(str).str[:800] + ' ' +
            self.df['genre_str'] * 4 + ' ' +
            self.df['author_name'].astype(str).str.replace(' ', '_') * 3
        )
        
        self.tfidf_vectorizer = TfidfVectorizer(
            stop_words='english',
            max_features=5000,
            ngram_range=(1, 2),
            min_df=1
        )
        
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.df['content_soup'])
        self.cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
        
        # Build title index
        self.title_to_idx = {title.lower(): idx for idx, title in enumerate(self.df['title'])}
        
        print(f"Generated ML artefacts for {len(self.df)} books")
        print(f"Cosine similarity matrix: {self.cosine_sim.shape}")
    
    def get_recommendations(self, book_title, n=5, min_rating=0.0, 
                           language=None, genre_filter=None, 
                           popularity_weight=0.2):
        """
        Get book recommendations using hybrid content + popularity scoring.
        
        Args:
            book_title: Title (or partial title) of seed book
            n: Number of recommendations
            min_rating: Minimum rating filter
            language: Language filter
            genre_filter: Genre filter
            popularity_weight: Balance between content similarity (0) and popularity (1)
        
        Returns:
            list: Recommendation dictionaries with metadata
        """
        self._ensure_loaded()
        
        if self.df is None or self.cosine_sim is None:
            return []
        
        # Find seed book with fuzzy matching
        query_lower = book_title.lower()
        matches = [(title, idx) for title, idx in self.title_to_idx.items() if query_lower in title]
        
        if not matches:
            return []
        
        matches.sort(key=lambda x: len(x[0]))
        seed_idx = matches[0][1]
        seed_book = self.df.iloc[seed_idx]
        
        # Compute similarity scores
        sim_scores = [(i, s) for i, s in enumerate(self.cosine_sim[seed_idx]) if i != seed_idx]
        sim_arr = np.array([s for _, s in sim_scores])
        pop_arr = np.array([self.df.iloc[i].get('popularity_score', 0) for i, _ in sim_scores])
        
        # Normalize similarity
        if sim_arr.max() > 0:
            sim_arr = sim_arr / sim_arr.max()
        
        # Hybrid score
        hybrid = (1 - popularity_weight) * sim_arr + popularity_weight * pop_arr
        ranked = sorted(zip([i for i, _ in sim_scores], hybrid, sim_arr, pop_arr),
                       key=lambda x: x[1], reverse=True)
        
        # Filter and build results
        results = []
        for idx, hybrid_score, sim_score, pop_score in ranked:
            row = self.df.iloc[idx]
            
            if float(row.get('rating', 0)) < min_rating:
                continue
            if language and str(row.get('language', '')).lower() != language.lower():
                continue
            if genre_filter and genre_filter.lower() not in str(row.get('genre_str', '')).lower():
                continue
            
            results.append({
                'id': int(row['id']) if 'id' in row else idx,
                'title': row['title'],
                'author': row['author_name'],
                'genres': row.get('genres_list', [])[:5],
                'rating': round(float(row.get('rating', 0)), 2),
                'ratings_count': int(row.get('ratings', 0)),
                'language': str(row.get('language', 'Unknown')),
                'similarity': round(float(sim_score), 3),
                'hybrid_score': round(float(hybrid_score), 3),
                'imageURL': str(row.get('imageURL', '')),
                'reason': f"Similar to '{seed_book['title']}' (Similarity: {round(float(sim_score), 2)})"
            })
            
            if len(results) >= n:
                break
        
        return results
    
    def search_books(self, query, max_results=10):
        """
        Search books by title with fuzzy matching.
        
        Args:
            query: Search query
            max_results: Maximum results to return
        
        Returns:
            list: Book search results
        """
        self._ensure_loaded()
        
        if self.df is None:
            return []
        
        query_lower = query.lower()
        matches = [(title, idx) for title, idx in self.title_to_idx.items() if query_lower in title]
        matches.sort(key=lambda x: len(x[0]))
        
        results = []
        for _, idx in matches[:max_results]:
            row = self.df.iloc[idx]
            results.append({
                'id': int(row['id']) if 'id' in row else idx,
                'title': row['title'],
                'author': row['author_name'],
                'rating': float(row.get('rating', 0)),
                'imageURL': str(row.get('imageURL', ''))
            })
        
        return results
    
    def get_top_books_by_genre(self, genre, n=10, min_ratings=0):
        """Get top books by genre."""
        self._ensure_loaded()
        
        if self.df is None:
            return []
        
        mask = self.df['genre_str'].str.contains(genre, case=False, na=False)
        if min_ratings:
            mask &= self.df['ratings'] >= min_ratings
        
        subset = self.df[mask].sort_values('popularity_score', ascending=False).head(n)
        
        return [
            {
                'id': int(row['id']) if 'id' in row else i,
                'title': row['title'],
                'author': row['author_name'],
                'genres': row.get('genres_list', [])[:5],
                'rating': float(row.get('rating', 0)),
                'ratings_count': int(row.get('ratings', 0)),
                'imageURL': str(row.get('imageURL', ''))
            }
            for i, (_, row) in enumerate(subset.iterrows())
        ]
    
    def get_books_by_author(self, author, n=10):
        """Get books by author."""
        self._ensure_loaded()
        
        if self.df is None:
            return []
        
        mask = self.df['author_name'].str.contains(author, case=False, na=False)
        subset = self.df[mask].sort_values('popularity_score', ascending=False).head(n)
        
        return [
            {
                'id': int(row['id']) if 'id' in row else i,
                'title': row['title'],
                'author': row['author_name'],
                'genres': row.get('genres_list', [])[:5],
                'rating': float(row.get('rating', 0)),
                'ratings_count': int(row.get('ratings', 0)),
                'imageURL': str(row.get('imageURL', ''))
            }
            for i, (_, row) in enumerate(subset.iterrows())
        ]


# Initialize singleton instance
def get_ml_engine():
    """Get or create ML recommendation engine instance."""
    return MLRecommendationEngine()

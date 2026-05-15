#!/usr/bin/env python
"""Debug ML engine initialization."""
import traceback

try:
    print("Importing app...")
    from app import create_app
    
    print("Creating app...")
    app = create_app()
    
    print("Testing ML engine in app context...")
    with app.app_context():
        from app.services.ml_recommendation_engine import get_ml_engine
        from app.models.book import Book
        
        print(f"Books in database: {Book.query.count()}")
        
        ml_engine = get_ml_engine()
        print(f"ML engine instance: {ml_engine}")
        print(f"Artefacts loaded: {ml_engine._artefacts_loaded if hasattr(ml_engine, '_artefacts_loaded') else 'Unknown'}")
        
        # Try to call a method to trigger lazy loading
        print("\nTesting get_recommendations...")
        results = ml_engine.get_recommendations("Normal People", n=3)
        print(f"Results: {len(results)} books")
        if results:
            print(f"Sample: {results[0]}")
        else:
            print("No results returned")
            
        print(f"\nAfter call - Artefacts loaded: {ml_engine._artefacts_loaded}")
        print(f"DataFrame: {ml_engine.df is not None}")
        print(f"Cosine similarity: {ml_engine.cosine_sim is not None}")
        print(f"Title index: {ml_engine.title_to_idx is not None}")
        print(f"TF-IDF vectorizer: {ml_engine.tfidf_vectorizer is not None}")

except Exception as e:
    print(f"Error: {e}")
    traceback.print_exc()

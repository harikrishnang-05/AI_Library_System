"""
Initialize ML recommendation engine when the Flask app starts.
This ensures the ML artefacts are generated or loaded.
"""

def init_ml_engine(app):
    """Initialize the ML recommendation engine with Flask context."""
    with app.app_context():
        try:
            from app.services.ml_recommendation_engine import get_ml_engine
            print("Initializing ML Recommendation Engine...")
            ml_engine = get_ml_engine()
            print("ML Recommendation Engine initialized successfully")
            return ml_engine
        except Exception as e:
            print(f" Warning: Could not initialize ML engine: {e}")
            print("   App will use fallback recommendation engine")
            return None

#!/usr/bin/env python
"""Test script to verify app creation works."""
import sys
import traceback

try:
    print("Testing app creation...")
    from app import create_app
    
    print("Creating app...")
    app = create_app()
    
    print(" App created successfully!")
    print(f"Registered blueprints: {list(app.blueprints.keys())}")
    
    # Check if ML engine is accessible in first request context
    print("\nTesting ML engine lazily...")
    from app.services.ml_recommendation_engine import get_ml_engine
    
    # This should work now because we're in the app context
    with app.app_context():
        from flask import Flask
        ml_engine = get_ml_engine()
        print(" ML Engine accessed successfully!")
        print(f"ML Engine ready: {ml_engine is not None}")
        print(f"Artefacts loaded: {ml_engine._artefacts_loaded if hasattr(ml_engine, '_artefacts_loaded') else 'Unknown'}")
    
except Exception as e:
    print(f" Error: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n All tests passed!")

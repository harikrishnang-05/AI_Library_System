import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  Warning: python-dotenv not installed. Using default configuration.")

from app import create_app

app = create_app()

if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    
    print(f" Starting AI Bookstore Server...")
    print(f" Server running at http://{host}:{port}")
    print(f" Debug mode: {debug}")
    print(f" Visit http://localhost:{port} to access the bookstore")
    print(f" Admin panel at http://localhost:{port}/admin")
    
    app.run(host=host, port=port, debug=debug)


"""
Run LOGA CMS with Waitress (Windows-friendly WSGI server).
"""

from waitress import serve
from app import create_app

# ✅ Create the Flask app using your factory
app = create_app()

if __name__ == "__main__":
    print("Starting LOGA CMS with Waitress on http://0.0.0.0:8000")
    serve(app, host="0.0.0.0", port=8000)

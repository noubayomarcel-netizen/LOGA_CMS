"""
LOGA CMS - WSGI Entry Point
Used for running the application with production servers (Gunicorn, uWSGI, etc.)
"""

from app import app

# Expose the Flask app as a WSGI callable
application = app

if __name__ == "__main__":
    # For local testing only
    application.run(debug=True, host="0.0.0.0", port=5000)

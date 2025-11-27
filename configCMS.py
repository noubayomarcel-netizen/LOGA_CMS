"""
LOGA CMS - Configuration
Centralized configuration class for Flask application.
Supports environment overrides and safe defaults for development.
"""

import os

class ConfigCMS:
    # Debug mode
    DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")

    # Security
    SECRET_KEY = os.getenv("SECRET_KEY", "loga_cms_default_secret")

    # Database
    # ✅ Default: SQLite file inside 'instance' folder (auto-created if missing)
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
    os.makedirs(INSTANCE_DIR, exist_ok=True)  # ensure folder exists

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(INSTANCE_DIR, 'loga.sqlite')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File paths
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", os.path.join("static", "images", "athletes"))
    EXPORT_FOLDER = os.getenv("EXPORT_FOLDER", "exports")
    MATCH_FILE = os.getenv("MATCH_FILE", os.path.join("data", "matches.json"))

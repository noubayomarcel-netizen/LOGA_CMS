"""
LOGA CMS - Seed Countries Script (scripts/see_countries.py)
Seeds the database with ISO 3166-1 alpha-2 country codes and names.
Used for athlete internationalization and flag display.
"""

from extensions import db
from modelsCMS.models import Country
from app import app  # Import the Flask app factory

# ✅ ISO 3166-1 alpha-2 country codes (sample set, extend as needed)
COUNTRIES = [
    {"code": "CM", "name": "Cameroon"},
    {"code": "US", "name": "United States"},
    {"code": "FR", "name": "France"},
    {"code": "GB", "name": "United Kingdom"},
    {"code": "NG", "name": "Nigeria"},
    {"code": "BR", "name": "Brazil"},
    {"code": "JP", "name": "Japan"},
    {"code": "DE", "name": "Germany"},
    {"code": "IT", "name": "Italy"},
    {"code": "ES", "name": "Spain"},
    {"code": "CA", "name": "Canada"},
    {"code": "IN", "name": "India"},
    {"code": "CN", "name": "China"},
    {"code": "RU", "name": "Russia"},
    {"code": "ZA", "name": "South Africa"},
    {"code": "EG", "name": "Egypt"},
    {"code": "MX", "name": "Mexico"},
    {"code": "AR", "name": "Argentina"},
    {"code": "AU", "name": "Australia"},
    {"code": "KR", "name": "South Korea"},
]


def seed_countries():
    """
    Seed the database with country codes and names.
    """
    with app.app_context():
        # Clear existing countries
        db.session.query(Country).delete()
        db.session.commit()

        # Insert new countries
        countries = [Country(code=c["code"], name=c["name"]) for c in COUNTRIES]
        db.session.bulk_save_objects(countries)
        db.session.commit()

        print(f"[Seed] Inserted {len(countries)} countries into the database.")


if __name__ == "__main__":
    seed_countries()

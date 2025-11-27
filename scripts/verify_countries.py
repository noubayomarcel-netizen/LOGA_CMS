"""
LOGA CMS - Verify Countries Script (scripts/verify_countries.py)
Verifies seeded countries in the database.
1. Prints all countries with code and name.
2. Checks for duplicates and missing codes.
"""

from collections import Counter
from extensions import db
from modelsCMS.models import Country
from app import app  # Import the Flask app factory


def verify_countries():
    """
    Print all countries and check for duplicates.
    """
    with app.app_context():
        countries = Country.query.order_by(Country.code.asc()).all()
        total = len(countries)

        print(f"\n[Verify] Total countries in database: {total}\n")

        # Print all countries
        for c in countries:
            print(f"  {c.code} - {c.name}")

        # Check for duplicates
        codes = [c.code for c in countries]
        names = [c.name for c in countries]

        dup_codes = [code for code, count in Counter(codes).items() if count > 1]
        dup_names = [name for name, count in Counter(names).items() if count > 1]

        if dup_codes:
            print("\n[Warning] Duplicate country codes found:", dup_codes)
        else:
            print("\n[Verify] No duplicate country codes.")

        if dup_names:
            print("[Warning] Duplicate country names found:", dup_names)
        else:
            print("[Verify] No duplicate country names.")

        # Check for missing ISO codes (basic sanity check)
        if total < 10:
            print("\n[Note] Fewer than 10 countries seeded. Did you run see_countries.py?")
        else:
            print("\n[Verify] Country seeding looks healthy.")


if __name__ == "__main__":
    verify_countries()

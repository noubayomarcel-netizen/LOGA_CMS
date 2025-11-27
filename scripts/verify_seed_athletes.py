"""
LOGA CMS - Verify Seed Athletes Script (scripts/verify_seed_athletes.py)
Summarizes seeded athletes by sport, level, and country.
Useful for confirming distribution after running test_seed_athletes.py.
"""

from collections import Counter
from extensions import db
from modelsCMS.models import Athlete
from app import app  # Import the Flask app factory


def verify_athletes():
    """
    Print summary statistics of seeded athletes.
    """
    with app.app_context():
        athletes = Athlete.query.all()
        total = len(athletes)

        print(f"\n[Verify] Total athletes in database: {total}\n")

        # Count by sport
        sports = Counter([a.sport for a in athletes if a.sport])
        print("By Sport:")
        for sport, count in sports.items():
            print(f"  {sport}: {count}")

        # Count by level/belt_or_award
        levels = Counter([a.belt_or_award for a in athletes if a.belt_or_award])
        print("\nBy Level:")
        for level, count in levels.items():
            print(f"  {level}: {count}")

        # Count by country_code
        countries = Counter([getattr(a, "country_code", None) for a in athletes if getattr(a, "country_code", None)])
        print("\nBy Country:")
        for country, count in countries.items():
            print(f"  {country}: {count}")

        # Waiver signed distribution
        waivers = Counter([a.waiver_signed for a in athletes])
        print("\nBy Waiver Signed:")
        print(f"  Signed: {waivers.get(True, 0)}")
        print(f"  Not Signed: {waivers.get(False, 0)}")

        print("\n[Verify] Athlete seeding verification complete.\n")


if __name__ == "__main__":
    verify_athletes()

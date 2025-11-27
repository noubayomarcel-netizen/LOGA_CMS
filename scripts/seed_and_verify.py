"""
LOGA CMS - Seed and Verify Athletes Script (scripts/seed_and_verify.py)
Runs both seeding and verification in one go:
1. Seeds the database with sample athletes.
2. Prints summary statistics by sport, level, country, and waiver status.
"""

import random
from datetime import date
from collections import Counter
from extensions import db
from modelsCMS.models import Athlete
from app import app  # Import the Flask app factory

# Sample data pools
NAMES = [
    "Alice", "Bob", "Charlie", "Diana", "Ethan", "Fiona",
    "George", "Hannah", "Ivan", "Julia", "Kevin", "Laura",
    "Michael", "Nina", "Oscar", "Paula", "Quentin", "Rachel",
    "Sam", "Tina", "Umar", "Vera", "William", "Xenia", "Yusuf", "Zara"
]

SPORTS = ["BJJ", "Wrestling"]
LEVELS_BJJ = ["white", "blue", "purple", "brown", "black"]
LEVELS_WRESTLING = ["bronze", "silver", "gold"]
COUNTRY_CODES = ["CM", "US", "FR", "GB", "NG", "BR", "JP", "DE", "IT", "ES"]


def seed_athletes(count=60):
    """
    Seed the database with sample athletes.
    """
    # Clear existing athletes
    db.session.query(Athlete).delete()
    db.session.commit()

    athletes = []
    for i in range(count):
        name = random.choice(NAMES) + f"_{i+1}"
        sport = random.choice(SPORTS)
        if sport == "BJJ":
            level = random.choice(LEVELS_BJJ)
        else:
            level = random.choice(LEVELS_WRESTLING)

        athlete = Athlete(
            name=name,
            dob=date(2000 + random.randint(0, 10), random.randint(1, 12), random.randint(1, 28)),
            weight=random.uniform(50, 120),
            sport=sport,
            belt_or_award=level,
            waiver_signed=random.choice([True, False]),
            photo_filename=None,
            club=random.choice(["Club A", "Club B", "Club C", "Club D"]),
            notes="Seeded athlete for testing",
            country_code=random.choice(COUNTRY_CODES)
        )
        athletes.append(athlete)

    db.session.bulk_save_objects(athletes)
    db.session.commit()
    print(f"[Seed] Inserted {count} sample athletes into the database.")


def verify_athletes():
    """
    Print summary statistics of seeded athletes.
    """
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
    with app.app_context():
        seed_athletes()
        verify_athletes()

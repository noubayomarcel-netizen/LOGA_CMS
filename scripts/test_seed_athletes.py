"""
LOGA CMS - Test Seed Athletes Script (scripts/test_seed_athletes.py)
Seeds the database with sample athletes for testing purposes.
Covers multiple sports, weight classes, genders, and countries.
"""

import random
from datetime import date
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
    with app.app_context():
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


if __name__ == "__main__":
    seed_athletes()

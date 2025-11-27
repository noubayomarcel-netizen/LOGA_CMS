"""
LOGA CMS - Seed Everything Script (scripts/seed_everything.py)
Seeds athletes, groups, and matches, then verifies distributions.
1. Seeds athletes with randomized attributes.
2. Seeds groups with randomized sport and competition type.
3. Seeds matches linking athletes into groups.
4. Prints verification summaries for athletes, groups, and matches.
"""

import random
from datetime import date
from collections import Counter
from extensions import db
from modelsCMS.models import Athlete, Match, Group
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
COMP_TYPES = ["round_robin", "knockout", "hybrid"]


def seed_athletes(count=60):
    """Seed the database with sample athletes."""
    db.session.query(Athlete).delete()
    db.session.commit()

    athletes = []
    for i in range(count):
        name = random.choice(NAMES) + f"_{i+1}"
        sport = random.choice(SPORTS)
        level = random.choice(LEVELS_BJJ if sport == "BJJ" else LEVELS_WRESTLING)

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
    print(f"[Seed] Inserted {count} sample athletes.")


def seed_groups(count=10):
    """Seed the database with sample groups."""
    db.session.query(Group).delete()
    db.session.commit()

    groups = []
    for i in range(count):
        sport = random.choice(SPORTS)
        comp_type = random.choice(COMP_TYPES)

        group = Group(
            label=f"Group_{i+1}",
            sport=sport,
            comp_type=comp_type
        )
        groups.append(group)

    db.session.bulk_save_objects(groups)
    db.session.commit()
    print(f"[Seed] Inserted {count} sample groups.")


def seed_matches(count=30):
    """Seed the database with sample matches linked to athletes and groups."""
    db.session.query(Match).delete()
    db.session.commit()

    athletes = Athlete.query.all()
    groups = Group.query.all()

    if not athletes or not groups:
        print("[Seed] No athletes or groups found. Please seed athletes and groups first.")
        return

    matches = []
    for i in range(count):
        group = random.choice(groups)
        red, blue = random.sample(athletes, 2)

        match = Match(
            group_id=group.id,
            order_index=i + 1,
            athlete_red_id=red.id,
            athlete_blue_id=blue.id,
            status="pending",
            round_name=random.choice(["Round 1", "Quarterfinal", "Semifinal", "Final"]),
            red_score=0,
            blue_score=0,
            winner_id=None
        )
        matches.append(match)

    db.session.bulk_save_objects(matches)
    db.session.commit()
    print(f"[Seed] Inserted {count} sample matches.")


def verify_athletes():
    """Print summary statistics of seeded athletes."""
    athletes = Athlete.query.all()
    total = len(athletes)
    print(f"\n[Verify] Total athletes: {total}\n")

    sports = Counter([a.sport for a in athletes if a.sport])
    print("By Sport:")
    for sport, count in sports.items():
        print(f"  {sport}: {count}")

    levels = Counter([a.belt_or_award for a in athletes if a.belt_or_award])
    print("\nBy Level:")
    for level, count in levels.items():
        print(f"  {level}: {count}")

    countries = Counter([getattr(a, "country_code", None) for a in athletes if getattr(a, "country_code", None)])
    print("\nBy Country:")
    for country, count in countries.items():
        print(f"  {country}: {count}")

    waivers = Counter([a.waiver_signed for a in athletes])
    print("\nBy Waiver Signed:")
    print(f"  Signed: {waivers.get(True, 0)}")
    print(f"  Not Signed: {waivers.get(False, 0)}")


def verify_groups():
    """Print summary statistics of seeded groups."""
    groups = Group.query.all()
    total = len(groups)
    print(f"\n[Verify] Total groups: {total}\n")

    sports = Counter([g.sport for g in groups if g.sport])
    print("By Sport:")
    for sport, count in sports.items():
        print(f"  {sport}: {count}")

    comp_types = Counter([g.comp_type for g in groups if g.comp_type])
    print("\nBy Competition Type:")
    for comp_type, count in comp_types.items():
        print(f"  {comp_type}: {count}")


def verify_matches():
    """Print summary statistics of seeded matches."""
    matches = Match.query.all()
    total = len(matches)
    print(f"\n[Verify] Total matches: {total}\n")

    groups = Counter([m.group_id for m in matches if m.group_id])
    print("By Group:")
    for group_id, count in groups.items():
        print(f"  Group {group_id}: {count}")

    rounds = Counter([m.round_name for m in matches if m.round_name])
    print("\nBy Round:")
    for round_name, count in rounds.items():
        print(f"  {round_name}: {count}")

    statuses = Counter([m.status for m in matches if m.status])
    print("\nBy Status:")
    for status, count in statuses.items():
        print(f"  {status}: {count}")


if __name__ == "__main__":
    with app.app_context():
        seed_athletes()
        seed_groups()
        seed_matches()
        verify_athletes()
        verify_groups()
        verify_matches()
        print("\n[Verify] Seeding and verification complete.\n")

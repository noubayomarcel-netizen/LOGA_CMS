"""
LOGA CMS - Seed and Verify Matches Script (scripts/seed_and_verify_matches.py)
Runs both seeding and verification in one go:
1. Seeds the database with sample matches linked to athletes.
2. Prints summary statistics by group, round, and status.
"""

import random
from collections import Counter
from extensions import db
from modelsCMS.models import Athlete, Match, Group
from app import app  # Import the Flask app factory


def seed_matches(count=30):
    """
    Seed the database with sample matches.
    Links athletes randomly into red/blue pairs across groups.
    """
    # Clear existing matches
    db.session.query(Match).delete()
    db.session.commit()

    athletes = Athlete.query.all()
    groups = Group.query.all()

    if not athletes or not groups:
        print("[Seed] No athletes or groups found. Please seed athletes and groups first.")
        return

    matches = []
    for i in range(count):
        # Randomly assign group
        group = random.choice(groups)

        # Randomly pick two distinct athletes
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
    print(f"[Seed] Inserted {count} sample matches into the database.")


def verify_matches():
    """
    Print summary statistics of seeded matches.
    """
    matches = Match.query.all()
    total = len(matches)

    print(f"\n[Verify] Total matches in database: {total}\n")

    # Count by group
    groups = Counter([m.group_id for m in matches if m.group_id])
    print("By Group:")
    for group_id, count in groups.items():
        print(f"  Group {group_id}: {count}")

    # Count by round
    rounds = Counter([m.round_name for m in matches if m.round_name])
    print("\nBy Round:")
    for round_name, count in rounds.items():
        print(f"  {round_name}: {count}")

    # Count by status
    statuses = Counter([m.status for m in matches if m.status])
    print("\nBy Status:")
    for status, count in statuses.items():
        print(f"  {status}: {count}")

    print("\n[Verify] Match seeding verification complete.\n")


if __name__ == "__main__":
    with app.app_context():
        seed_matches()
        verify_matches()

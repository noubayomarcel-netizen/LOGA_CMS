"""
LOGA CMS - Seed and Verify Groups Script (scripts/seed_and_verify_groups.py)
Seeds groups with randomized attributes, then verifies distribution.
1. Seeds groups with sport and competition type.
2. Prints verification summaries by sport and competition type.
"""

import random
from collections import Counter
from extensions import db
from modelsCMS.models import Group
from app import app  # Import the Flask app factory

SPORTS = ["BJJ", "Wrestling"]
COMP_TYPES = ["round_robin", "knockout", "hybrid"]


def seed_groups(count=10):
    """
    Seed the database with sample groups.
    """
    # Clear existing groups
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


def verify_groups():
    """
    Print summary statistics of seeded groups.
    """
    groups = Group.query.all()
    total = len(groups)
    print(f"\n[Verify] Total groups: {total}\n")

    # Count by sport
    sports = Counter([g.sport for g in groups if g.sport])
    print("By Sport:")
    for sport, count in sports.items():
        print(f"  {sport}: {count}")

    # Count by competition type
    comp_types = Counter([g.comp_type for g in groups if g.comp_type])
    print("\nBy Competition Type:")
    for comp_type, count in comp_types.items():
        print(f"  {comp_type}: {count}")

    print("\n[Verify] Group seeding verification complete.\n")


if __name__ == "__main__":
    with app.app_context():
        seed_groups()
        verify_groups()

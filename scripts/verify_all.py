"""
LOGA CMS - Verify All Script (scripts/verify_all.py)
Verifies seeded athletes, groups, matches, and countries in one consolidated report.
"""

from collections import Counter
from extensions import db
from modelsCMS.models import Athlete, Match, Group, Country
from app import app  # Import the Flask app factory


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


def verify_countries():
    """Print summary statistics of seeded countries."""
    countries = Country.query.order_by(Country.code.asc()).all()
    total = len(countries)
    print(f"\n[Verify] Total countries: {total}\n")

    for c in countries:
        print(f"  {c.code} - {c.name}")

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


if __name__ == "__main__":
    with app.app_context():
        verify_athletes()
        verify_groups()
        verify_matches()
        verify_countries()
        print("\n[Verify] Consolidated verification complete.\n")

"""
LOGA CMS - Manage Script
Provides command-line utilities for database migrations and app management.
"""

import os
from flask.cli import FlaskGroup
from app import create_app, db

# ✅ Create the Flask app using your factory
app = create_app()
cli = FlaskGroup(app)


@cli.command("create_db")
def create_db():
    """Create all database tables."""
    db.create_all()
    print("✅ Database tables created.")


@cli.command("drop_db")
def drop_db():
    """Drop all database tables."""
    db.drop_all()
    print("⚠️ Database tables dropped.")


@cli.command("seed_db")
def seed_db():
    """Seed the database with demo athletes, groups, and matches."""
    from modelsCMS.athlete import Athlete
    from modelsCMS.group import Group
    from modelsCMS.match import Match

    # ✅ Demo athletes
    athletes = [
        Athlete(name="Alice Wrestler", sport="wrestling", weight=65,
                club="Falcon Club", country_code="GB"),
        Athlete(name="Bob Grappler", sport="bjj", weight=70,
                club="Panther Gym", country_code="US"),
        Athlete(name="Charlie Fighter", sport="wrestling", weight=80,
                club="Lion Dojo", country_code="CM"),
        Athlete(name="Diana Roll", sport="bjj", weight=60,
                club="Tiger Academy", country_code="FR"),
    ]
    db.session.add_all(athletes)

    # ✅ Demo groups
    group_a = Group(label="Group A", comp_type="wrestling")
    group_b = Group(label="Group B", comp_type="bjj")
    db.session.add_all([group_a, group_b])
    db.session.flush()  # ensure IDs are available

    # ✅ Demo matches
    match1 = Match(group_id=group_a.id,
                   red_id=athletes[0].id,
                   blue_id=athletes[2].id,
                   status="pending")
    match2 = Match(group_id=group_b.id,
                   red_id=athletes[1].id,
                   blue_id=athletes[3].id,
                   status="complete")
    db.session.add_all([match1, match2])

    db.session.commit()
    print("🌱 Database seeded with demo athletes, groups, and matches.")


@cli.command("reset_db")
def reset_db():
    """Drop, recreate, and seed the database in one step."""
    db.drop_all()
    print("⚠️ Database tables dropped.")
    db.create_all()
    print("✅ Database tables recreated.")
    seed_db()


@cli.command("list_db")
def list_db():
    """List current rows in athletes, groups, and matches tables."""
    from modelsCMS.athlete import Athlete
    from modelsCMS.group import Group
    from modelsCMS.match import Match

    print("\n=== Athletes ===")
    for athlete in Athlete.query.all():
        print(f"{athlete.id}: {athlete.name} | {athlete.sport} | {athlete.weight}kg | {athlete.club} | {athlete.country_code}")

    print("\n=== Groups ===")
    for group in Group.query.all():
        print(f"{group.id}: {group.label} | {group.comp_type}")

    print("\n=== Matches ===")
    for match in Match.query.all():
        print(f"{match.id}: Group {match.group_id} | Red={match.red_id} vs Blue={match.blue_id} | Status={match.status}")

    print("\n📋 Database listing complete.")


@cli.command("clear_matches")
def clear_matches():
    """Delete all matches while keeping athletes and groups intact."""
    from modelsCMS.match import Match
    deleted = Match.query.delete()
    db.session.commit()
    print(f"🧹 Cleared {deleted} matches from the database (athletes and groups preserved).")


@cli.command("export_db")
def export_db():
    """Export athletes, groups, and matches to an Excel file."""
    import xlsxwriter
    from modelsCMS.athlete import Athlete
    from modelsCMS.group import Group
    from modelsCMS.match import Match

    export_path = os.path.join("exports", "loga_export.xlsx")
    os.makedirs("exports", exist_ok=True)

    workbook = xlsxwriter.Workbook(export_path)

    # Athletes sheet
    ws_athletes = workbook.add_worksheet("Athletes")
    ws_athletes.write_row(0, 0, ["ID", "Name", "Sport", "Weight", "Club", "Country"])
    for row, athlete in enumerate(Athlete.query.all(), start=1):
        ws_athletes.write_row(row, 0, [athlete.id, athlete.name, athlete.sport,
                                       athlete.weight, athlete.club, athlete.country_code])

    # Groups sheet
    ws_groups = workbook.add_worksheet("Groups")
    ws_groups.write_row(0, 0, ["ID", "Label", "Competition Type"])
    for row, group in enumerate(Group.query.all(), start=1):
        ws_groups.write_row(row, 0, [group.id, group.label, group.comp_type])

    # Matches sheet
    ws_matches = workbook.add_worksheet("Matches")
    ws_matches.write_row(0, 0, ["ID", "Group ID", "Red ID", "Blue ID", "Status"])
    for row, match in enumerate(Match.query.all(), start=1):
        ws_matches.write_row(row, 0, [match.id, match.group_id,
                                      match.red_id, match.blue_id, match.status])

    workbook.close
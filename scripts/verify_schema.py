"""
LOGA CMS - Verify Schema Script (scripts/verify_schema.py)
Checks that all expected tables and columns exist in the database.
Useful after running migrations to confirm schema integrity.
"""

from extensions import db
from sqlalchemy import inspect
from app import app  # Import your Flask app factory

EXPECTED_TABLES = {
    "athletes": [
        "id", "name", "dob", "weight_kg", "sport", "level",
        "waiver_signed", "photo_path", "club", "notes",
        "created_at", "updated_at"
    ],
    "groups": ["id", "sport", "label", "comp_type"],
    "group_members": ["id", "group_id", "athlete_id", "position"],
    "matches": [
        "id", "group_id", "round_name", "athlete_red_id", "athlete_blue_id",
        "status", "winner_id", "order_index", "match_number", "phase_level",
        "red_score", "blue_score"
    ],
    "score_events": [
        "id", "match_id", "athlete_id", "points", "foul", "phase", "timestamp"
    ],
    "match_events": [
        "id", "match_id", "event", "timestamp", "extra"
    ],
    "results": [
        "id", "group_id", "athlete_id", "rank", "medal",
        "wins", "losses", "matches", "points"
    ]
}


def verify_schema():
    """Verify that all expected tables and columns exist."""
    with app.app_context():
        inspector = inspect(db.engine)

        print("\n[Schema Verification] Starting check...\n")

        for table, expected_columns in EXPECTED_TABLES.items():
            if not inspector.has_table(table):
                print(f"[ERROR] Missing table: {table}")
                continue

            actual_columns = [col["name"] for col in inspector.get_columns(table)]
            missing = [col for col in expected_columns if col not in actual_columns]
            extra = [col for col in actual_columns if col not in expected_columns]

            print(f"Table: {table}")
            print(f"  Columns: {', '.join(actual_columns)}")

            if missing:
                print(f"  [WARNING] Missing columns: {', '.join(missing)}")
            if extra:
                print(f"  [Note] Extra columns present: {', '.join(extra)}")

            if not missing:
                print("  [OK] All expected columns present.\n")
            else:
                print("  [CHECK] Schema mismatch detected.\n")

        print("[Schema Verification] Complete.\n")


if __name__ == "__main__":
    verify_schema()

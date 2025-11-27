"""
LOGA CMS - Database Migration Script (scripts/migrate_db.py)
Provides migration commands using Flask-Migrate (Alembic).
Run this script to initialize, upgrade, or downgrade the database schema.
"""

from flask import Flask
from flask_migrate import Migrate, upgrade, downgrade, init, migrate, revision
from extensions import db
from modelsCMS import models  # import your models so Alembic sees them

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///loga_cms.db"  # or Postgres URI
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
migrate_obj = Migrate(app, db)


def run_upgrade():
    """Apply latest migrations to upgrade schema."""
    with app.app_context():
        upgrade()
        print("[Migrate] Database upgraded to latest revision.")


def run_downgrade():
    """Downgrade schema by one revision."""
    with app.app_context():
        downgrade()
        print("[Migrate] Database downgraded by one revision.")


def run_init():
    """Initialize Alembic migration environment."""
    with app.app_context():
        init()
        print("[Migrate] Alembic environment initialized.")


def run_migrate(message="Auto migration"):
    """Generate migration script based on model changes."""
    with app.app_context():
        migrate(message=message)
        print(f"[Migrate] Migration script generated: {message}")


def run_revision(message="Manual revision"):
    """Create a new revision file without auto-detection."""
    with app.app_context():
        revision(message=message)
        print(f"[Migrate] Manual revision created: {message}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="LOGA CMS Migration Helper")
    parser.add_argument("command", choices=["init", "migrate", "upgrade", "downgrade", "revision"])
    parser.add_argument("--message", help="Message for migration/revision", default="Schema update")

    args = parser.parse_args()

    if args.command == "init":
        run_init()
    elif args.command == "migrate":
        run_migrate(message=args.message)
    elif args.command == "upgrade":
        run_upgrade()
    elif args.command == "downgrade":
        run_downgrade()
    elif args.command == "revision":
        run_revision(message=args.message)

"""
LOGA CMS - Integrity Service (services/integrity.py)
Provides dynamic checks for schema, schedule, and results health.
"""

from sqlalchemy import inspect
from extensions import db
from modelsCMS.models import Match, Result, Group


def check_integrity():
    """
    Run integrity checks across schema, schedule, and results.
    Returns a dict with status values: 'ok', 'warning', or 'error'.
    """
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()

    # Schema check: ensure core tables exist
    required_tables = {"athlete", "group", "match", "result", "score_event"}
    missing_tables = required_tables - set(tables)
    schema_status = "ok" if not missing_tables else "error"

    # Schedule check: ensure matches have phase levels assigned
    matches = Match.query.all()
    if not matches:
        schedule_status = "warning"  # no matches yet
    elif all(m.phase_level for m in matches):
        schedule_status = "ok"
    else:
        schedule_status = "warning"

    # Results check: ensure results exist for groups with matches
    groups = Group.query.all()
    results = Result.query.all()
    if not groups:
        results_status = "warning"
    elif results and all(r.medal or r.rank for r in results):
        results_status = "ok"
    else:
        results_status = "warning"

    return {
        "schema": schema_status,
        "schedule": schedule_status,
        "results": results_status,
    }

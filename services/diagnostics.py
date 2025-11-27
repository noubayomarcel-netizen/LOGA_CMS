"""
LOGA CMS - Diagnostics Service (services/diagnostics.py)
Computes integrity checks for schema, schedule, and results.
"""

from modelsCMS.models import Athlete, Match, Result
from extensions import db

def check_schema():
    """
    Verify that required tables and relationships exist.
    Returns 'ok', 'warning', or 'error'.
    """
    try:
        # Example: ensure athletes exist
        athlete_count = Athlete.query.count()
        match_count = Match.query.count()
        if athlete_count == 0 or match_count == 0:
            return "warning"
        return "ok"
    except Exception:
        return "error"

def check_schedule():
    """
    Verify matches are properly ordered and phases assigned.
    Returns 'ok', 'warning', or 'error'.
    """
    try:
        matches = Match.query.order_by(Match.order_index.asc()).all()
        if not matches:
            return "warning"

        # Check for duplicate order_index
        seen = set()
        for m in matches:
            if m.order_index in seen:
                return "warning"
            seen.add(m.order_index)

        return "ok"
    except Exception:
        return "error"

def check_results():
    """
    Verify completed matches have results stored.
    Returns 'ok', 'warning', or 'error'.
    """
    try:
        completed = Match.query.filter_by(status="completed").all()
        if not completed:
            return "warning"

        for m in completed:
            res = Result.query.filter_by(match_id=m.id).first()
            if not res:
                return "warning"

        return "ok"
    except Exception:
        return "error"

def compute_integrity():
    """
    Compute full integrity summary.
    """
    return {
        "schema": check_schema(),
        "schedule": check_schedule(),
        "results": check_results()
    }

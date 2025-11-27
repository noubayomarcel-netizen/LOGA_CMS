"""
LOGA CMS - Admin Export Results Route (routes/admin_export_results.py)
Provides a CSV export of competition results at /admin/export/results.
"""

import csv
import io
from flask import Blueprint, Response
from extensions import db
from modelsCMS.models import Result, Group, Athlete

admin_export_results_bp = Blueprint("admin_export_results", __name__)

@admin_export_results_bp.route("/admin/export/results")
def export_results():
    """
    Export all competition results as a CSV file.
    Columns: Group, Athlete, Rank, Medal, Wins, Losses, Matches, Points
    """
    # Query results with relationships
    results = (
        db.session.query(Result)
        .join(Group, Result.group_id == Group.id)
        .join(Athlete, Result.athlete_id == Athlete.id)
        .order_by(Group.id.asc(), Result.rank.asc())
        .all()
    )

    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Group", "Athlete", "Rank", "Medal", "Wins", "Losses", "Matches", "Points"])

    for r in results:
        writer.writerow([
            r.group.label if r.group else "",
            r.athlete.name if r.athlete else "",
            r.rank,
            r.medal or "",
            r.wins,
            r.losses,
            r.matches,
            r.points
        ])

    # Return as downloadable response
    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=competition_results.csv"
    return response

"""
LOGA CMS - Admin Schedule Diagnostic Route (routes/admin_schedule.py)
Provides a web-based view of all matches with their assigned phase levels.
"""

from flask import Blueprint, render_template_string
from datetime import datetime
from extensions import db
from modelsCMS.models import Match, Group, Athlete

admin_schedule_bp = Blueprint("admin_schedule", __name__)

@admin_schedule_bp.route("/admin/schedule")
def schedule_report():
    # Query all matches with group and athlete info
    matches = (
        db.session.query(Match)
        .join(Group, Match.group_id == Group.id)
        .outerjoin(Athlete, Match.athlete_red_id == Athlete.id)
        .outerjoin(Athlete, Match.athlete_blue_id == Athlete.id)
        .order_by(Match.group_id.asc(), Match.order_index.asc())
        .all()
    )

    html = """
    <html>
    <head>
        <title>LOGA CMS Schedule Diagnostic</title>
        <link rel="stylesheet" href="/static/css/diagnostic.css">
    </head>
    <body>
        <h1>LOGA CMS Schedule Diagnostic</h1>
        <p>All matches with assigned phase levels.</p>
        <table class="table table-bordered table-striped">
            <thead>
                <tr>
                    <th>Match ID</th>
                    <th>Group</th>
                    <th>Round</th>
                    <th>Phase Level</th>
                    <th>Red Athlete</th>
                    <th>Blue Athlete</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {% for m in matches %}
                <tr>
                    <td>{{ m.id }}</td>
                    <td>{{ m.group.label if m.group else "N/A" }}</td>
                    <td>{{ m.round_name or "N/A" }}</td>
                    <td>{{ m.phase_level or "N/A" }}</td>
                    <td>{{ m.athlete_red.name if m.athlete_red else "TBD" }}</td>
                    <td>{{ m.athlete_blue.name if m.athlete_blue else "TBD" }}</td>
                    <td>{{ m.status or "pending" }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        <footer>Generated at {{ now }}</footer>
    </body>
    </html>
    """
    return render_template_string(html, matches=matches, now=datetime.utcnow())

"""
LOGA CMS - Competition Integrity Dashboard (routes/admin_integrity.py)
Provides a unified view of schema, schedule, and results diagnostics.
"""

from flask import Blueprint, render_template_string
from datetime import datetime
from extensions import db
from modelsCMS.models import Match, Group, Result, Athlete
from sqlalchemy import inspect

admin_integrity_bp = Blueprint("admin_integrity", __name__)

@admin_integrity_bp.route("/admin/integrity")
def integrity_dashboard():
    inspector = inspect(db.engine)

    # Schema check: list of tables
    tables = inspector.get_table_names()

    # Schedule check: matches with phase levels
    matches = (
        db.session.query(Match)
        .join(Group, Match.group_id == Group.id)
        .order_by(Match.group_id.asc(), Match.order_index.asc())
        .all()
    )

    # Results check: standings per group
    results = (
        db.session.query(Result)
        .join(Group, Result.group_id == Group.id)
        .join(Athlete, Result.athlete_id == Athlete.id)
        .order_by(Group.id.asc(), Result.rank.asc())
        .all()
    )

    html = """
    <html>
    <head>
        <title>LOGA CMS Competition Integrity Dashboard</title>
        <link rel="stylesheet" href="/static/css/diagnostic.css">
    </head>
    <body>
        <h1>Competition Integrity Dashboard</h1>
        <p>Unified view of schema, schedule, and results checks.</p>

        <h2>Schema Verification</h2>
        <p>Tables present in database:</p>
        <ul>
            {% for t in tables %}
                <li>{{ t }}</li>
            {% endfor %}
        </ul>

        <h2>Schedule Verification</h2>
        <table class="table table-bordered table-striped">
            <thead>
                <tr>
                    <th>Match ID</th>
                    <th>Group</th>
                    <th>Round</th>
                    <th>Phase Level</th>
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
                    <td>{{ m.status or "pending" }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <h2>Results Verification</h2>
        <table class="table table-bordered table-striped">
            <thead>
                <tr>
                    <th>Group</th>
                    <th>Athlete</th>
                    <th>Rank</th>
                    <th>Medal</th>
                    <th>Wins</th>
                    <th>Losses</th>
                    <th>Matches</th>
                    <th>Points</th>
                </tr>
            </thead>
            <tbody>
                {% for r in results %}
                <tr>
                    <td>{{ r.group.label if r.group else "N/A" }}</td>
                    <td>{{ r.athlete.name if r.athlete else "N/A" }}</td>
                    <td>{{ r.rank }}</td>
                    <td>{{ r.medal or "-" }}</td>
                    <td>{{ r.wins }}</td>
                    <td>{{ r.losses }}</td>
                    <td>{{ r.matches }}</td>
                    <td>{{ r.points }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <footer>Generated at {{ now }}</footer>
    </body>
    </html>
    """
    return render_template_string(html, tables=tables, matches=matches, results=results, now=datetime.utcnow())

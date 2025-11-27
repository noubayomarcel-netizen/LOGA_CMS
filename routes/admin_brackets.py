"""
LOGA CMS - Admin Brackets Diagnostic Route (routes/admin_brackets.py)
Provides a web-based view of all generated matches per group.
"""

from flask import Blueprint, render_template_string
from datetime import datetime
from extensions import db
from modelsCMS.models import Group, Match, Athlete

admin_brackets_bp = Blueprint("admin_brackets", __name__)

@admin_brackets_bp.route("/admin/brackets")
def brackets_report():
    # Query all groups with their matches
    groups = Group.query.order_by(Group.label.asc()).all()

    html = """
    <html>
    <head>
        <title>LOGA CMS Brackets Diagnostic</title>
        <link rel="stylesheet" href="/static/css/diagnostic.css">
    </head>
    <body>
        <h1>Brackets Diagnostic</h1>
        <p>All matches generated per group with round names and athlete assignments.</p>

        {% if groups %}
            {% for g in groups %}
            <section class="group-block">
                <h2>{{ g.label }} ({{ g.comp_type|capitalize }})</h2>
                <table class="table table-bordered table-striped">
                    <thead>
                        <tr>
                            <th>Match ID</th>
                            <th>Round</th>
                            <th>Match #</th>
                            <th>Red Athlete</th>
                            <th>Blue Athlete</th>
                            <th>Status</th>
                            <th>Winner</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for m in g.matches %}
                        <tr>
                            <td>{{ m.id }}</td>
                            <td>{{ m.round_name or "N/A" }}</td>
                            <td>{{ m.match_number }}</td>
                            <td>{{ m.athlete_red.name if m.athlete_red else "BYE" }}</td>
                            <td>{{ m.athlete_blue.name if m.athlete_blue else "BYE" }}</td>
                            <td>{{ m.status or "pending" }}</td>
                            <td>{{ m.winner.name if m.winner else "-" }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </section>
            {% endfor %}
        {% else %}
            <div class="alert alert-info">No groups or matches have been generated yet.</div>
        {% endif %}

        <footer>Generated at {{ now }}</footer>
    </body>
    </html>
    """
    return render_template_string(html, groups=groups, now=datetime.utcnow())

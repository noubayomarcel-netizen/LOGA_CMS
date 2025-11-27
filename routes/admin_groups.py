"""
LOGA CMS - Admin Groups Diagnostic Route (routes/admin_groups.py)
Provides a web-based view of all groups with their athletes.
"""

from flask import Blueprint, render_template_string
from datetime import datetime
from extensions import db
from modelsCMS.models import Group, GroupMember, Athlete

admin_groups_bp = Blueprint("admin_groups", __name__)

@admin_groups_bp.route("/admin/groups")
def groups_report():
    # Query all groups with their members
    groups = Group.query.order_by(Group.sport.asc(), Group.label.asc()).all()

    html = """
    <html>
    <head>
        <title>LOGA CMS Groups Diagnostic</title>
        <link rel="stylesheet" href="/static/css/diagnostic.css">
    </head>
    <body>
        <h1>Groups Diagnostic</h1>
        <p>All groups with their assigned athletes.</p>
        {% if groups %}
            {% for g in groups %}
            <section class="group-block">
                <h2>{{ g.label }} ({{ g.sport.capitalize() }})</h2>
                <table class="table table-bordered table-striped">
                    <thead>
                        <tr>
                            <th>Athlete ID</th>
                            <th>Name</th>
                            <th>Level</th>
                            <th>Weight (kg)</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for gm in g.members %}
                        <tr>
                            <td>{{ gm.athlete.id }}</td>
                            <td>{{ gm.athlete.name }}</td>
                            <td>{{ gm.athlete.level or "N/A" }}</td>
                            <td>{{ gm.athlete.weight_kg or "N/A" }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </section>
            {% endfor %}
        {% else %}
            <div class="alert alert-info">No groups have been created yet.</div>
        {% endif %}
        <footer>Generated at {{ now }}</footer>
    </body>
    </html>
    """
    return render_template_string(html, groups=groups, now=datetime.utcnow())

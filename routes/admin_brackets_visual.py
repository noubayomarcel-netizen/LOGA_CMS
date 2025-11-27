"""
LOGA CMS - Admin Brackets Visual Route (routes/admin_brackets_visual.py)
Provides a tree-style visualization of elimination brackets per group.
"""

from flask import Blueprint, render_template_string
from datetime import datetime
from extensions import db
from modelsCMS.models import Group, Match, Athlete

admin_brackets_visual_bp = Blueprint("admin_brackets_visual", __name__)

@admin_brackets_visual_bp.route("/admin/brackets/visual")
def brackets_visual():
    groups = Group.query.order_by(Group.label.asc()).all()

    html = """
    <html>
    <head>
        <title>LOGA CMS Brackets Visual</title>
        <link rel="stylesheet" href="/static/css/diagnostic.css">
        <style>
            .bracket-container {
                display: flex;
                flex-direction: row;
                gap: 2rem;
                margin-bottom: 3rem;
            }
            .round {
                display: flex;
                flex-direction: column;
                gap: 1rem;
                min-width: 150px;
            }
            .match {
                border: 1px solid #ccc;
                border-radius: 6px;
                padding: 0.5rem;
                background: #f9f9f9;
                text-align: center;
            }
            .winner {
                font-weight: bold;
                color: #28a745;
            }
            .bye {
                color: #999;
                font-style: italic;
            }
        </style>
    </head>
    <body>
        <h1>Brackets Visual</h1>
        <p>Tree-style visualization of elimination rounds per group.</p>

        {% if groups %}
            {% for g in groups %}
            <section>
                <h2>{{ g.label }} ({{ g.comp_type|capitalize }})</h2>
                <div class="bracket-container">
                    {% set rounds = {} %}
                    {% for m in g.matches %}
                        {% set r = m.round_name or "Other" %}
                        {% if r not in rounds %}
                            {% set _ = rounds.update({r: []}) %}
                        {% endif %}
                        {% set _ = rounds[r].append(m) %}
                    {% endfor %}

                    {% for round, matches in rounds.items() %}
                    <div class="round">
                        <h3>{{ round }}</h3>
                        {% for m in matches %}
                        <div class="match">
                            <div>
                                {{ m.athlete_red.name if m.athlete_red else "BYE" }}
                            </div>
                            <div>vs</div>
                            <div>
                                {{ m.athlete_blue.name if m.athlete_blue else "BYE" }}
                            </div>
                            <div>Status: {{ m.status or "pending" }}</div>
                            <div class="winner">
                                {% if m.winner %}
                                    Winner: {{ m.winner.name }}
                                {% endif %}
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                    {% endfor %}
                </div>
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

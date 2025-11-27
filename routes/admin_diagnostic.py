"""
LOGA CMS - Admin Diagnostics Hub (routes/admin_diagnostic.py)
Provides a unified diagnostics page at /admin/diagnostic linking to schema, seed verification, and event logs.
"""

from flask import Blueprint, render_template_string
from datetime import datetime

admin_diagnostic_bp = Blueprint("admin_diagnostic", __name__)

@admin_diagnostic_bp.route("/admin/diagnostic")
def diagnostic_hub():
    html = """
    <html>
    <head>
        <title>LOGA CMS Diagnostics Hub</title>
        <link rel="stylesheet" href="/static/css/diagnostic.css">
    </head>
    <body>
        <h1>LOGA CMS Diagnostics Hub</h1>
        <p>Centralized access to all system checks and reports.</p>
        <ul>
            <li><a href="/admin/schema">Schema Verification</a></li>
            <li><a href="/admin/seed">Seed Verification</a></li>
            <li><a href="/admin/events">Match Event Logs</a></li>
        </ul>
        <footer>Generated at {{ now }}</footer>
    </body>
    </html>
    """
    return render_template_string(html, now=datetime.utcnow())

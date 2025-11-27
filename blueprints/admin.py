"""
LOGA CMS - Admin blueprint (blueprints/admn.py)
Provides admin dashboard, navigation, diagnostics, and CRUD utilities.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, send_file
from modelsCMS.models import Athlete, Match, SettingsCMS
from extensions import db
import os
import pandas as pd  # ✅ Excel export support

bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin",
    template_folder="../templates/admin"
)

# ... existing routes ...

# -----------------------------
# ✅ Multi-sheet Excel Export
# -----------------------------

@bp.route("/export/all_excel")
def export_all_excel():
    """
    Export Athletes, Matches, and SettingsCMS into one Excel workbook with multiple sheets.
    """
    # Athletes
    athletes = Athlete.query.order_by(Athlete.name.asc()).all()
    athlete_rows = []
    for a in athletes:
        athlete_rows.append({
            "ID": a.id,
            "Name": a.name,
            "DOB": a.dob.isoformat() if a.dob else "",
            "Weight": a.weight or "",
            "Sport": a.sport or "",
            "Level": a.belt_or_award or "",
            "Club": a.club or "",
            "Waiver Signed": a.waiver_signed,
            "Notes": a.notes or ""
        })
    df_athletes = pd.DataFrame(athlete_rows)

    # Matches
    matches = Match.query.order_by(Match.order_index.asc()).all()
    match_rows = []
    for m in matches:
        match_rows.append({
            "ID": m.id,
            "Group ID": m.group_id or "",
            "Order Index": m.order_index,
            "Red Athlete ID": m.athlete_red_id or "",
            "Blue Athlete ID": m.athlete_blue_id or "",
            "Status": m.status or "",
            "Red Score": m.red_score or 0,
            "Blue Score": m.blue_score or 0,
            "Winner ID": m.winner_id or ""
        })
    df_matches = pd.DataFrame(match_rows)

    # Settings
    settings = SettingsCMS.query.all()
    settings_rows = []
    for s in settings:
        settings_rows.append({
            "ID": s.id,
            "Key": s.key,
            "Value": s.value,
            "Description": s.description or ""
        })
    df_settings = pd.DataFrame(settings_rows)

    # Write to Excel with multiple sheets
    export_file = os.path.join("exports", "loga_admin_all.xlsx")
    os.makedirs("exports", exist_ok=True)
    with pd.ExcelWriter(export_file, engine="openpyxl") as writer:
        df_athletes.to_excel(writer, sheet_name="Athletes", index=False)
        df_matches.to_excel(writer, sheet_name="Matches", index=False)
        df_settings.to_excel(writer, sheet_name="Settings", index=False)

    return send_file(export_file, as_attachment=True, download_name="loga_admin_all.xlsx")

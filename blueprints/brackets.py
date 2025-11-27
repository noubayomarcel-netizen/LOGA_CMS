"""
LOGA CMS - Brackets blueprint (blueprints/brackets.py)
Handles bracket generation, scheduling, and rendering grouped matches.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from services.brackets import generate_brackets
from modelsCMS.models import Group, Match, Athlete
import logging

# ✅ Blueprint setup
bp = Blueprint(
    "brackets",
    __name__,
    url_prefix="/brackets",
    template_folder="../templates/brackets"
)


@bp.route("/")
def brackets_home():
    """
    Default brackets page.
    Ensures brackets are generated before display.
    Renders grouped matches with resolved red/blue athletes.
    """
    try:
        generate_brackets()
    except Exception as e:
        logging.error(f"Bracket generation failed: {e}")
        flash(f"Bracket generation failed: {e}", "danger")

    items = []  # list of (group, [ (match, red_athlete, blue_athlete) ])
    groups = Group.query.order_by(Group.label.asc()).all()

    for group in groups:
        matches = (
            Match.query.filter_by(group_id=group.id)
            .order_by(Match.order_index.asc())
            .all()
        )

        paired_matches = []
        for match in matches:
            red_athlete = Athlete.query.get(match.athlete_red_id) if match.athlete_red_id else None
            blue_athlete = Athlete.query.get(match.athlete_blue_id) if match.athlete_blue_id else None
            paired_matches.append((match, red_athlete, blue_athlete))

        items.append((group, paired_matches))

    return render_template("brackets/brackets.html", items=items)


@bp.route("/generate", methods=["POST"])
def brackets_generate():
    """
    Explicitly generate brackets based on current registrations and group settings.
    """
    try:
        generate_brackets()
        flash("✅ Brackets generated successfully.", "success")
    except Exception as e:
        logging.error(f"Bracket generation failed: {e}")
        flash(f"❌ Bracket generation failed: {e}", "danger")
    return redirect(url_for("brackets.brackets_home"))


@bp.route("/regenerate", methods=["POST"])
def brackets_regenerate():
    """
    Regenerate brackets while keeping current competition type choices.
    """
    try:
        generate_brackets()
        flash("🔄 Brackets regenerated successfully.", "info")
    except Exception as e:
        logging.error(f"Bracket regeneration failed: {e}")
        flash(f"❌ Bracket regeneration failed: {e}", "danger")
    return redirect(url_for("brackets.brackets_home"))

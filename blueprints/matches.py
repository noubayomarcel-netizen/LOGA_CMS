"""
LOGA CMS - Matches blueprint (blueprints/matches.py)
Handles listing, scheduling, next-match navigation, renumbering,
match deletion, grouped phase overview, phase diagnostics, CSV export,
and inline result editing.
"""

from flask import Blueprint, render_template, redirect, url_for, request, flash, Response
from services.scheduling import compute_balanced_schedule
from modelsCMS.models import Match
from modelsCMS.models import Athlete
from extensions import db

# ✅ Blueprint setup
bp = Blueprint(
    "matches",
    __name__,
    url_prefix="/matches",
    template_folder="../templates/matches"
)


@bp.route("/")
def matches_home():
    """
    Recompute schedule before listing matches.
    Render all matches with resolved red/blue athletes.
    """
    try:
        compute_balanced_schedule()
    except Exception as e:
        flash(f"Schedule computation failed: {e}", "danger")

    rows = []
    matches = Match.query.order_by(Match.order_index.asc()).all()

    for m in matches:
        red_athlete = Athlete.query.get(m.athlete_red_id) if m.athlete_red_id else None
        blue_athlete = Athlete.query.get(m.athlete_blue_id) if m.athlete_blue_id else None
        rows.append((m, red_athlete, blue_athlete))

    return render_template("matches/matches.html", matches=rows)


@bp.route("/overview")
def matches_overview():
    """
    Group matches by phase and render overview.
    """
    matches = Match.query.order_by(Match.phase.asc(), Match.order_index.asc()).all()
    grouped_matches = {}

    for m in matches:
        phase_label = m.phase or "Unassigned Phase"
        grouped_matches.setdefault(phase_label, []).append(m)

    return render_template("matches/matches_overview.html", grouped_matches=grouped_matches)


@bp.route("/next")
def next_match():
    """
    Load the next pending match in order and render the scoreboard.
    Selects the lowest order_index match with status 'pending'.
    """
    match = (
        Match.query.filter_by(status="pending")
        .order_by(Match.order_index.asc())
        .first()
    )
    if not match:
        flash("No pending matches found.", "info")
        return redirect(url_for("matches.matches_home"))

    red_athlete = Athlete.query.get(match.athlete_red_id) if match.athlete_red_id else None
    blue_athlete = Athlete.query.get(match.athlete_blue_id) if match.athlete_blue_id else None

    return render_template(
        "score/scoreboard.html",
        match=match,
        red=red_athlete,
        blue=blue_athlete
    )


@bp.route("/renumber", methods=["POST"])
def renumber():
    """
    Recompute balanced schedule with optional rest-gap.
    """
    try:
        rest_gap = int(request.form.get("rest_gap", 1))
    except ValueError:
        rest_gap = 1

    try:
        compute_balanced_schedule(rest_gap=rest_gap)
        flash(f"Matches renumbered with rest gap {rest_gap}.", "success")
    except Exception as e:
        flash(f"Renumbering failed: {e}", "danger")

    return redirect(url_for("matches.matches_home"))


@bp.route("/<int:match_id>/delete", methods=["POST"])
def delete_match(match_id):
    """
    Delete a match by ID.
    """
    m = Match.query.get_or_404(match_id)
    try:
        db.session.delete(m)
        db.session.commit()
        flash(f"Match {match_id} deleted successfully.", "warning")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete match {match_id}: {e}", "danger")

    return redirect(url_for("matches.matches_home"))


@bp.route("/<int:match_id>/edit_result", methods=["POST"])
def edit_result(match_id):
    """
    Edit match result (scores + winner) from brackets modal.
    """
    m = Match.query.get_or_404(match_id)
    try:
        red_score = int(request.form.get("red_score", 0))
        blue_score = int(request.form.get("blue_score", 0))
        winner_id = request.form.get("winner_id")

        m.red_score = red_score
        m.blue_score = blue_score

        if winner_id:
            m.winner_id = int(winner_id)
            m.status = "completed"
        else:
            m.winner_id = None
            m.status = "pending"

        db.session.commit()
        flash(f"Match {match_id} updated successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error updating match {match_id}: {e}", "danger")

    return redirect(url_for("brackets.brackets_home"))


# -----------------------------
# ✅ Phase diagnostics + export
# -----------------------------

EXPECTED_COUNTS = {
    "Round of 16": 8,
    "Quarterfinals": 4,
    "Semifinals": 2,
    "Finals": 1,
}


@bp.route("/diagnostic")
def matches_diagnostic():
    """
    Verify match distribution across phases and render diagnostics.
    """
    actual = {}
    for m in Match.query.all():
        phase = m.phase or "Unassigned"
        actual[phase] = actual.get(phase, 0) + 1

    diagnostics = []
    for phase, exp in EXPECTED_COUNTS.items():
        act = actual.get(phase, 0)
        status = "ok" if act == exp else ("warning" if act > 0 else "missing")
        diagnostics.append({"phase": phase, "expected": exp, "actual": act, "status": status})

    # Include phases not expected but present
    for phase, act in actual.items():
        if phase not in EXPECTED_COUNTS:
            diagnostics.append({"phase": phase, "expected": 0, "actual": act, "status": "extra"})

    return render_template("matches/matches_diagnostic.html", diagnostics=diagnostics)


@bp.route("/diagnostic/export")
def matches_diagnostic_export():
    """
    Export diagnostics as CSV for auditing.
    """
    actual = {}
    for m in Match.query.all():
        phase = m.phase or "Unassigned"
        actual[phase] = actual.get(phase, 0) + 1

    lines = ["phase,expected,actual,status"]
    for phase, exp in EXPECTED_COUNTS.items():
        act = actual.get(phase, 0)
        status = "ok" if act == exp else ("warning" if act > 0 else "missing")
        lines.append(f"{phase},{exp},{act},{status}")
    for phase, act in actual.items():
        if phase not in EXPECTED_COUNTS:
            lines.append(f"{phase},0,{act},extra")

    csv_data = "\n".join(lines)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=matches_diagnostic.csv"}
    )

"""
LOGA CMS - Scorekeeping blueprint (blueprints/score.py)
Handles scoreboard display, next-match navigation, end fight, and challenge logging.
"""

from flask import Blueprint, render_template, redirect, url_for, request, flash
from modelsCMS.models import Match, Athlete
from extensions import db
from services.brackets import advance_winner

# ✅ Blueprint setup
bp = Blueprint(
    "score",
    __name__,
    url_prefix="/score",
    template_folder="../templates/score"
)


@bp.route("/")
def score_home():
    """
    Redirect to the first pending match scoreboard if available,
    otherwise render an empty scoreboard.
    """
    match = (
        Match.query.filter_by(status="pending")
        .order_by(Match.order_index.asc())
        .first()
    )
    if match:
        return redirect(url_for("score.scoreboard_match", match_id=match.id))

    # No pending matches
    return render_template(
        "score/scoreboard.html",
        match=None,
        red_name="Red Athlete",
        blue_name="Blue Athlete",
        red_score=0,
        blue_score=0
    )


@bp.route("/match/<int:match_id>")
def scoreboard_match(match_id):
    """
    Render the scoreboard for a specific match, with athlete names resolved.
    """
    match = Match.query.get_or_404(match_id)

    red = Athlete.query.get(match.athlete_red_id) if match.athlete_red_id else None
    blue = Athlete.query.get(match.athlete_blue_id) if match.athlete_blue_id else None

    red_name = red.name if red else "Red Athlete"
    blue_name = blue.name if blue else "Blue Athlete"

    red_score = getattr(match, "red_score", 0) or 0
    blue_score = getattr(match, "blue_score", 0) or 0

    return render_template(
        "score/scoreboard.html",
        match=match,
        red_name=red_name,
        blue_name=blue_name,
        red_score=red_score,
        blue_score=blue_score
    )


@bp.route("/<int:match_id>/end", methods=["POST"])
def end_fight(match_id):
    """
    End a fight: save scores, mark match complete, and advance winner in bracket.
    """
    match = Match.query.get_or_404(match_id)

    # Defensive parsing of scores
    try:
        match.red_score = int(request.form.get("red_score", match.red_score or 0))
    except Exception:
        match.red_score = match.red_score or 0

    try:
        match.blue_score = int(request.form.get("blue_score", match.blue_score or 0))
    except Exception:
        match.blue_score = match.blue_score or 0

    match.status = "complete"

    # Decide winner
    if match.red_score > match.blue_score:
        match.winner_id = match.athlete_red_id
    elif match.blue_score > match.red_score:
        match.winner_id = match.athlete_blue_id
    else:
        match.winner_id = None  # draw

    db.session.commit()

    # Advance winner in bracket if there is one
    if match.winner_id:
        try:
            advance_winner(match.id, match.winner_id)
        except Exception as e:
            flash(f"Failed to advance winner: {e}", "danger")

    # If all finals complete, redirect to results
    finals_remaining = Match.query.filter_by(round_name="Final", status="pending").count()
    if finals_remaining == 0:
        return redirect(url_for("results.show_results"))

    return redirect(url_for("score.score_home"))


@bp.route("/<int:match_id>/challenge", methods=["POST"])
def challenge(match_id):
    """
    Log a challenge event for a match.
    (Stub: extend with MatchChallenge model if needed.)
    """
    match = Match.query.get_or_404(match_id)
    flash(f"Challenge logged for match {match.id}.", "info")
    return redirect(url_for("score.scoreboard_match", match_id=match.id))

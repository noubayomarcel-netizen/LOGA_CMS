# routes/scoreboard.py
from flask import Blueprint, render_template, abort
from extensions import db
from modelsCMS.match import Match
from modelsCMS.athlete import Athlete

scoreboard_bp = Blueprint("scoreboard", __name__)

@scoreboard_bp.route("/")
def scoreboard_blank():
    """Generic scoreboard page (no match loaded)."""
    return render_template(
        "scoreboard.html",
        red="Red Athlete",
        blue="Blue Athlete",
        sport="bjj",
        match=None
    )

@scoreboard_bp.route("/<int:match_id>")
def scoreboard_match(match_id):
    """Scoreboard tied to a specific match ID, loads athletes."""
    match = db.session.get(Match, match_id)
    if not match:
        abort(404, description=f"Match {match_id} not found")

    red_athlete = db.session.get(Athlete, match.athlete1_id)
    blue_athlete = db.session.get(Athlete, match.athlete2_id)

    red_name = red_athlete.name if red_athlete else "Red Athlete"
    blue_name = blue_athlete.name if blue_athlete else "Blue Athlete"

    # sport can be derived; default to BJJ
    sport_type = getattr(match, "sport", "bjj")

    return render_template(
        "scoreboard.html",
        red=red_name,
        blue=blue_name,
        sport=sport_type,
        match=match
    )

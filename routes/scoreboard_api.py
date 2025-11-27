"""
LOGA CMS - Scoreboard API (routes/scoreboard_api.py)
Provides API endpoints for updating scores and logging timer events.
"""

from flask import Blueprint, request, jsonify, abort
from extensions import db
from modelsCMS.match import Match, MatchScore, MatchEvent

scoreboard_api_bp = Blueprint("scoreboard_api", __name__)


@scoreboard_api_bp.route("/api/score/<int:match_id>", methods=["POST"])
def update_score(match_id):
    """Increment score for an athlete in a match."""
    payload = request.get_json(silent=True) or {}
    athlete_id = payload.get("athlete_id")
    points = payload.get("points")

    if athlete_id is None or points is None:
        abort(400, description="Missing athlete_id or points")

    match = db.session.get(Match, match_id)
    if not match:
        abort(404, description=f"Match {match_id} not found")

    score = (
        db.session.query(MatchScore)
        .filter_by(match_id=match_id, athlete_id=athlete_id)
        .first()
    )
    if not score:
        score = MatchScore(match_id=match_id, athlete_id=athlete_id, points=0, fouls=0)
        db.session.add(score)

    try:
        score.points = max(0, (score.points or 0) + int(points))
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Failed to update score: {e}")

    return jsonify({
        "status": "ok",
        "match_id": match_id,
        "athlete_id": athlete_id,
        "points": score.points,
        "fouls": score.fouls
    })


@scoreboard_api_bp.route("/api/timer/<int:match_id>", methods=["POST"])
def log_timer_event(match_id):
    """Log timer events (start, pause, reset, phase transitions)."""
    payload = request.get_json(silent=True) or {}
    event = payload.get("event")
    timestamp = payload.get("timestamp")
    extra = payload.get("extra", {})

    if not event:
        abort(400, description="Missing event")

    match = db.session.get(Match, match_id)
    if not match:
        abort(404, description=f"Match {match_id} not found")

    # Persist event
    match_event = MatchEvent(
        match_id=match_id,
        event=event,
        timestamp=timestamp,
        extra=extra
    )
    try:
        db.session.add(match_event)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Failed to log timer event: {e}")

    return jsonify({
        "status": "ok",
        "match_id": match_id,
        "event": event,
        "timestamp": timestamp,
        "extra": extra
    })

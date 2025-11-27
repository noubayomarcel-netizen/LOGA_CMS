"""
LOGA CMS - Referee Control Panel (blueprints/referee.py)
Allows referees to mark matches as completed and set outcomes (win, draw, disqualification).
Automatically logs timeline events for transparency.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from modelsCMS.models import Match, Athlete
from modelsCMS.match_event import MatchEvent  # ✅ timeline model
from extensions import db
from services.broadcast import broadcast_match_update  # ✅ modular import

bp = Blueprint(
    "referee",
    __name__,
    url_prefix="/referee",
    template_folder="../templates/referee"
)


@bp.route("/panel/<int:match_id>", methods=["GET", "POST"])
def referee_panel(match_id):
    """Referee panel to finalize a match outcome (win, draw, disqualification)."""
    match = Match.query.get_or_404(match_id)

    if request.method == "POST":
        outcome = request.form.get("winner_id")

        if not outcome:
            flash("No outcome selected.", "warning")
            return redirect(url_for("referee.referee_panel", match_id=match.id))

        try:
            if outcome == "draw":
                match.winner_id = None
                match.status = "complete"
                db.session.add(MatchEvent(
                    match_id=match.id,
                    athlete_id=None,
                    time="end",
                    description="Match ended in draw",
                    type="draw"
                ))
                db.session.commit()
                broadcast_match_update(match.id, {"winner": "Draw"})
                flash(f"Match {match.id} marked as Draw.", "info")

            elif outcome == "dq_red":
                match.winner_id = match.athlete_blue.id if match.athlete_blue else None
                match.status = "complete"
                db.session.add(MatchEvent(
                    match_id=match.id,
                    athlete_id=match.athlete_red.id if match.athlete_red else None,
                    time="end",
                    description="Red athlete disqualified",
                    type="disqualification"
                ))
                db.session.commit()
                broadcast_match_update(match.id, {"winner": "Disqualified Red"})
                flash(
                    f"Match {match.id}: {match.athlete_red.name if match.athlete_red else 'Red'} disqualified. "
                    f"Winner: {match.athlete_blue.name if match.athlete_blue else 'None'}",
                    "danger"
                )

            elif outcome == "dq_blue":
                match.winner_id = match.athlete_red.id if match.athlete_red else None
                match.status = "complete"
                db.session.add(MatchEvent(
                    match_id=match.id,
                    athlete_id=match.athlete_blue.id if match.athlete_blue else None,
                    time="end",
                    description="Blue athlete disqualified",
                    type="disqualification"
                ))
                db.session.commit()
                broadcast_match_update(match.id, {"winner": "Disqualified Blue"})
                flash(
                    f"Match {match.id}: {match.athlete_blue.name if match.athlete_blue else 'Blue'} disqualified. "
                    f"Winner: {match.athlete_red.name if match.athlete_red else 'None'}",
                    "danger"
                )

            else:
                # ✅ Standard win outcome
                winner = Athlete.query.get(int(outcome))
                if not winner:
                    flash("Invalid winner selected.", "danger")
                    return redirect(url_for("referee.referee_panel", match_id=match.id))

                match.winner_id = winner.id
                match.status = "complete"
                db.session.add(MatchEvent(
                    match_id=match.id,
                    athlete_id=winner.id,
                    time="end",
                    description=f"Winner declared: {winner.name}",
                    type="win"
                ))
                db.session.commit()
                broadcast_match_update(match.id, {"winner": winner.name})
                flash(f"Match {match.id} marked complete. Winner: {winner.name}", "success")

        except Exception as e:
            db.session.rollback()
            flash(f"Error updating match {match.id}: {e}", "danger")

        return redirect(url_for("matches.matches_home"))

    # ✅ Pass timeline events to template for viewing
    timeline = match.timeline.order_by(MatchEvent.created_at).all()
    return render_template("referee_panel.html", match=match, timeline=timeline)

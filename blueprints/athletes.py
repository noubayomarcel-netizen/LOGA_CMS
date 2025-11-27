"""
LOGA CMS - Athletes Blueprint
Handles athlete listing, registration, detail views, editing, deletion, and filtering.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from extensions import db
from modelsCMS.athlete import Athlete

bp = Blueprint(
    "athletes",
    __name__,
    url_prefix="/athletes",
    template_folder="../templates/athletes"
)


@bp.route("/")
def list_athletes():
    """List all athletes with optional filters."""
    query = Athlete.query
    name = request.args.get("name")
    sport = request.args.get("sport")
    club = request.args.get("club")

    if name:
        query = query.filter(Athlete.name.ilike(f"%{name}%"))
    if sport:
        query = query.filter(Athlete.sport.ilike(f"%{sport}%"))
    if club:
        query = query.filter(Athlete.club.ilike(f"%{club}%"))

    athletes = query.order_by(Athlete.name.asc()).all()
    return render_template("athletes/list.html", athletes=athletes)


@bp.route("/add", methods=["GET", "POST"])
def add_athlete():
    """Add a new athlete via form."""
    if request.method == "POST":
        name = request.form.get("name")
        sport = request.form.get("sport")
        weight = request.form.get("weight")
        club = request.form.get("club")
        country_code = request.form.get("country_code")

        if not name or not sport:
            flash("Name and sport are required.", "danger")
            return redirect(url_for("athletes.add_athlete"))

        try:
            weight_val = int(weight) if weight else None
        except ValueError:
            flash("Weight must be a number.", "danger")
            return redirect(url_for("athletes.add_athlete"))

        athlete = Athlete(
            name=name,
            sport=sport,
            weight=weight_val,
            club=club,
            country_code=country_code
        )
        db.session.add(athlete)
        db.session.commit()
        flash(f"Athlete {name} added successfully.", "success")
        return redirect(url_for("athletes.list_athletes"))

    return render_template("athletes/add.html")


@bp.route("/<int:athlete_id>")
def athlete_detail(athlete_id):
    """View details for a single athlete."""
    athlete = Athlete.query.get_or_404(athlete_id)
    return render_template("athletes/detail.html", athlete=athlete)


@bp.route("/<int:athlete_id>/edit", methods=["GET", "POST"])
def edit_athlete(athlete_id):
    """Edit an existing athlete."""
    athlete = Athlete.query.get_or_404(athlete_id)
    if request.method == "POST":
        athlete.name = request.form.get("name")
        athlete.sport = request.form.get("sport")
        try:
            athlete.weight = int(request.form.get("weight")) if request.form.get("weight") else None
        except ValueError:
            flash("Weight must be a number.", "danger")
            return redirect(url_for("athletes.edit_athlete", athlete_id=athlete.id))
        athlete.club = request.form.get("club")
        athlete.country_code = request.form.get("country_code")
        db.session.commit()
        flash(f"Athlete {athlete.name} updated successfully.", "success")
        return redirect(url_for("athletes.athlete_detail", athlete_id=athlete.id))
    return render_template("athletes/edit.html", athlete=athlete)


@bp.route("/<int:athlete_id>/delete", methods=["POST"])
def delete_athlete(athlete_id):
    """Delete an athlete."""
    athlete = Athlete.query.get_or_404(athlete_id)
    db.session.delete(athlete)
    db.session.commit()
    flash(f"Athlete {athlete.name} deleted successfully.", "warning")
    return redirect(url_for("athletes.list_athletes"))

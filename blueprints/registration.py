"""
LOGA CMS - Registration Blueprint (blueprints/registration.py)
Handles athlete registration, listing, adding, editing, and deletion.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
import os

from extensions import db
from modelsCMS.models import Athlete

bp = Blueprint(
    "registration",
    __name__,
    url_prefix="/registration",
    template_folder="../templates/registration"
)


@bp.route("/athletes")
def athlete_list():
    """
    Display all registered athletes.
    """
    athletes = Athlete.query.order_by(Athlete.name.asc()).all()
    return render_template("athlete_list.html", athletes=athletes)


@bp.route("/add", methods=["POST"])
def add_athlete():
    """
    Add a new athlete from modal form.
    """
    try:
        name = request.form.get("name")
        weight_kg = request.form.get("weight_kg")
        level = request.form.get("level")
        sport = request.form.get("sport")
        club = request.form.get("club")
        country_code = request.form.get("country_code")

        # Handle photo upload
        photo_file = request.files.get("photo")
        photo_filename = None
        if photo_file and photo_file.filename:
            filename = secure_filename(photo_file.filename)
            photo_path = os.path.join("static/images/athletes", filename)
            photo_file.save(photo_path)
            photo_filename = filename

        athlete = Athlete(
            name=name,
            weight_kg=weight_kg,
            level=level,
            sport=sport,
            club=club,
            country_code=country_code,
            photo_filename=photo_filename
        )
        db.session.add(athlete)
        db.session.commit()
        flash(f"Athlete {name} added successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to add athlete: {e}", "danger")

    return redirect(url_for("registration.athlete_list"))


@bp.route("/<int:athlete_id>/edit", methods=["POST"])
def edit_athlete(athlete_id):
    """
    Edit an existing athlete from modal form.
    """
    athlete = Athlete.query.get_or_404(athlete_id)
    try:
        athlete.name = request.form.get("name")
        athlete.weight_kg = request.form.get("weight_kg")
        athlete.level = request.form.get("level")
        athlete.sport = request.form.get("sport")
        athlete.club = request.form.get("club")
        athlete.country_code = request.form.get("country_code")

        # Handle photo upload
        photo_file = request.files.get("photo")
        if photo_file and photo_file.filename:
            filename = secure_filename(photo_file.filename)
            photo_path = os.path.join("static/images/athletes", filename)
            photo_file.save(photo_path)
            athlete.photo_filename = filename

        db.session.commit()
        flash(f"Athlete {athlete.name} updated successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to update athlete: {e}", "danger")

    return redirect(url_for("registration.athlete_list"))


@bp.route("/<int:athlete_id>/delete", methods=["POST"])
def delete_athlete(athlete_id):
    """
    Delete an athlete by ID.
    """
    athlete = Athlete.query.get_or_404(athlete_id)
    try:
        db.session.delete(athlete)
        db.session.commit()
        flash(f"Athlete {athlete.name} deleted successfully.", "warning")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete athlete: {e}", "danger")

    return redirect(url_for("registration.athlete_list"))

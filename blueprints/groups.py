"""
LOGA CMS - Groups Blueprint
Handles group listing, creation, editing, deletion, and detail views.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from extensions import db
from modelsCMS.group import Group

bp = Blueprint(
    "groups",
    __name__,
    url_prefix="/groups",
    template_folder="../templates/groups"
)


@bp.route("/")
def list_groups():
    """List all groups."""
    groups = Group.query.order_by(Group.label.asc()).all()
    return render_template("groups/list.html", groups=groups)


@bp.route("/add", methods=["GET", "POST"])
def add_group():
    """Add a new group via form."""
    if request.method == "POST":
        label = request.form.get("label", "").strip()
        comp_type = request.form.get("comp_type", "").strip()

        if not label or not comp_type:
            flash("Label and competition type are required.", "danger")
            return redirect(url_for("groups.add_group"))

        group = Group(label=label, comp_type=comp_type)
        db.session.add(group)
        db.session.commit()
        flash(f"✅ Group '{label}' added successfully.", "success")
        return redirect(url_for("groups.list_groups"))

    return render_template("groups/add.html")


@bp.route("/<int:group_id>")
def group_detail(group_id):
    """View details for a single group."""
    group = Group.query.get_or_404(group_id)
    return render_template("groups/detail.html", group=group)


@bp.route("/<int:group_id>/edit", methods=["GET", "POST"])
def edit_group(group_id):
    """Edit an existing group."""
    group = Group.query.get_or_404(group_id)
    if request.method == "POST":
        label = request.form.get("label", "").strip()
        comp_type = request.form.get("comp_type", "").strip()

        if not label or not comp_type:
            flash("Label and competition type are required.", "danger")
            return redirect(url_for("groups.edit_group", group_id=group.id))

        group.label = label
        group.comp_type = comp_type
        db.session.commit()
        flash(f"✏️ Group '{group.label}' updated successfully.", "success")
        return redirect(url_for("groups.group_detail", group_id=group.id))

    return render_template("groups/edit.html", group=group)


@bp.route("/<int:group_id>/delete", methods=["POST"])
def delete_group(group_id):
    """Delete a group."""
    group = Group.query.get_or_404(group_id)
    db.session.delete(group)
    db.session.commit()
    flash(f"🗑 Group '{group.label}' deleted successfully.", "warning")
    return redirect(url_for("groups.list_groups"))

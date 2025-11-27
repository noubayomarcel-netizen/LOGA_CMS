"""
LOGA CMS - Grouping blueprint (blueprints/grouping.py)
Handles athlete grouping, balancing, and per-athlete actions with undo support.
"""

from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from services.grouping import group_athletes, auto_balance_groups
from modelsCMS.models import db, Athlete, Group, GroupMember
import logging

# ✅ Define the blueprint
bp = Blueprint(
    "grouping",
    __name__,
    url_prefix="/grouping",
    template_folder="../templates/grouping"
)


@bp.route("/")
def grouping_home():
    """
    Display all groups with their athletes.
    """
    groups = Group.query.order_by(Group.sport, Group.label).all()
    items = []
    for g in groups:
        members = GroupMember.query.filter_by(group_id=g.id).order_by(GroupMember.position).all()
        athletes = [Athlete.query.get(m.athlete_id) for m in members]
        items.append((g, athletes))
    return render_template("grouping/grouping.html", items=items, mode="manual")


@bp.route("/generate", methods=["POST"])
def grouping_generate():
    """
    Generate groups based on selected mode (weight, level, etc.).
    """
    mode = request.form.get("mode", "weight")
    try:
        group_athletes(mode)
        flash(f"✅ Groups generated using mode: {mode}", "success")
    except Exception as e:
        logging.error(f"Group generation failed: {e}")
        flash(f"❌ Group generation failed: {e}", "danger")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/balance", methods=["POST"])
def auto_balance():
    """
    Auto-balance groups for fairness.
    """
    try:
        auto_balance_groups()
        flash("🔄 Groups balanced successfully.", "info")
    except Exception as e:
        logging.error(f"Auto-balance failed: {e}")
        flash(f"❌ Auto-balance failed: {e}", "danger")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/set_comp_type_all", methods=["POST"])
def set_comp_type_all():
    """
    Set competition type for all groups.
    """
    comp_type = request.form.get("comp_type", "round_robin")
    for g in Group.query.all():
        g.comp_type = comp_type
    db.session.commit()
    flash(f"Competition type set to {comp_type} for all groups.", "success")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/<int:group_id>/set_comp_type", methods=["POST"])
def set_comp_type(group_id):
    """
    Set competition type for a single group.
    """
    comp_type = request.form.get("comp_type", "round_robin")
    g = Group.query.get_or_404(group_id)
    g.comp_type = comp_type
    db.session.commit()
    flash(f"Competition type for {g.label} set to {comp_type}.", "success")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/<int:group_id>/clear", methods=["POST"])
def clear_group(group_id):
    """
    Remove all members from a group, but store them in session for undo.
    """
    members = GroupMember.query.filter_by(group_id=group_id).all()
    session["undo"] = {
        "action": "clear_group",
        "group_id": group_id,
        "athlete_ids": [m.athlete_id for m in members],
    }
    GroupMember.query.filter_by(group_id=group_id).delete()
    db.session.commit()
    flash("⚠️ Group cleared successfully. <a href='/grouping/undo'>Undo</a>", "warning")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/athlete/<int:athlete_id>/update", methods=["POST"])
def athlete_update(athlete_id):
    """
    Update athlete details inside a group.
    """
    a = Athlete.query.get_or_404(athlete_id)
    old_data = {"name": a.name, "weight": a.weight, "belt_or_award": a.belt_or_award}
    a.name = request.form.get("name", a.name).strip()
    weight_str = request.form.get("weight", "")
    if weight_str.strip():
        try:
            a.weight = float(weight_str)
        except ValueError:
            flash("Weight must be numeric.", "danger")
    a.belt_or_award = request.form.get("level", a.belt_or_award)
    db.session.commit()
    session["undo"] = {"action": "update", "athlete_id": athlete_id, "old_data": old_data}
    flash(f"Athlete {a.name} updated successfully. <a href='/grouping/undo'>Undo</a>", "success")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/athlete/<int:athlete_id>/delete", methods=["POST"])
def athlete_delete(athlete_id):
    """
    Remove athlete from a group.
    """
    gm = GroupMember.query.filter_by(athlete_id=athlete_id).first()
    if gm:
        session["undo"] = {"action": "delete", "athlete_id": athlete_id, "group_id": gm.group_id}
        db.session.delete(gm)
        db.session.commit()
        flash("Athlete removed from group. <a href='/grouping/undo'>Undo</a>", "danger")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/athlete/<int:athlete_id>/move", methods=["POST"])
def athlete_move(athlete_id):
    """
    Move athlete to another group.
    """
    target_group_id = int(request.form.get("target_group_id"))
    gm = GroupMember.query.filter_by(athlete_id=athlete_id).first()
    if gm:
        old_group_id = gm.group_id
        gm.group_id = target_group_id
        db.session.commit()
        session["undo"] = {"action": "move", "athlete_id": athlete_id, "old_group_id": old_group_id}
        flash("Athlete moved successfully. <a href='/grouping/undo'>Undo</a>", "info")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/athlete/<int:athlete_id>/reorder", methods=["POST"])
def athlete_reorder(athlete_id):
    """
    Reorder athlete position inside a group.
    """
    direction = request.form.get("direction")
    gm = GroupMember.query.filter_by(athlete_id=athlete_id).first()
    if gm:
        old_position = gm.position
        if direction == "up":
            gm.position = max(0, gm.position - 1)
        elif direction == "down":
            gm.position = gm.position + 1
        db.session.commit()
        session["undo"] = {"action": "reorder", "athlete_id": athlete_id, "old_position": old_position}
        flash("Athlete reordered successfully. <a href='/grouping/undo'>Undo</a>", "info")
    return redirect(url_for("grouping.grouping_home"))


@bp.route("/undo")
def undo():
    """
    Undo the last action stored in session.
    """
    action = session.pop("undo", None)
    if not action:
        flash("Nothing to undo.", "secondary")
        return redirect(url_for("grouping.grouping_home"))

    if action["action"] == "clear_group":
        for athlete_id in action["athlete_ids"]:
            gm = GroupMember(group_id=action["group_id"], athlete_id=athlete_id)
            db.session.add(gm)
        db.session.commit()
        flash("Group restore successful.", "success")

    elif action["action"] == "update":
        a = Athlete.query.get(action["athlete_id"])
        if a:
            a.name = action["old_data"]["name"]
            a.weight = action["old_data"]["weight"]
            a.belt_or_award = action["old_data"]["belt_or_award"]
            db.session.commit()
            flash(f"Update undone for athlete {a.name}.", "success")

    elif action["action"] == "delete":
        gm = GroupMember(group_id=action["group_id"], athlete_id=action["athlete_id"])
        db.session.add(gm)
        db.session.commit()
        flash("Athlete restored to group.", "success")

    elif action["action"] == "move":
        gm = GroupMember.query.filter_by(athlete_id=action["athlete_id"]).first()
        if gm:
            gm.group_id = action["old_group_id"]
            db.session.commit()
            flash("Move undone: athlete returned to original group.", "success")

    elif action["action"] == "reorder":
        gm = GroupMember.query.filter_by(athlete_id=action["athlete_id"]).first()
        if gm:
            gm.position = action["old_position"]
            db.session.commit()
            flash("Reorder undone.", "success")

    return redirect(url_for("grouping.grouping_home"))

"""
LOGA CMS - Results service (services/results.py)
Aggregates results per group: ranks athletes by wins, losses, and points.
Assigns medals to top 3 athletes in each group.
"""

from modelsCMS.models import Group, GroupMember, Athlete, Match
from extensions import db


def compute_results():
    """
    Aggregate results per group:
    - Count wins, losses, matches, points per athlete
    - Sort athletes by wins, then points, then fewer losses
    - Assign medals (Gold, Silver, Bronze) to top 3
    Returns a list of dicts: {group, results}
    """
    output = []

    # Iterate through all groups ordered by label
    groups = Group.query.order_by(Group.label.asc()).all()
    if not groups:
        return output

    for g in groups:
        # Get members of this group
        members = GroupMember.query.filter_by(group_id=g.id).all()
        athletes = [Athlete.query.get(m.athlete_id) for m in members if m.athlete_id]

        if not athletes:
            output.append({"group": g, "results": []})
            continue

        # Initialize stats per athlete
        stats = {
            a.id: {
                "athlete": a,
                "wins": 0,
                "losses": 0,
                "matches": 0,
                "points": 0,
                "medal": None,
            }
            for a in athletes
        }

        # Process matches in this group
        matches = Match.query.filter_by(group_id=g.id).all()
        for m in matches:
            if not m.athlete_red_id or not m.athlete_blue_id:
                continue

            # Update matches count and points
            if m.athlete_red_id in stats:
                stats[m.athlete_red_id]["matches"] += 1
                stats[m.athlete_red_id]["points"] += m.red_score or 0
            if m.athlete_blue_id in stats:
                stats[m.athlete_blue_id]["matches"] += 1
                stats[m.athlete_blue_id]["points"] += m.blue_score or 0

            # Update wins/losses if match is complete
            if m.status == "complete" and m.winner_id:
                if m.winner_id in stats:
                    stats[m.winner_id]["wins"] += 1
                loser_id = (
                    m.athlete_red_id
                    if m.winner_id == m.athlete_blue_id
                    else m.athlete_blue_id
                )
                if loser_id in stats:
                    stats[loser_id]["losses"] += 1

        # Sort athletes by wins, then points, then fewer losses
        ranked = sorted(
            stats.values(),
            key=lambda s: (s["wins"], s["points"], -s["losses"]),
            reverse=True,
        )

        # Assign medals to top 3
        if ranked:
            ranked[0]["medal"] = "Gold"
        if len(ranked) > 1:
            ranked[1]["medal"] = "Silver"
        if len(ranked) > 2:
            ranked[2]["medal"] = "Bronze"

        # Append group results
        output.append({"group": g, "results": ranked})

    return output

"""
LOGA CMS - Scheduling service (services/scheduling.py)
Computes balanced schedules and assigns phase levels dynamically.
Supports round robin, knockout, and hybrid competition types.
"""

import math
from typing import Optional
from modelsCMS.models import Match, Group
from extensions import db


def compute_balanced_schedule() -> None:
    """
    Compute or recompute the schedule and assign phase levels dynamically.
    - Round robin groups → "Group Stage"
    - Knockout brackets → Quarterfinal, Semifinal, Final, etc.
    - Hybrid → Group Stage first, then Knockout rounds
    """
    matches = Match.query.order_by(Match.order_index.asc()).all()
    if not matches:
        return

    for m in matches:
        group: Optional[Group] = Group.query.get(m.group_id)

        if not group:
            m.phase_level = "Other"
            continue

        if group.comp_type == "round_robin":
            # All matches in round robin groups are Group Stage
            m.phase_level = "Group Stage"

        elif group.comp_type in ("knockout", "elimination"):
            # Knockout bracket assignment
            assign_knockout_phase(m, group.id)

        elif group.comp_type == "hybrid":
            # Hybrid: first round robin, then knockout
            if m.round_name and "Group" in m.round_name:
                m.phase_level = "Group Stage"
            else:
                assign_knockout_phase(m, group.id)

        else:
            m.phase_level = "Other"

        # Ensure match_number is always set
        if not m.match_number:
            m.match_number = m.order_index

    db.session.commit()


def assign_knockout_phase(match: Match, group_id: int) -> None:
    """
    Assign knockout phase levels based on order_index and bracket size.
    Uses matches only from the same group to determine bracket size.
    """
    group_matches = (
        Match.query.filter_by(group_id=group_id)
        .order_by(Match.order_index.asc())
        .all()
    )
    total_matches = len(group_matches)

    if total_matches == 0:
        match.phase_level = "Other"
        return

    # Estimate number of rounds based on bracket size
    rounds = int(math.log2(total_matches + 1)) if total_matches > 1 else 1

    round_names = {
        1: "Final",
        2: "Semifinal",
        3: "Quarterfinal",
        4: "Round of 16",
        5: "Round of 32",
        6: "Round of 64",
    }

    match_index = match.order_index
    match_counter = 0
    assigned = None

    # Work backwards from final to earlier rounds
    for r in range(rounds, 0, -1):
        num_matches_in_round = 2 ** (r - 1)
        round_label = round_names.get(r, f"Round of {2**r}")
        if match_index >= match_counter and match_index < match_counter + num_matches_in_round:
            assigned = round_label
            break
        match_counter += num_matches_in_round

    match.phase_level = assigned or "Other"

    # Ensure match_number is set consistently
    if not match.match_number:
        match.match_number = match.order_index

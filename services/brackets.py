"""
LOGA CMS - Brackets service (services/brackets.py)
Generates matches for each group based on competition type.
Supports round robin and direct elimination with progressive rounds.
"""

import random
from modelsCMS.models import db, Group, GroupMember, Match


def generate_brackets():
    """
    Generate matches for each group based on competition type.
    Clears existing matches, then rebuilds according to group.comp_type.
    """
    # Clear existing matches
    db.session.query(Match).delete()
    db.session.commit()

    # Process groups in label order for consistency
    for g in Group.query.order_by(Group.label.asc()).all():
        members = GroupMember.query.filter_by(group_id=g.id).all()
        ids = [m.athlete_id for m in members]

        # Skip empty groups
        if not ids:
            continue

        # Shuffle for randomness
        random.shuffle(ids)

        if g.comp_type == "round_robin":
            _generate_round_robin(g.id, ids)
        else:
            _generate_elimination(g.id, ids)

    db.session.commit()


def _generate_round_robin(group_id: int, athlete_ids: list[int]):
    """
    Generate round robin matches for a group.
    Each athlete faces every other athlete once.
    """
    order = 1
    for i in range(len(athlete_ids)):
        for j in range(i + 1, len(athlete_ids)):
            db.session.add(
                Match(
                    group_id=group_id,
                    round_name="Group Stage",
                    athlete_red_id=athlete_ids[i],
                    athlete_blue_id=athlete_ids[j],
                    order_index=order,
                    match_number=order,
                    status="pending",
                )
            )
            order += 1


def _generate_elimination(group_id: int, athlete_ids: list[int]):
    """
    Generate direct elimination bracket matches for a group.
    Pads with None for byes, assigns progressive round names.
    """
    # Pad to nearest power of 2
    size = 1
    while size < len(athlete_ids):
        size *= 2
    while len(athlete_ids) < size:
        athlete_ids.append(None)

    # Round name mapping
    round_names = {
        2: "Final",
        4: "Semifinals",
        8: "Quarterfinals",
        16: "Round of 16",
        32: "Round of 32",
        64: "Round of 64",
    }

    # Generate initial round
    order = 1
    round_name = round_names.get(size, f"Round of {size}")
    for i in range(0, size, 2):
        a = athlete_ids[i]
        b = athlete_ids[i + 1]
        db.session.add(
            Match(
                group_id=group_id,
                round_name=round_name,
                athlete_red_id=a,
                athlete_blue_id=b,
                order_index=order,
                match_number=order,
                status="pending",
            )
        )
        order += 1

    # Future: progressive rounds will be generated dynamically as winners advance


def advance_winner(match_id: int, winner_id: int):
    """
    Advance the winner of a match to the next round in elimination brackets.
    Updates the match record, marks complete, and assigns the winner to the next round slot.
    """
    match = Match.query.get(match_id)
    if not match:
        print(f"No match found with id {match_id}")
        return None

    # Mark match complete and set winner
    match.winner_id = winner_id
    match.status = "complete"
    db.session.commit()

    # Handle progression only if not Final or Group Stage
    if match.round_name not in ("Final", "Group Stage"):
        next_match_number = (match.match_number + 1) // 2
        next_round_name = _next_round_name(match.round_name)

        next_match = (
            Match.query.filter_by(
                group_id=match.group_id,
                round_name=next_round_name,
                match_number=next_match_number,
            ).first()
        )

        if next_match:
            # Place winner into red or blue slot depending on odd/even match_number
            if match.match_number % 2 == 1:
                next_match.athlete_red_id = winner_id
            else:
                next_match.athlete_blue_id = winner_id
            db.session.commit()
            print(f"Winner {winner_id} advanced to {next_round_name} (Match {next_match.id})")

    print(f"Winner advanced for match {match_id}")
    return match


def _next_round_name(current_round: str) -> str:
    """
    Helper to map current round name to the next round name.
    """
    mapping = {
        "Round of 64": "Round of 32",
        "Round of 32": "Round of 16",
        "Round of 16": "Quarterfinals",
        "Quarterfinals": "Semifinals",
        "Semifinals": "Final",
    }
    return mapping.get(current_round, "Final")

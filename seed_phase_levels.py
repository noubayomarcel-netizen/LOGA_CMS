# scripts/seed_phase_levels.py
from models import db, Match
import math

def seed_phase_levels():
    """
    Assign phase levels for hybrid formats:
    - Group stage matches labeled 'Group Stage'
    - Knockout matches labeled by round (Final, Semifinal, Quarterfinal, etc.)
    """

    matches = Match.query.order_by(Match.order_index).all()
    if not matches:
        print("No matches found.")
        return

    # Separate group stage vs knockout
    group_matches = [m for m in matches if m.phase_level == "Group Stage"]
    knockout_matches = [m for m in matches if m.phase_level != "Group Stage"]

    # Label group stage
    for m in group_matches:
        m.phase_level = "Group Stage"

    # Knockout seeding
    total_knockout = len(knockout_matches)
    if total_knockout == 0:
        db.session.commit()
        print("Only group stage matches found.")
        return

    rounds = int(math.log2(total_knockout + 1))

    round_names = {
        1: "Final",
        2: "Semifinal",
        3: "Quarterfinal",
        4: "Round of 16",
        5: "Round of 32",
        6: "Round of 64"
    }

    match_index = 0
    for r in range(rounds, 0, -1):
        num_matches_in_round = 2 ** (r - 1)
        round_label = round_names.get(r, f"Round of {2**r}")
        for _ in range(num_matches_in_round):
            if match_index < total_knockout:
                knockout_matches[match_index].phase_level = round_label
                match_index += 1

    db.session.commit()
    print("Hybrid phase levels seeded successfully.")

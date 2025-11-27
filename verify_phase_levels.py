# verify_phase_levels.py
from models import db, Match, Athlete

def verify_phase_levels():
    """
    Print all matches grouped by their phase_level, showing athlete names.
    """
    matches = Match.query.order_by(Match.phase_level, Match.order_index).all()

    grouped = {}
    for m in matches:
        phase = m.phase_level or "Unassigned"
        grouped.setdefault(phase, []).append(m)

    for phase, phase_matches in grouped.items():
        print(f"\n=== {phase} ===")
        for m in phase_matches:
            red_name = m.athlete_red.name if m.athlete_red else "TBD"
            blue_name = m.athlete_blue.name if m.athlete_blue else "TBD"
            winner_name = m.winner.name if m.winner else "—"
            print(
                f"Match ID: {m.id:3d} | Order: {m.order_index:2d} | "
                f"{red_name} (Red) vs {blue_name} (Blue) | Winner: {winner_name}"
            )

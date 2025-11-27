"""
LOGA Competition Management System (LOGA CMS)
Scoring service (scoring6.py)
"""

from modelsCMS.matchCMS import MatchCMS
from configCMS import ConfigCMS
from datetime import datetime, timezone

class ScoringService6:
    """
    Service to apply scoring rules for BJJ and Wrestling.
    """

    # Default scoring maps (can be overridden in SettingsCMS)
    BJJ_SCORING = {
        "takedown": 2,
        "guard_pass": 3,
        "mount": 4,
        "back_control": 4,
        "sweep": 2,
    }

    WRESTLING_SCORING = {
        "takedown": 2,
        "escape": 1,
        "reversal": 2,
        "near_fall": 2,
        "pin": 5,
    }
    @staticmethod
    def apply_action(match, athlete, action, sport="BJJ"):
        """
        Apply a scoring action to a match for a given athlete.
        """
        if sport == "BJJ":
            points = ScoringService6.BJJ_SCORING.get(action, 0)
        elif sport == "Wrestling":
            points = ScoringService6.WRESTLING_SCORING.get(action, 0)
        else:
            raise ValueError(f"Unsupported sport: {sport}")

        if athlete == "A":
            match.score_A += points
        elif athlete == "B":
            match.score_B += points

        match.last_updated = datetime.now(timezone.utc).isoformat()
        return match

    @staticmethod
    def add_foul(match, athlete):
        """
        Add a foul to a given athlete.
        """
        if athlete == "A":
            match.fouls_A += 1
        elif athlete == "B":
            match.fouls_B += 1

        match.last_updated = datetime.now(timezone.utc).isoformat()
        return match
    @staticmethod
    def reset_match(match):
        """
        Reset scores, fouls, and timer for a match.
        """
        match.score_A = 0
        match.score_B = 0
        match.fouls_A = 0
        match.fouls_B = 0
        match.time_left = 0
        match.phase = "round1"
        match.result = None
        match.last_updated = datetime.now(timezone.utc).isoformat()
        return match

    @staticmethod
    def save_match(match):
        """
        Save updated match back to JSON file.
        """
        all_matches = MatchCMS.load_all()
        updated = []

        for m in all_matches:
            if m["id"] == match.id:
                updated.append(match.to_dict())
            else:
                updated.append(m)

        import json
        with open(ConfigCMS.MATCH_FILE, "w") as f:
            json.dump(updated, f, indent=4)

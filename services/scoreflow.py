"""
LOGA CMS - Scoreflow service (services/scoreflow.py)
Handles the full scorekeeping workflow:
- Add and update scores for matches
- Record detailed scoring events (points, fouls)
- Integrate with Results service for medal standings
- Provide undo and phase management hooks
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional, Dict, Any, List

from extensions import db
from modelsCMS.models import (
    Match,
    Athlete,
    Group,
    GroupMember,
    ScoreEvent,
    Result,
    MatchEvent,
)
from services.results import compute_results


# -------- Core helpers --------------------------------------------------------

def _safe_commit() -> bool:
    """Commit the current session and rollback on error. Returns True on success."""
    try:
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False


def _adjust_match_totals_for_event(match: Match, event: ScoreEvent) -> None:
    """Adjust match totals based on a scoring event (only points affect totals)."""
    if event.athlete_id == match.athlete_red_id:
        match.red_score = (match.red_score or 0) + (event.points or 0)
    elif event.athlete_id == match.athlete_blue_id:
        match.blue_score = (match.blue_score or 0) + (event.points or 0)


def _reverse_match_totals_for_event(match: Match, event: ScoreEvent) -> None:
    """Reverse match totals for an event being undone."""
    if event.athlete_id == match.athlete_red_id:
        match.red_score = max(0, (match.red_score or 0) - (event.points or 0))
    elif event.athlete_id == match.athlete_blue_id:
        match.blue_score = max(0, (match.blue_score or 0) - (event.points or 0))


def _persist_timer_event(match_id: int, event: str, extra: Optional[Dict[str, Any]] = None) -> None:
    """Create a MatchEvent record (audit log for timer/phase actions)."""
    db.session.add(MatchEvent(
        match_id=match_id,
        event=event,
        timestamp=datetime.utcnow(),
        extra=extra or {},
    ))


# -------- Public API ----------------------------------------------------------

def add_score(
    match_id: int,
    athlete_id: int,
    points: int = 0,
    foul: int = 0,
    phase: Optional[str] = None
) -> Optional[ScoreEvent]:
    """
    Add a detailed scoring event for an athlete in a match.
    Records points, fouls, and optional phase info, updates match totals, and recomputes results.
    """
    match = Match.query.get(match_id)
    if not match:
        return None

    # Validate athlete is part of the match if provided
    if athlete_id not in filter(None, [match.athlete_red_id, match.athlete_blue_id]):
        return None

    event = ScoreEvent(
        match_id=match_id,
        athlete_id=athlete_id,
        points=int(points or 0),
        foul=int(foul or 0),
        phase=phase,
        timestamp=datetime.utcnow(),
    )
    db.session.add(event)

    _adjust_match_totals_for_event(match, event)

    if not _safe_commit():
        return None

    # Audit: record a timer event for "score_update"
    _persist_timer_event(match_id, "score_update", extra={
        "athlete_id": athlete_id,
        "points": event.points,
        "foul": event.foul,
        "phase": phase,
        "red_total": match.red_score,
        "blue_total": match.blue_score,
    })
    _safe_commit()

    update_results_for_group(match.group_id)
    return event


def update_score(
    match_id: int,
    red_score: Optional[int] = None,
    blue_score: Optional[int] = None,
    status: Optional[str] = None,
    winner_id: Optional[int] = None
) -> Optional[Match]:
    """
    Update match scores directly (manual override).
    Supports updating totals, status, and winner.
    """
    match = Match.query.get(match_id)
    if not match:
        return None

    if red_score is not None:
        match.red_score = int(red_score)
    if blue_score is not None:
        match.blue_score = int(blue_score)
    if status:
        match.status = status
    if winner_id:
        # Winner must be one of the match participants (or None to clear)
        if winner_id in filter(None, [match.athlete_red_id, match.athlete_blue_id]):
            match.winner_id = winner_id

    # Commit changes
    if not _safe_commit():
        return None

    # Audit: manual override event
    _persist_timer_event(match_id, "manual_score_override", extra={
        "red_score": match.red_score,
        "blue_score": match.blue_score,
        "status": match.status,
        "winner_id": match.winner_id,
    })
    _safe_commit()

    update_results_for_group(match.group_id)
    return match


def undo_last_event(match_id: int) -> Optional[Match]:
    """
    Undo the last scoring event for a match.
    Rolls back points/fouls and updates totals, then recomputes results.
    """
    last_event = (
        ScoreEvent.query
        .filter_by(match_id=match_id)
        .order_by(ScoreEvent.timestamp.desc())
        .first()
    )
    if not last_event:
        return None

    match = Match.query.get(match_id)
    if not match:
        return None

    _reverse_match_totals_for_event(match, last_event)
    db.session.delete(last_event)

    if not _safe_commit():
        return None

    # Audit: event undo
    _persist_timer_event(match_id, "undo_score_event", extra={
        "undone_event_id": last_event.id,
        "athlete_id": last_event.athlete_id,
        "points": last_event.points,
        "foul": last_event.foul,
        "phase": last_event.phase,
        "red_total": match.red_score,
        "blue_total": match.blue_score,
    })
    _safe_commit()

    update_results_for_group(match.group_id)
    return match


def update_results_for_group(group_id: int) -> Optional[Dict[str, Any]]:
    """
    Recompute results for a group and persist medal standings.
    Expects compute_results() to return a list of { "group": Group, "results": [...] } dicts
    covering all groups; we will select the matching one and persist its rows.
    """
    results_data: List[Dict[str, Any]] = compute_results()
    group_results = next((gd for gd in results_data if gd["group"].id == group_id), None)
    if not group_results:
        return None

    # Clear old results for this group
    Result.query.filter_by(group_id=group_id).delete()

    # Persist new standings
    for idx, row in enumerate(group_results["results"], start=1):
        # Row is expected to include keys: athlete (Athlete), wins, losses, matches, points, medal?
        result = Result(
            group_id=group_id,
            athlete_id=row["athlete"].id,
            rank=idx,
            medal=row.get("medal"),
            wins=row.get("wins", 0),
            losses=row.get("losses", 0),
            matches=row.get("matches", 0),
            points=row.get("points", 0),
        )
        db.session.add(result)

    if not _safe_commit():
        return None

    return group_results


def finalize_match(match_id: int) -> Optional[Match]:
    """
    Determine winner based on current totals and mark the match complete.
    If tied, leaves winner unset (can be resolved by overtime or manual override).
    """
    match = Match.query.get(match_id)
    if not match:
        return None

    red = match.red_score or 0
    blue = match.blue_score or 0

    if red > blue:
        match.winner_id = match.athlete_red_id
    elif blue > red:
        match.winner_id = match.athlete_blue_id
    else:
        match.winner_id = None  # tie — needs resolution

    match.status = "complete"

    if not _safe_commit():
        return None

    _persist_timer_event(match_id, "finalize_match", extra={
        "red_total": red,
        "blue_total": blue,
        "winner_id": match.winner_id,
        "status": match.status,
    })
    _safe_commit()

    update_results_for_group(match.group_id)
    return match


def advance_phase(match_id: int, next_phase: str) -> Optional[Match]:
    """
    Advance a match to the next phase (e.g., Quarterfinal, Semifinal, Overtime).
    Records a MatchEvent for audit. Uses Match.phase_level field.
    """
    match = Match.query.get(match_id)
    if not match:
        return None

    match.phase_level = next_phase

    if not _safe_commit():
        return None

    _persist_timer_event(match_id, "phase_advance", extra={"next_phase": next_phase})
    _safe_commit()

    return match


def reset_match_timer(match_id: int) -> Optional[Match]:
    """
    Record a timer reset action in MatchEvent (does not change scores).
    """
    match = Match.query.get(match_id)
    if not match:
        return None

    _persist_timer_event(match_id, "timer_reset")
    if not _safe_commit():
        return None
    return match


def pause_match_timer(match_id: int) -> Optional[Match]:
    """
    Record a timer pause action in MatchEvent.
    """
    match = Match.query.get(match_id)
    if not match:
        return None

    _persist_timer_event(match_id, "timer_pause")
    if not _safe_commit():
        return None
    return match


def start_match_timer(match_id: int) -> Optional[Match]:
    """
    Record a timer start action in MatchEvent.
    """
    match = Match.query.get(match_id)
    if not match:
        return None

    _persist_timer_event(match_id, "timer_start")
    if not _safe_commit():
        return None
    return match

"""
LOGA CMS - MatchEvent Model
Stores timeline events for matches (points, penalties, submissions, warnings, etc.)
"""

from extensions import db
from datetime import datetime

# Import related models explicitly to avoid registry errors
from modelsCMS.models import Match, Athlete


class MatchEvent(db.Model):
    __tablename__ = "match_events"

    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey("matches.id"), nullable=False)
    athlete_id = db.Column(db.Integer, db.ForeignKey("athletes.id"), nullable=True)

    time = db.Column(db.String(20), nullable=False)  # e.g. "02:15"
    description = db.Column(db.String(255), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # point, penalty, submission, warning, etc.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    match = db.relationship("Match", back_populates="events")
    athlete = db.relationship("Athlete", back_populates="events")

    def __repr__(self):
        return f"<MatchEvent {self.id} | Match {self.match_id} | {self.type} - {self.description}>"

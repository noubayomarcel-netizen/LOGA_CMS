"""
LOGA CMS - Database models
Defines Athlete, Group, GroupMember, Match, ScoreEvent, MatchEvent, Result, and init_db.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Athlete(db.Model):
    __tablename__ = "athletes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False, index=True)
    dob = db.Column(db.Date, nullable=True)
    weight_kg = db.Column(db.Float, nullable=False, index=True)
    sport = db.Column(db.String(50), nullable=False, index=True)
    level = db.Column(db.String(50), nullable=True, index=True)  # belt/award/grade
    waiver_signed = db.Column(db.Boolean, default=False)
    photo_path = db.Column(db.String(255), nullable=True)
    club = db.Column(db.String(120), nullable=True, index=True)
    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    events = db.relationship("MatchEvent", back_populates="athlete", cascade="all, delete-orphan")
    score_events = db.relationship("ScoreEvent", back_populates="athlete", cascade="all, delete-orphan")
    results = db.relationship("Result", back_populates="athlete", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Athlete id={self.id} name={self.name} sport={self.sport} level={self.level}>"


class Group(db.Model):
    __tablename__ = "groups"

    id = db.Column(db.Integer, primary_key=True)
    sport = db.Column(db.String(50), nullable=False, index=True)
    label = db.Column(db.String(120), nullable=False, index=True)
    comp_type = db.Column(db.String(20), default="round_robin", nullable=False)

    # Relationships
    members = db.relationship("GroupMember", backref="group", lazy="select", cascade="all, delete-orphan")
    matches = db.relationship("Match", backref="group", lazy="select", cascade="all, delete-orphan")
    results = db.relationship("Result", back_populates="group", lazy="select", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Group id={self.id} label={self.label} sport={self.sport} comp_type={self.comp_type}>"


class GroupMember(db.Model):
    __tablename__ = "group_members"

    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey("groups.id"), nullable=False, index=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey("athletes.id"), nullable=False, index=True)
    position = db.Column(db.Integer, default=0, index=True)

    athlete = db.relationship("Athlete", backref="group_members", lazy="joined")

    def __repr__(self):
        return f"<GroupMember id={self.id} athlete_id={self.athlete_id} group_id={self.group_id}>"


class Match(db.Model):
    __tablename__ = "matches"

    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey("groups.id"), nullable=False, index=True)
    round_name = db.Column(db.String(50), nullable=False)

    athlete_red_id = db.Column(db.Integer, db.ForeignKey("athletes.id"), nullable=True, index=True)
    athlete_blue_id = db.Column(db.Integer, db.ForeignKey("athletes.id"), nullable=True, index=True)
    winner_id = db.Column(db.Integer, db.ForeignKey("athletes.id"), nullable=True, index=True)

    status = db.Column(db.String(20), default="pending", nullable=False, index=True)
    order_index = db.Column(db.Integer, default=0, index=True)
    match_number = db.Column(db.Integer, nullable=True, index=True)
    phase_level = db.Column(db.String(50), nullable=True, index=True)

    red_score = db.Column(db.Integer, default=0)
    blue_score = db.Column(db.Integer, default=0)

    # Relationships
    athlete_red = db.relationship("Athlete", foreign_keys=[athlete_red_id], backref="matches_as_red", lazy="joined")
    athlete_blue = db.relationship("Athlete", foreign_keys=[athlete_blue_id], backref="matches_as_blue", lazy="joined")
    winner = db.relationship("Athlete", foreign_keys=[winner_id], backref="matches_won", lazy="joined")

    score_events = db.relationship("ScoreEvent", back_populates="match", lazy="select", cascade="all, delete-orphan")
    timer_events = db.relationship("MatchEvent", back_populates="match", lazy="select", cascade="all, delete-orphan")

    def __repr__(self):
        return (
            f"<Match id={self.id} round={self.round_name} "
            f"phase={self.phase_level} status={self.status} "
            f"red={self.athlete_red_id} blue={self.athlete_blue_id} winner={self.winner_id}>"
        )


class MatchEvent(db.Model):
    __tablename__ = "match_events"

    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey("matches.id"), nullable=False, index=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey("athletes.id"), nullable=True, index=True)

    # Flexible event payload (timeline or timer control)
    time = db.Column(db.String(20), nullable=True)          # e.g. "02:15"
    description = db.Column(db.String(255), nullable=True)  # free text
    type = db.Column(db.String(50), nullable=True)          # point, penalty, submission, warning...
    event = db.Column(db.String(50), nullable=True)         # start, pause, reset, phase
    extra = db.Column(db.JSON, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    match = db.relationship("Match", back_populates="timer_events")
    athlete = db.relationship("Athlete", back_populates="events")

    def __repr__(self):
        return f"<MatchEvent id={self.id} match={self.match_id} type={self.type} event={self.event}>"


class ScoreEvent(db.Model):
    __tablename__ = "score_events"

    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey("matches.id"), nullable=False, index=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey("athletes.id"), nullable=True, index=True)

    # Per-side aggregates
    points_red = db.Column(db.Integer, default=0)
    points_blue = db.Column(db.Integer, default=0)
    foul_red = db.Column(db.Integer, default=0)
    foul_blue = db.Column(db.Integer, default=0)

    # Per-athlete scoring event
    points = db.Column(db.Integer, default=0)
    foul = db.Column(db.Integer, default=0)
    phase = db.Column(db.String(50), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    match = db.relationship("Match", back_populates="score_events")
    athlete = db.relationship("Athlete", back_populates="score_events")

    def __repr__(self):
        return f"<ScoreEvent id={self.id} match={self.match_id} athlete={self.athlete_id} points={self.points} foul={self.foul}>"


class Result(db.Model):
    __tablename__ = "results"

    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey("groups.id"), nullable=False, index=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey("athletes.id"), nullable=False, index=True)

    rank = db.Column(db.Integer, nullable=False)           # final standing
    medal = db.Column(db.String(20), nullable=True)        # Gold, Silver, Bronze
    wins = db.Column(db.Integer, default=0)
    losses = db.Column(db.Integer, default=0)
    matches = db.Column(db.Integer, default=0)
    points = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    athlete = db.relationship("Athlete", back_populates="results")
    group = db.relationship("Group", back_populates="results")

    def __repr__(self):
        return f"<Result id={self.id} group={self.group_id} athlete={self.athlete_id} rank={self.rank} medal={self.medal}>"


def init_db(app):
    """Initialize database and create all tables."""
    db.init_app(app)
    with app.app_context():
        db.create_all()

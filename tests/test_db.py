"""
Basic database verification tests for LOGA CMS.
Checks that all tables exist and simple inserts/queries work.
"""

import pytest
from flask import Flask
from extensions import db
from modelsCMS.models import Athlete, Group, Match, MatchEvent, ScoreEvent, Result


@pytest.fixture(scope="module")
def test_app():
    """Create a Flask app with in-memory SQLite for testing."""
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


def test_tables_exist(test_app):
    """Ensure all expected tables are present in metadata."""
    tables = db.Model.metadata.tables.keys()
    expected = {
        "athletes",
        "groups",
        "group_members",
        "matches",
        "match_events",
        "score_events",
        "results",
    }
    assert expected.issubset(set(tables))


def test_insert_and_query(test_app):
    """Insert sample records and verify relationships."""
    with test_app.app_context():
        # Create athlete
        athlete = Athlete(name="Test Athlete", sport="BJJ", weight_kg=70)
        db.session.add(athlete)

        # Create group
        group = Group(sport="BJJ", label="Lightweight", comp_type="round_robin")
        db.session.add(group)

        # Create match
        match = Match(group=group, round_name="Quarterfinal", athlete_red=athlete)
        db.session.add(match)

        # Create match event
        event = MatchEvent(match=match, athlete=athlete, time="01:30",
                           description="Takedown", type="point")
        db.session.add(event)

        # Create score event
        score_event = ScoreEvent(match=match, athlete=athlete,
                                 points=2, foul=0, phase="Quarterfinal")
        db.session.add(score_event)

        # Create result
        result = Result(group=group, athlete=athlete,
                        rank=1, medal="Gold", wins=1, losses=0, matches=1, points=2)
        db.session.add(result)

        db.session.commit()

        # Query back
        assert Athlete.query.count() == 1
        assert Group.query.count() == 1
        assert Match.query.count() == 1
        assert MatchEvent.query.count() == 1
        assert ScoreEvent.query.count() == 1
        assert Result.query.count() == 1

        # Relationship checks
        assert match.timer_events[0].description == "Takedown"
        assert athlete.events[0].type == "point"
        assert match.score_events[0].points == 2
        assert athlete.score_events[0].phase == "Quarterfinal"
        assert athlete.results[0].medal == "Gold"
        assert group.results[0].rank == 1

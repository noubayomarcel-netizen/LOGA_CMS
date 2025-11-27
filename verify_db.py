from app import app
from extensions import db
from modelsCMS.match_event import MatchEvent

with app.app_context():
    print("Tables:", db.inspect(db.engine).get_table_names())

    e = MatchEvent(match_id=1, time="00:30", description="Test event", type="point")
    db.session.add(e)
    db.session.commit()

    print("Events:", MatchEvent.query.all())

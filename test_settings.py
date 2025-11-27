"""
LOGA CMS quick test script for settings CRUD
"""

from app import create_app
from extensions import db
from modelsCMS.settings import Setting

app = create_app()

with app.app_context():
    # Insert a new setting
    s = Setting(key="theme", value="dark")
    db.session.add(s)
    db.session.commit()
    print("Inserted setting:", s)

    # List all settings
    print("All settings:", Setting.query.all())

    # Update the setting
    s.value = "light"
    db.session.commit()
    print("Updated setting:", Setting.query.all())

    # Delete the setting
    db.session.delete(s)
    db.session.commit()
    print("After delete:", Setting.query.all())

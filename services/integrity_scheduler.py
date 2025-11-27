"""
LOGA CMS - Integrity Scheduler (services/integrity_scheduler.py)
Runs periodic integrity checks in the background and logs issues.
Supports APScheduler or Celery integration.
"""

import logging
from apscheduler.schedulers.background import BackgroundScheduler
from services.integrity import check_integrity

# Configure logging
logger = logging.getLogger("integrity_scheduler")
logger.setLevel(logging.INFO)

def run_integrity_check():
    """Run integrity check and log results."""
    status = check_integrity()
    logger.info("Integrity Check Results: %s", status)

    # Log warnings/errors explicitly
    for key, value in status.items():
        if value == "warning":
            logger.warning("Integrity warning in %s subsystem", key)
        elif value == "error":
            logger.error("Integrity error in %s subsystem", key)

def start_scheduler(app):
    """
    Start background scheduler tied to Flask app lifecycle.
    Runs integrity check every 10 minutes.
    """
    scheduler = BackgroundScheduler()
    scheduler.add_job(run_integrity_check, "interval", minutes=10)
    scheduler.start()

    # Shut down scheduler when app stops
    @app.teardown_appcontext
    def shutdown_scheduler(exception=None):
        scheduler.shutdown()

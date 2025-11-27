"""
LOGA CMS - Main Application Entry Point
Initializes Flask app, loads configuration, registers blueprints, sets up extensions,
and injects global context (year + integrity diagnostics).
"""

from datetime import datetime, timezone
from flask import Flask, render_template, send_from_directory
from extensions import db, migrate
from configCMS import ConfigCMS
from services.diagnostics import compute_integrity  # ✅ diagnostics service
from services.broadcast import broadcast_match_update  # ✅ moved to services module
import os

# Import blueprints (except referee, which comes after broadcast import)
from blueprints.home import bp as home_bp
from blueprints.registration import bp as registration_bp
from blueprints.grouping import bp as grouping_bp
from blueprints.brackets import bp as brackets_bp
from blueprints.matches import bp as matches_bp
from blueprints.score import bp as score_bp
from blueprints.results import bp as results_bp
# Optional additional modules
# from blueprints.export import bp as export_bp
# from blueprints.settings import bp as settings_bp
# from blueprints.monitor import bp as monitor_bp

# Import referee blueprint AFTER broadcast is available
from blueprints.referee import bp as referee_bp


def create_app():
    """Application factory for LOGA CMS."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
        instance_relative_config=True
    )

    # ✅ Load configuration
    app.config.from_object(ConfigCMS)
    app.config.from_pyfile("config.py", silent=True)  # optional instance config

    # ✅ Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # ✅ Register blueprints
    app.register_blueprint(home_bp)
    app.register_blueprint(registration_bp, url_prefix="/registration")
    app.register_blueprint(grouping_bp, url_prefix="/grouping")
    app.register_blueprint(brackets_bp, url_prefix="/brackets")
    app.register_blueprint(matches_bp, url_prefix="/matches")
    app.register_blueprint(score_bp, url_prefix="/score")
    app.register_blueprint(results_bp, url_prefix="/results")
    app.register_blueprint(referee_bp, url_prefix="/referee")
    # app.register_blueprint(export_bp, url_prefix="/export")
    # app.register_blueprint(settings_bp, url_prefix="/settings")
    # app.register_blueprint(monitor_bp, url_prefix="/monitor")

    # ✅ Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("errors/500.html"), 500

    # ✅ Context processor: inject year + integrity diagnostics
    @app.context_processor
    def inject_globals():
        return {
            "current_year": datetime.now(timezone.utc).year,
            "integrity": compute_integrity()
        }

    # ✅ Favicon handler
    @app.route('/favicon.ico')
    def favicon():
        return send_from_directory(
            os.path.join(app.root_path, 'static'),
            'favicon.ico',
            mimetype='image/vnd.microsoft.icon'
        )

    return app


# Expose app globally
app = create_app()

if __name__ == "__main__":
    print("\n=== Registered Endpoints in LOGA CMS ===")
    for rule in app.url_map.iter_rules():
        print(f"Endpoint: {rule.endpoint:30s} | URL: {rule}")
    print("========================================\n")

    # ✅ Print integrity diagnostics at startup
    print("=== Integrity Diagnostics ===")
    print(compute_integrity())
    print("=============================\n")

    # Run development server
    app.run(debug=True, host="0.0.0.0", port=5000)

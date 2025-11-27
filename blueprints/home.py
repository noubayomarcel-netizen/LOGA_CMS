"""
LOGA CMS - Home Blueprint (blueprints/home.py)
Handles dashboard redirect and rendering of the LOGA CMS home page.
"""

from flask import Blueprint, render_template, redirect, url_for, flash
import logging

# ✅ Blueprint setup
bp = Blueprint(
    "home",
    __name__,
    url_prefix="/",
    template_folder="../templates/home"
)


@bp.route("/")
def root_redirect():
    """
    Redirect root URL to the CMS home dashboard.
    """
    return redirect(url_for("home.home_page"))


@bp.route("/home")
def home_page():
    """
    Render the home page of LOGA CMS.
    """
    try:
        return render_template("homeCMS.html")
    except Exception as e:
        # Defensive fallback if template is missing or fails
        logging.error(f"Error rendering home page: {e}")
        flash(f"Error rendering home page: {e}", "danger")
        return "<h1>LOGA CMS</h1><p>Home page could not be loaded.</p>"

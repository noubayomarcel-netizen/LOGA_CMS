"""
LOGA CMS - Flag Utilities
Provides helper functions to resolve flag URLs for athletes.
"""

from flask import url_for

def get_flag_url(country_code: str) -> str | None:
    """
    Resolve the static URL for a flag image given an ISO alpha-2 code.
    Example: "CM" -> /static/flags/cm.png
    """
    if not country_code:
        return None
    return url_for("static", filename=f"flags/{country_code.lower()}.png")

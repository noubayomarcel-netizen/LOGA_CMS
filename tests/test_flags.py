"""
LOGA CMS - Unit Tests for Flag Utilities
Validates that get_flag_url resolves correct static paths.
"""

import pytest
from flask import Flask
from utils.flags import get_flag_url

@pytest.fixture
def app():
    app = Flask(__name__, static_folder="static")
    app.testing = True
    return app

def test_get_flag_url_valid(app):
    with app.test_request_context():
        url = get_flag_url("CM")
        assert url.endswith("/static/flags/cm.png")

def test_get_flag_url_lowercase(app):
    with app.test_request_context():
        url = get_flag_url("us")
        assert url.endswith("/static/flags/us.png")

def test_get_flag_url_none(app):
    with app.test_request_context():
        url = get_flag_url(None)
        assert url is None

def test_get_flag_url_empty(app):
    with app.test_request_context():
        url = get_flag_url("")
        assert url is None

"""Pytest fixtures for SmartEats backend."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_ROOT))
os.chdir(BACKEND_ROOT)

# Must run before any `import app...` (test modules import app.ml.* at collection time).
os.environ["DATABASE_URL"] = "sqlite:///:memory:"


@pytest.fixture
def app():
    """Fresh schema per test function (in-memory SQLite via DATABASE_URL above)."""
    from app import create_app
    from app.extensions import db

    application = create_app("development")
    application.config["TESTING"] = True

    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()

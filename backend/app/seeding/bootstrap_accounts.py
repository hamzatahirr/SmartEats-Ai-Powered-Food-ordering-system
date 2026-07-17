"""
Shared helpers for optional demo / admin accounts (development).

Flask-SQLAlchemy resolves ``sqlite:///smarteats.db`` under the app instance folder
(see flask_sqlalchemy.extension). ML seeding alone does not create an admin; this
module restores the same admin as ``flask seed-db`` when missing.
"""

from __future__ import annotations

import os


def ensure_default_admin_user() -> bool:
    """
    Create admin@smarteats.com / admin123 if no user with that email exists.

    Returns:
        True if a new admin row was inserted, False if one already existed.
    """
    if os.getenv("FLASK_ENV", "development").lower() == "production":
        return False

    from app.extensions import db
    from app.models import User

    email = "admin@smarteats.com"
    if User.query.filter_by(email=email).first():
        return False

    admin = User(
        username="admin",
        email=email,
        role="admin",
        first_name="Admin",
        last_name="User",
        is_active=True,
        profile_completed=True,
    )
    admin.password = "admin123"
    db.session.add(admin)
    db.session.commit()
    return True

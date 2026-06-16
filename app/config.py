"""Application configuration.

Reads a handful of settings from the environment so the app can run both
locally (SQLite file) and in Docker without code changes.
"""

from __future__ import annotations

import os


class Settings:
    """Tiny settings holder (no external dependency needed for this)."""

    #: SQLAlchemy database URL. Defaults to a local SQLite file.
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./app.db")

    #: Lock an account after this many consecutive failed login attempts.
    max_failed_logins: int = int(os.getenv("MAX_FAILED_LOGINS", "3"))


settings = Settings()

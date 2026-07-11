"""
Application configuration.

By default the app runs on SQLite so it works out of the box with zero setup.
To use MySQL in production, set the DATABASE_URL environment variable, e.g.:

    export DATABASE_URL="mysql+pymysql://optiload_user:password@localhost:3306/optiload_db"

and make sure the schema in database/schema.sql has been applied (or let
SQLAlchemy create the tables for you via `flask --app run.py shell` ->
`db.create_all()`, which run.py already does on first launch).
"""

import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'optiload.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    JSON_SORT_KEYS = False


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}

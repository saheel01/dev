"""Application factory for the DevOps bootcamp 3-tier app.

This is the APPLICATION tier. It talks to the DATA tier (Postgres) over the
network and is fronted by the WEB tier (nginx) in later days.
"""
import os
from flask import Flask

from .db import db


def create_app(config=None):
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-not-a-real-secret")

    # The data tier connection comes from the environment, never from code.
    db_url = os.environ.get("DATABASE_URL", "sqlite:///local.db")
    # SQLAlchemy expects "postgresql://", but some tools hand out "postgres://".
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if config:
        app.config.update(config)

    db.init_app(app)

    from .routes import bp
    app.register_blueprint(bp)

    # Create tables if they do not exist yet (idempotent). In production you
    # would use migrations; this keeps the "run it by hand" lab simple.
    with app.app_context():
        db.create_all()

    return app

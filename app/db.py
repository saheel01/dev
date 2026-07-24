"""Shared SQLAlchemy instance (imported by the app factory and the models)."""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

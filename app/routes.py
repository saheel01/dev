"""HTTP routes for the guestbook app.

Endpoints:
  GET  /              HTML page: list entries + a form to add one
  POST /entries       add a guestbook entry, then redirect back to /
  GET  /api/entries   JSON list of entries (used by tests and the API demo)
  GET  /healthz       health check (used for container healthchecks + monitoring)
"""
from flask import (
    Blueprint, render_template, request, redirect, url_for, jsonify,
)
from sqlalchemy import text

from .db import db
from .models import Entry

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    entries = Entry.query.order_by(Entry.created_at.desc()).all()
    return render_template("index.html", entries=entries)


@bp.post("/entries")
def add_entry():
    name = (request.form.get("name") or "").strip()
    message = (request.form.get("message") or "").strip()
    if name and message:
        db.session.add(Entry(name=name[:80], message=message[:280]))
        db.session.commit()
    return redirect(url_for("main.index"))


@bp.get("/api/entries")
def api_entries():
    entries = Entry.query.order_by(Entry.created_at.desc()).all()
    return jsonify([e.to_dict() for e in entries])


@bp.get("/healthz")
def healthz():
    db_ok = True
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    payload = {"status": "ok" if db_ok else "degraded",
               "db": "ok" if db_ok else "down"}
    return jsonify(payload), (200 if db_ok else 503)

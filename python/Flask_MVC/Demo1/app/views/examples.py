"""A complete create/list/read blueprint with bounded cursor pagination."""

import sqlite3

from flask import Blueprint, abort, current_app, jsonify, request, url_for
from werkzeug.exceptions import UnsupportedMediaType

from app.example_db import connection
from app.models import ExampleModel

examples = Blueprint("examples", __name__, url_prefix="/api/examples")
MAX_ID = 2**63 - 1


def _serialize(row):
    return ExampleModel(row["id"], row["name"]).to_dict()


def _bounded(name, default, low, high):
    raw = request.args.get(name, str(default))
    if not raw.isascii() or not raw.isdigit() or len(raw) > 19 or not low <= int(raw) <= high:
        abort(400, description=f"Invalid {name}")
    return int(raw)


@examples.get("")
def page():
    after = _bounded("after", 0, 0, MAX_ID)
    limit = _bounded("limit", 20, 1, 100)
    rows = connection().execute(
        "SELECT id, name FROM examples WHERE id > ? ORDER BY id LIMIT ?", (after, limit + 1)
    ).fetchall()
    return jsonify(items=[_serialize(row) for row in rows[:limit]],
                   next_after=rows[limit - 1]["id"] if len(rows) > limit else None)


@examples.get("/<item_id>")
def detail(item_id):
    if not item_id.isascii() or not item_id.isdigit() or len(item_id) > 19 or int(item_id) > MAX_ID:
        abort(404)
    row = connection().execute(
        "SELECT id, name FROM examples WHERE id = ?", (int(item_id),)
    ).fetchone()
    if row is None:
        abort(404)
    return jsonify(_serialize(row))


@examples.post("")
def create():
    data = request.get_json()
    name = data.get("name") if isinstance(data, dict) else None
    if not isinstance(name, str) or set(data) != {"name"}:
        return jsonify(error="Expected a single string field named 'name'"), 422
    name = name.strip()
    if not 1 <= len(name) <= 80 or not name.isprintable():
        return jsonify(error="Use 1 to 80 printable characters"), 422

    db = connection()
    try:
        with db:
            item_id = db.execute("INSERT INTO examples(name) VALUES (?)", (name,)).lastrowid
    except sqlite3.IntegrityError:
        return jsonify(error="Name already exists"), 409
    return (jsonify(ExampleModel(item_id, name).to_dict()), 201,
            {"Location": url_for(".detail", item_id=item_id)})


@examples.errorhandler(UnsupportedMediaType)
def wrong_type(error):
    return jsonify(error="Expected application/json"), 415


@examples.errorhandler(sqlite3.OperationalError)
def unavailable(error):
    current_app.logger.warning("Example database is unavailable", exc_info=True)
    return jsonify(error="Example database unavailable"), 503

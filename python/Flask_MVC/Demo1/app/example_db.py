"""An opt-in SQLite extension for the local example only."""

import sqlite3
from pathlib import Path

import click
from flask import current_app, g


def _path():
    return Path(current_app.config["EXAMPLE_DB"]).expanduser().resolve()


def connection() -> sqlite3.Connection:
    # Only the CLI may create the file. Request handlers require an existing DB.
    if "example_connection" not in g:
        db = sqlite3.connect(_path().as_uri() + "?mode=rw", uri=True, timeout=2)
        db.row_factory = sqlite3.Row
        g.example_connection = db
    return g.example_connection


def _close(error=None):
    db = g.pop("example_connection", None)
    if db is not None:
        db.close()


def init_app(app):
    app.teardown_appcontext(_close)

    @app.cli.command("init-example-db")
    def initialize():
        """Create the examples table without dropping any previous rows."""
        path = _path()
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path, timeout=2)
        try:
            with db:
                db.execute("""CREATE TABLE IF NOT EXISTS examples (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE CHECK(length(name) BETWEEN 1 AND 80)
                )""")
        finally:
            db.close()
        click.echo("Example database ready")

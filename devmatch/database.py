"""One schema for local SQLite and hosted PostgreSQL."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import current_app

SCHEMA = Path(__file__).with_name("schema.sql").read_text()


class Postgres:
    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, params=()):
        return self.connection.execute(sql.replace("?", "%s"), params)


@contextmanager
def database():
    url = current_app.config.get("DATABASE_URL")
    if url:
        import psycopg
        from psycopg.rows import dict_row

        with psycopg.connect(url, row_factory=dict_row, connect_timeout=8) as conn:
            if not current_app.extensions.get("schema_ready"):
                conn.execute("SELECT pg_advisory_xact_lock(7382984)")
                conn.execute(
                    SCHEMA.replace(
                        "INTEGER PRIMARY KEY AUTOINCREMENT", "BIGSERIAL PRIMARY KEY"
                    ).replace("INTEGER", "BIGINT")
                )
                conn.commit()
                current_app.extensions["schema_ready"] = True
            yield Postgres(conn)
        return
    path = current_app.config["DATABASE_PATH"]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA)
        with conn:
            yield conn
    finally:
        conn.close()

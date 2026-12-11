import os
import sqlite3

from flask import g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "jobtracker.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row             # rows can be read like dicts: row["name"]
    conn.execute("PRAGMA foreign_keys = ON")   # SQLite ignores foreign keys unless this is on
    return conn


def get_db():
    """Return this request's connection, opening it the first time it's needed."""
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    """Drop and recreate every table, then load the sample data."""
    conn = connect()
    for filename in ("schema.sql", "seed.sql"):
        with open(os.path.join(BASE_DIR, filename)) as f:
            conn.executescript(f.read())
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Database reset: {DB_PATH}")

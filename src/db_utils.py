# src/db_utils.py
# Shared SQLite connection helpers — used by etl.py, analytics.py, insights.py
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "olist.db")


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    """
    Return a sqlite3 connection with:
      - foreign key enforcement ON
      - WAL journal mode for better concurrent read performance
    """
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


def execute_sql_file(conn: sqlite3.Connection, sql_path: str) -> None:
    """Read a .sql file and execute all statements in it."""
    with open(sql_path, "r", encoding="utf-8") as fh:
        sql = fh.read()
    conn.executescript(sql)

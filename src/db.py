# src/db.py
import sqlite3
from contextlib import contextmanager
import os

# allow dynamic override
DB_PATH = os.getenv("LIBRARY_DB_PATH", os.path.join("data", "library.db"))

@contextmanager
def get_db_connection():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

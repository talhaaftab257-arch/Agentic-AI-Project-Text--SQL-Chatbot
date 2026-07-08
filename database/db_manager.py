import sqlite3
import os

DB_NAME = os.getenv("DB_PATH", "analytics.db")

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def execute_query(query: str, params: tuple = ()):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

def init_db(schema_sql: str):
    with get_connection() as conn:
        conn.executescript(schema_sql)
        conn.commit()

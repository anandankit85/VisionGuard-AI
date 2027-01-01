import sqlite3
from contextlib import contextmanager
from .config import DB_PATH

@contextmanager
def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_name TEXT NOT NULL,
            timestamp_seconds REAL NOT NULL,
            label TEXT NOT NULL,
            confidence REAL NOT NULL,
            description TEXT NOT NULL,
            model_version TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")

def insert_event(video_name, timestamp_seconds, label, confidence, description, model_version):
    with connect() as con:
        cur = con.execute("INSERT INTO events(video_name,timestamp_seconds,label,confidence,description,model_version) VALUES(?,?,?,?,?,?)",
            (video_name, timestamp_seconds, label, confidence, description, model_version))
        return cur.lastrowid

def list_events(limit=200):
    with connect() as con:
        rows = con.execute("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

def search_events(query, limit=50):
    with connect() as con:
        rows = con.execute("SELECT * FROM events WHERE description LIKE ? OR label LIKE ? ORDER BY id DESC LIMIT ?",
            (f"%{query}%", f"%{query}%", limit)).fetchall()
        return [dict(row) for row in rows]

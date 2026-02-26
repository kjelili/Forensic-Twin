import sqlite3
from pathlib import Path

DB_PATH = Path("storage") / "data.db"

SCHEMA = [
"""CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    stored_path TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    md5 TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    uploaded_at TEXT NOT NULL,
    notes TEXT
);""",
"""CREATE TABLE IF NOT EXISTS twins (
    id TEXT PRIMARY KEY,
    evidence_id TEXT NOT NULL,
    os_image TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_snapshot_at TEXT,
    FOREIGN KEY(evidence_id) REFERENCES evidence(id)
);""",
"""CREATE TABLE IF NOT EXISTS events (
    id TEXT PRIMARY KEY,
    twin_id TEXT NOT NULL,
    ts TEXT NOT NULL,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    detail TEXT NOT NULL,
    FOREIGN KEY(twin_id) REFERENCES twins(id)
);""",
"""CREATE TABLE IF NOT EXISTS notes (
    id TEXT PRIMARY KEY,
    twin_id TEXT NOT NULL,
    author TEXT NOT NULL,
    ts TEXT NOT NULL,
    text TEXT NOT NULL,
    FOREIGN KEY(twin_id) REFERENCES twins(id)
);"""
]

def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    for stmt in SCHEMA:
        cur.execute(stmt)
    conn.commit()
    conn.close()

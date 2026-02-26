from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from src.db.database import get_conn

VALID_OS_IMAGES = [
    "Windows 11 (Golden)",
    "Windows 10 (Golden)",
    "Ubuntu 22.04 (Golden)",
    "Kali Linux (Golden)",
    "macOS (Golden) [placeholder]",
    "Android (Golden) [placeholder]",
]

def _now():
    return datetime.now(timezone.utc).isoformat()

def create_twin(evidence_id: str, os_image: str) -> Dict[str, Any]:
    twin_id = str(uuid.uuid4())
    conn = get_conn()
    conn.execute(
        """INSERT INTO twins (id, evidence_id, os_image, status, created_at, last_snapshot_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (twin_id, evidence_id, os_image, "STOPPED", _now(), None),
    )
    conn.commit()
    conn.close()
    add_event(twin_id, "twin_created", "INFO", f"Twin created using OS image: {os_image}")
    return get_twin(twin_id)

def list_twins(evidence_id: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_conn()
    if evidence_id:
        rows = conn.execute(
            "SELECT * FROM twins WHERE evidence_id=? ORDER BY created_at DESC", (evidence_id,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM twins ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_twin(twin_id: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM twins WHERE id=?", (twin_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def set_status(twin_id: str, status: str, detail: str):
    conn = get_conn()
    conn.execute("UPDATE twins SET status=? WHERE id=?", (status, twin_id))
    conn.commit()
    conn.close()
    add_event(twin_id, f"twin_{status.lower()}", "INFO", detail)

def snapshot(twin_id: str, label: str = "pre-exec"):
    conn = get_conn()
    conn.execute("UPDATE twins SET last_snapshot_at=? WHERE id=?", (_now(), twin_id))
    conn.commit()
    conn.close()
    add_event(twin_id, "snapshot", "INFO", f"Snapshot captured: {label}")

def reset_to_snapshot(twin_id: str):
    add_event(twin_id, "reset", "WARN", "Reset twin to last snapshot (simulated).")

def add_event(twin_id: str, event_type: str, severity: str, detail: str):
    event_id = str(uuid.uuid4())
    conn = get_conn()
    conn.execute(
        """INSERT INTO events (id, twin_id, ts, event_type, severity, detail)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (event_id, twin_id, _now(), event_type, severity, detail),
    )
    conn.commit()
    conn.close()

def list_events(twin_id: str, limit: int = 200) -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM events WHERE twin_id=? ORDER BY ts DESC LIMIT ?", (twin_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_note(twin_id: str, author: str, text: str):
    note_id = str(uuid.uuid4())
    conn = get_conn()
    conn.execute(
        """INSERT INTO notes (id, twin_id, author, ts, text)
           VALUES (?, ?, ?, ?, ?)""",
        (note_id, twin_id, author, _now(), text),
    )
    conn.commit()
    conn.close()
    add_event(twin_id, "analyst_note", "INFO", f"Note added by {author}.")

def list_notes(twin_id: str) -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM notes WHERE twin_id=? ORDER BY ts DESC", (twin_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

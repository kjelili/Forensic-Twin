from __future__ import annotations
import uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List

from src.db.database import get_conn
from src.services.utils import compute_hashes

EVIDENCE_DIR = Path("storage") / "evidence"

def ingest_file(uploaded_file, notes: Optional[str] = None) -> Dict[str, Any]:
    """Store file to disk, compute hashes, and persist metadata."""
    evidence_id = str(uuid.uuid4())
    safe_name = uploaded_file.name.replace("/", "_").replace("\\", "_")
    stored_path = EVIDENCE_DIR / f"{evidence_id}__{safe_name}"
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    with stored_path.open("wb") as f:
        f.write(uploaded_file.getbuffer())

    sha256, md5 = compute_hashes(stored_path)
    size_bytes = stored_path.stat().st_size
    uploaded_at = datetime.now(timezone.utc).isoformat()

    conn = get_conn()
    conn.execute(
        """INSERT INTO evidence (id, filename, stored_path, sha256, md5, size_bytes, uploaded_at, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (evidence_id, safe_name, str(stored_path), sha256, md5, size_bytes, uploaded_at, notes),
    )
    conn.commit()
    conn.close()

    return {
        "id": evidence_id,
        "filename": safe_name,
        "stored_path": str(stored_path),
        "sha256": sha256,
        "md5": md5,
        "size_bytes": size_bytes,
        "uploaded_at": uploaded_at,
        "notes": notes,
    }

def list_evidence() -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM evidence ORDER BY uploaded_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_evidence(evidence_id: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM evidence WHERE id=?", (evidence_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

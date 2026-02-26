from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List
import json
import uuid

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from src.services.evidence import get_evidence
from src.services.twin import get_twin, list_events, list_notes

REPORTS_DIR = Path("storage") / "reports"

def _now():
    return datetime.now(timezone.utc).isoformat()

def build_report(twin_id: str) -> Dict[str, Any]:
    twin = get_twin(twin_id)
    if not twin:
        raise ValueError("Twin not found")
    evidence = get_evidence(twin["evidence_id"])
    events = list_events(twin_id, limit=500)[::-1]  # oldest->newest
    notes = list_notes(twin_id)[::-1]

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_id = str(uuid.uuid4())
    pdf_path = REPORTS_DIR / f"report__{report_id}.pdf"
    json_path = REPORTS_DIR / f"report__{report_id}.json"

    payload = {
        "report_id": report_id,
        "created_at": _now(),
        "twin": twin,
        "evidence": evidence,
        "events": events,
        "notes": notes,
        "integrity": {
            "sha256": evidence["sha256"] if evidence else None,
            "md5": evidence["md5"] if evidence else None,
        }
    }

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    _write_pdf(pdf_path, payload)

    return {
        "report_id": report_id,
        "created_at": payload["created_at"],
        "pdf_path": str(pdf_path),
        "json_path": str(json_path),
    }

def _write_pdf(path: Path, payload: Dict[str, Any]):
    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    y = height - 48

    def line(txt, size=11, gap=14):
        nonlocal y
        if y < 60:
            c.showPage()
            y = height - 48
        c.setFont("Helvetica", size)
        c.drawString(48, y, txt[:120])
        y -= gap

    line("Forensic Twin - Court-Ready Report (Demo)", 16, 22)
    line(f"Report ID: {payload['report_id']}", 11)
    line(f"Created (UTC): {payload['created_at']}", 11)
    line(" ")
    ev = payload.get("evidence") or {}
    line("Evidence Summary", 13, 18)
    line(f"Evidence ID: {ev.get('id')}")
    line(f"Filename: {ev.get('filename')}")
    line(f"Size (bytes): {ev.get('size_bytes')}")
    line(f"Uploaded (UTC): {ev.get('uploaded_at')}")
    line(f"SHA-256: {ev.get('sha256')}", 9, 12)
    line(f"MD5: {ev.get('md5')}", 9, 12)
    line(" ")
    twin = payload.get("twin") or {}
    line("Twin Summary", 13, 18)
    line(f"Twin ID: {twin.get('id')}")
    line(f"OS Image: {twin.get('os_image')}")
    line(f"Status: {twin.get('status')}")
    line(f"Created (UTC): {twin.get('created_at')}")
    line(f"Last Snapshot (UTC): {twin.get('last_snapshot_at')}")
    line(" ")
    line("Chronological Activity Log", 13, 18)
    for e in payload.get("events", []):
        line(f"{e['ts']} | {e['severity']} | {e['event_type']} | {e['detail']}", 8, 10)

    if payload.get("notes"):
        line(" ")
        line("Analyst Notes", 13, 18)
        for n in payload.get("notes", []):
            line(f"{n['ts']} | {n['author']}: {n['text']}", 9, 12)

    c.showPage()
    c.save()

import streamlit as st
from src.db.database import init_db
from src.services.auth import require_password

st.set_page_config(page_title="Governance", page_icon="🛡️", layout="wide")
init_db()
require_password()

st.title("🛡️ Governance & Court-Readiness Checklist (MVP)")
st.caption("Use this to align the demo app to your FRD and plan the real sandbox integration.")

st.markdown("""
### Evidence integrity
- **SHA-256 + MD5** computed at ingestion (baseline integrity).
- Evidence stored by ID + filename; **original should be read-only/WORM** in production (S3 Object Lock / immutable storage).

### Digital Chain of Custody (DCoC)
- Every lifecycle action and analyst note becomes a timestamped event.
- Production hardening:
  - Periodic re-hash of VM state / artefacts.
  - Hash-chain / immutable ledger anchoring.
  - Dual authorization for destructive actions (delete, purge).

### Isolation & network protocol (production target)
- Per-twin isolated VLAN / SDN (no route to corp network).
- Honey-services to emulate DNS/HTTP/SMTP so malware reveals intent without reaching the internet.
- If live egress is required: forced proxy with high-logging + strict egress filtering.

### Anti-evasion & monitoring (production target)
- Prefer **VMI/agentless telemetry** to reduce anti-VM detection.
- Capture: process tree, file writes, registry, memory injections, DNS/HTTP attempts.
- Store logs in a tamper-evident store; use append-only semantics.

### Reporting
- Standardized PDF/JSON output including:
  - Evidence hashes
  - Timeline of events
  - Analyst notes / annotations
  - Environment metadata (OS image, snapshot IDs)
""")

st.info("This demo implements the *data structures and artefacts* needed for court-style reporting; swap the simulated twin engine for a real sandbox backend when you're ready.")

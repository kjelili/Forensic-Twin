import streamlit as st
from streamlit_autorefresh import st_autorefresh

from src.db.database import init_db
from src.services.auth import require_password
from src.services.evidence import list_evidence, get_evidence
from src.services.twin import (
    VALID_OS_IMAGES, create_twin, list_twins, get_twin,
    set_status, snapshot, reset_to_snapshot, add_event, list_events, add_note, list_notes
)
from src.services.reporting import build_report

st.set_page_config(page_title="Twins", page_icon="🧬", layout="wide")
init_db()
require_password()

st.title("🧬 Forensic Twin Orchestrator (Simulated)")
st.caption("Create and manage an isolated 'twin' per evidence item. Lifecycle actions emit events to the Observer log.")

evidence = list_evidence()
if not evidence:
    st.warning("Upload evidence first in the Ingest page.")
    st.stop()

evidence_map = {f"{e['filename']} ({e['id'][:8]})": e["id"] for e in evidence}
sel_label = st.selectbox("Select evidence", list(evidence_map.keys()))
evidence_id = evidence_map[sel_label]
ev = get_evidence(evidence_id)

st.subheader("Create a twin")
colA, colB = st.columns([2,1])
os_image = colA.selectbox("Golden image", VALID_OS_IMAGES)
if colB.button("Create", type="primary"):
    t = create_twin(evidence_id, os_image)
    st.success(f"Twin created: {t['id'][:8]}")

st.divider()
twins = list_twins(evidence_id)
if not twins:
    st.info("No twins for this evidence yet.")
    st.stop()

twin_map = {f"{t['id'][:8]} — {t['os_image']} — {t['status']}": t["id"] for t in twins}
twin_label = st.selectbox("Select twin", list(twin_map.keys()))
twin_id = twin_map[twin_label]
twin = get_twin(twin_id)

st.subheader("Lifecycle controls")
c1, c2, c3, c4 = st.columns(4)
if c1.button("Start ▶️"):
    set_status(twin_id, "RUNNING", "Twin started (simulated).")

if c2.button("Stop ⏹️"):
    set_status(twin_id, "STOPPED", "Twin stopped (simulated).")

if c3.button("Snapshot 📸"):
    snapshot(twin_id, label="manual")
if c4.button("Reset ↩️"):
    reset_to_snapshot(twin_id)

st.divider()
st.subheader("Observer log (auto-refresh)")
st_autorefresh(interval=2500, key="log_refresh")
events = list_events(twin_id, limit=100)
if not events:
    st.info("No events yet.")
else:
    for e in events:
        badge = "🟢" if e["severity"] == "INFO" else "🟠" if e["severity"] == "WARN" else "🔴"
        st.write(f"{badge} `{e['ts']}` **{e['event_type']}** — {e['detail']}")        

st.divider()
st.subheader("Collaboration: analyst notes")
with st.form("note_form", clear_on_submit=True):
    author = st.text_input("Author", value="Analyst")
    text = st.text_area("Note", placeholder="Observations, hypothesis, IOC candidates, etc.")
    submitted = st.form_submit_button("Add note")
    if submitted and text.strip():
        add_note(twin_id, author.strip() or "Analyst", text.strip())
        st.success("Note added.")

notes = list_notes(twin_id)
if notes:
    for n in notes[:20]:
        st.markdown(f"- `{n['ts']}` **{n['author']}**: {n['text']}")
else:
    st.caption("No notes yet.")

st.divider()
st.subheader("Automated reporting & export")
if st.button("Generate PDF + JSON report", type="primary"):
    rep = build_report(twin_id)
    st.success("Report generated.")
    with open(rep["pdf_path"], "rb") as f:
        st.download_button("Download PDF", data=f, file_name="forensic_twin_report.pdf", mime="application/pdf")
    with open(rep["json_path"], "rb") as f:
        st.download_button("Download JSON", data=f, file_name="forensic_twin_report.json", mime="application/json")

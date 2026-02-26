import streamlit as st
from src.db.database import init_db
from src.services.auth import require_password
from src.services.evidence import ingest_file, list_evidence

st.set_page_config(page_title="Ingest Evidence", page_icon="📥", layout="wide")
init_db()
require_password()

st.title("📥 Evidence Ingestion & Integrity")
st.caption("Upload a suspicious file / disk image. The app stores it read-only (local storage), computes SHA-256 + MD5, and writes metadata to SQLite.")

uploaded = st.file_uploader("Upload evidence", type=None)
notes = st.text_area("Notes (optional)", placeholder="Context, case ref, source, etc.")

if uploaded and st.button("Ingest & Hash", type="primary"):
    rec = ingest_file(uploaded, notes=notes.strip() or None)
    st.success("Evidence ingested.")
    st.json({k: rec[k] for k in ["id","filename","sha256","md5","size_bytes","uploaded_at"]})

st.divider()
st.subheader("Recent evidence")
items = list_evidence()
if not items:
    st.info("No evidence uploaded yet.")
else:
    for e in items[:25]:
        with st.expander(f"{e['filename']} — {e['uploaded_at']}"):
            st.code(e["id"])
            cols = st.columns(2)
            cols[0].write("**SHA-256**"); cols[0].code(e["sha256"])
            cols[1].write("**MD5**"); cols[1].code(e["md5"])
            st.write(f"Size: {e['size_bytes']} bytes")
            if e.get("notes"):
                st.write("Notes:"); st.write(e["notes"])

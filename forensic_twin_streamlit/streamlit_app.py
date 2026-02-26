import streamlit as st
from src.db.database import init_db
from src.services.auth import require_password

st.set_page_config(
    page_title="Forensic Twin (Demo)",
    page_icon="🧪",
    layout="wide",
)

init_db()
require_password()

st.title("🧪 Forensic Twin (Demo)")
st.caption("A Streamlit-ready demo app that implements evidence ingestion, chain-of-custody hashing, twin lifecycle (simulated), activity logs, and court-style report export.")

col1, col2 = st.columns([2,1], vertical_alignment="top")
with col1:
    st.markdown("""
**What this demo is (and isn't)**

- ✅ A deployable UI + data model that matches the FRD modules: ingestion/integrity, twin orchestrator, observer log, collaboration notes, reporting/export.
- ❌ Not a real VM sandbox. The 'twin' is simulated so you can validate product flows and data artefacts before integrating QEMU/KVM/Guacamole, etc.

Use the sidebar pages to upload evidence, create a twin, generate events/notes, and export a PDF/JSON report.
""")
with col2:
    st.info("Next integration step: replace simulated actions with calls to your backend orchestrator (FastAPI + Libvirt/Firecracker) while keeping the Streamlit UI unchanged.")

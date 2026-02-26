# Forensic Twin (Streamlit Demo)

A **deployable Streamlit web app** that implements the workflow described in the Forensic Twin FRD:
evidence ingestion + hashing, simulated twin lifecycle, observer log timeline, analyst notes, and
**court-style PDF/JSON report export**.

> This repo is intentionally a *demo/MVP UI* that can later be wired to a real sandbox backend (FastAPI + Libvirt/Firecracker + Guacamole/WebRTC).

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Optional password gate (recommended)

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
2. Set `APP_PASSWORD` to a strong value

On Streamlit Cloud, set `APP_PASSWORD` in **App secrets**.

## Deployment (Streamlit Cloud)

- Main file: `streamlit_app.py`
- Python version: any 3.10+
- Add app secrets: `APP_PASSWORD`

## Folder layout

- `streamlit_app.py` — landing page
- `pages/` — multipage UI
- `src/` — services + SQLite data model
- `storage/` — local persisted evidence + generated reports (use object storage in production)

## Next backend integration steps

- Replace `src/services/twin.py` actions with calls to a backend orchestrator (FastAPI).
- Emit real telemetry into `events` (syscalls, registry, network).
- Store evidence and reports in S3/WORM; anchor integrity hashes to an immutable ledger.

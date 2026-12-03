---
name: run-app
description: Start the AI Legal Assistant locally (FastAPI backend + Streamlit UI) and smoke-test upload and analysis. Use when the user wants to run, demo or manually test the app.
---

# Run the app locally

Prerequisites: `uv` is installed and `.env` exists with `GROQ_API_KEY` (copy `.env.example`; never print `.env`).

1. From the repo root: `uv sync`
2. API (terminal 1): `uv run uvicorn apps.api.main:app --reload --port 8000`
   - Health check: `curl http://localhost:8000/api/v1/health` returns `{"status":"ok"}`
   - Docs: http://localhost:8000/docs
3. UI (terminal 2): `uv run streamlit run apps/ui/app.py`, then open http://localhost:8501
4. Smoke test:
   - **Upload**: upload a small DOCX or PDF contract. Metadata comes back, and
     `data/processed/<document_id>.json` is created.
   - **Analyze**: click *Review whole contract*. The progress checklist fills in, then the summary,
     playbook table and findings appear. Ask a question below and check that it cites clauses.
   - **Reports**: download the Markdown report and click *Create redlined Word file*. Open the
     .docx in Word and check that the tracked changes and comments look right.
5. If a step fails, the job's error is shown in the UI. Full details are in the API terminal log.
   A missing `GROQ_API_KEY` returns 503.

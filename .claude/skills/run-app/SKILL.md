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
   - Upload a small DOCX or PDF contract on the Upload page. Metadata should come back, and
     `data/vector_db/index.faiss` should be updated.
   - On the Analyze page, ask "Identify termination risks". All three sections should return text
     that refers to the uploaded contract.
5. If the analysis mentions nothing from the contract, check that the upload was embedded
   (`DocumentService` → `EmbeddingService`) and that only intended documents are in `data/vector_db`.
   To reset, delete `data/vector_db` (with the user's OK) and re-upload.

The first run downloads the MiniLM embedding model (~90 MB) from HuggingFace.

# AI Legal Assistant

AI contract analysis: upload a contract (PDF/DOCX/XLSX), then three LLM agents report
**risks**, **obligations** and **compliance** issues, plus an executive-summary report.

## Stack
- **API:** FastAPI (`apps/api`), Pydantic v2, settings from `.env` via `apps/api/core/config.py`
- **LLM:** Groq `qwen/qwen3-32b` through `langchain-groq`
- **Retrieval:** chunking (`ai/chunking/legal_chunker.py`) → MiniLM embeddings → FAISS in `data/vector_db`
- **UI:** Streamlit (`apps/ui`), which calls the API at `http://localhost:8000/api/v1`
- **Package manager:** `uv` (Python ≥ 3.10)

## Commands (run from the repo root)
```bash
uv sync                                           # install deps
uv run uvicorn apps.api.main:app --reload         # API  → http://localhost:8000/docs
uv run streamlit run apps/ui/app.py               # UI   → http://localhost:8501
uv run pytest                                     # tests
uv run ruff check . && uv run ruff format .       # lint + format
```
Always run from the repo root: imports are `apps.api...`, and `.env` and `data/` are resolved
relative to the working directory. `python apps/api/main.py` from inside `apps/api` does not work.

## Request flow
```
POST /documents/upload → DocumentService → loader (pdf/docx/xlsx) → EmbeddingService
                       → chunk_legal_text → VectorStore (FAISS, data/vector_db)
                       → metadata_store.save_document (full text, data/processed/<id>.json)
POST /analysis/documents/{id}/jobs → background job (services/jobs.py); poll GET /jobs/{job_id} for
                       progress, then GET /analysis/documents/{id} for the saved result
POST /analysis/documents/{id} → (same work, blocking) ContractReviewService → LangGraph pipeline (ai/pipeline/graph.py):
                       extract_clauses → classify (type, parties, governing law)
                       → risk | obligation | compliance review (parallel, every clause, Pydantic output)
                         + missing_clauses + playbook_review → verify (drop findings whose quote isn't in the text)
                       → summarize (executive summary from verified findings only)
POST /redlines/documents/{id}/jobs → background job; then GET /redlines/documents/{id} downloads the .docx
POST /redlines/documents/{id} → (blocking) RedlineService: latest saved review → RedlineDrafter (LLM edits per clause,
                       anchored + verified) → utils/docx_redline (tracked changes + comments) → .docx
GET/PUT/DELETE /playbook → view, save or reset the company playbook (standard + fallback positions)
POST /analysis/        → (legacy, question-based) AnalysisService → agents on top-k chunks → Groq
POST /reports/generate → ReportService → AnalysisService + executive summary → LegalReport
```

## Layout
| Path | What lives there |
|---|---|
| `apps/api/api/v1/routes/` | HTTP routes only. Keep them thin and call services |
| `apps/api/services/` | Business logic; `jobs.py` runs slow work in a background thread pool with progress (in memory: lost on restart, results are on disk) |
| `apps/api/ai/pipeline/` | Agent pipeline: `graph.py` (LangGraph), `review_agent.py`, `contract_steps.py` (classifier, missing clauses, summary), `playbook_reviewer.py`, `redline_drafter.py`, `verifier.py` |
| `apps/api/ai/agents/` | Legacy question-based agents, subclassing `BaseLegalAgent` |
| `apps/api/ai/prompts/` | Prompt templates, one module per agent |
| `apps/api/models/` | Pydantic models for API input and output |
| `apps/api/db/` | Vector store (FAISS), `metadata_store.py` (document text, latest review, original upload by id), `playbook_store.py` |
| `apps/api/playbooks/` | Built-in default playbook (JSON). A user's saved playbook lives in `data/playbook.json` |
| `apps/api/utils/docx_redline.py` | Writes Word tracked changes (`w:ins`/`w:del`) and comments; `text_utils.find_span` locates quotes |
| `apps/api/core/llm.py` | Shared `get_llm()` client. Use it instead of building `ChatGroq` per request |
| `apps/ui/components/` | Shared Streamlit views; `report_markdown.py` has `md_escape` for any model/contract text shown as Markdown |
| `tests/` | pytest. Mirrors `apps/api` (`tests/services`, `tests/ai`, …); `tests/ui` uses Streamlit `AppTest` |

## Rules
- **Never read, print or commit `.env`.** Secrets come from `.env` (template: `.env.example`).
- **Never commit runtime data:** `data/uploads/`, `data/vector_db/`, `data/processed/`, `data/playbook.json`.
- **Mock LLM and embedding calls in tests.** Tests must run offline and must not need a Groq key.
- **New agent = agent + prompt + schema + test + wiring.** Use the `new-legal-agent` skill.
- LLM output that the code consumes should be validated with a Pydantic model, not passed on as a raw string.
- Contract text and anything the model wrote from it is untrusted: fence it in prompts
  (`<contract>`, `<profile>`, `<findings>`, with tags stripped) and pass it through `md_escape` in the UI.
- Prefer one shared `VectorStore` and LLM client over building new ones per request.
- Use timezone-aware datetimes: `datetime.now(timezone.utc)`, not `datetime.utcnow()`.
- Commits follow Conventional Commits (`feat:`, `fix:`, `chore:`, `test:`, `docs:`, `refactor:`).
- Line endings: the repo stores LF and Windows checkouts use `core.autocrlf=true`. Don't mass-convert files.

## Working style
The main session plans and decides. Delegate to sub-agents in `.claude/agents/`:
- `code-reviewer`: review a diff before committing
- `test-writer`: add or extend pytest coverage for changed code
- `legal-prompt-engineer`: change or tune prompts in `ai/prompts/`
- `security-auditor`: uploads, deserialization, secrets and dependency risks

## Known gaps / roadmap
Done: clause-by-clause pipeline with structured output, citation verifier, classifier,
missing-clause detection, Indian-law compliance checks, playbook checks and executive summary
(`/analysis/documents/{id}`); redlined Word file with tracked changes (`/redlines/documents/{id}`);
both run as background jobs with live progress in the UI.
1. Legacy `/analysis/` and `/reports/generate` still use top-k retrieval over ALL documents and
   unparsed text. Move reports onto `ContractAnalysis` and retire the legacy agents.
2. Legacy agents rebuild vector stores and embedding models per request. Cache or remove them.
3. Next: contract-type-specific checklists, multiple named playbooks, keeping run-level
   formatting when redlining a paragraph (currently simplified to the first run's format).
4. Jobs are in-process and in-memory: fine for one local API process; a multi-worker
   deployment needs a shared queue (e.g. Redis + RQ/Celery).
5. Empty stubs: `core/security.py`, `models/query.py`,
   `ui/components/documents_viewer.py`.

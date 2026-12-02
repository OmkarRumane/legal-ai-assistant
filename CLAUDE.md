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
POST /analysis/        → AnalysisService → Risk / Obligation / Compliance agents
                       → BaseLegalAgent.retrieve_context (top-k) → prompt → Groq
POST /reports/generate → ReportService → AnalysisService + executive summary → LegalReport
```

## Layout
| Path | What lives there |
|---|---|
| `apps/api/api/v1/routes/` | HTTP routes only. Keep them thin and call services |
| `apps/api/services/` | Business logic |
| `apps/api/ai/agents/` | One class per agent, subclassing `BaseLegalAgent` |
| `apps/api/ai/prompts/` | Prompt templates, one module per agent |
| `apps/api/models/` | Pydantic models for API input and output |
| `apps/api/db/` | Vector store (FAISS). `metadata_store.py` is not implemented yet |
| `tests/` | pytest. Mirrors `apps/api` (`tests/services`, `tests/ai`, …) |

## Rules
- **Never read, print or commit `.env`.** Secrets come from `.env` (template: `.env.example`).
- **Never commit runtime data:** `data/uploads/`, `data/vector_db/`, `data/processed/`.
- **Mock LLM and embedding calls in tests.** Tests must run offline and must not need a Groq key.
- **New agent = agent + prompt + schema + test + wiring.** Use the `new-legal-agent` skill.
- LLM output that the code consumes should be validated with a Pydantic model, not passed on as a raw string.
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
1. Analysis is not scoped to one document: retrieval searches every indexed document. Add `document_id` filtering.
2. Agents read only the top-5 chunks. Move to clause-by-clause review of the whole contract.
3. Agent output is unparsed text. Enforce structured output with Pydantic schemas.
4. Each request rebuilds agents, vector stores and embedding models. Cache them as singletons.
5. Planned agentic pipeline (LangGraph): ingestion → classifier → clause extractor →
   risk/obligation/compliance in parallel → Indian-law and playbook checks → verifier → report.
6. Empty stubs: `core/security.py`, `db/metadata_store.py`, `models/query.py`,
   `utils/text_utils.py`, `ui/components/documents_viewer.py`.

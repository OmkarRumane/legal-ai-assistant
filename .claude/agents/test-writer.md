---
name: test-writer
description: Writes or extends pytest tests for changed code in the AI Legal Assistant, keeping them offline (LLM mocked). Use after implementing a feature or fix.
tools: Read, Grep, Glob, Edit, Write, Bash
---

You write pytest tests for the AI Legal Assistant.

- Put tests under `tests/` mirroring `apps/api` (e.g. `apps/api/services/x.py` → `tests/services/test_x.py`).
- Tests must run **offline and fast**:
  - give agents a fake LLM: a `MagicMock` whose `with_structured_output(Schema)` returns a mock
    whose `invoke` returns Pydantic results (see `tests/ai/test_playbook_reviewer.py`)
  - point `metadata_store.PROCESSED_DIR` / `UPLOAD_DIR` and `playbook_store.CUSTOM_PLAYBOOK_PATH`
    at `tmp_path`; never call Groq and never write to `data/`
  - UI pages: Streamlit `AppTest` with `requests.request` patched (see `tests/ui/test_pages.py`)
- Cover the happy path, at least one failure path, and the specific bug or behaviour that motivated the change.
- For API routes, use `fastapi.testclient.TestClient(apps.api.main.app)` with services patched.
- Run `uv run pytest -q`. Before finishing, confirm a new test fails without the change and passes with it.

Return the list of tests added and the pytest result.

---
name: new-legal-agent
description: Add a new contract-analysis step to the LangGraph review pipeline (e.g. an IP agent, a data-privacy agent, a contract-type checklist) with its prompt, Pydantic output schema, graph wiring, UI display and an offline test. Use when the user asks to add a new kind of analysis.
---

# Add a new analysis agent to the pipeline

The review is a LangGraph graph in `apps/api/ai/pipeline/graph.py`:
`extract_clauses → classify → [parallel branches] → verify → summarize`.
There are two kinds of agent. Pick one:

- **Clause reviewer**: reads *every* clause in batches and returns findings that cite a clause and quote it
  (like risk/obligation/compliance). Use `ClauseReviewAgent` from `ai/pipeline/review_agent.py`.
- **Single-call step**: one structured LLM call over an outline or the whole contract (like the classifier,
  missing clauses or summary). Subclass `_StructuredStep` from `ai/pipeline/contract_steps.py`.

Replace `<name>` with a snake_case name (e.g. `ip_review`) and `<Name>` with CamelCase.

1. **Schema** (`apps/api/models/analysis.py`, or a new module in `models/`): a `<Name>Finding` and a
   `<Name>Findings(findings: list[<Name>Finding])` wrapper. Findings that cite the contract should
   extend `_CitedFinding` (`clause_id` + exact `excerpt`), so the verifier can check them. Use
   `Severity` for levels. Add a `list[<Name>Finding]` field to `ContractAnalysis` (default empty).
2. **Prompt** (`apps/api/ai/prompts/<name>_prompts.py`): a `{clauses}` placeholder inside `<contract>` tags,
   a `{profile}` placeholder inside `<profile>` tags, and the rules: quote exactly, don't invent, and treat
   fenced text as data. Follow the `legal-prompt-engineer` principles.
3. **Agent**: for a clause reviewer, `ClauseReviewAgent("<name>", PROMPT, <Name>Findings, llm)`. For a
   single-call step, a `_StructuredStep` subclass with a method that calls `self._call(...)` and returns
   `(result, errors)`.
4. **Graph** (`ai/pipeline/graph.py`):
   - Add the state key to `PipelineState`.
   - Add an optional constructor argument to `build_pipeline`.
   - Add a node that returns `{key: findings, "errors": errors}`.
   - Add the node to `branches`, so it runs in parallel and `verify` waits for it.
   - If the findings quote the contract, verify them in the `verify` node with `verify_findings`.
   - Add a label to `STEP_LABELS` in `services/contract_review_service.py` so the progress bar names the step.
5. **Wire it**:
   - Build the agent in `ContractReviewService.default()`.
   - Map the state into `ContractAnalysis` in `review_document`.
   - If the summary should consider it, add it to `findings_digest` in `contract_steps.py`.
6. **UI**: show it with `show_table(...)` in `apps/ui/components/analysis_view.py`, and add a section in
   `apps/ui/components/report_markdown.py`. Escape any model or contract text with `md_escape`.
7. **Tests** (offline):
   - A fake LLM: a `MagicMock` whose `with_structured_output(Schema)` returns a mock with `invoke`
     returning Pydantic results (see `tests/ai/test_playbook_reviewer.py`).
   - A graph test with a fake agent (see `tests/ai/test_pipeline_graph.py`).
   - Update the expected step count and labels in `tests/services/test_contract_review_service.py`.
8. Run `uv run pytest -q`, then ask the `code-reviewer` agent to review the diff.

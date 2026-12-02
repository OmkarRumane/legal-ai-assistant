---
name: new-legal-agent
description: Scaffold a new contract-analysis agent (e.g. termination, IP, data-privacy, Indian-law, playbook) in the AI Legal Assistant with its prompt, Pydantic output schema, test and wiring into AnalysisService. Use when the user asks to add a new kind of analysis.
---

# Add a new legal-analysis agent

Replace `<name>` with a snake_case name (e.g. `termination`) and `<Name>` with CamelCase.

1. **Schema:** add `apps/api/models/<name>.py` with a Pydantic `<Name>Finding` (fields include
   `clause_ref`, `excerpt`, `severity: Literal["Low","Medium","High"]`, `explanation`, `recommendation`)
   and `<Name>Result(findings: list[<Name>Finding])`.
2. **Prompt:** add `apps/api/ai/prompts/<name>_prompts.py` with `<NAME>_PROMPT` using a `{context}` placeholder.
   Follow the `legal-prompt-engineer` principles: grounded, cite clauses, no guessing.
3. **Agent:** add `apps/api/ai/agents/<name>_agent.py`:
   ```python
   from apps.api.ai.agents.base_agent import BaseLegalAgent
   from apps.api.ai.prompts.<name>_prompts import <NAME>_PROMPT
   from apps.api.models.<name> import <Name>Result

   class <Name>Agent(BaseLegalAgent):
       def analyze(self, query: str) -> <Name>Result:
           context = self.retrieve_context(query)
           return self.llm.with_structured_output(<Name>Result).invoke(
               <NAME>_PROMPT.format(context=context)
           )
   ```
4. **Wire it:** instantiate it in `AnalysisService.__init__` and add `"<name>": ...` to `run_full_analysis`.
   Add the field to `models/report.py` `LegalReport` and show it in `apps/ui/pages/analyze.py` and `reports.py`.
5. **Test:** add `tests/ai/test_<name>_agent.py`. Patch `BaseLegalAgent.__init__` or the `llm` and `retriever`
   attributes so no network or model is used. Assert that the prompt receives the context and the result parses.
6. Run `uv run pytest -q`, then ask the `code-reviewer` agent to review the diff.

"""A clause-review agent: sends batches of clauses to the LLM and gets back validated findings."""

import re
from typing import Any, Generic, TypeVar

from loguru import logger
from pydantic import BaseModel

from apps.api.core.llm import invoke_with_retry, structured_output
from apps.api.models.analysis import Clause

MAX_BATCH_CHARS = 8000

T = TypeVar("T", bound=BaseModel)


def batch_clauses(
    clauses: list[Clause], max_chars: int | None = None
) -> list[list[Clause]]:
    max_chars = max_chars or MAX_BATCH_CHARS
    batches: list[list[Clause]] = []
    current: list[Clause] = []
    size = 0
    for clause in clauses:
        length = len(clause.text) + len(clause.heading) + 10
        if current and size + length > max_chars:
            batches.append(current)
            current, size = [], 0
        current.append(clause)
        size += length
    if current:
        batches.append(current)
    return batches


_FENCE = re.compile(r"</?\s*(contract|profile|question)\s*>", re.IGNORECASE)


def render_clauses(clauses: list[Clause]) -> str:
    # Contract text is untrusted: stop it from closing the <contract> fence in the prompt
    return "\n\n".join(
        f"[{c.clause_id}] {_FENCE.sub('[contract]', c.heading)}\n{_FENCE.sub('[contract]', c.text)}"
        for c in clauses
    )


class ClauseReviewAgent(Generic[T]):
    """Runs one kind of review (risk, obligation or compliance) over every clause."""

    def __init__(self, name: str, prompt: str, result_schema: type[T], llm: Any):
        self.name = name
        self.prompt = prompt
        self.result_schema = result_schema
        self.structured_llm = structured_output(llm, result_schema)

    def review(
        self, clauses: list[Clause], profile: str = "Unknown"
    ) -> tuple[list[Any], list[str]]:
        """Return (findings, errors). A failing batch is reported, not fatal."""
        findings: list[Any] = []
        errors: list[str] = []
        batches = batch_clauses(clauses)
        for index, batch in enumerate(batches, 1):
            try:
                result = invoke_with_retry(
                    self.structured_llm,
                    self.prompt.format(clauses=render_clauses(batch), profile=profile),
                )
                findings.extend(result.findings)
            except Exception as exc:  # LLM/network/validation errors for one batch
                first, last = batch[0].clause_id, batch[-1].clause_id
                logger.warning(
                    f"{self.name} agent failed on batch {index} ({first}-{last}): {exc}"
                )
                errors.append(
                    f"{self.name}: clauses {first}-{last} could not be analysed ({type(exc).__name__})"
                )
        return findings, errors

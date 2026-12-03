"""Answer a question about one contract, citing (and verifying) the clauses relied on.

Short contracts are answered from their full text. Longer ones first ask the model which
clauses matter (from a one-line outline of every clause), then answer from those clauses'
full text. Every citation's quote must be found in the cited clause; an answer with no
verified citation is marked "unverified" rather than shown as fact.

No embeddings or vector store: contracts are small enough for the model to pick clauses
from an outline, and that keeps the question scoped to this one document.
"""

import time
from typing import Any

from loguru import logger

from apps.api.ai.pipeline.contract_steps import render_clause_outline, strip_fences
from apps.api.ai.pipeline.review_agent import render_clauses
from apps.api.ai.pipeline.verifier import verify_findings
from apps.api.ai.prompts.question_prompts import ANSWER_PROMPT, SELECT_CLAUSES_PROMPT
from apps.api.core.llm import structured_output
from apps.api.models.analysis import Clause
from apps.api.models.question import ContractAnswer, DraftAnswer, RelevantClauses

FULL_TEXT_LIMIT = 10000  # contracts shorter than this skip the clause-selection step
MAX_SELECTED_CLAUSES = 6
MAX_CONTEXT_CHARS = 12000
RETRY_DELAY_SECONDS = 2.0

MAX_OUTLINE_CHARS = 30000  # keeps the selection prompt within the model's context
NOTHING_RELEVANT = (
    "I couldn't find a clause in this contract that deals with that question."
)
SELECTION_FAILED = (
    "I couldn't work out which clauses deal with that question. Try rephrasing it, or name the "
    "clause or topic you mean."
)


def _invoke(runnable: Any, prompt: str) -> Any:
    try:
        return runnable.invoke(prompt)
    except Exception:  # one retry for rate limits / transient errors
        logger.warning("question step failed once; retrying")
        time.sleep(RETRY_DELAY_SECONDS)
        return runnable.invoke(prompt)


def _limit(clauses: list[Clause], max_chars: int) -> list[Clause]:
    kept, size = [], 0
    for clause in clauses:
        if kept and size + len(clause.text) > max_chars:
            break
        kept.append(clause)
        size += len(clause.text)
    return kept


class _SelectionFailed(Exception):
    pass


class QuestionAnswerer:
    def __init__(self, llm: Any):
        self.select_llm = structured_output(llm, RelevantClauses)
        self.answer_llm = structured_output(llm, DraftAnswer)

    def _select(self, question: str, clauses: list[Clause]) -> list[Clause]:
        if sum(len(c.text) for c in clauses) <= FULL_TEXT_LIMIT:
            return clauses
        # shorter previews (down to headings only) for very long contracts
        outline = ""
        for preview_chars in (160, 60, 0):
            outline = render_clause_outline(clauses, preview_chars)
            if len(outline) <= MAX_OUTLINE_CHARS:
                break
        result: RelevantClauses = _invoke(
            self.select_llm,
            SELECT_CLAUSES_PROMPT.format(
                question=question,
                clauses=outline[:MAX_OUTLINE_CHARS],
                max_clauses=MAX_SELECTED_CLAUSES,
            ),
        )
        by_id = {c.clause_id: c for c in clauses}
        ids = [cid for cid in dict.fromkeys(result.clause_ids) if cid in by_id]
        if result.clause_ids and not ids:
            logger.warning(
                f"clause selection returned only unknown ids: {result.clause_ids[:10]}"
            )
            raise _SelectionFailed
        return [by_id[cid] for cid in ids[:MAX_SELECTED_CLAUSES]]

    def answer(
        self, question: str, clauses: list[Clause], profile: str
    ) -> ContractAnswer:
        question = strip_fences(" ".join(question.split()))
        try:
            selected = _limit(self._select(question, clauses), MAX_CONTEXT_CHARS)
        except _SelectionFailed:
            return ContractAnswer(
                question=question, answer=SELECTION_FAILED, status="not_in_contract"
            )
        consulted = [c.clause_id for c in selected]
        if not selected:
            return ContractAnswer(
                question=question, answer=NOTHING_RELEVANT, status="not_in_contract"
            )

        draft: DraftAnswer = _invoke(
            self.answer_llm,
            ANSWER_PROMPT.format(
                question=question,
                profile=strip_fences(profile),
                clauses=render_clauses(selected),
            ),
        )
        # quotes are checked against the clauses the model actually saw
        verified, _ = verify_findings("question", draft.citations, selected)

        if not draft.answered_from_contract:
            status = "not_in_contract"
            verified = []  # don't show "supporting" quotes next to "not covered"
        elif verified:
            status = "answered"
        else:
            status = "unverified"
        return ContractAnswer(
            question=question,
            answer=draft.answer.strip(),
            status=status,
            citations=verified,
            clauses_consulted=consulted,
        )

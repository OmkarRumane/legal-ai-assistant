"""Answer a question about one contract, citing (and verifying) the clauses relied on.

Short contracts are answered from their full text. Longer ones first ask the model which
clauses matter, reading every clause a batch at a time, then answer from those clauses. Every citation's quote must be found in the cited clause; an answer with no
verified citation is marked "unverified" rather than shown as fact.

No embeddings or vector store: contracts are small enough for the model to read and pick
clauses, and that keeps the question scoped to this one document.
"""

from itertools import zip_longest
from typing import Any

from loguru import logger

from apps.api.ai.pipeline.contract_steps import strip_fences
from apps.api.ai.pipeline.review_agent import batch_clauses, render_clauses
from apps.api.ai.pipeline.verifier import verify_findings
from apps.api.ai.prompts.question_prompts import ANSWER_PROMPT, SELECT_CLAUSES_PROMPT
from apps.api.core.llm import invoke_with_retry, structured_output
from apps.api.models.analysis import Clause
from apps.api.models.question import ContractAnswer, DraftAnswer, RelevantClauses

FULL_TEXT_LIMIT = 10000  # contracts shorter than this skip the clause-selection step
MAX_SELECTED_CLAUSES = 6
MAX_CONTEXT_CHARS = 12000

NOTHING_RELEVANT = (
    "I couldn't find a clause in this contract that deals with that question."
)
SELECTION_FAILED = (
    "I couldn't work out which clauses deal with that question. Try rephrasing it, or name the "
    "clause or topic you mean."
)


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
        # Read every clause in full, a batch per call. If the batches together pick too many,
        # choose again among those picked, for as long as that narrows them down.
        by_id = {c.clause_id: c for c in clauses}
        picked, returned = self._pick(question, clauses)
        if returned and not picked:
            logger.warning(f"clause selection returned only unknown ids: {returned[:10]}")
            raise _SelectionFailed
        while len(picked) > MAX_SELECTED_CLAUSES:
            narrowed, _ = self._pick(question, [by_id[cid] for cid in picked])
            if not 0 < len(narrowed) < len(picked):
                break
            picked = narrowed
        return [by_id[cid] for cid in picked[:MAX_SELECTED_CLAUSES]]

    def _pick(self, question: str, clauses: list[Clause]) -> tuple[list[str], list[str]]:
        """Return (known ids, every id the model returned). Known ids are ordered by each
        batch's first choice, then each batch's second, and so on."""
        per_batch: list[list[str]] = []
        returned: list[str] = []
        for batch in batch_clauses(clauses):
            result: RelevantClauses = invoke_with_retry(
                self.select_llm,
                SELECT_CLAUSES_PROMPT.format(
                    question=question,
                    clauses=render_clauses(batch),
                    max_clauses=MAX_SELECTED_CLAUSES,
                ),
            )
            ids = {c.clause_id for c in batch}
            returned.extend(result.clause_ids)
            per_batch.append([i for i in result.clause_ids if i in ids][:MAX_SELECTED_CLAUSES])
        ranked = [i for rank in zip_longest(*per_batch) for i in rank if i]
        return list(dict.fromkeys(ranked)), returned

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

        draft: DraftAnswer = invoke_with_retry(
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

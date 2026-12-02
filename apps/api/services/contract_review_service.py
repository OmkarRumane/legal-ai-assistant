"""Runs the clause-by-clause agent pipeline on one uploaded document."""

from datetime import datetime, timezone
from functools import lru_cache

from apps.api.ai.pipeline.graph import build_pipeline
from apps.api.ai.pipeline.review_agent import ClauseReviewAgent
from apps.api.ai.prompts.clause_review_prompts import (
    COMPLIANCE_CLAUSE_PROMPT,
    OBLIGATION_CLAUSE_PROMPT,
    RISK_CLAUSE_PROMPT,
)
from apps.api.core.llm import get_llm
from apps.api.db.metadata_store import load_document
from apps.api.models.analysis import (
    ComplianceFindings,
    ContractAnalysis,
    ObligationFindings,
    RiskFindings,
)


class ContractReviewService:
    def __init__(self, pipeline):
        self.pipeline = pipeline

    @classmethod
    def default(cls) -> "ContractReviewService":
        llm = get_llm()
        return cls(
            build_pipeline(
                {
                    "risk": ClauseReviewAgent("risk", RISK_CLAUSE_PROMPT, RiskFindings, llm),
                    "obligation": ClauseReviewAgent(
                        "obligation", OBLIGATION_CLAUSE_PROMPT, ObligationFindings, llm
                    ),
                    "compliance": ClauseReviewAgent(
                        "compliance", COMPLIANCE_CLAUSE_PROMPT, ComplianceFindings, llm
                    ),
                }
            )
        )

    def review_document(self, document_id: str) -> ContractAnalysis:
        """Raises DocumentNotFoundError if the document was never uploaded."""
        document = load_document(document_id)
        state = self.pipeline.invoke({"text": document["text"], "errors": []})
        return ContractAnalysis(
            document_id=document_id,
            filename=document.get("metadata", {}).get("filename"),
            generated_at=datetime.now(timezone.utc),
            clause_count=len(state.get("clauses") or []),
            risks=state.get("risks") or [],
            obligations=state.get("obligations") or [],
            compliance=state.get("compliance") or [],
            rejected=state.get("rejected") or [],
            errors=state.get("errors") or [],
        )


@lru_cache(maxsize=1)
def get_contract_review_service() -> ContractReviewService:
    """Shared instance: builds the LLM client and graph once per process."""
    return ContractReviewService.default()

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from apps.api.db.metadata_store import DocumentNotFoundError
from apps.api.models.analysis import ContractAnalysis
from apps.api.services.analysis_service import AnalysisService
from apps.api.services.contract_review_service import (
    ContractReviewService,
    get_contract_review_service,
)

router = APIRouter(prefix="/analysis", tags=["Analysis"])


class AnalysisRequest(BaseModel):
    query: str


@router.post("/")
def analyze_contract(request: AnalysisRequest):
    """Question-based analysis over the top matching chunks (legacy)."""
    service = AnalysisService()
    return service.run_full_analysis(request.query)


def contract_review_service() -> ContractReviewService:
    try:
        return get_contract_review_service()
    except RuntimeError as exc:  # e.g. GROQ_API_KEY missing
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/documents/{document_id}", response_model=ContractAnalysis)
def review_document(
    document_id: str,
    service: ContractReviewService = Depends(contract_review_service),
):
    """Clause-by-clause review of one uploaded document by the agent pipeline."""
    try:
        return service.review_document(document_id)
    except DocumentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

import hashlib

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from apps.api.db.metadata_store import (
    AnalysisNotFoundError,
    DocumentNotFoundError,
    load_analysis,
    load_document,
)
from apps.api.db.playbook_store import load_playbook
from apps.api.models.analysis import ContractAnalysis
from apps.api.services.analysis_service import AnalysisService
from apps.api.services.contract_review_service import (
    ContractReviewService,
    get_contract_review_service,
)
from apps.api.services.jobs import Job, JobManager, get_job_manager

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


@router.post("/documents/{document_id}/jobs", response_model=Job, status_code=202)
def start_review_job(
    document_id: str,
    service: ContractReviewService = Depends(contract_review_service),
    jobs: JobManager = Depends(get_job_manager),
):
    """Start the review in the background. Poll GET /jobs/{job_id} for progress, then fetch
    the result from GET /analysis/documents/{document_id}. If a review of this document is
    already running, that job is returned instead of starting another."""
    try:
        load_document(document_id)  # fail fast with 404 instead of inside the job
    except DocumentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    # a running review is reused only if the playbook hasn't changed since it started
    playbook, _ = load_playbook()
    key = hashlib.sha256(playbook.model_dump_json().encode()).hexdigest()[:16]
    return jobs.submit(
        "review",
        document_id,
        lambda progress: service.review_document(document_id, progress),
        key=key,
    )


@router.get("/documents/{document_id}", response_model=ContractAnalysis)
def get_latest_review(document_id: str):
    """The most recent completed review of this document."""
    try:
        return ContractAnalysis.model_validate_json(load_analysis(document_id))
    except (DocumentNotFoundError, AnalysisNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:  # saved by an older version of the app
        raise HTTPException(
            status_code=404, detail="The saved review is from an older version; run it again."
        ) from exc

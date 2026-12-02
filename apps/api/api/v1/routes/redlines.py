import json
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Response

from apps.api.db.metadata_store import AnalysisNotFoundError, DocumentNotFoundError
from apps.api.services.redline_service import RedlineService, get_redline_service

router = APIRouter(prefix="/redlines", tags=["Redlines"])

MAX_HEADER_NOTES = 15
DOCX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def redline_service() -> RedlineService:
    try:
        return get_redline_service()
    except RuntimeError as exc:  # e.g. GROQ_API_KEY missing
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/documents/{document_id}")
def create_redline(document_id: str, service: RedlineService = Depends(redline_service)):
    """Word file of the contract with tracked changes and comments fixing the issues found in
    its latest review. Run POST /analysis/documents/{document_id} first.

    The X-Redline-Stats header carries a JSON summary (edits applied, clauses added, ...)."""
    try:
        content, filename, stats = service.build(document_id)
    except DocumentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AnalysisNotFoundError as exc:
        raise HTTPException(
            status_code=409, detail=f"{exc}. Run the contract review first."
        ) from exc
    # keep the header small (proxies often cap headers at ~8 KB)
    header = stats.model_dump()
    header["skipped_total"] = len(stats.skipped)
    header["skipped"] = [s[:200] for s in stats.skipped[:MAX_HEADER_NOTES]]
    header["errors"] = [e[:200] for e in stats.errors[:MAX_HEADER_NOTES]]
    return Response(
        content=content,
        media_type=DOCX_MEDIA_TYPE,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}",
            "X-Redline-Stats": json.dumps(header, ensure_ascii=True),
            "Access-Control-Expose-Headers": "X-Redline-Stats",
        },
    )

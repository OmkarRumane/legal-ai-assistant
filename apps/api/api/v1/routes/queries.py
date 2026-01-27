from fastapi import APIRouter
from pydantic import BaseModel
from apps.api.services.analysis_service import AnalysisService

router = APIRouter(prefix="/analysis", tags=["Analysis"])


class AnalysisRequest(BaseModel):
    query: str


@router.post("/")
def analyze_contract(request: AnalysisRequest):
    service = AnalysisService()
    return service.run_full_analysis(request.query)

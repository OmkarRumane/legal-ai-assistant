from fastapi import APIRouter
from pydantic import BaseModel

from apps.api.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])


class ReportRequest(BaseModel):
    query: str


@router.post("/generate")
def generate_report(request: ReportRequest):
    service = ReportService()
    report = service.generate_report(request.query)
    return report

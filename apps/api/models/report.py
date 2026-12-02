from datetime import datetime
from typing import Any

from pydantic import BaseModel


class LegalReport(BaseModel):
    report_id: str
    generated_at: datetime
    query: str
    risks: Any
    obligations: Any
    compliance: Any
    executive_summary: str

from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    file_type: str
    uploaded_at: datetime
    size_kb: float
    page_count: Optional[int] = None

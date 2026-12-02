from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    file_type: str
    uploaded_at: datetime
    size_kb: float
    page_count: Optional[int] = None

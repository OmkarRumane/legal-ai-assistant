"""Stores each uploaded document's metadata and extracted text as JSON under data/processed.

The clause-by-clause pipeline needs the full text of one specific document, which the
vector store cannot give back reliably, so we keep it here keyed by document_id.
"""

import json
import os
import uuid
from typing import Any

PROCESSED_DIR = "data/processed"


class DocumentNotFoundError(LookupError):
    pass


def _path_for(document_id: str) -> str:
    # document_ids are UUIDs we generate; rejecting anything else blocks path traversal
    try:
        canonical = str(uuid.UUID(document_id))
    except (ValueError, TypeError, AttributeError) as exc:
        raise DocumentNotFoundError(f"Invalid document id: {document_id!r}") from exc
    if canonical != document_id:  # reject "{...}", "urn:uuid:...", undashed or uppercase forms
        raise DocumentNotFoundError(f"Invalid document id: {document_id!r}")
    return os.path.join(PROCESSED_DIR, f"{document_id}.json")


def save_document(document_id: str, metadata: dict[str, Any], text: str) -> None:
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    with open(_path_for(document_id), "w", encoding="utf-8") as f:
        json.dump({"metadata": metadata, "text": text}, f, ensure_ascii=False, default=str)


def load_document(document_id: str) -> dict[str, Any]:
    path = _path_for(document_id)
    if not os.path.exists(path):
        raise DocumentNotFoundError(f"Document {document_id} not found")
    with open(path, encoding="utf-8") as f:
        return json.load(f)

"""Stores each uploaded document's metadata and extracted text as JSON under data/processed.

The clause-by-clause pipeline needs the full text of one specific document, which the
vector store cannot give back reliably, so we keep it here keyed by document_id.
"""

import json
import os
import tempfile
import uuid
from typing import Any, Optional

PROCESSED_DIR = "data/processed"
UPLOAD_DIR = "data/uploads"  # same folder file_utils.save_uploaded_file writes to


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


class AnalysisNotFoundError(LookupError):
    pass


def _analysis_path(document_id: str) -> str:
    return _path_for(document_id).removesuffix(".json") + ".analysis.json"


def save_analysis(document_id: str, analysis_json: str) -> None:
    """Keep the latest review so follow-up steps (e.g. redlines) don't re-run the LLM."""
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    # temp file + atomic replace: a redline request never reads a half-written review
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=PROCESSED_DIR, suffix=".tmp", delete=False
    ) as tmp:
        tmp.write(analysis_json)
    os.replace(tmp.name, _analysis_path(document_id))


def load_analysis(document_id: str) -> str:
    path = _analysis_path(document_id)
    if not os.path.exists(path):
        raise AnalysisNotFoundError(f"Document {document_id} has not been reviewed yet")
    with open(path, encoding="utf-8") as f:
        return f.read()


def find_upload(document_id: str) -> Optional[str]:
    """Path of the original uploaded file (data/uploads/<id>.<ext>), if it still exists."""
    _path_for(document_id)  # validates the id
    if not os.path.isdir(UPLOAD_DIR):
        return None
    for name in sorted(os.listdir(UPLOAD_DIR)):
        stem, _, _ = name.partition(".")
        if stem == document_id:
            return os.path.join(UPLOAD_DIR, name)
    return None

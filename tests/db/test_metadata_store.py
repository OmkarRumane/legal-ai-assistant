import uuid

import pytest

from apps.api.db import metadata_store
from apps.api.db.metadata_store import (
    DocumentNotFoundError,
    load_document,
    save_document,
)


@pytest.fixture(autouse=True)
def tmp_store(tmp_path, monkeypatch):
    monkeypatch.setattr(metadata_store, "PROCESSED_DIR", str(tmp_path))


def test_round_trip():
    doc_id = str(uuid.uuid4())
    save_document(doc_id, {"filename": "nda.pdf"}, "Clause 1. Confidentiality ₹ 10,000")
    assert load_document(doc_id) == {
        "metadata": {"filename": "nda.pdf"},
        "text": "Clause 1. Confidentiality ₹ 10,000",
    }


def test_unknown_document():
    with pytest.raises(DocumentNotFoundError):
        load_document(str(uuid.uuid4()))


@pytest.mark.parametrize("bad_id", ["../../.env", "abc", "", "0" * 32])
def test_non_uuid_ids_are_rejected(bad_id):
    with pytest.raises(DocumentNotFoundError):
        load_document(bad_id)


@pytest.mark.parametrize("form", ["{%s}", "urn:uuid:%s", "UPPER"])
def test_non_canonical_uuid_forms_are_rejected(form):
    doc_id = str(uuid.uuid4())
    variant = doc_id.upper() if form == "UPPER" else form % doc_id
    with pytest.raises(DocumentNotFoundError):
        load_document(variant)


def test_analysis_round_trip_and_missing(tmp_path, monkeypatch):
    from apps.api.db.metadata_store import (
        AnalysisNotFoundError,
        load_analysis,
        save_analysis,
    )

    doc_id = str(uuid.uuid4())
    with pytest.raises(AnalysisNotFoundError):
        load_analysis(doc_id)
    save_analysis(doc_id, '{"ok": true}')
    assert load_analysis(doc_id) == '{"ok": true}'


def test_find_upload(tmp_path, monkeypatch):
    from apps.api.db.metadata_store import find_upload

    uploads = tmp_path / "uploads"
    monkeypatch.setattr(metadata_store, "UPLOAD_DIR", str(uploads))
    doc_id = str(uuid.uuid4())
    assert find_upload(doc_id) is None
    uploads.mkdir()
    (uploads / f"{uuid.uuid4()}.pdf").write_bytes(b"other")
    (uploads / f"{doc_id}.DOCX").write_bytes(b"mine")
    assert find_upload(doc_id).endswith(f"{doc_id}.DOCX")
    with pytest.raises(DocumentNotFoundError):
        find_upload("../secrets")

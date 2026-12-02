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

import json
import uuid
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from apps.api.api.v1.routes import redlines
from apps.api.db.metadata_store import AnalysisNotFoundError, DocumentNotFoundError
from apps.api.main import app
from apps.api.models.redline import RedlineStats


def client_with(service) -> TestClient:
    app.dependency_overrides[redlines.redline_service] = lambda: service
    return TestClient(app)


def teardown_function():
    app.dependency_overrides.clear()


def test_returns_docx_with_stats_header():
    service = MagicMock()
    service.build.return_value = (
        b"PK-docx-bytes",
        "Master Services Agreement_redline.docx",
        RedlineStats(edits_applied=3, clauses_added=1, not_placed=0, skipped=[], errors=[]),
    )
    response = client_with(service).post(f"/api/v1/redlines/documents/{uuid.uuid4()}")

    assert response.status_code == 200
    assert response.content == b"PK-docx-bytes"
    assert response.headers["content-type"].startswith(redlines.DOCX_MEDIA_TYPE)
    assert "Master%20Services%20Agreement_redline.docx" in response.headers["content-disposition"]
    assert json.loads(response.headers["x-redline-stats"])["edits_applied"] == 3


def test_not_reviewed_is_409_and_unknown_is_404():
    service = MagicMock()
    service.build.side_effect = AnalysisNotFoundError("Document x has not been reviewed yet")
    response = client_with(service).post(f"/api/v1/redlines/documents/{uuid.uuid4()}")
    assert response.status_code == 409
    assert "Run the contract review first" in response.json()["detail"]

    service.build.side_effect = DocumentNotFoundError("nope")
    assert (
        client_with(service).post(f"/api/v1/redlines/documents/{uuid.uuid4()}").status_code == 404
    )


def test_missing_key_is_503(monkeypatch):
    def no_key():
        raise RuntimeError("GROQ_API_KEY is not set.")

    monkeypatch.setattr(redlines, "get_redline_service", no_key)
    response = TestClient(app).post(f"/api/v1/redlines/documents/{uuid.uuid4()}")
    assert response.status_code == 503


def test_stats_header_is_capped():
    service = MagicMock()
    service.build.return_value = (
        b"PK",
        "x_redline.docx",
        RedlineStats(
            edits_applied=0,
            clauses_added=0,
            not_placed=0,
            skipped=[f"C{i}: " + "x" * 500 for i in range(100)],
            errors=[],
        ),
    )
    response = client_with(service).post(f"/api/v1/redlines/documents/{uuid.uuid4()}")
    stats = json.loads(response.headers["x-redline-stats"])
    assert stats["skipped_total"] == 100
    assert len(stats["skipped"]) == redlines.MAX_HEADER_NOTES
    assert len(response.headers["x-redline-stats"]) < 4000

"""Headless Streamlit tests for the Analyze and Reports pages (API calls mocked)."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

UI_DIR = Path(__file__).resolve().parents[2] / "apps" / "ui"
DOC_ID = "11111111-1111-1111-1111-111111111111"

ANALYSIS = {
    "document_id": DOC_ID,
    "filename": "msa.pdf",
    "generated_at": "2026-12-02T18:00:00Z",
    "clause_count": 6,
    "profile": {
        "contract_type": "MSA",
        "summary": "Software services",
        "parties": [{"name": "Acme", "role": "Client"}],
        "governing_law": "India",
        "jurisdiction": "Mumbai",
        "effective_date": None,
        "term": None,
    },
    "executive_summary": {
        "overall_risk": "High",
        "summary": "Uncapped liability.",
        "key_actions": ["Cap liability"],
    },
    "risks": [
        {
            "clause_id": "C4",
            "excerpt": "liability is unlimited for any loss",
            "risk_type": "Liability",
            "risk_level": "High",
            "explanation": "x",
            "recommendation": "y",
        }
    ],
    "obligations": [],
    "compliance": [],
    "missing_clauses": [
        {
            "clause_name": "Force Majeure",
            "importance": "Medium",
            "why_it_matters": "x",
            "suggested_wording": "y",
        }
    ],
    "rejected": [],
    "errors": [],
}


@pytest.fixture(autouse=True)
def ui_on_path(monkeypatch):
    # `streamlit run apps/ui/app.py` puts apps/ui on sys.path; mirror that for page imports
    monkeypatch.syspath_prepend(str(UI_DIR))
    yield
    for name in [m for m in sys.modules if m.startswith("components")]:
        sys.modules.pop(name)


@pytest.mark.parametrize(
    "page, button", [("analyze.py", "Review whole contract"), ("reports.py", "Generate report")]
)
def test_page_runs_review_and_shows_summary(page, button):
    response = MagicMock(status_code=200)
    response.json.return_value = ANALYSIS
    with patch("requests.post", return_value=response) as post:
        app = AppTest.from_file(str(UI_DIR / "pages" / page), default_timeout=30)
        app.session_state["last_document_id"] = DOC_ID
        app.run()
        next(b for b in app.button if b.label == button).click().run()

    assert not app.exception
    assert post.call_args.args[0].endswith(f"/analysis/documents/{DOC_ID}")
    assert "Overall risk: High" in " ".join(m.value for m in app.markdown)
    assert len(app.dataframe) >= 2


def test_missing_api_key_shows_clear_error():
    response = MagicMock(status_code=503)
    response.json.return_value = {"detail": "GROQ_API_KEY is not set."}
    with patch("requests.post", return_value=response):
        app = AppTest.from_file(str(UI_DIR / "pages" / "analyze.py"), default_timeout=30)
        app.session_state["last_document_id"] = DOC_ID
        app.run()
        next(b for b in app.button if b.label == "Review whole contract").click().run()

    assert [e.value for e in app.error] == ["GROQ_API_KEY is not set."]


def test_api_not_running_shows_clear_error():
    import requests

    with patch("requests.post", side_effect=requests.ConnectionError("refused")):
        app = AppTest.from_file(str(UI_DIR / "pages" / "analyze.py"), default_timeout=30)
        app.session_state["last_document_id"] = DOC_ID
        app.run()
        next(b for b in app.button if b.label == "Review whole contract").click().run()

    assert not app.exception
    assert "Could not reach the API" in app.error[0].value

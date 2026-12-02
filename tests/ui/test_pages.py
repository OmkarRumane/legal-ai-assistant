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
    "playbook_name": "Ours",
    "playbook": [
        {
            "rule_id": "cap",
            "topic": "Limitation of liability",
            "status": "deviates",
            "severity": "High",
            "clause_id": "C4",
            "excerpt": "liability is unlimited for any loss",
            "standard_position": "1x fees",
            "explanation": "No cap",
            "suggested_change": "Add a cap",
        },
        {
            "rule_id": "law",
            "topic": "Governing law",
            "status": "meets",
            "severity": None,
            "clause_id": "C6",
            "excerpt": "laws of India",
            "standard_position": "Indian law",
            "explanation": "ok",
            "suggested_change": None,
        },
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


def test_analyze_page_shows_playbook_results():
    response = MagicMock(status_code=200)
    response.json.return_value = ANALYSIS
    with patch("requests.post", return_value=response):
        app = AppTest.from_file(str(UI_DIR / "pages" / "analyze.py"), default_timeout=30)
        app.session_state["last_document_id"] = DOC_ID
        app.run()
        next(b for b in app.button if b.label == "Review whole contract").click().run()

    assert "Playbook check: Ours" in " ".join(m.value for m in app.markdown)
    playbook_table = app.dataframe[0].value
    assert list(playbook_table["status"]) == ["❌ Deviates", "✅ Meets"]


def test_playbook_page_loads_and_saves_rules():
    loaded = MagicMock(status_code=200)
    loaded.json.return_value = {
        "is_custom": False,
        "playbook": {
            "name": "Default",
            "rules": [
                {
                    "rule_id": "cap",
                    "topic": "Cap",
                    "standard_position": "1x fees",
                    "fallback_position": None,
                    "severity_if_violated": "High",
                    "applies_to": ["services", "nda"],
                }
            ],
        },
    }
    saved = MagicMock(status_code=200)
    saved.json.return_value = {**loaded.json.return_value, "is_custom": True}

    with patch("requests.request", side_effect=[loaded, saved]) as request:
        app = AppTest.from_file(str(UI_DIR / "pages" / "playbook.py"), default_timeout=30)
        app.run()
        assert not app.exception
        next(b for b in app.button if "Save playbook" in b.label).click().run()

    method, url = request.call_args.args
    sent = request.call_args.kwargs["json"]
    assert (method, url.endswith("/playbook")) == ("PUT", True)
    assert sent["name"] == "Default"
    assert sent["rules"] == [
        {
            "rule_id": "cap",
            "topic": "Cap",
            "standard_position": "1x fees",
            "fallback_position": None,
            "severity_if_violated": "High",
            "absence_meets": False,
            "applies_to": ["services", "nda"],
        }
    ]
    assert "Saved 1 rules" in app.success[0].value


def test_blank_cells_are_not_saved_as_nan():
    import pandas as pd

    from apps.ui.components.playbook_table import to_rules

    frame = pd.DataFrame(
        [
            {
                "rule_id": None,
                "topic": "Cap",
                "standard_position": "1x",
                "fallback_position": float("nan"),
                "severity_if_violated": None,
                "absence_meets": None,
                "applies_to": float("nan"),
            },
            {
                "rule_id": float("nan"),
                "topic": float("nan"),
                "standard_position": None,
                "fallback_position": None,
                "severity_if_violated": float("nan"),
                "absence_meets": None,
                "applies_to": None,
            },
        ]
    )
    assert to_rules(frame) == [
        {
            "rule_id": "Cap",
            "topic": "Cap",
            "standard_position": "1x",
            "fallback_position": None,
            "severity_if_violated": "Medium",
            "absence_meets": False,
            "applies_to": [],
        }
    ]


def test_reports_page_creates_redline_download():
    review = MagicMock(status_code=200)
    review.json.return_value = ANALYSIS
    redline = MagicMock(status_code=200, content=b"PK-docx")
    redline.headers = {
        "X-Redline-Stats": '{"edits_applied": 3, "clauses_added": 1, "not_placed": 1, '
        '"skipped": ["C9: x"], "errors": []}'
    }

    def post(url, **kwargs):
        return redline if "/redlines/" in url else review

    with patch("requests.post", side_effect=post) as posted:
        app = AppTest.from_file(str(UI_DIR / "pages" / "reports.py"), default_timeout=30)
        app.session_state["last_document_id"] = DOC_ID
        app.run()
        next(b for b in app.button if b.label == "Generate report").click().run()
        next(b for b in app.button if b.label == "Create redlined Word file").click().run()

    assert not app.exception
    assert posted.call_args.args[0].endswith(f"/redlines/documents/{DOC_ID}")
    assert "3 changes and 1 new clauses drafted." in app.success[-1].value

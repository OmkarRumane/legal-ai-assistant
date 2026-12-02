import threading

import pytest

from apps.api.ai.pipeline.graph import build_pipeline
from apps.api.models.analysis import ComplianceFinding, ObligationFinding, RiskFinding


class FakeReviewer:
    def __init__(self, make_findings, errors=None):
        self.make_findings = make_findings
        self.errors = errors or []
        self.seen_clause_ids = None
        self.thread = None

    def review(self, clauses):
        self.seen_clause_ids = [c.clause_id for c in clauses]
        self.thread = threading.get_ident()
        return self.make_findings(clauses), self.errors


def test_pipeline_reviews_every_clause_and_verifies(sample_contract):
    risk = FakeReviewer(
        lambda cs: [
            RiskFinding(
                clause_id="C4",
                excerpt="liability is unlimited for any loss",
                risk_type="Liability",
                risk_level="High",
                explanation="Uncapped",
                recommendation="Cap at fees paid",
            ),
            RiskFinding(  # hallucinated: not in the contract
                clause_id="C5",
                excerpt="terminate with 90 days notice",
                risk_type="Termination",
                risk_level="Low",
                explanation="x",
                recommendation="y",
            ),
        ]
    )
    obligation = FakeReviewer(
        lambda cs: [
            ObligationFinding(
                clause_id="C3",
                excerpt="The Client shall pay all invoices within 15 days",
                obligated_party="Client",
                obligation="Pay invoices",
                deadline="15 days",
                penalty="24% interest",
            )
        ]
    )
    compliance = FakeReviewer(
        lambda cs: [
            ComplianceFinding(
                clause_id="C1",  # wrong id, quote is really in C6
                excerpt="governed by the laws of India",
                regulation="Indian Contract Act 1872",
                issue="Check stamp duty for Maharashtra",
                severity="Medium",
                recommendation="Pay stamp duty",
            )
        ],
        errors=["compliance: clauses C2-C2 could not be analysed (TimeoutError)"],
    )

    pipeline = build_pipeline({"risk": risk, "obligation": obligation, "compliance": compliance})
    state = pipeline.invoke({"text": sample_contract, "errors": []})

    all_ids = [c.clause_id for c in state["clauses"]]
    assert len(all_ids) == 6
    for reviewer in (risk, obligation, compliance):
        assert reviewer.seen_clause_ids == all_ids

    assert [r.excerpt for r in state["risks"]] == ["liability is unlimited for any loss"]
    assert state["obligations"][0].obligated_party == "Client"
    assert state["compliance"][0].clause_id == "C6"
    assert [r.excerpt for r in state["rejected"]] == ["terminate with 90 days notice"]
    assert state["errors"] == ["compliance: clauses C2-C2 could not be analysed (TimeoutError)"]


def test_empty_document_skips_reviewers():
    reviewers = {k: FakeReviewer(lambda cs: []) for k in ("risk", "obligation", "compliance")}
    state = build_pipeline(reviewers).invoke({"text": "  ", "errors": []})

    assert state["clauses"] == []
    assert all(r.seen_clause_ids is None for r in reviewers.values())
    assert state["errors"] == ["No clauses could be extracted from the document"]


def test_missing_reviewer_is_rejected():
    with pytest.raises(ValueError, match="compliance"):
        build_pipeline({"risk": FakeReviewer(list), "obligation": FakeReviewer(list)})

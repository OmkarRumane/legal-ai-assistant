"""LangGraph pipeline for full-contract review.

    extract_clauses ─┬─> risk_review ───────┐
                     ├─> obligation_review ─┼─> verify ─> END
                     └─> compliance_review ─┘

The three review agents run in parallel (same superstep) over every clause, then the
verifier drops findings whose quotes are not in the contract.
"""

import operator
from typing import Annotated, Any, Protocol, TypedDict

from langgraph.graph import END, START, StateGraph

from apps.api.ai.chunking.clause_extractor import extract_clauses
from apps.api.ai.pipeline.verifier import verify_findings
from apps.api.models.analysis import Clause, RejectedFinding


class Reviewer(Protocol):
    def review(self, clauses: list[Clause]) -> tuple[list[Any], list[str]]: ...


class PipelineState(TypedDict, total=False):
    text: str
    clauses: list[Clause]
    risks: list[Any]
    obligations: list[Any]
    compliance: list[Any]
    rejected: list[RejectedFinding]
    # Written by the parallel branches, so it needs a reducer to merge them
    errors: Annotated[list[str], operator.add]


REVIEW_KEYS = {"risk": "risks", "obligation": "obligations", "compliance": "compliance"}


def build_pipeline(reviewers: dict[str, Reviewer]):
    """reviewers maps 'risk' / 'obligation' / 'compliance' to an agent with .review()."""
    missing = set(REVIEW_KEYS) - set(reviewers)
    if missing:
        raise ValueError(f"Missing reviewers: {sorted(missing)}")

    def extract(state: PipelineState) -> dict:
        clauses = extract_clauses(state["text"])
        if not clauses:
            return {"clauses": [], "errors": ["No clauses could be extracted from the document"]}
        return {"clauses": clauses}

    def make_review_node(category: str):
        def node(state: PipelineState) -> dict:
            clauses = state.get("clauses") or []
            if not clauses:
                return {REVIEW_KEYS[category]: []}
            findings, errors = reviewers[category].review(clauses)
            return {REVIEW_KEYS[category]: findings, "errors": errors}

        return node

    def verify(state: PipelineState) -> dict:
        clauses = state.get("clauses") or []
        update: dict[str, Any] = {}
        rejected: list[RejectedFinding] = []
        for category, key in REVIEW_KEYS.items():
            kept, dropped = verify_findings(category, state.get(key) or [], clauses)
            update[key] = kept
            rejected.extend(dropped)
        update["rejected"] = rejected
        return update

    graph = StateGraph(PipelineState)
    graph.add_node("extract_clauses", extract)
    graph.add_node("verify", verify)
    graph.add_edge(START, "extract_clauses")
    for category in REVIEW_KEYS:
        node_name = f"{category}_review"
        graph.add_node(node_name, make_review_node(category))
        graph.add_edge("extract_clauses", node_name)
    # verify waits for all three review branches
    graph.add_edge([f"{c}_review" for c in REVIEW_KEYS], "verify")
    graph.add_edge("verify", END)
    return graph.compile()

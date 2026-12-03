"""Models for redline drafting (LLM outputs and the plan applied to the Word file)."""

from datetime import datetime

from pydantic import BaseModel, Field

from apps.api.models.common import LLMOutput


class ClauseEdit(LLMOutput):
    original: str = Field(
        description="A whole sentence copied EXACTLY from the clause, to be replaced or deleted"
    )
    replacement: str = Field(
        description="The sentence as it should read; empty to delete it"
    )
    reason: str = Field(description="One sentence on why, for the margin comment")


class ClauseEdits(LLMOutput):
    edits: list[ClauseEdit] = Field(default_factory=list)


class NewClause(LLMOutput):
    heading: str
    text: str
    reason: str = Field(description="One sentence on why this clause is proposed")


class NewClauses(LLMOutput):
    clauses: list[NewClause] = Field(default_factory=list)


class RedlineIssue(BaseModel):
    """One problem from the review that a redline should fix."""

    clause_id: str | None = None  # None = something missing that needs a new clause
    severity: str
    source: str  # e.g. "Playbook: Limitation of liability (deviates)"
    problem: str
    target: str  # the recommendation / standard position / suggested wording


class PlannedEdit(BaseModel):
    clause_id: str
    original: str
    replacement: str
    comment: str


class RedlinePlan(BaseModel):
    edits: list[PlannedEdit] = Field(default_factory=list)
    additions: list[NewClause] = Field(default_factory=list)
    skipped: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class RedlineStats(BaseModel):
    edits_applied: int
    clauses_added: int
    not_placed: int
    skipped: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class RedlineDownload(BaseModel):
    """Saved alongside the latest redline .docx."""

    filename: str
    stats: RedlineStats
    review_generated_at: datetime = Field(
        description="Which review the redline was built from"
    )

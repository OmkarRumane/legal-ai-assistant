"""Playbook: a company's standard positions that every contract is checked against."""

import re
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

from apps.api.models.common import LLMOutput, Severity

AssessmentStatus = Literal["meets", "fallback", "deviates", "not_addressed"]
# needs_review: the model gave a result but its quote could not be found in the contract
PlaybookStatus = Literal[
    "meets", "fallback", "deviates", "not_addressed", "needs_review"
]

MAX_RULES = 50
MAX_TEXT = 2000


class PlaybookRule(BaseModel):
    rule_id: str = Field(
        max_length=100, description="Short slug, e.g. 'limitation-of-liability'"
    )
    topic: str = Field(
        min_length=1, max_length=200, description="e.g. 'Limitation of liability'"
    )
    standard_position: str = Field(
        min_length=1,
        max_length=MAX_TEXT,
        description="What we want the contract to say",
    )
    fallback_position: Optional[str] = Field(
        None,
        max_length=MAX_TEXT,
        description="The most we will accept if the standard is refused",
    )
    severity_if_violated: Severity = "Medium"
    absence_meets: bool = Field(
        False,
        description="True if having no clause on this topic is fine for us "
        "(e.g. no auto-renewal or no non-compete clause)",
    )
    applies_to: list[str] = Field(
        default_factory=list,
        max_length=20,
        description="Contract types this rule applies to (matched against the classifier's "
        "contract_type, case-insensitive substring). Empty = all contracts.",
    )

    @field_validator("rule_id")
    @classmethod
    def _slug(cls, value: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
        if not slug:
            raise ValueError("rule_id must contain letters or digits")
        return slug

    def applies(self, contract_type: Optional[str]) -> bool:
        if not self.applies_to or not contract_type:
            return True
        kind = contract_type.lower()
        return any(t.strip().lower() in kind for t in self.applies_to if t.strip())


class Playbook(BaseModel):
    name: str = Field("Company playbook", max_length=200)
    # each rule costs an LLM call per review, so keep the list bounded
    rules: list[PlaybookRule] = Field(default_factory=list, max_length=MAX_RULES)

    @field_validator("rules")
    @classmethod
    def _unique_ids(cls, rules: list[PlaybookRule]) -> list[PlaybookRule]:
        seen: set[str] = set()
        for rule in rules:
            if rule.rule_id in seen:
                raise ValueError(f"Duplicate rule_id: {rule.rule_id}")
            seen.add(rule.rule_id)
        return rules


# --- LLM step outputs -------------------------------------------------------------------


class RuleClauses(LLMOutput):
    rule_id: str
    clause_ids: list[str] = Field(
        default_factory=list, description="Up to 4 clause ids relevant to this rule"
    )


class RuleClauseMap(LLMOutput):
    items: list[RuleClauses] = Field(default_factory=list)


class PlaybookAssessment(LLMOutput):
    status: AssessmentStatus = Field(
        description="meets = matches the standard; fallback = only the fallback is met; "
        "deviates = worse than the fallback; not_addressed = these clauses don't cover the topic"
    )
    clause_id: Optional[str] = Field(
        None, description="Clause the assessment is based on"
    )
    excerpt: Optional[str] = Field(
        None,
        description="Exact quote (one sentence or less) from that clause; null if not_addressed",
    )
    explanation: str
    suggested_change: Optional[str] = Field(
        None, description="Wording that would bring the clause to the standard position"
    )


# --- Result returned to the API ---------------------------------------------------------


class PlaybookFinding(BaseModel):
    rule_id: str
    topic: str
    status: PlaybookStatus
    severity: Optional[Severity] = Field(
        None,
        description="Rule severity when the contract deviates, doesn't address it or needs "
        "review; Low when only the fallback is met; null when it meets the standard",
    )
    rule_severity: Severity = Field(
        "Medium", description="The rule's severity_if_violated"
    )
    based_on_absence: bool = Field(
        False,
        description="Result comes from the topic being absent, so there is no quote",
    )
    clause_id: Optional[str] = None
    excerpt: Optional[str] = None
    standard_position: str
    explanation: str
    suggested_change: Optional[str] = None

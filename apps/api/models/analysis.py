"""Structured models for the clause-by-clause contract analysis pipeline."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

Severity = Literal["Low", "Medium", "High"]


class Clause(BaseModel):
    clause_id: str = Field(description="Stable id such as 'C3', used for citations")
    heading: str = Field(description="Clause number/title as written, e.g. '7. Termination'")
    text: str


class _CitedFinding(BaseModel):
    clause_id: str = Field(description="Id of the clause this finding comes from, e.g. 'C3'")
    excerpt: str = Field(
        description="Short exact quote (one sentence or less) copied verbatim from that clause"
    )


class RiskFinding(_CitedFinding):
    risk_type: str = Field(description="e.g. Liability, Termination, Ambiguity, Indemnity, IP")
    risk_level: Severity
    explanation: str
    recommendation: str


class ObligationFinding(_CitedFinding):
    obligated_party: str
    obligation: str
    deadline: Optional[str] = None
    penalty: Optional[str] = None


class ComplianceFinding(_CitedFinding):
    regulation: str = Field(description="Law or regulation concerned, e.g. 'DPDP Act 2023'")
    issue: str
    severity: Severity
    recommendation: str


class RiskFindings(BaseModel):
    findings: list[RiskFinding] = Field(default_factory=list)


class ObligationFindings(BaseModel):
    findings: list[ObligationFinding] = Field(default_factory=list)


class ComplianceFindings(BaseModel):
    findings: list[ComplianceFinding] = Field(default_factory=list)


class RejectedFinding(BaseModel):
    category: Literal["risk", "obligation", "compliance"]
    clause_id: str
    excerpt: str
    reason: str


class ContractAnalysis(BaseModel):
    document_id: str
    filename: Optional[str] = None
    generated_at: datetime
    clause_count: int
    risks: list[RiskFinding]
    obligations: list[ObligationFinding]
    compliance: list[ComplianceFinding]
    rejected: list[RejectedFinding] = Field(
        default_factory=list,
        description="Findings dropped by the verifier because their quote was not in the contract",
    )
    errors: list[str] = Field(default_factory=list)

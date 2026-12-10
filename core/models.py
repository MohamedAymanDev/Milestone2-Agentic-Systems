from typing import Literal
from pydantic import BaseModel, Field


class ProposalInput(BaseModel):
    """Input describing a business proposal."""

    title: str
    department: str
    vendor: str
    amount: float = Field(gt=0)
    expected_annual_benefit: float = Field(gt=0)
    description: str
    project_year: int = Field(gt=0)


class FinancialMetrics(BaseModel):
    """Deterministic financial calculations."""

    total_cost: float
    total_benefit: float
    roi: float
    net_benefit: float
    payback_months: float
    npv: float


class DecisionMemo(BaseModel):
    """Structured decision memo returned by the AI council."""

    decision: Literal[
        "APPROVE",
        "APPROVE_WITH_CONDITIONS",
        "REJECT",
        "ESCALATE"
    ]

    risk_level: Literal["LOW", "MEDIUM", "HIGH"]

    doa_tier: str

    needs_human_review: bool

    signoff_reason: str

    executive_summary: str

    compliance_findings: str

    financial_findings: str

    market_finding: str

    recommended_action: str


class AgentStepTrace(BaseModel):
    """Human-readable log entry for an agent step."""

    speaker: str

    step_type: str

    content: str


class CouncilResult(BaseModel):
    """Complete output returned by the AI council."""

    proposal_input: ProposalInput

    memo: DecisionMemo

    trace: list[AgentStepTrace] = Field(default_factory=list)
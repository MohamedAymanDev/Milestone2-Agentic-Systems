from pydantic import ValidationError

from core.models import (
    ProposalInput,
    FinancialMetrics,
    DecisionMemo,
    AgentStepTrace,
    CouncilResult,
)


def test_valid_proposal():
    """Test ProposalInput with valid business proposal data."""

    proposal = ProposalInput(
        title="AI Customer Support",
        department="IT",
        vendor="OpenAI",
        amount=50000,
        expected_annual_benefit=80000,
        description="Automate customer support using AI.",
    )

    assert proposal.amount == 50000
    assert proposal.expected_annual_benefit == 80000

    print("PASS: Valid proposal accepted.")


def test_negative_proposal_amount():
    """Test that negative proposal amounts are rejected."""

    try:
        ProposalInput(
            title="AI Customer Support",
            department="IT",
            vendor="OpenAI",
            amount=-50000,
            expected_annual_benefit=80000,
            description="Automate customer support using AI.",
        )
    except ValidationError:
        print("PASS: Negative proposal amount rejected.")
        return

    raise AssertionError("Negative proposal amount was accepted.")


def test_inconsistent_financial_metrics():
    """Test whether inconsistent financial metrics are detected."""

    metrics = FinancialMetrics(
        total_cost=50000,
        total_benefit=80000,
        net_benefit=100000,
        roi=60,
        payback_months=-5,
        npv=-10000,
    )

    print("WARNING: Financial model accepted inconsistent metrics.")
    print(metrics)


if __name__ == "__main__":
    test_valid_proposal()
    test_negative_proposal_amount()
    test_inconsistent_financial_metrics()
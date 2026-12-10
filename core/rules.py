"""Deterministic corporate rules.

Keeping business rules and thresholds in pure Python
ensures they cannot be hallucinated and can be tested easily.
"""

# CONSTANTS

DOA_CONTROLLER_THRESHOLD = 25_000.0
DOA_CFO_THRESHOLD = 100_000.0

DEFAULT_DISCOUNT_RATE = 0.10
MAX_PAYBACK_MONTHS = 24.0
MIN_ROI_PERCENT = 20.0


# 1. Delegation of Authority

def get_doa_tier(amount: float) -> str:
    """Return the corporate delegation of authority approval tier."""

    if amount <= DOA_CONTROLLER_THRESHOLD:
        return "tier 1 - department manager"

    elif amount <= DOA_CFO_THRESHOLD:
        return "tier 2 - chief financial officer"

    else:
        return "tier 3 - chief executive officer, investment committee"


# 2. Financial Metrics

def compute_financial_metrics(
    amount: float,
    expected_annual_benefits: float,
    project_years: float,
    discount_rate: float = DEFAULT_DISCOUNT_RATE,
) -> dict[str, float | bool | None]:
    """Calculate total benefits, net benefit, ROI, payback months, and NPV."""

    total_benefits = expected_annual_benefits * project_years

    net_benefit = total_benefits - amount

    roi = (net_benefit / amount) * 100.0 if amount > 0 else None

    if expected_annual_benefits > 0:
        payback_months = amount / (expected_annual_benefits / 12.0)
    else:
        payback_months = None

    npv = -amount + sum(
        expected_annual_benefits / ((1 + discount_rate) ** year)
        for year in range(1, int(project_years) + 1)
    )

    return {
        "total_cost": amount,
        "total_benefit": total_benefits,
        "net_benefit": net_benefit,
        "roi": roi,
        "payback_months": payback_months,
        "npv": npv,
    }


# 3. Human Signoff Requirements

def evaluate_signoff_requirements(
    amount_usd: float,
    decision: str,
    risk_level: str,
) -> tuple[bool, str]:
    """Determine deterministic signoff requirements."""

    reason: list[str] = []

    if amount_usd > DOA_CFO_THRESHOLD:
        reason.append("requires CFO approval")

    if risk_level.upper() == "HIGH":
        reason.append("risk level assessed as high")

    if decision.upper() in {"REJECT", "ESCALATE"}:
        reason.append(f"decision is {decision.upper()}")

    if not reason:
        return False, "within policy bounds; standard approval process"

    return True, "; ".join(reason)
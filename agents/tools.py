"""Deterministic and external tools used by worker agents."""

import json
from pathlib import Path

from langchain_core.tools import tool

from core.rules import get_doa_tier, compute_financial_metrics
from infra.config import get_settings


MAX_WEB_RESULTS_CHARS = 1000


def load_policies(policies_path: Path | None = None) -> list[dict]:
    """Load corporate policies from a JSON file."""

    path = policies_path or get_settings().policies_path

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def search_policies_text(
    topic: str,
    policies_path: Path | None = None
) -> str:
    """Match a topic query against policies and return readable clauses."""

    policies = load_policies(policies_path)

    tokens = {
        word.strip(".,?!").lower()
        for word in topic.split()
        if len(word) > 2
    }

    scored: list[tuple[int, dict]] = []

    for policy in policies:
        clauses = policy.get("clauses", [])

        if not isinstance(clauses, list):
            clauses = [str(clauses)]

        haystack = " ".join([
            str(policy.get("topic", "")),
            str(policy.get("rule", "")),
            " ".join(str(clause) for clause in clauses),
        ]).lower()

        hits = sum(1 for token in tokens if token in haystack)

        if hits > 0:
            scored.append((hits, policy))

    scored.sort(key=lambda pair: pair[0], reverse=True)

    top_items = [policy for _, policy in scored[:3]] or policies[:3]

    lines = []

    for policy in top_items:
        clauses = policy.get("clauses", [])

        if not isinstance(clauses, list):
            clauses = [str(clauses)]

        policy_text = (
            f"{policy.get('id', 'Unknown')} | "
            f"{policy.get('topic', 'Unknown')} - "
            f"{policy.get('rule', '')}\n"
            + "\n".join(str(clause) for clause in clauses)
        )

        lines.append(policy_text)

    return "\n\n".join(lines)


@tool
def check_policy(topic: str) -> str:
    """Look up internal delegation of authority and compliance policies."""

    return search_policies_text(topic)


@tool
def calculate_financial(
    amount: float,
    expected_annual_benefits: float,
    project_years: float,
    discount_rate: float = 0.10,
) -> str:
    """Calculate DOA tier, NPV, ROI, and payback period."""

    metrics = compute_financial_metrics(
        amount=amount,
        expected_annual_benefits=expected_annual_benefits,
        project_years=project_years,
        discount_rate=discount_rate,
    )

    doa_tier = get_doa_tier(amount)

    return json.dumps(
        {
            "doa_tier": doa_tier,
            **metrics,
        },
        indent=2,
    )


@tool
def search_web(query: str) -> str:
    """Search the web for vendor reputation, SaaS compliance, or pricing."""

    try:
        from ddgs import DDGS

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))

        if not results:
            return "No results found for query: " + query

        formatted = [
            (
                f"- {result.get('title', 'Result')}: "
                f"{result.get('body', '')} "
                f"(URL: {result.get('href', '')})"
            )
            for result in results
        ]

        return "\n".join(formatted)[:MAX_WEB_RESULTS_CHARS]

    except Exception as error:
        return f"Error occurred while searching web: {error}"
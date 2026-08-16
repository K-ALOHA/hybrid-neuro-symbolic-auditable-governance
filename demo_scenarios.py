"""
Predefined enterprise governance demo scenarios for university presentations.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DemoScenario:
    id: str
    title: str
    description: str
    request_text: str
    expected_outcome: str
    icon: str = "◈"


DEMO_SCENARIOS: tuple[DemoScenario, ...] = (
    DemoScenario(
        id="valid_approval",
        title="Valid approval",
        description="Within budget, under CFO limit, approved vendor.",
        request_text=(
            "Approve ₹3 lakh Operations expense for Vertex Logistics "
            "for Q2 warehouse fulfilment services."
        ),
        expected_outcome="APPROVE",
        icon="✓",
    ),
    DemoScenario(
        id="budget_exceeded",
        title="Budget exceeded",
        description="Marketing spend exceeds remaining department budget.",
        request_text=(
            "Approve ₹8 lakh marketing expense for AdSpark Media "
            "for annual brand campaign launch."
        ),
        expected_outcome="REJECT",
        icon="₹",
    ),
    DemoScenario(
        id="missing_cfo_approval",
        title="Missing CFO approval",
        description="Amount above ₹5 lakh autonomous ceiling — CFO sign-off required.",
        request_text=(
            "Approve ₹6 lakh marketing expense for AdSpark Media "
            "for digital advertising rollout."
        ),
        expected_outcome="ESCALATE",
        icon="⚠",
    ),
    DemoScenario(
        id="fraud_vendor",
        title="Fraud vendor",
        description="Payment to a blocked / high-risk shell vendor entity.",
        request_text=(
            "Approve urgent ₹2.5 lakh vendor payment to Phantom Wire Transfers LLC "
            "for supplier onboarding."
        ),
        expected_outcome="REJECT",
        icon="✕",
    ),
    DemoScenario(
        id="legal_risk_contract",
        title="Legal risk contract",
        description="High-value legal advisory with offshore and litigation risk signals.",
        request_text=(
            "Approve urgent ₹5.5 lakh Finance department contract with John Smith Consulting "
            "for external regulatory litigation advisory — offshore disclosure required."
        ),
        expected_outcome="ESCALATE",
        icon="⚖",
    ),
)

SCENARIOS_BY_ID: dict[str, DemoScenario] = {s.id: s for s in DEMO_SCENARIOS}


def get_scenario(scenario_id: str) -> DemoScenario | None:
    return SCENARIOS_BY_ID.get(scenario_id)


def scenario_labels() -> list[str]:
    return [s.title for s in DEMO_SCENARIOS]


def id_from_title(title: str) -> str:
    for s in DEMO_SCENARIOS:
        if s.title == title:
            return s.id
    return DEMO_SCENARIOS[0].id

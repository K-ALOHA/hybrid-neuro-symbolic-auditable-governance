"""Phase 4 regressions for registry-backed procurement policy scope."""

from policy.engine.interaction_engine import InteractionEngine
from policy.engine.policy_engine import PolicyEngine


def _scoped_policy_ids(facts: dict[str, object]) -> set[str]:
    result = InteractionEngine(PolicyEngine()).evaluate(facts, evidence=[], domain="procurement")
    return {policy["policy_id"] for policy in result["policy_results"]}


def test_p002_is_not_scoped_for_purchase_committee_route() -> None:
    """P002's applicability note limits it to direct purchase without quotation."""
    policy_ids = _scoped_policy_ids(
        {
            "amount": 50_000,
            "gem_availability": False,
            "procurement_route": "purchase_committee",
            "purchase_committee_formed": True,
            "purchase_committee_approval": True,
        }
    )

    assert policy_ids == {"P003"}


def test_standard_bidding_excludes_open_and_single_tender_policies() -> None:
    """P006 requires open mode; P008 requires single/proprietary mode; P009 is below threshold."""
    policy_ids = _scoped_policy_ids(
        {
            "amount": 300_000,
            "gem_availability": False,
            "procurement_route": "standard_bidding",
            "tender_mode": "limited",
            "bidder_count": 3,
            "e_procurement_used": True,
        }
    )

    assert policy_ids == {"P005", "P007", "P010"}


def test_open_tender_keeps_open_tender_and_procedural_overlays() -> None:
    """P006, P009 and P010 apply at the registry's open/e-publishing thresholds."""
    policy_ids = _scoped_policy_ids(
        {
            "amount": 2_500_000,
            "gem_availability": False,
            "procurement_route": "open_tender",
            "tender_mode": "open",
            "bidder_count": 3,
            "e_publish_done": True,
            "e_procurement_used": True,
        }
    )

    assert policy_ids == {"P006", "P009", "P010"}


def test_p001_has_no_amount_threshold_in_registry_or_evaluation() -> None:
    """P001_C1/C2 depend only on GeM availability and route, not procurement value."""
    result = PolicyEngine().evaluate_one(
        "P001",
        {
            "amount": 300_000,
            "gem_availability": True,
            "procurement_route": "standard_bidding",
        },
        evidence=[],
        domain="procurement",
    )

    assert result is not None
    assert result["satisfied_conditions"] == ["P001_C1", "P001_C2"]


def test_p011_is_scoped_for_outside_gem_route_when_gem_is_available() -> None:
    """P011 is P001's registry-defined evidence gate for outside-GeM procurement."""
    policy_ids = _scoped_policy_ids(
        {
            "amount": 50_000,
            "gem_availability": True,
            "procurement_route": "purchase_committee",
            "purchase_committee_formed": True,
            "purchase_committee_approval": True,
        }
    )

    assert policy_ids == {"P001", "P003", "P011"}


def test_p009_below_threshold_is_not_failed_by_unrelated_false_fact() -> None:
    """Only an explicit e-publication failure can fail the P009 requirement."""
    result = PolicyEngine().evaluate_one(
        "P009",
        {
            "amount": 2_499_999,
            "gem_availability": False,
            "procurement_route": "open_tender",
            "tender_mode": "open",
            "e_publish_done": True,
        },
        evidence=[],
        domain="procurement",
    )

    assert result is not None
    assert result["status"] == "PASS"

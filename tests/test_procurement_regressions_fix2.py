import pytest

from governor_agent import GovernorAgent


def test_explicit_direct_purchase_below_limit_remains_direct():
    gov = GovernorAgent()
    extraction = {"domain": "procurement", "procurement_route": "direct_purchase", "amount": 20000}
    out = gov.evaluate(extraction, raw_text="explicit direct purchase, small amount")
    assert out["procurement_route"] == "direct_purchase"


def test_explicit_direct_purchase_above_limit_overridden_to_purchase_committee():
    gov = GovernorAgent()
    # explicit direct_purchase but amount above direct limit (25000)
    extraction = {"domain": "procurement", "procurement_route": "direct_purchase", "amount": 50000}
    out = gov.evaluate(extraction, raw_text="explicit direct purchase, large amount")
    assert out["procurement_route"] == "purchase_committee"


def test_exact_boundary_value_follow_repository_semantics():
    gov = GovernorAgent()
    # amount exactly equal to direct limit should remain direct_purchase
    extraction = {"domain": "procurement", "procurement_route": "direct_purchase", "amount": 25000}
    out = gov.evaluate(extraction, raw_text="boundary amount")
    assert out["procurement_route"] == "direct_purchase"


def test_limited_tender_behaviour_unchanged():
    gov = GovernorAgent()
    extraction = {"domain": "procurement", "tender_mode": "limited", "amount": 300000}
    out = gov.evaluate(extraction, raw_text="limited tender")
    assert out["procurement_route"] == "limited_tender"


def test_single_tender_behaviour_unchanged():
    gov = GovernorAgent()
    extraction = {"domain": "procurement", "tender_mode": "single", "amount": 50000}
    out = gov.evaluate(extraction, raw_text="single tender")
    assert out["procurement_route"] == "single_tender"

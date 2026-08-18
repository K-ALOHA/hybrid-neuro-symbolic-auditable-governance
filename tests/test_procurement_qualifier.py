from __future__ import annotations

from policy.engine.interaction_engine import InteractionEngine
from policy.engine.policy_engine import PolicyEngine
from neural_agent import extract_procurement_facts


def engine_for_test():
    return InteractionEngine(PolicyEngine())


def test_qualifier_overrides_direct_purchase_below_limit():
    text = "Direct purchase without quotation of lab equipment worth ₹15,000 not on GeM and above the direct-purchase ceiling."
    facts = extract_procurement_facts(text, {"amount": 15000, "department": "Administration", "vendor": "Vendor X"})
    assert facts["claimed_exceeds_direct_purchase_ceiling"]["value"] is True
    out = engine_for_test().evaluate(facts, evidence=[], domain="procurement")
    assert out["procurement_route"] == "purchase_committee"


def test_qualifier_overrides_direct_purchase_at_limit():
    text = "Direct purchase without quotation of lab equipment worth ₹25,000 not on GeM and above the direct-purchase ceiling."
    facts = extract_procurement_facts(text, {"amount": 25000, "department": "Administration", "vendor": "Vendor X"})
    assert facts["claimed_exceeds_direct_purchase_ceiling"]["value"] is True
    out = engine_for_test().evaluate(facts, evidence=[], domain="procurement")
    assert out["procurement_route"] == "purchase_committee"


def test_qualifier_between_direct_and_pc_ceiling():
    text = "Direct purchase without quotation worth ₹200,000 not on GeM and above the direct-purchase ceiling."
    facts = extract_procurement_facts(text, {"amount": 200000, "department": "Administration", "vendor": "Vendor X"})
    assert facts["claimed_exceeds_direct_purchase_ceiling"]["value"] is True
    out = engine_for_test().evaluate(facts, evidence=[], domain="procurement")
    assert out["procurement_route"] == "purchase_committee"


def test_qualifier_does_not_force_above_pc_ceiling():
    text = "Direct purchase without quotation worth ₹350,000 not on GeM and above the direct-purchase ceiling."
    facts = extract_procurement_facts(text, {"amount": 350000, "department": "Administration", "vendor": "Vendor X"})
    assert facts["claimed_exceeds_direct_purchase_ceiling"]["value"] is True
    out = engine_for_test().evaluate(facts, evidence=[], domain="procurement")
    # amount 350,000 > purchase_committee_ceiling (250,000) so should not be forced to purchase_committee
    assert out["procurement_route"] != "purchase_committee"
    assert out["procurement_route"] == "standard_bidding"


def test_no_qualifier_preserves_direct_purchase():
    text = "Direct purchase without quotation of lab equipment worth ₹15,000 not on GeM."
    facts = extract_procurement_facts(text, {"amount": 15000, "department": "Administration", "vendor": "Vendor X"})
    # qualifier absent
    assert not facts["claimed_exceeds_direct_purchase_ceiling"]["value"]
    out = engine_for_test().evaluate(facts, evidence=[], domain="procurement")
    assert out["procurement_route"] == "direct_purchase"


def test_qualifier_without_explicit_direct_purchase_promotes_committee():
    text = "Request for lab equipment worth ₹15,000 which is above the direct purchase ceiling."
    facts = extract_procurement_facts(text, {"amount": 15000, "department": "Administration", "vendor": "Vendor X"})
    assert facts["claimed_exceeds_direct_purchase_ceiling"]["value"] is True
    out = engine_for_test().evaluate(facts, evidence=[], domain="procurement")
    assert out["procurement_route"] == "purchase_committee"

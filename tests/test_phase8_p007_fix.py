"""
Regression tests for PHASE8: P007 compliance status derivation fix.

Issue: P007 (Limited Tender Process Compliance) was returning REVIEW_REQUIRED
when the amount was outside the limited_tender band but bidders were sufficient.
This occurred because untriggered compliance policies defaulted to REVIEW_REQUIRED
instead of PASS.

Root Cause: In policy_engine.py _derive_status(), when trigger_result == "FALSE" 
for a compliance policy, the default was REVIEW_REQUIRED. However, semantics vary:
- If only scope conditions fail (e.g., amount band), the policy doesn't apply → PASS
- If enforcement conditions fail (e.g., bidder count) despite declaration, → REVIEW_REQUIRED

Fix: Add condition-aware logic to distinguish between scope and enforcement failures.
For P007 specifically:
- If C1 (amount band) fails but C2 and C3 pass → PASS (policy scope doesn't apply)
- If C3 (bidder count) fails and C2 passes → REVIEW_REQUIRED (enforcement violation)
"""

import pytest
from policy.engine.policy_engine import PolicyEngine


class TestPhase8P007ComplianceStatusDerivation:
    """Test P007 status derivation for different condition failure combinations."""

    def test_p007_scope_failure_returns_pass(self):
        """P007 returns PASS when amount is outside band but bidders are sufficient."""
        engine = PolicyEngine()
        facts = {
            "amount": 180000,  # Below limited_tender_min (250000)
            "entity": "central_government",
            "procurement_type": "goods",
            "tender_mode": "limited",
            "bidder_count": 3,  # >= minimum_lte_bidders (3)
        }
        result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
        assert result is not None
        assert result["status"] == "PASS"
        assert result["trigger_result"] == "FALSE"
        assert "P007_C1" in result["failed_conditions"]
        assert "P007_C2" in result["satisfied_conditions"]
        assert "P007_C3" in result["satisfied_conditions"]

    def test_p007_enforcement_failure_returns_review_required(self):
        """P007 returns REVIEW_REQUIRED when bidder count is insufficient despite limited tender declaration."""
        engine = PolicyEngine()
        facts = {
            "amount": 400000,  # Within limited_tender band (250k-2.5m)
            "entity": "central_government",
            "procurement_type": "goods",
            "tender_mode": "limited",
            "bidder_count": 2,  # < minimum_lte_bidders (3)
        }
        result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
        assert result is not None
        assert result["status"] == "REVIEW_REQUIRED"
        assert result["trigger_result"] == "FALSE"
        assert "P007_C3" in result["failed_conditions"]
        assert "P007_C2" in result["satisfied_conditions"]

    def test_p007_all_conditions_satisfied_returns_pass(self):
        """P007 returns PASS when all conditions are satisfied (trigger TRUE, evidence not required)."""
        engine = PolicyEngine()
        facts = {
            "amount": 500000,  # Within band
            "entity": "central_government",
            "procurement_type": "goods",
            "tender_mode": "limited",
            "bidder_count": 3,  # >= minimum
        }
        result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
        assert result is not None
        assert result["status"] == "PASS"
        assert result["trigger_result"] == "TRUE"
        # When trigger is TRUE, all conditions are satisfied
        assert "P007_C1" in result["satisfied_conditions"]
        assert "P007_C2" in result["satisfied_conditions"]
        assert "P007_C3" in result["satisfied_conditions"]

    def test_p007_multiple_scope_failures_with_enforcement_pass(self):
        """P007 returns PASS when amount is outside band (both C1 bounds) but bidders sufficient."""
        engine = PolicyEngine()
        facts = {
            "amount": 2500001,  # Above open_tender_threshold (not in limited_tender band)
            "entity": "central_government",
            "procurement_type": "goods",
            "tender_mode": "limited",
            "bidder_count": 3,
        }
        result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
        assert result is not None
        # When amount is outside band AND tender_mode is limited, C1 fails
        # But C2 (tender mode check) and C3 (bidder count) both pass
        # So policy scope doesn't apply → PASS
        assert result["status"] == "PASS"

    def test_p007_scope_and_enforcement_both_fail_returns_review_required(self):
        """When both scope and enforcement conditions fail, return REVIEW_REQUIRED (enforcement takes precedence)."""
        engine = PolicyEngine()
        facts = {
            "amount": 100000,  # Below limited_tender_min (250000)
            "entity": "central_government",
            "procurement_type": "goods",
            "tender_mode": "limited",
            "bidder_count": 2,  # < minimum (3)
        }
        result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
        assert result is not None
        # C1 fails (amount below range)
        # C2 passes (tender mode = limited)
        # C3 fails (bidders < 3)
        # Since C3 fails despite C2 being true, escalate for enforcement review
        assert result["status"] == "REVIEW_REQUIRED"

    def test_p003_scope_failure_returns_pass_when_amount_is_below_purchase_committee_threshold(self):
        """P003 is not in scope when the value falls below the purchase committee band."""
        engine = PolicyEngine()
        facts = {
            "amount": 20000,
            "entity": "central_government",
            "procurement_type": "goods",
            "purchase_committee_formed": True,
            "purchase_committee_approval": True,
        }
        result = engine.evaluate_one("P003", facts, evidence=[], domain="procurement")
        assert result is not None
        assert result["trigger_result"] == "FALSE"
        assert result["status"] == "PASS"
        assert "P003_C1" in result["failed_conditions"]

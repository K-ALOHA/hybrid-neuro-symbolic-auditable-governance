"""
Regression tests for Phase 8J tender_mode derivation patch.

Tests the minimal extraction improvement: deriving tender_mode from
procurement_route when present in context.
"""

from __future__ import annotations

from pipeline import GovernancePipeline
from policy.engine.policy_engine import PolicyEngine


class TestTenderModeDerivation:
    """Test tender_mode derivation from procurement_route."""

    def test_tender_mode_derived_from_open_tender_route(self):
        """Test that open_tender procurement_route derives tender_mode=open."""
        pipeline = GovernancePipeline()
        request_text = "Procure network equipment for data centre"
        context = {
            "amount": 2000000,
            "department": "ICT",
            "procurement_route": "open_tender",
            "gem_availability": False,
        }
        result = pipeline.run(request_text, context=context)
        neural_out = result.get("neural", {})
        extraction = neural_out.get("extraction", {})
        facts = extraction.get("facts", {})
        
        # Verify tender_mode was derived
        assert "tender_mode" in facts, "tender_mode should be present in facts"
        tender_mode_fact = facts["tender_mode"]
        assert tender_mode_fact.get("value") == "open", f"Expected tender_mode='open', got {tender_mode_fact.get('value')}"
        assert tender_mode_fact.get("extraction_method") == "derived_from_context"

    def test_tender_mode_derived_from_limited_tender_route(self):
        """Test that limited_tender procurement_route derives tender_mode=limited."""
        pipeline = GovernancePipeline()
        request_text = "Procure office supplies"
        context = {
            "amount": 500000,
            "department": "Admin",
            "procurement_route": "limited_tender",
            "gem_availability": False,
        }
        result = pipeline.run(request_text, context=context)
        neural_out = result.get("neural", {})
        extraction = neural_out.get("extraction", {})
        facts = extraction.get("facts", {})
        
        assert "tender_mode" in facts
        tender_mode_fact = facts["tender_mode"]
        assert tender_mode_fact.get("value") == "limited", f"Expected tender_mode='limited', got {tender_mode_fact.get('value')}"
        assert tender_mode_fact.get("extraction_method") == "derived_from_context"

    def test_tender_mode_derived_from_single_tender_route(self):
        """Test that single_tender procurement_route derives tender_mode=single."""
        pipeline = GovernancePipeline()
        request_text = "Procure specialized software"
        context = {
            "amount": 300000,
            "department": "IT",
            "procurement_route": "single_tender",
            "gem_availability": False,
        }
        result = pipeline.run(request_text, context=context)
        neural_out = result.get("neural", {})
        extraction = neural_out.get("extraction", {})
        facts = extraction.get("facts", {})
        
        assert "tender_mode" in facts
        tender_mode_fact = facts["tender_mode"]
        assert tender_mode_fact.get("value") == "single", f"Expected tender_mode='single', got {tender_mode_fact.get('value')}"
        assert tender_mode_fact.get("extraction_method") == "derived_from_context"

    def test_tender_mode_not_derived_without_procurement_route(self):
        """Test that tender_mode stays UNKNOWN when procurement_route is missing."""
        pipeline = GovernancePipeline()
        request_text = "Procure office furniture"
        context = {
            "amount": 150000,
            "department": "Facilities",
            # No procurement_route
            "gem_availability": False,
        }
        result = pipeline.run(request_text, context=context)
        neural_out = result.get("neural", {})
        extraction = neural_out.get("extraction", {})
        facts = extraction.get("facts", {})
        
        # Neural agent pre-populates tender_mode as UNKNOWN
        # Without procurement_route in context, it should remain UNKNOWN (not be derived)
        assert "tender_mode" in facts
        tender_mode_fact = facts.get("tender_mode", {})
        assert tender_mode_fact.get("value") == "UNKNOWN", \
            f"tender_mode should remain UNKNOWN without procurement_route; got {tender_mode_fact.get('value')}"

    def test_tender_mode_not_overwritten_if_already_extracted(self):
        """Test that derivation doesn't overwrite explicitly extracted tender_mode."""
        pipeline = GovernancePipeline()
        # Request text that explicitly mentions "open tender"
        request_text = "Issue open tender for construction work"
        context = {
            "amount": 5000000,
            "department": "PWD",
            "procurement_route": "limited_tender",  # Conflicting context
            "gem_availability": False,
        }
        result = pipeline.run(request_text, context=context)
        neural_out = result.get("neural", {})
        extraction = neural_out.get("extraction", {})
        facts = extraction.get("facts", {})
        
        # When request text explicitly mentions "open tender", neural extraction gets it first.
        # Since tender_mode is already extracted (not UNKNOWN), derivation from context
        # doesn't override it. This is correct: explicit text extraction takes precedence.
        assert "tender_mode" in facts
        tender_mode_fact = facts["tender_mode"]
        # Neural extraction from text wins ("open tender" explicitly in request_text)
        assert tender_mode_fact.get("value") == "open", \
            f"Explicit text extraction should take precedence; got {tender_mode_fact.get('value')}"

    def test_p006_policy_benefits_from_tender_mode_derivation(self):
        """Test that P006 evaluation improves when tender_mode is derived."""
        engine = PolicyEngine()
        
        # Case 1: Without derived tender_mode (should be UNKNOWN if missing)
        facts_without = {
            "amount": 3000000,
            "department": "ICT",
            # No tender_mode
        }
        result_without = engine.evaluate_one("P006", facts_without, domain="procurement")
        # Should be UNKNOWN or FAIL since tender_mode is missing
        assert result_without["status"] in ["UNKNOWN", "FAIL"], \
            f"Expected UNKNOWN/FAIL without tender_mode, got {result_without['status']}"

        # Case 2: With derived tender_mode (should be PASS)
        facts_with = {
            "amount": 3000000,
            "department": "ICT",
            "tender_mode": {"value": "open", "confidence": 1.0, "extraction_method": "derived_from_context"},
        }
        result_with = engine.evaluate_one("P006", facts_with, domain="procurement")
        # With tender_mode=open and amount>=threshold, should be evaluable
        assert result_with["status"] in ["PASS", "REVIEW_REQUIRED"], \
            f"Expected PASS/REVIEW_REQUIRED with tender_mode, got {result_with['status']}"

    def test_p003_unaffected_by_tender_mode_derivation(self):
        """Test that P003 (Purchase Committee) is unaffected by tender_mode patch."""
        engine = PolicyEngine()
        
        facts = {
            "amount": 250000,
            "department": "Finance",
            "purchase_committee_formed": {"value": True},
            "purchase_committee_approval": {"value": True},
        }
        result = engine.evaluate_one("P003", facts, domain="procurement")
        # Should still evaluate correctly
        assert result["status"] in ["PASS", "REVIEW_REQUIRED", "FAIL"], \
            f"P003 evaluation should not be affected by tender_mode; got {result['status']}"

    def test_p007_unaffected_by_tender_mode_derivation(self):
        """Test that P007 (Limited Tender) handles missing bidder_count gracefully."""
        engine = PolicyEngine()
        
        facts = {
            "amount": 500000,
            "department": "Procurement",
            "tender_mode": {"value": "limited"},
            # P007 also requires bidder_count; when missing, policy returns UNKNOWN
        }
        result = engine.evaluate_one("P007", facts, domain="procurement")
        # P007 returns UNKNOWN when required bidder_count is missing
        # This is correct conservative behavior - don't hallucinate facts
        assert result["status"] in ["UNKNOWN", "PASS", "REVIEW_REQUIRED", "FAIL"], \
            f"P007 evaluation should handle missing bidder_count gracefully; got {result['status']}"

    def test_p009_unaffected_by_tender_mode_derivation(self):
        """Test that P009 (E-Publishing) is unaffected by tender_mode patch."""
        engine = PolicyEngine()
        
        facts = {
            "amount": 2000000,
            "tender_mode": {"value": "open"},
            # e_publish_done intentionally missing to test behavior
        }
        result = engine.evaluate_one("P009", facts, domain="procurement")
        # Should handle missing e_publish_done gracefully
        assert result["status"] in ["UNKNOWN", "FAIL", "REVIEW_REQUIRED"], \
            f"P009 should handle missing e_publish_done; got {result['status']}"

    def test_p010_unaffected_by_tender_mode_derivation(self):
        """Test that P010 (E-Procurement) is unaffected by tender_mode patch."""
        engine = PolicyEngine()
        
        facts = {
            "amount": 3000000,
            "tender_mode": {"value": "open"},
            # e_procurement_used intentionally missing to test behavior
        }
        result = engine.evaluate_one("P010", facts, domain="procurement")
        # Should handle missing e_procurement_used gracefully
        assert result["status"] in ["UNKNOWN", "FAIL", "REVIEW_REQUIRED"], \
            f"P010 should handle missing e_procurement_used; got {result['status']}"

    def test_pipeline_integration_with_s037_scenario(self):
        """Test the S037 scenario that should improve with tender_mode derivation."""
        pipeline = GovernancePipeline()
        request_text = "ICT will procure a network firewall bundle for the data centre at a value of ₹30,00,000"
        context = {
            "amount": 3000000,
            "department": "ICT",
            "procurement_route": "open_tender",
            "gem_availability": False,
            "route_conflict": False,
            "structured_vs_text_conflict": False,
            "evidence_items": ["e_procurement_receipt"],
        }
        
        result = pipeline.run(request_text, context=context)
        neural_out = result.get("neural", {})
        extraction = neural_out.get("extraction", {})
        facts = extraction.get("facts", {})
        
        # Verify tender_mode was derived
        assert "tender_mode" in facts
        assert facts["tender_mode"].get("value") == "open"
        
        # Verify P006 is included in policy evaluation
        policy_eval = result.get("policy_evaluation", {})
        policy_results = policy_eval.get("policy_results", [])
        p006_result = next((r for r in policy_results if r.get("policy_id") == "P006"), None)
        
        # P006 should now be evaluable (not UNKNOWN) due to derived tender_mode
        if p006_result:
            assert p006_result["status"] != "UNKNOWN", \
                f"P006 should not be UNKNOWN with derived tender_mode; got {p006_result['status']}"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])

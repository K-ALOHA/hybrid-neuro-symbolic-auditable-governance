"""
Phase 8E-E: Policy Semantics Reference Implementation

Reference model implementing the Phase 8E-D semantic contract.
This is NOT production code yet—a testable reference for correctness verification.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Literal

PolicyStatus = Literal["PASS", "FAIL", "NOT_APPLICABLE", "UNKNOWN", "REVIEW_REQUIRED"]


@dataclass
class PolicyEvaluationContext:
    """Context for policy evaluation."""
    policy_id: str
    trigger_conditions: list[tuple[str, str, str]]  # (condition_id, expression, result)
    required_facts: list[str]
    missing_facts: list[str]
    enforcement_conditions: list[tuple[str, str, str]]  # (condition_id, expression, result)
    evidence_status: dict[str, str]  # claim -> status
    is_violation_policy: bool


class PolicySemanticsReference:
    """Reference implementation of policy semantic contract."""
    
    @staticmethod
    def evaluate_trigger_applicability(
        trigger_conditions: list[tuple[str, str, str]],
        missing_required_facts: list[str],
        policy_id: str,
    ) -> tuple[bool, Literal["TRUE", "FALSE", "UNKNOWN"]]:
        """Evaluate if policy is applicable.
        
        Returns:
            (is_applicable, trigger_result)
            where is_applicable=True means policy applies
            and trigger_result shows TRUE/FALSE/UNKNOWN
        """
        # If any required fact for applicability is missing, cannot determine
        # applicability-specific facts for each policy
        if policy_id == "P003":
            # P003 requires amount for applicability
            if "amount" in missing_required_facts:
                return False, "UNKNOWN"
        
        if policy_id == "P001":
            # P001 requires gem_availability
            if "gem_availability" in missing_required_facts:
                return False, "UNKNOWN"
        
        if policy_id == "P005":
            # P005 requires amount
            if "amount" in missing_required_facts:
                return False, "UNKNOWN"
        
        # Evaluate all trigger conditions
        if not trigger_conditions:
            return False, "UNKNOWN"
        
        # Determine overall trigger result
        condition_results = [result for _, _, result in trigger_conditions]
        
        if all(r == "TRUE" for r in condition_results):
            return True, "TRUE"  # All conditions met, policy applies
        elif all(r == "FALSE" for r in condition_results):
            return False, "FALSE"  # No conditions met, policy doesn't apply
        elif any(r == "UNKNOWN" for r in condition_results):
            if any(r == "TRUE" for r in condition_results):
                # Some true, some unknown -> unclear applicability
                return False, "UNKNOWN"
            else:
                # All false or unknown, no definitive truth
                return False, "UNKNOWN"
        else:
            return False, "FALSE"
    
    @staticmethod
    def evaluate_enforcement_compliance(
        enforcement_conditions: list[tuple[str, str, str]],
        missing_enforcement_facts: list[str],
        evidence_status: dict[str, str],
        policy_id: str,
        is_violation_policy: bool,
    ) -> PolicyStatus:
        """Evaluate if enforcement/compliance requirements are met.
        
        Given that policy applies, check if compliance/enforcement is satisfied.
        """
        # Missing enforcement facts or evidence -> need review
        if missing_enforcement_facts:
            return "REVIEW_REQUIRED"
        
        if any(v == "MISSING" for v in evidence_status.values()):
            return "REVIEW_REQUIRED"
        
        if any(v == "CONFLICTING" for v in evidence_status.values()):
            return "REVIEW_REQUIRED"
        
        # Evaluate conditions
        if not enforcement_conditions:
            # No enforcement conditions defined -> assume PASS
            return "PASS"
        
        condition_results = [result for _, _, result in enforcement_conditions]
        
        if all(r == "TRUE" for r in condition_results):
            # All enforcement conditions met
            return "FAIL" if is_violation_policy else "PASS"
        elif any(r == "UNKNOWN" for r in condition_results):
            # Some enforcement condition is unknown
            return "REVIEW_REQUIRED"
        else:
            # Enforcement conditions not met
            return "FAIL" if is_violation_policy else "FAIL"
    
    @staticmethod
    def derive_policy_status(ctx: PolicyEvaluationContext) -> PolicyStatus:
        """Derive final policy status from evaluation context.
        
        Implements the semantic contract:
        1. Check applicability
        2. If applicable, check compliance
        3. Return status based on results
        """
        
        # Step 1: Determine applicability
        is_applicable, trigger_result = PolicySemanticsReference.evaluate_trigger_applicability(
            ctx.trigger_conditions,
            ctx.missing_facts,
            ctx.policy_id,
        )
        
        # Step 2: Return NOT_APPLICABLE if policy doesn't apply
        if not is_applicable and trigger_result == "FALSE":
            return "NOT_APPLICABLE"
        
        # Step 3: Return UNKNOWN if applicability cannot be determined
        if not is_applicable and trigger_result == "UNKNOWN":
            return "UNKNOWN"
        
        # Step 4: Policy is applicable. Check enforcement/compliance.
        if is_applicable:
            return PolicySemanticsReference.evaluate_enforcement_compliance(
                ctx.enforcement_conditions,
                ctx.missing_facts,  # enforcement facts are also in missing_facts
                ctx.evidence_status,
                ctx.policy_id,
                ctx.is_violation_policy,
            )
        
        # Shouldn't reach here
        return "UNKNOWN"
    
    @staticmethod
    def classify_missing_facts(policy_id: str, all_missing: list[str]) -> tuple[list[str], list[str]]:
        """Classify missing facts as applicability vs. enforcement.
        
        Returns (applicability_missing, enforcement_missing)
        """
        
        applicability_facts = {
            "P001": ["gem_availability"],
            "P002": ["amount", "gem_availability"],
            "P003": ["amount"],
            "P005": ["amount"],
            "P006": ["amount"],
            "P007": ["amount", "exception_valid_tender"],
            "P008": ["amount", "exception_valid_tender"],
            "P009": ["amount"],
            "P010": ["amount"],
            "P011": ["amount"],
        }.get(policy_id, [])
        
        applicability_missing = [f for f in all_missing if f in applicability_facts]
        enforcement_missing = [f for f in all_missing if f not in applicability_facts]
        
        return applicability_missing, enforcement_missing


def test_reference_semantics():
    """Quick smoke test of reference implementation."""
    print("Testing reference semantics...")
    
    # Test 1: P003 with amount known, committee unknown
    ctx = PolicyEvaluationContext(
        policy_id="P003",
        trigger_conditions=[
            ("P003_C1", "amount > direct_purchase_limit AND amount <= pc_ceiling", "TRUE"),
        ],
        required_facts=["amount", "purchase_committee_formed", "purchase_committee_approval"],
        missing_facts=["purchase_committee_formed", "purchase_committee_approval"],
        enforcement_conditions=[
            ("P003_C2", "purchase_committee_formed == true AND approval == true", "UNKNOWN"),
        ],
        evidence_status={},
        is_violation_policy=False,
    )
    
    status = PolicySemanticsReference.derive_policy_status(ctx)
    print(f"  P003 (committee unknown): {status} (expected REVIEW_REQUIRED)")
    assert status == "REVIEW_REQUIRED", f"Expected REVIEW_REQUIRED, got {status}"
    
    # Test 2: P001 with gem_availability = false (not applicable)
    ctx = PolicyEvaluationContext(
        policy_id="P001",
        trigger_conditions=[
            ("P001_C1", "gem_availability == true", "FALSE"),
        ],
        required_facts=["gem_availability"],
        missing_facts=[],
        enforcement_conditions=[],
        evidence_status={},
        is_violation_policy=True,
    )
    
    status = PolicySemanticsReference.derive_policy_status(ctx)
    print(f"  P001 (gem unavailable): {status} (expected NOT_APPLICABLE)")
    assert status == "NOT_APPLICABLE", f"Expected NOT_APPLICABLE, got {status}"
    
    # Test 3: P003 with amount unknown
    ctx = PolicyEvaluationContext(
        policy_id="P003",
        trigger_conditions=[
            ("P003_C1", "amount > direct_purchase_limit", "UNKNOWN"),
        ],
        required_facts=["amount"],
        missing_facts=["amount"],
        enforcement_conditions=[],
        evidence_status={},
        is_violation_policy=False,
    )
    
    status = PolicySemanticsReference.derive_policy_status(ctx)
    print(f"  P003 (amount unknown): {status} (expected UNKNOWN)")
    assert status == "UNKNOWN", f"Expected UNKNOWN, got {status}"
    
    print("✅ All tests passed")


if __name__ == "__main__":
    test_reference_semantics()

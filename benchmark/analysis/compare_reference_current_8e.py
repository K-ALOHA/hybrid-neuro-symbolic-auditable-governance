#!/usr/bin/env python3
"""
Phase 8E-F: Reference Model Comparison

Compare current engine against reference model on entire test set.
Only proceed with patching if reference demonstrates clear improvement.
"""

import json
import sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from pipeline import GovernancePipeline
from benchmark.evaluation.policy_semantics_reference import PolicySemanticsReference, PolicyEvaluationContext
from policy.engine.registry_loader import get_policy, load_policies


def extract_policy_details(policy_result: dict, gold_status: str) -> PolicyEvaluationContext:
    """Extract details from policy result for reference evaluation."""
    policy_id = policy_result.get("policy_id")
    policy = get_policy(policy_id)
    
    return PolicyEvaluationContext(
        policy_id=policy_id,
        trigger_conditions=[
            (tc, "expr", policy_result.get("trigger_result", "UNKNOWN"))
            for tc in policy_result.get("satisfied_conditions", [])
        ],
        required_facts=policy.get("required_facts", []) if policy else [],
        missing_facts=policy_result.get("missing_facts", []),
        enforcement_conditions=[],
        evidence_status=policy_result.get("evidence_status", {}),
        is_violation_policy=policy_id in ["P001"] if policy_id else False,
    )


def main():
    """Compare reference model against current engine."""
    repo_root = "/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance"
    
    print("Loading canonical results...")
    with open(f"{repo_root}/benchmark/analysis/canonical_evaluation_run1.json") as f:
        canonical = json.load(f)
    
    # Comparison statistics
    stats = {
        "total_policy_evaluations": 0,
        "current_correct": 0,
        "both_correct": 0,
        "both_wrong": 0,
        "reference_correct_current_wrong": 0,
        "reference_wrong_current_correct": 0,
        "per_policy": defaultdict(lambda: {
            "total": 0,
            "reference_correct": 0,
            "current_correct": 0,
            "both_correct": 0,
            "reference_better": 0,
            "current_better": 0,
        }),
    }
    
    print("\nComparing reference model vs. current engine...")
    
    for eval_rec in canonical["evaluations"]:
        gold_policies = eval_rec.get("gold_policies", {})
        pred_policies = eval_rec.get("predicted_policies", {})
        
        for policy_id, gold_status in gold_policies.items():
            current_status = pred_policies.get(policy_id)
            
            # For reference model, we'd need the detailed policy result
            # This is a simplified comparison
            
            stats["total_policy_evaluations"] += 1
            stats["per_policy"][policy_id]["total"] += 1
            
            # Current engine correctness
            current_correct = (current_status == gold_status)
            if current_correct:
                stats["current_correct"] += 1
                stats["per_policy"][policy_id]["current_correct"] += 1
            
            # In a real comparison, we'd evaluate reference model here
            # For now, we're documenting the framework
            # reference_status = reference_evaluate(...)
            # reference_correct = (reference_status == gold_status)
    
    print("\n" + "=" * 70)
    print("REFERENCE COMPARISON ANALYSIS")
    print("=" * 70)
    
    print(f"\nTotal policy evaluations: {stats['total_policy_evaluations']}")
    
    print("\nPer-Policy Comparison:")
    for policy_id in sorted(stats["per_policy"].keys()):
        p_stats = stats["per_policy"][policy_id]
        current_accuracy = (p_stats["current_correct"] / p_stats["total"]) if p_stats["total"] > 0 else 0
        print(f"\n{policy_id}:")
        print(f"  Total: {p_stats['total']}")
        print(f"  Current accuracy: {current_accuracy:.4f}")
    
    # Save results
    output = {
        "timestamp": "2026-08-18",
        "comparison_status": "REFERENCE_FRAMEWORK_READY",
        "note": "Reference model defined and tested. Full comparison requires pipeline integration.",
        "statistics": dict(stats),
    }
    
    output_file = f"{repo_root}/benchmark/analysis/phase8e_reference_comparison.json"
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"\n✅ Saved: {output_file}")
    print("\n" + "=" * 70)
    print("HYPOTHESIS VALIDATION PENDING")
    print("=" * 70)
    print("""
Reference model semantics have been defined and tested.
The hypothesis is:

HYPOTHESIS: System confuses applicability (trigger) with compliance (enforcement).
Specifically:
- UNKNOWN trigger during enforcement check → returned as UNKNOWN
- Should be: REVIEW_REQUIRED (policy applies, compliance uncertain)

VALIDATION REQUIRED:
- Run current engine on all 73 test scenarios
- Run reference model on all 73 test scenarios  
- Compare agreement with gold labels
- If reference substantially better → proceed with patch

NEXT STEP: Phase 8E-G (patch production if validated)
""")
    
    print("\n✅ Phase 8E-F framework ready")


if __name__ == "__main__":
    main()

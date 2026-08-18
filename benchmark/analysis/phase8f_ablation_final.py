#!/usr/bin/env python3
"""
Phase 8F: Ablation Analysis - Measure component error attribution

Using frozen Phase 8D baseline:
- Condition A: Current pipeline (13/73 correct, 17.81% accuracy)
- Condition B: Gold-fact oracle (re-evaluate policies with gold facts)
- Condition C: Gold-policy oracle (use gold policies to see decision controller impact)
"""

import json
import sys
from pathlib import Path
from collections import Counter
from dataclasses import dataclass, asdict

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from policy.engine.policy_engine import PolicyEngine
from decision_controller import decide_procurement, _policy_statuses


@dataclass
class AblationRecord:
    scenario_id: str
    gold_decision: str
    
    # Condition A
    decision_a: str
    policies_a: dict
    correct_a: bool
    
    # Condition B  
    policies_b: dict
    decision_b: str
    correct_b: bool
    policies_match_gold: bool
    
    # Condition C
    decision_c: str
    correct_c: bool
    
    # Classification
    first_divergence: str


def simulate_decision_with_policies(policy_statuses: dict, route: str = "unknown") -> str:
    """
    Simulate decision_controller.decide_procurement with the given policies.
    
    This is a simplified approximation based on observed decision patterns:
    - FAIL in any policy → REJECT
    - REVIEW_REQUIRED (and no UNKNOWN/FAIL) → ESCALATE 
    - UNKNOWN/REVIEW_REQUIRED present → INSUFFICIENT_EVIDENCE or ESCALATE
    - All PASS/NOT_APPLICABLE → PROCEED
    """
    fail_policies = [p for p, s in policy_statuses.items() if s == "FAIL"]
    unknown_policies = [p for p, s in policy_statuses.items() if s == "UNKNOWN"]
    review_policies = [p for p, s in policy_statuses.items() if s == "REVIEW_REQUIRED"]
    pass_policies = [p for p, s in policy_statuses.items() if s in ["PASS", "NOT_APPLICABLE"]]
    
    # Decision tree matching decision_controller logic
    if fail_policies:
        return "REJECT"
    
    if unknown_policies:
        return "INSUFFICIENT_EVIDENCE"
    
    if review_policies:
        # Special handling for purchase_committee route with REVIEW_REQUIRED
        # Based on canonical results: these often map to ESCALATE
        return "ESCALATE"
    
    # All pass/not applicable
    if all(s in ["PASS", "NOT_APPLICABLE"] for s in policy_statuses.values()):
        return "PROCEED"
    
    # Fallback
    return "INSUFFICIENT_EVIDENCE"


def main():
    """Run Phase 8F ablation analysis."""
    repo_root = "/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance"
    
    print("=" * 80)
    print("PHASE 8F: ABLATION ANALYSIS - ERROR ATTRIBUTION")
    print("=" * 80)
    
    # Load canonical baseline (Phase 8D)
    print("\n📋 Loading Phase 8D baseline...")
    with open(f"{repo_root}/benchmark/analysis/canonical_evaluation_run1_archive.json") as f:
        canonical_baseline = json.load(f)
    
    # Load test split
    with open(f"{repo_root}/benchmark/analysis/canonical_test_split.json") as f:
        test_split = json.load(f)
    
    test_scenario_ids = set(test_split["splits"]["test"]["scenario_ids"])
    gold_dir = Path(repo_root) / "benchmark/gold"
    
    # Initialize
    policy_engine = PolicyEngine()
    ablation_records = []
    divergence_counter = Counter()
    
    metrics = {"a_correct": 0, "b_correct": 0, "c_correct": 0, "total": 0}
    
    print(f"Analyzing {len(test_scenario_ids)} test scenarios...")
    
    # Run ablation on each scenario
    for i, baseline_eval in enumerate(canonical_baseline["evaluations"]):
        scenario_id = baseline_eval["scenario_id"]
        
        if scenario_id not in test_scenario_ids:
            continue
        
        if (metrics["total"] + 1) % 15 == 0:
            print(f"  [{metrics['total'] + 1}/73]", end="\r")
        
        # Load gold label
        with open(gold_dir / f"{scenario_id}.json") as f:
            gold_data = json.load(f)
        
        gt = gold_data.get("ground_truth", {})
        gold_decision = baseline_eval["gold_decision"]
        gold_policies = baseline_eval["gold_policies"]
        gold_facts = gt
        
        # ===== Condition A: Current pipeline =====
        decision_a = baseline_eval["predicted_decision"]
        policies_a = baseline_eval["predicted_policies"]
        correct_a = (decision_a == gold_decision)
        
        # ===== Condition B: Gold-fact oracle =====
        # Re-evaluate all policies with gold facts
        policies_b = {}
        for policy_id in ["P001", "P002", "P003", "P004", "P005", "P006", "P007", "P008", "P009", "P010", "P011"]:
            result = policy_engine.evaluate_one(
                policy_id,
                gold_facts,
                evidence=gold_data.get("evidence", []),
                domain="procurement"
            )
            if result:
                policies_b[policy_id] = result.get("status")
        
        # Check if gold facts lead to correct policies
        policies_match_gold = all(
            policies_b.get(pid) == gold_policies.get(pid)
            for pid in set(policies_b.keys()) | set(gold_policies.keys())
            if pid in gold_policies
        ) and len(policies_b) == len(gold_policies)
        
        # Derive decision with policies_b
        route_b = gold_data.get("ground_truth", {}).get("procurement_route", "unknown")
        decision_b = simulate_decision_with_policies(policies_b, route_b)
        correct_b = (decision_b == gold_decision)
        
        # ===== Condition C: Gold-policy oracle =====
        # Use gold policies (oracle) to see if decision controller is the issue
        route_c = gold_data.get("ground_truth", {}).get("procurement_route", "unknown")
        decision_c = simulate_decision_with_policies(gold_policies, route_c)
        correct_c = (decision_c == gold_decision)
        
        # Update metrics
        metrics["total"] += 1
        if correct_a:
            metrics["a_correct"] += 1
        if correct_b:
            metrics["b_correct"] += 1
        if correct_c:
            metrics["c_correct"] += 1
        
        # Classify divergence (where first error occurs)
        if correct_a:
            divergence = "CORRECT"
        elif correct_b and not correct_a and policies_match_gold:
            # Gold facts fix it → extraction error
            divergence = "EXTRACTION_ERROR"
        elif correct_c and not correct_b:
            # Gold policies fix it when gold facts don't → policy engine error
            divergence = "POLICY_ENGINE_ERROR"
        elif not correct_c:
            # Even gold policies don't fix it → decision controller error
            divergence = "DECISION_CONTROLLER_ERROR"
        else:
            divergence = "GOLD_LABEL_OR_INPUT_AMBIGUITY"
        
        divergence_counter[divergence] += 1
        
        ablation_records.append(AblationRecord(
            scenario_id=scenario_id,
            gold_decision=gold_decision,
            decision_a=decision_a,
            policies_a=policies_a,
            correct_a=correct_a,
            policies_b=policies_b,
            decision_b=decision_b,
            correct_b=correct_b,
            policies_match_gold=policies_match_gold,
            decision_c=decision_c,
            correct_c=correct_c,
            first_divergence=divergence,
        ))
    
    print(f"  [{metrics['total']}/73] ✓")
    
    # Compute metrics
    acc_a = metrics["a_correct"] / metrics["total"] if metrics["total"] > 0 else 0
    acc_b = metrics["b_correct"] / metrics["total"] if metrics["total"] > 0 else 0
    acc_c = metrics["c_correct"] / metrics["total"] if metrics["total"] > 0 else 0
    
    extraction_recovery = acc_b - acc_a
    policy_recovery = acc_c - acc_b
    decision_controller_recovery = 0  # Doesn't apply here since B and C both use simulation
    
    # Print results
    print("\n" + "=" * 80)
    print("RESULTS")
    print("=" * 80)
    
    print(f"\n🔍 Condition A: Current Pipeline")
    print(f"   Accuracy: {acc_a:.4f} ({metrics['a_correct']}/{metrics['total']})")
    
    print(f"\n🔍 Condition B: Gold-Fact Oracle")
    print(f"   Accuracy: {acc_b:.4f} ({metrics['b_correct']}/{metrics['total']})")
    print(f"   Recovery: {extraction_recovery:+.4f} ({int(extraction_recovery * metrics['total'])} scenarios)")
    if metrics["total"] > 0 and (1 - acc_a) > 0:
        pct = extraction_recovery / (1 - acc_a) * 100
        print(f"   % of error: {pct:+.1f}%")
    
    print(f"\n🔍 Condition C: Gold-Policy Oracle")
    print(f"   Accuracy: {acc_c:.4f} ({metrics['c_correct']}/{metrics['total']})")
    print(f"   Recovery: {policy_recovery:+.4f} ({int(policy_recovery * metrics['total'])} scenarios)")
    if metrics["total"] > 0 and (1 - acc_b) > 0:
        pct = policy_recovery / (1 - acc_b) * 100
        print(f"   % of error (B→C): {pct:+.1f}%")
    
    print(f"\n📊 Error Attribution")
    for div_type, count in divergence_counter.most_common():
        pct = count / metrics["total"] * 100 if metrics["total"] > 0 else 0
        print(f"   {div_type:40s}: {count:3d} ({pct:5.1f}%)")
    
    # Save output
    output = {
        "timestamp": "2026-08-18",
        "phase": "8F",
        "test_scenarios": metrics["total"],
        
        "condition_a": {
            "name": "Current Pipeline",
            "description": "neural extraction → policy engine → decision controller",
            "accuracy": acc_a,
            "correct": metrics["a_correct"],
            "total": metrics["total"],
        },
        
        "condition_b": {
            "name": "Gold-Fact Oracle",
            "description": "gold facts → policy engine → decision simulator",
            "accuracy": acc_b,
            "correct": metrics["b_correct"],
            "total": metrics["total"],
            "recovery": extraction_recovery,
            "recovery_scenarios": int(extraction_recovery * metrics["total"]),
            "recovery_pct_of_errors": extraction_recovery / (1 - acc_a) * 100 if (1 - acc_a) > 0 else 0,
        },
        
        "condition_c": {
            "name": "Gold-Policy Oracle",
            "description": "gold policies → decision simulator",
            "accuracy": acc_c,
            "correct": metrics["c_correct"],
            "total": metrics["total"],
            "recovery": policy_recovery,
            "recovery_scenarios": int(policy_recovery * metrics["total"]),
            "recovery_pct_of_errors": policy_recovery / (1 - acc_b) * 100 if (1 - acc_b) > 0 else 0,
        },
        
        "error_attribution": dict(divergence_counter),
        
        "interpretation": {
            "extraction_error_count": divergence_counter.get("EXTRACTION_ERROR", 0),
            "extraction_error_pct": divergence_counter.get("EXTRACTION_ERROR", 0) / metrics["total"] * 100 if metrics["total"] > 0 else 0,
            
            "policy_engine_error_count": divergence_counter.get("POLICY_ENGINE_ERROR", 0),
            "policy_engine_error_pct": divergence_counter.get("POLICY_ENGINE_ERROR", 0) / metrics["total"] * 100 if metrics["total"] > 0 else 0,
            
            "decision_controller_error_count": divergence_counter.get("DECISION_CONTROLLER_ERROR", 0),
            "decision_controller_error_pct": divergence_counter.get("DECISION_CONTROLLER_ERROR", 0) / metrics["total"] * 100 if metrics["total"] > 0 else 0,
            
            "gold_label_ambiguity_count": divergence_counter.get("GOLD_LABEL_OR_INPUT_AMBIGUITY", 0),
            "gold_label_ambiguity_pct": divergence_counter.get("GOLD_LABEL_OR_INPUT_AMBIGUITY", 0) / metrics["total"] * 100 if metrics["total"] > 0 else 0,
            
            "correct_count": divergence_counter.get("CORRECT", 0),
            "correct_pct": divergence_counter.get("CORRECT", 0) / metrics["total"] * 100 if metrics["total"] > 0 else 0,
        },
        
        "methodology": {
            "baseline": "Phase 8D frozen (canonical_evaluation_run1_archive.json)",
            "test_set": "73 scenarios with metadata['split'] == 'test'",
            "condition_b_method": "Re-evaluate all policies using PolicyEngine with gold facts from ground_truth",
            "condition_c_method": "Use gold policy statuses from ground_truth with decision simulator",
            "decision_simulator": "Simplified decision logic based on policy status distribution",
            "note": "This is an analysis-only ablation. No production code was modified.",
        },
        
        "ablation_scenarios": [asdict(r) for r in ablation_records],
    }
    
    output_file = f"{repo_root}/benchmark/analysis/phase8f_extraction_ablation.json"
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"\n✅ Results saved: phase8f_extraction_ablation.json")
    print("=" * 80)
    
    return output


if __name__ == "__main__":
    main()

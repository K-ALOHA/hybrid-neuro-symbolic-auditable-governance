#!/usr/bin/env python3
"""
Phase 8F: Neural Extraction Ablation Analysis

Evaluate three conditions to measure component error attribution:
A) Current pipeline: neural extraction → policy engine → decision controller
B) Gold-fact oracle: gold facts → policy engine → decision controller  
C) Gold-policy oracle: current extraction → gold policies → decision controller

Returns decision accuracy for each condition to measure recovery potential.
"""

import json
import sys
from pathlib import Path
from collections import Counter
from dataclasses import dataclass, asdict

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from policy.engine.policy_engine import PolicyEngine


@dataclass
class AblationResult:
    scenario_id: str
    gold_decision: str
    
    # Condition A: Current pipeline
    decision_a: str
    policies_a: dict
    correct_a: bool
    
    # Condition B: Gold-fact oracle
    policies_b: dict
    correct_b: bool
    policies_correct_b: bool
    
    # Condition C: Gold-policy oracle
    correct_c: bool
    
    # Classification
    first_divergence: str


def derive_decision_from_policies(policy_statuses: dict, procurement_route: str = None) -> str:
    """
    Approximate decision synthesis from policy statuses.
    This is a simplified heuristic based on observation of canonical results.
    """
    # If any policy is FAIL, decision is likely REJECT
    if any(s == "FAIL" for s in policy_statuses.values()):
        return "REJECT"
    
    # If any policy is REVIEW_REQUIRED and all others are PASS/NOT_APPLICABLE, need escalation
    review_required = sum(1 for s in policy_statuses.values() if s == "REVIEW_REQUIRED")
    pass_or_na = sum(1 for s in policy_statuses.values() if s in ["PASS", "NOT_APPLICABLE"])
    unknown = sum(1 for s in policy_statuses.values() if s == "UNKNOWN")
    
    if review_required > 0 and unknown == 0:
        return "ESCALATE"
    
    # If any UNKNOWN, insufficient evidence
    if unknown > 0:
        return "INSUFFICIENT_EVIDENCE"
    
    # If all applicable policies are PASS
    if all(s in ["PASS", "NOT_APPLICABLE"] for s in policy_statuses.values()):
        return "APPROVE"
    
    return "INSUFFICIENT_EVIDENCE"


def main():
    """Run ablation analysis on frozen Phase 8D baseline."""
    repo_root = "/Users/kaloha/Desktop/Hybrid Neuro-Symbolic Multi-Agent framework for Auditable Autonomous Governance"
    
    print("=" * 80)
    print("PHASE 8F: NEURAL EXTRACTION ABLATION ANALYSIS")
    print("=" * 80)
    
    # Load canonical baseline
    print("\nLoading Phase 8D baseline results...")
    with open(f"{repo_root}/benchmark/analysis/canonical_evaluation_run1_archive.json") as f:
        canonical_baseline = json.load(f)
    
    # Load test split definition
    with open(f"{repo_root}/benchmark/analysis/canonical_test_split.json") as f:
        test_split = json.load(f)
    
    test_scenario_ids = set(test_split["splits"]["test"]["scenario_ids"])
    gold_dir = Path(repo_root) / "benchmark/gold"
    policy_engine = PolicyEngine()
    
    print(f"Loaded {len(canonical_baseline['evaluations'])} evaluations")
    print(f"Analyzing {len(test_scenario_ids)} test scenarios")
    
    # Run ablation
    ablation_results = []
    divergence_counts = Counter()
    
    metrics = {
        "a_correct": 0,
        "b_correct": 0,
        "c_correct": 0,
        "total": 0,
    }
    
    print("\nRunning ablation analysis...")
    
    for i, eval_rec in enumerate(canonical_baseline["evaluations"]):
        scenario_id = eval_rec["scenario_id"]
        
        if scenario_id not in test_scenario_ids:
            continue
        
        if (metrics["total"] + 1) % 10 == 0:
            print(f"  [{metrics['total'] + 1}/73]", end="\r")
        
        # Load gold label
        with open(gold_dir / f"{scenario_id}.json") as f:
            gold_data = json.load(f)
        
        gold_decision = eval_rec["gold_decision"]
        gold_policies = eval_rec["gold_policies"]
        gold_facts = gold_data.get("ground_truth", {})
        
        # Condition A: Current pipeline (from baseline)
        decision_a = eval_rec["predicted_decision"]
        policies_a = eval_rec["predicted_policies"]
        correct_a = (decision_a == gold_decision)
        
        # Condition B: Gold-fact oracle
        # Re-evaluate policy engine with gold facts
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
        
        # Check if gold facts would lead to correct policies
        policies_correct_b = all(
            policies_b.get(pid) == gold_policies.get(pid)
            for pid in set(policies_b.keys()) | set(gold_policies.keys())
            if pid in gold_policies
        )
        
        # Derive decision from gold-fact policies (condition B)
        decision_b = derive_decision_from_policies(policies_b)
        correct_b = (decision_b == gold_decision)
        
        # Condition C: Gold-policy oracle
        # Use gold policies but keep current extraction/decision logic
        # This tells us if decision controller is the bottleneck
        decision_c = derive_decision_from_policies(gold_policies)
        correct_c = (decision_c == gold_decision)
        
        # Track metrics
        metrics["total"] += 1
        if correct_a:
            metrics["a_correct"] += 1
        if correct_b:
            metrics["b_correct"] += 1
        if correct_c:
            metrics["c_correct"] += 1
        
        # Classify divergence
        if correct_a:
            divergence = "CORRECT"
        elif not policies_correct_b and policies_a != gold_policies:
            # Policies are wrong because extraction was wrong
            divergence = "EXTRACTION_ERROR"
        elif policies_correct_b and correct_b and not correct_a:
            # Policies from gold facts are correct but current policies are wrong
            divergence = "EXTRACTION_ERROR"
        elif not correct_c:
            # Even with gold policies, decision is wrong
            divergence = "DECISION_CONTROLLER_ERROR"
        else:
            divergence = "POLICY_ENGINE_ERROR"
        
        divergence_counts[divergence] += 1
        
        ablation_results.append(AblationResult(
            scenario_id=scenario_id,
            gold_decision=gold_decision,
            decision_a=decision_a,
            policies_a=policies_a,
            correct_a=correct_a,
            policies_b=policies_b,
            correct_b=correct_b,
            policies_correct_b=policies_correct_b,
            correct_c=correct_c,
            first_divergence=divergence,
        ))
    
    print(f"  [{metrics['total']}/73] ✓")
    
    # Compute metrics
    accuracy_a = metrics["a_correct"] / metrics["total"] if metrics["total"] > 0 else 0
    accuracy_b = metrics["b_correct"] / metrics["total"] if metrics["total"] > 0 else 0
    accuracy_c = metrics["c_correct"] / metrics["total"] if metrics["total"] > 0 else 0
    
    extraction_recovery = accuracy_b - accuracy_a
    policy_recovery = accuracy_c - accuracy_a
    decision_controller_recovery = accuracy_c - accuracy_b
    
    print("\n" + "=" * 80)
    print("ABLATION RESULTS")
    print("=" * 80)
    
    print(f"\nCondition A: Current Pipeline")
    print(f"  Decision Accuracy:  {accuracy_a:.4f} ({metrics['a_correct']}/{metrics['total']})")
    
    print(f"\nCondition B: Gold-Fact Oracle")
    print(f"  Decision Accuracy:  {accuracy_b:.4f} ({metrics['b_correct']}/{metrics['total']})")
    print(f"  Recovery:           {extraction_recovery:+.4f} ({int(extraction_recovery * metrics['total'])} scenarios)")
    if extraction_recovery > 0:
        print(f"  % of error:         {extraction_recovery / (1 - accuracy_a) * 100:.1f}%")
    
    print(f"\nCondition C: Gold-Policy Oracle")
    print(f"  Decision Accuracy:  {accuracy_c:.4f} ({metrics['c_correct']}/{metrics['total']})")
    print(f"  Recovery:           {policy_recovery:+.4f} ({int(policy_recovery * metrics['total'])} scenarios)")
    if policy_recovery > 0:
        print(f"  % of error:         {policy_recovery / (1 - accuracy_a) * 100:.1f}%")
    
    print(f"\nComponent Contribution to Errors:")
    print(f"  Extraction (B - A):           {extraction_recovery:+.4f} ({int(extraction_recovery * metrics['total'])} scenarios)")
    print(f"  Policy Engine (via B):        (included in extraction recovery)")
    print(f"  Decision Controller (C - B):  {decision_controller_recovery:+.4f} ({int(decision_controller_recovery * metrics['total'])} scenarios)")
    
    print(f"\nFirst Divergence Classification:")
    for div_type, count in divergence_counts.most_common():
        pct = count / metrics["total"] * 100 if metrics["total"] > 0 else 0
        print(f"  {div_type:40s}: {count:3d} ({pct:5.1f}%)")
    
    # Save results
    output = {
        "timestamp": "2026-08-18",
        "phase": "8F",
        "test_scenarios": metrics["total"],
        
        "condition_a_current_pipeline": {
            "name": "Current Pipeline",
            "description": "neural extraction → policy engine → decision controller",
            "decision_accuracy": accuracy_a,
            "scenarios_correct": metrics["a_correct"],
            "total": metrics["total"],
        },
        
        "condition_b_gold_fact_oracle": {
            "name": "Gold-Fact Oracle",
            "description": "gold facts → policy engine → decision controller",
            "decision_accuracy": accuracy_b,
            "scenarios_correct": metrics["b_correct"],
            "total": metrics["total"],
            "recovery": extraction_recovery,
            "recovery_scenarios": int(extraction_recovery * metrics["total"]),
            "recovery_percentage": extraction_recovery / (1 - accuracy_a) * 100 if (1 - accuracy_a) > 0 else 0,
        },
        
        "condition_c_gold_policy_oracle": {
            "name": "Gold-Policy Oracle",
            "description": "current extraction → gold policies → decision controller",
            "decision_accuracy": accuracy_c,
            "scenarios_correct": metrics["c_correct"],
            "total": metrics["total"],
            "recovery": policy_recovery,
            "recovery_scenarios": int(policy_recovery * metrics["total"]),
            "recovery_percentage": policy_recovery / (1 - accuracy_a) * 100 if (1 - accuracy_a) > 0 else 0,
        },
        
        "component_error_attribution": {
            "extraction_recovery_absolute": extraction_recovery,
            "extraction_recovery_scenarios": int(extraction_recovery * metrics["total"]),
            "extraction_recovery_percentage": extraction_recovery / (1 - accuracy_a) * 100 if (1 - accuracy_a) > 0 else 0,
            
            "policy_engine_included_in_extraction": True,
            
            "decision_controller_recovery_absolute": decision_controller_recovery,
            "decision_controller_recovery_scenarios": int(decision_controller_recovery * metrics["total"]),
            "decision_controller_recovery_percentage": decision_controller_recovery / (1 - accuracy_a) * 100 if (1 - accuracy_a) > 0 else 0,
        },
        
        "first_divergence": dict(divergence_counts),
        
        "key_findings": [
            f"Extraction recovery potential: {extraction_recovery:+.4f} ({int(extraction_recovery * metrics['total'])} scenarios, " +
            f"{extraction_recovery / (1 - accuracy_a) * 100:.1f}% of errors)" if (1 - accuracy_a) > 0 else "No errors",
            
            f"Decision controller recovery potential: {decision_controller_recovery:+.4f} ({int(decision_controller_recovery * metrics['total'])} scenarios, " +
            f"{decision_controller_recovery / (1 - accuracy_a) * 100:.1f}% of errors)" if (1 - accuracy_a) > 0 else "No errors",
        ],
        
        "ablation_scenarios": [asdict(r) for r in ablation_results],
    }
    
    output_file = f"{repo_root}/benchmark/analysis/phase8f_extraction_ablation.json"
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"\n✅ Results saved: {output_file}")
    
    return output, ablation_results


if __name__ == "__main__":
    output, ablation_results = main()

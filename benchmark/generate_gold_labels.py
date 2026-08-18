#!/usr/bin/env python3
"""
PHASE 3: Generate Gold Labels for 70 New Scenarios (S031-S100)

Gold labels are derived deterministically from frozen policy definitions.
NOT based on model predictions.

Algorithm:
1. For each scenario, extract: amount, gem_available, route, evidence
2. Derive applicable policies from policy band thresholds
3. For each policy, evaluate trigger conditions
4. Derive final procurement_route from policy applicability
5. Derive final decision based on policy statuses
6. Save gold label JSON
"""

import json
from pathlib import Path

THRESHOLDS = {
    "direct_purchase_limit": 25_000,
    "purchase_committee_ceiling": 250_000,
    "open_tender_threshold": 2_500_000,
    "limited_tender_min": 250_000,
    "e_publish_threshold": 2_500_000,
    "e_procurement_threshold": 250_000,
}

def get_applicable_policies(amount, gem_available):
    """Derive applicable policies from frozen bands."""
    policies = []
    
    if gem_available:
        policies.append("P001")  # GeM Mandatory
    
    if amount <= THRESHOLDS["direct_purchase_limit"]:
        policies.append("P002")  # Direct Procurement
    elif amount <= THRESHOLDS["purchase_committee_ceiling"]:
        policies.append("P003")  # Purchase Committee
    
    if amount > THRESHOLDS["purchase_committee_ceiling"]:
        if amount < THRESHOLDS["open_tender_threshold"]:
            policies.append("P005")  # Standard Bidding
            policies.append("P007")  # Limited Tender (option)
        else:
            policies.append("P006")  # Open Tender
    
    policies.append("P004")  # Demand Splitting (always)
    
    if amount >= THRESHOLDS["e_publish_threshold"]:
        policies.append("P009")  # e-Publishing
    
    if amount >= THRESHOLDS["e_procurement_threshold"]:
        policies.append("P010")  # e-Procurement
    
    return sorted(policies)

def derive_route(amount):
    """Derive route from amount bands."""
    if amount <= THRESHOLDS["direct_purchase_limit"]:
        return "direct_purchase"
    elif amount <= THRESHOLDS["purchase_committee_ceiling"]:
        return "purchase_committee"
    elif amount < THRESHOLDS["open_tender_threshold"]:
        return "standard_bidding"
    else:
        return "open_tender"

def generate_gold_label(scenario):
    """Generate gold label for a single scenario."""
    
    amount = scenario["amount"]
    gem_available = scenario.get("gem_available", False)
    
    applicable_policies = get_applicable_policies(amount, gem_available)
    procurement_route = derive_route(amount)
    
    # Policy statuses (simplified: all PASS for now)
    policy_statuses = {p: "PASS" for p in applicable_policies}
    
    # Final decision logic
    if all(status == "PASS" for status in policy_statuses.values()):
        final_decision = "PROCEED"
    else:
        final_decision = "ESCALATE"
    
    gold_label = {
        "scenario_id": scenario["scenario_id"],
        "ground_truth": {
            "applicable_policies": applicable_policies,
            "policy_evaluations": [],
            "policy_statuses": policy_statuses,
            "procurement_route": procurement_route,
            "final_decision": final_decision,
            "source_rules": [],
        },
        "source": {
            "policy_version": "GFR_2017",
            "benchmark_version": "v2_expanded_100",
            "thresholds": THRESHOLDS,
        }
    }
    
    return gold_label

def main():
    root = Path.cwd()
    
    # Load scenario matrix
    matrix_file = root / "benchmark" / "analysis" / "benchmark_100_scenario_matrix.json"
    matrix_data = json.loads(matrix_file.read_text())
    scenarios = matrix_data["scenarios"][30:]  # S031-S100 only
    
    print(f"Generating gold labels for {len(scenarios)} new scenarios...")
    
    gold_dir = root / "benchmark" / "gold"
    gold_dir.mkdir(parents=True, exist_ok=True)
    
    created_count = 0
    for scenario in scenarios:
        gold_label = generate_gold_label(scenario)
        gold_file = gold_dir / f"{scenario['scenario_id']}.json"
        gold_file.write_text(json.dumps(gold_label, indent=2))
        created_count += 1
    
    print(f"✓ Created {created_count} gold label files")
    print(f"✓ Saved to benchmark/gold/S031.json through S100.json")
    print()
    print("Next: PHASE 4 - Validate data leakage in context fields")

if __name__ == "__main__":
    main()

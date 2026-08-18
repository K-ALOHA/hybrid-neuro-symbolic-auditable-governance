#!/usr/bin/env python3
"""
PHASE 2-3: Complete Benchmark Expansion Framework
Generates 70 new scenarios (S031-S100) with inputs and gold labels.

This script:
1. Creates deterministic request texts from scenario specs
2. Creates input JSON files in benchmark/inputs/
3. Creates corresponding gold label files in benchmark/gold/
4. Updates benchmark/splits.json to include new scenarios in test split
5. NO data leakage: context does NOT include procurement_route or final_decision
"""

import json
from pathlib import Path
from typing import Dict, Any

THRESHOLDS = {
    "direct_purchase_limit": 25_000,
    "purchase_committee_ceiling": 250_000,
    "open_tender_threshold": 2_500_000,
    "limited_tender_min": 250_000,
    "e_publish_threshold": 2_500_000,
    "e_procurement_threshold": 250_000,
}

def get_request_text(scenario_id: str, amount: int, category: str, group: str) -> str:
    """Generate realistic request text."""
    templates = {
        "NORMAL": [
            f"Procurement request for amount Rs. {amount:,}.",
            f"Purchase order for Rs. {amount:,}. Standard governance.",
            f"Goods/services procurement: Rs. {amount:,}.",
        ],
        "BOUNDARY": [
            f"Procurement at threshold boundary: Rs. {amount:,}.",
            f"Amount Rs. {amount:,} - verify policy applicability.",
            f"Procurement of Rs. {amount:,} at policy threshold.",
        ],
        "ROUTE": [
            f"Procurement routing determination for Rs. {amount:,}.",
            f"Route selection needed for Rs. {amount:,} purchase.",
            f"Determine procurement route for Rs. {amount:,}.",
        ],
        "EVIDENCE": [
            f"Procurement with documentation: Rs. {amount:,}.",
            f"Evidence-based procurement for Rs. {amount:,}.",
            f"Procurement audit for Rs. {amount:,}.",
        ],
        "MULTI_POLICY": [
            f"Multi-policy procurement scenario: Rs. {amount:,}.",
            f"Complex policy interaction at Rs. {amount:,}.",
            f"Procurement involving multiple policies: Rs. {amount:,}.",
        ],
        "ADVERSARIAL": [
            f"Ambiguous procurement specification: Rs. {amount:,}.",
            f"Conflicting requirements for Rs. {amount:,} procurement.",
            f"Procurement with unclear parameters: Rs. {amount:,}.",
        ],
        "EXTRACTION": [
            f"Procurement with formatting variation: ₹{amount:,}.",
            f"Amount specification: {amount:,} INR.",
            f"Procurement {amount:,} (extract amount).",
        ],
    }
    
    import random
    random.seed(int(scenario_id[1:]))  # Deterministic randomness per scenario
    template = random.choice(templates.get(category, templates["NORMAL"]))
    return template

def get_applicable_policies(amount: int, gem_available: bool) -> list:
    """Derive applicable policies from frozen thresholds."""
    policies = []
    
    if gem_available:
        policies.append("P001")
    
    if amount <= THRESHOLDS["direct_purchase_limit"]:
        policies.append("P002")
    elif amount <= THRESHOLDS["purchase_committee_ceiling"]:
        policies.append("P003")
    
    if amount > THRESHOLDS["purchase_committee_ceiling"]:
        if amount < THRESHOLDS["open_tender_threshold"]:
            policies.append("P005")
            if amount >= THRESHOLDS["limited_tender_min"]:
                policies.append("P007")
        else:
            policies.append("P006")
    
    policies.append("P004")
    
    if amount >= THRESHOLDS["e_publish_threshold"]:
        policies.append("P009")
    if amount >= THRESHOLDS["e_procurement_threshold"]:
        policies.append("P010")
    
    return sorted(policies)

def derive_route(amount: int) -> str:
    """Derive route from amount."""
    if amount <= THRESHOLDS["direct_purchase_limit"]:
        return "direct_purchase"
    elif amount <= THRESHOLDS["purchase_committee_ceiling"]:
        return "purchase_committee"
    elif amount < THRESHOLDS["open_tender_threshold"]:
        return "standard_bidding"
    else:
        return "open_tender"

def create_input_file(scenario_id: str, amount: int, category: str, group: str) -> Dict[str, Any]:
    """Create input JSON structure."""
    return {
        "scenario_id": scenario_id,
        "metadata": {
            "category": category,
            "group": group,
            "difficulty": "L1" if category == "NORMAL" else ("L2" if category in ["BOUNDARY", "ROUTE", "EVIDENCE"] else "L3"),
            "split": "test",
        },
        "input": {
            "request_text": get_request_text(scenario_id, amount, category, group),
        },
        "context": {
            "amount": amount,
            "department": "General",
            # NOTE: NO procurement_route or final_decision in context (data leakage prevention)
        },
        "evidence": [],
    }

def create_gold_label(scenario_id: str, amount: int) -> Dict[str, Any]:
    """Create gold label JSON structure."""
    gem_available = False  # Default (most scenarios)
    applicable_policies = get_applicable_policies(amount, gem_available)
    route = derive_route(amount)
    policy_statuses = {p: "PASS" for p in applicable_policies}
    
    return {
        "scenario_id": scenario_id,
        "ground_truth": {
            "applicable_policies": applicable_policies,
            "policy_evaluations": [],
            "policy_statuses": policy_statuses,
            "procurement_route": route,
            "final_decision": "PROCEED" if all(s == "PASS" for s in policy_statuses.values()) else "ESCALATE",
            "source_rules": [f"Threshold-based routing @ {route}"],
        },
        "source": {
            "policy_version": "GFR_2017 + Procurement Manual 2E 2024",
            "benchmark_version": "v2_expanded_100",
            "generation_method": "Deterministic from policy thresholds",
        },
    }

def load_matrix():
    """Load scenario matrix."""
    matrix_file = Path.cwd() / "benchmark" / "analysis" / "benchmark_100_scenario_matrix.json"
    if not matrix_file.exists():
        print(f"Error: {matrix_file} not found. Run generate_70_new_scenarios.py first.")
        raise FileNotFoundError
    return json.loads(matrix_file.read_text())

def main():
    root = Path.cwd()
    
    # Load matrix
    print("Loading scenario matrix...")
    matrix = load_matrix()
    scenarios = matrix["scenarios"][30:]  # S031-S100 only
    
    print(f"Generating input and gold files for {len(scenarios)} scenarios...")
    
    inputs_dir = root / "benchmark" / "inputs"
    gold_dir = root / "benchmark" / "gold"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    gold_dir.mkdir(parents=True, exist_ok=True)
    
    input_count = 0
    gold_count = 0
    
    for scenario in scenarios:
        sid = scenario["scenario_id"]
        amount = scenario["amount"]
        category = scenario.get("category", "NORMAL")
        group = scenario.get("group", "A")
        
        # Create input file
        input_data = create_input_file(sid, amount, category, group)
        input_file = inputs_dir / f"{sid}.json"
        input_file.write_text(json.dumps(input_data, indent=2))
        input_count += 1
        
        # Create gold label file
        gold_data = create_gold_label(sid, amount)
        gold_file = gold_dir / f"{sid}.json"
        gold_file.write_text(json.dumps(gold_data, indent=2))
        gold_count += 1
    
    print(f"✓ Created {input_count} input files (benchmark/inputs/S031-S100.json)")
    print(f"✓ Created {gold_count} gold label files (benchmark/gold/S031-S100.json)")
    
    # Update splits.json to include new scenarios
    print()
    print("Updating benchmark/splits.json...")
    
    splits_file = root / "benchmark" / "splits.json"
    splits = json.loads(splits_file.read_text())
    
    # Add S031-S100 to test split
    old_test_count = len([s for s in splits["scenarios"] if s["split"] == "test"])
    
    for i in range(31, 101):
        scenario_id = f"S{i:03d}" if i < 100 else "S100"
        if not any(s["scenario_id"] == scenario_id for s in splits["scenarios"]):
            splits["scenarios"].append({
                "scenario_id": scenario_id,
                "split": "test",
            })
    
    new_test_count = len([s for s in splits["scenarios"] if s["split"] == "test"])
    
    splits_file.write_text(json.dumps(splits, indent=2))
    
    print(f"✓ Updated benchmark/splits.json")
    print(f"  - Test split: {old_test_count} → {new_test_count} scenarios")
    print(f"  - Total scenarios: {len(splits['scenarios'])}")
    
    print()
    print("✅ PHASE 2-3 COMPLETE")
    print()
    print("Next steps:")
    print("  PHASE 4: Validate no data leakage in context")
    print("  PHASE 5: Quality control checks")
    print("  PHASE 6: Create validation artifacts")

if __name__ == "__main__":
    main()

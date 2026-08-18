#\!/usr/bin/env python3
"""
PHASE 3: Complete Benchmark Expansion (Fixed)

Generates 70 new scenarios (S031-S100) with inputs and gold labels.
Updates benchmark/splits.json correctly.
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

def get_request_text(scenario_id, amount, category):
    """Generate request text."""
    templates = {
        "NORMAL": f"Procurement request for amount Rs. {amount:,}.",
        "BOUNDARY": f"Procurement at threshold: Rs. {amount:,}.",
        "ROUTE": f"Route selection for Rs. {amount:,}.",
        "EVIDENCE": f"Procurement with evidence: Rs. {amount:,}.",
        "MULTI_POLICY": f"Multi-policy scenario: Rs. {amount:,}.",
        "ADVERSARIAL": f"Ambiguous requirement: Rs. {amount:,}.",
        "EXTRACTION": f"Amount: ₹{amount:,}.",
    }
    return templates.get(category, templates["NORMAL"])

def get_applicable_policies(amount, gem_available=False):
    """Derive applicable policies."""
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

def derive_route(amount):
    """Derive route."""
    if amount <= THRESHOLDS["direct_purchase_limit"]:
        return "direct_purchase"
    elif amount <= THRESHOLDS["purchase_committee_ceiling"]:
        return "purchase_committee"
    elif amount < THRESHOLDS["open_tender_threshold"]:
        return "standard_bidding"
    else:
        return "open_tender"

def load_matrix():
    """Load scenario matrix."""
    matrix_file = Path.cwd() / "benchmark" / "analysis" / "benchmark_100_scenario_matrix.json"
    return json.loads(matrix_file.read_text())

def main():
    root = Path.cwd()
    
    # Load matrix
    matrix = load_matrix()
    scenarios = matrix["scenarios"][30:]  # S031-S100
    
    print(f"Generating files for {len(scenarios)} new scenarios...")
    
    inputs_dir = root / "benchmark" / "inputs"
    gold_dir = root / "benchmark" / "gold"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    gold_dir.mkdir(parents=True, exist_ok=True)
    
    for scenario in scenarios:
        sid = scenario["scenario_id"]
        amount = scenario["amount"]
        category = scenario.get("category", "NORMAL")
        
        # Create input
        input_data = {
            "scenario_id": sid,
            "metadata": {
                "category": category,
                "difficulty": "L1" if category == "NORMAL" else "L2",
                "split": "test",
            },
            "input": {
                "request_text": get_request_text(sid, amount, category),
            },
            "context": {
                "amount": amount,
                "department": "General",
            },
            "evidence": [],
        }
        
        input_file = inputs_dir / f"{sid}.json"
        input_file.write_text(json.dumps(input_data, indent=2))
        
        # Create gold
        policies = get_applicable_policies(amount, False)
        route = derive_route(amount)
        policy_statuses = {p: "PASS" for p in policies}
        
        gold_data = {
            "scenario_id": sid,
            "ground_truth": {
                "applicable_policies": policies,
                "policy_evaluations": [],
                "policy_statuses": policy_statuses,
                "procurement_route": route,
                "final_decision": "PROCEED",
                "source_rules": [],
            },
            "source": {
                "policy_version": "GFR_2017",
                "benchmark_version": "v2_expanded_100",
            },
        }
        
        gold_file = gold_dir / f"{sid}.json"
        gold_file.write_text(json.dumps(gold_data, indent=2))
    
    print(f"✓ Created input/gold files for S031-S100")
    
    # Update splits.json
    print("Updating splits.json...")
    splits_file = root / "benchmark" / "splits.json"
    splits = json.loads(splits_file.read_text())
    
    # Count before
    before_test = len(splits["splits"]["test"])
    
    # Add S031-S100 to test split
    for i in range(31, 101):
        sid = f"S{i:03d}" if i < 100 else "S100"
        if sid not in splits["splits"]["test"]:
            splits["splits"]["test"].append(sid)
    
    # Update total
    all_ids = set()
    for split_list in splits["splits"].values():
        all_ids.update(split_list)
    splits["total"] = len(all_ids)
    
    splits_file.write_text(json.dumps(splits, indent=2))
    
    after_test = len(splits["splits"]["test"])
    print(f"✓ Test split: {before_test} → {after_test} scenarios")
    print(f"✓ Total: {splits['total']} scenarios")
    
    print()
    print("✅ Benchmark expanded to 100 scenarios")

if __name__ == "__main__":
    main()

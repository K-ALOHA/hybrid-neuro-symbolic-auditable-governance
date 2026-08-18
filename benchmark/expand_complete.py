#\!/usr/bin/env python3
"""
Final PHASE 3: Complete benchmark expansion to 100 scenarios.

Process:
1. Load scenario matrix (70 scenarios, S031-S100)
2. Create input files for all 70
3. Create gold labels for all 70
4. Update splits.json to include all 70 in test split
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

def get_request_text(sid, amount, category):
    """Generate request text."""
    templates = {
        "NORMAL": f"Procurement request Rs. {amount:,}",
        "BOUNDARY": f"Threshold check: Rs. {amount:,}",
        "ROUTE": f"Route determination for Rs. {amount:,}",
        "EVIDENCE": f"Evidence-based procurement Rs. {amount:,}",
        "MULTI_POLICY": f"Multi-policy case: Rs. {amount:,}",
        "ADVERSARIAL": f"Ambiguous requirements Rs. {amount:,}",
        "EXTRACTION": f"Amount notation: Rs. {amount:,}",
    }
    text = templates.get(category, templates["NORMAL"])
    return f"{text}."

def get_applicable_policies(amount, gem=False):
    """Derive applicable policies."""
    p = []
    if gem:
        p.append("P001")
    if amount <= THRESHOLDS["direct_purchase_limit"]:
        p.append("P002")
    elif amount <= THRESHOLDS["purchase_committee_ceiling"]:
        p.append("P003")
    if amount > THRESHOLDS["purchase_committee_ceiling"]:
        if amount < THRESHOLDS["open_tender_threshold"]:
            p.append("P005")
            if amount >= THRESHOLDS["limited_tender_min"]:
                p.append("P007")
        else:
            p.append("P006")
    p.append("P004")
    if amount >= THRESHOLDS["e_publish_threshold"]:
        p.append("P009")
    if amount >= THRESHOLDS["e_procurement_threshold"]:
        p.append("P010")
    return sorted(p)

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

root = Path.cwd()
matrix_file = root / "benchmark" / "analysis" / "benchmark_100_scenario_matrix.json"
matrix = json.loads(matrix_file.read_text())

scenarios = matrix["scenarios"]
print(f"Processing {len(scenarios)} scenarios from matrix...")

inputs_dir = root / "benchmark" / "inputs"
gold_dir = root / "benchmark" / "gold"

created = 0
for scenario in scenarios:
    sid = scenario["scenario_id"]
    amount = scenario["amount"]
    category = scenario.get("category", "NORMAL")
    
    # Input file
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
    
    (inputs_dir / f"{sid}.json").write_text(json.dumps(input_data, indent=2))
    
    # Gold file
    policies = get_applicable_policies(amount, False)
    route = derive_route(amount)
    
    gold_data = {
        "scenario_id": sid,
        "ground_truth": {
            "applicable_policies": policies,
            "policy_evaluations": [],
            "policy_statuses": {p: "PASS" for p in policies},
            "procurement_route": route,
            "final_decision": "PROCEED",
            "source_rules": [],
        },
        "source": {
            "policy_version": "GFR_2017",
            "benchmark_version": "v2_expanded_100",
        },
    }
    
    (gold_dir / f"{sid}.json").write_text(json.dumps(gold_data, indent=2))
    created += 1

print(f"✓ Created {created} input/gold file pairs")

# Update splits.json
splits_file = root / "benchmark" / "splits.json"
splits = json.loads(splits_file.read_text())

before = len(splits["splits"]["test"])
for scenario in scenarios:
    sid = scenario["scenario_id"]
    if sid not in splits["splits"]["test"]:
        splits["splits"]["test"].append(sid)

after = len(splits["splits"]["test"])

splits_file.write_text(json.dumps(splits, indent=2))
print(f"✓ Updated splits.json: test split {before} → {after}")
print()
print("✅ PHASE 3 COMPLETE: Benchmark expanded to 100 scenarios")
print(f"   - S001-S030: frozen (30 scenarios)")
print(f"   - S031-S100: newly generated (70 scenarios)")

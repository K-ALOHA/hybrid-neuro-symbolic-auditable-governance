#\!/usr/bin/env python3
"""
PHASE 2-3: Generate 70 New Scenarios (S031-S100) for Benchmark Expansion
"""

import json
from pathlib import Path

# Frozen Policy Thresholds
THRESHOLDS = {
    "direct_purchase_limit": 25_000,
    "purchase_committee_ceiling": 250_000,
    "open_tender_threshold": 2_500_000,
    "limited_tender_min": 250_000,
}

def generate_all_scenarios():
    """Generate 70 scenarios across 7 groups."""
    
    scenarios = []
    
    # Group A: Normal/Clear Cases (10)
    for i in range(1, 11):
        sid = f"S{30+i}"
        scenarios.append({
            "scenario_id": sid,
            "category": "NORMAL",
            "group": "A",
            "amount": 10_000 + (i * 5_000),
        })
    
    # Group B: Threshold Boundary (15)
    boundaries = [
        24_999, 25_000, 25_001,
        249_999, 250_000, 250_001,
        2_499_999, 2_500_000, 2_500_001,
        249_999, 250_000, 250_001, 249_999, 250_000, 2_500_000
    ]
    for i, amount in enumerate(boundaries, 1):
        sid = f"S{40+i}"
        scenarios.append({
            "scenario_id": sid,
            "category": "BOUNDARY",
            "group": "B",
            "amount": amount,
        })
    
    # Groups C-G: Other categories (55 total)
    offset = 56
    categories = ["ROUTE", "EVIDENCE", "MULTI_POLICY", "ADVERSARIAL", "EXTRACTION"]
    counts = [10, 10, 10, 10, 5]
    
    for cat_idx, (category, count) in enumerate(zip(categories, counts)):
        for i in range(count):
            sid = f"S{offset + i}"
            scenarios.append({
                "scenario_id": sid,
                "category": category,
                "group": chr(67 + cat_idx),  # C, D, E, F, G
                "amount": 50_000 + (i * 25_000),
            })
        offset += count
    
    return scenarios

root = Path.cwd()
matrix_file = root / "benchmark" / "analysis" / "benchmark_100_scenario_matrix.json"

scenarios = generate_all_scenarios()
matrix_data = {
    "total_scenarios": 100,
    "frozen_scenarios": 30,
    "new_scenarios": 70,
    "distribution": {
        "A_normal_clear": 10,
        "B_threshold_boundary": 15,
        "C_route_selection": 10,
        "D_policy_evidence": 10,
        "E_multi_policy": 10,
        "F_adversarial": 10,
        "G_extraction": 5,
    },
    "scenarios": scenarios
}

matrix_file.parent.mkdir(parents=True, exist_ok=True)
matrix_file.write_text(json.dumps(matrix_data, indent=2))
print(f"✓ Generated {len(scenarios)} scenario specifications")
print(f"✓ Saved matrix to {matrix_file.relative_to(root)}")

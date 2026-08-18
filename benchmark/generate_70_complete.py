#\!/usr/bin/env python3
"""Generate complete 70-scenario matrix (S031-S100)."""

import json
from pathlib import Path

def generate_scenarios():
    """Generate all 70 scenarios."""
    scenarios = []
    
    # Group A: Normal/Clear (10 scenarios)
    for i in range(1, 11):
        scenarios.append({
            "scenario_id": f"S{30+i}",
            "category": "NORMAL",
            "group": "A",
            "amount": 10_000 * i,
        })
    
    # Group B: Boundary (15 scenarios) 
    boundaries = [
        (24_999, "25k-1"),
        (25_000, "25k"),
        (25_001, "25k+1"),
        (50_000, "50k"),
        (100_000, "100k"),
        (150_000, "150k"),
        (200_000, "200k"),
        (249_999, "250k-1"),
        (250_000, "250k"),
        (250_001, "250k+1"),
        (1_000_000, "1M"),
        (2_499_999, "2.5M-1"),
        (2_500_000, "2.5M"),
        (2_500_001, "2.5M+1"),
        (5_000_000, "5M"),
    ]
    for amount, label in boundaries:
        scenarios.append({
            "scenario_id": f"S{41+len([s for s in scenarios if s['group']=='B'])}",
            "category": "BOUNDARY",
            "group": "B",
            "amount": amount,
            "label": label,
        })
    
    # Group C: Route (10 scenarios)
    routes = [100_000, 200_000, 300_000, 500_000, 750_000, 1_000_000, 
              1_500_000, 2_000_000, 3_000_000, 5_000_000]
    for i, amount in enumerate(routes):
        scenarios.append({
            "scenario_id": f"S{56+i}",
            "category": "ROUTE",
            "group": "C",
            "amount": amount,
        })
    
    # Group D: Evidence (10 scenarios)
    for i in range(10):
        scenarios.append({
            "scenario_id": f"S{66+i}",
            "category": "EVIDENCE",
            "group": "D",
            "amount": 50_000 + (i * 50_000),
        })
    
    # Group E: Multi-Policy (10 scenarios)
    for i in range(10):
        scenarios.append({
            "scenario_id": f"S{76+i}",
            "category": "MULTI_POLICY",
            "group": "E",
            "amount": 100_000 + (i * 100_000),
        })
    
    # Group F: Adversarial (10 scenarios)
    for i in range(10):
        scenarios.append({
            "scenario_id": f"S{86+i}",
            "category": "ADVERSARIAL",
            "group": "F",
            "amount": 75_000 + (i * 75_000),
        })
    
    # Group G: Extraction (5 scenarios)
    for i in range(5):
        scenarios.append({
            "scenario_id": f"S{96+i}",
            "category": "EXTRACTION",
            "group": "G",
            "amount": 150_000 + (i * 100_000),
        })
    
    return scenarios

root = Path.cwd()
scenarios = generate_scenarios()

print(f"Generated {len(scenarios)} scenarios:")
for group in ['A', 'B', 'C', 'D', 'E', 'F', 'G']:
    count = len([s for s in scenarios if s['group'] == group])
    print(f"  Group {group}: {count}")

# Save matrix
matrix_file = root / "benchmark" / "analysis" / "benchmark_100_scenario_matrix.json"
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

matrix_file.write_text(json.dumps(matrix_data, indent=2))
print(f"\n✓ Saved {matrix_file.relative_to(root)}")

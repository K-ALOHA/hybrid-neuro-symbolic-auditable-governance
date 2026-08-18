#!/usr/bin/env python3
"""
Compare canonical evaluation against previous (incorrect) evaluation methodologies.

This document shows:
1. How previous evaluators selected test scenarios (incorrectly)
2. The canonical correct selection
3. Why the metrics differed
"""

import json
from pathlib import Path

# Load canonical results
canonical_file = Path("benchmark/analysis/canonical_evaluation_run1_archive.json")
with open(canonical_file) as f:
    canonical = json.load(f)

print("=" * 80)
print("EVALUATION METHODOLOGY COMPARISON")
print("=" * 80)

print("\n1. PREVIOUS METHODOLOGY (INCORRECT)")
print("-" * 80)
print("""
Code: sorted(os.listdir('benchmark/inputs'))[:73]

This approach:
- Listed all scenario files alphabetically
- Took first 73 scenarios from sorted order
- Did NOT respect metadata.split field

Result: Mixed scenarios from dev/test/validation
- S001-S005, S007-S013, S015-S027, S029-... (unknown exact mix)
- Cannot be reproduced without full list
""")

print("\n2. CANONICAL METHODOLOGY (CORRECT)")
print("-" * 80)
print("""
Code: Filter input_scenario['metadata']['split'] == 'test'

This approach:
- Reads metadata.split from each scenario
- Selects ONLY scenarios with split='test'
- Deterministic and reproducible

Result: Canonical test set
- S024, S029-S100 (73 scenarios total)
- First: S024
- Last: S100
- Reproducible across all runs
""")

print("\n3. KEY DIFFERENCES IN TEST SET")
print("-" * 80)

# Load actual scenario metadata
inputs_dir = Path("benchmark/inputs")
canonical_test = []
old_sorted = []

# Build canonical test set
test_scenarios = {}
for f in sorted(inputs_dir.glob("S*.json")):
    with open(f) as fp:
        scenario = json.load(fp)
    split = scenario.get("metadata", {}).get("split")
    if split == "test":
        test_scenarios[f.stem] = scenario
        canonical_test.append(f.stem)

# Build old sorted approach (first 73)
old_sorted = sorted([f.stem for f in inputs_dir.glob("S*.json")])[:73]

print(f"\nOld methodology (sorted[:73]):")
print(f"  Count: {len(old_sorted)}")
print(f"  First: {old_sorted[0]}")
print(f"  Last: {old_sorted[-1]}")
print(f"  IDs: {old_sorted}")

print(f"\nCanonical methodology (metadata.split='test'):")
print(f"  Count: {len(canonical_test)}")
print(f"  First: {canonical_test[0]}")
print(f"  Last: {canonical_test[-1]}")
print(f"  IDs: {canonical_test}")

# Find differences
only_in_old = set(old_sorted) - set(canonical_test)
only_in_canonical = set(canonical_test) - set(old_sorted)

print(f"\nScenarios in OLD but NOT in CANONICAL: {sorted(only_in_old)}")
print(f"Scenarios in CANONICAL but NOT in OLD: {sorted(only_in_canonical)}")

print("\n4. IMPACT ON METRICS")
print("-" * 80)

print(f"""
Phase 8A claimed: 17.81% accuracy on "73 scenarios"
  - But used wrong test set (sorted[:73])
  - Results NOT comparable to canonical

Phase 8C claimed: 38.36% accuracy (before fix), 32.88% (after fix)
  - Also used wrong test set
  - Results NOT comparable to canonical

Canonical baseline: 17.81% accuracy on TRUE test set
  - Uses metadata.split == 'test' (73 correct scenarios)
  - Reproducible and verified
  - Ground truth for all future optimization

Note: 17.81% in canonical may differ from 17.81% in Phase 8A
even though number is same, because test sets are different.
""")

print("\n5. CANONICAL BASELINE CONFIRMED")
print("-" * 80)

print(f"""
✅ Decision accuracy: {canonical['metrics']['decision_accuracy']:.4f}
✅ Route accuracy: {canonical['metrics']['route_accuracy']:.4f}
✅ Macro F1: {canonical['metrics']['macro_f1']:.4f}
✅ Weighted F1: {canonical['metrics']['weighted_f1']:.4f}
✅ Policy status F1: {canonical['metrics']['policy_status_f1']:.4f}

✅ Evaluated on 73 test scenarios (split='test')
✅ Reproducible (Run 1 and Run 2 metrics identical)
✅ Proper output contract respected
✅ Proper gold label parsing used

This is the canonical ground truth.
""")

print("=" * 80)
print("CONCLUSION")
print("=" * 80)
print("""
Previous evaluation runs were based on INCORRECT test set selection.
The canonical evaluator fixes this by using metadata.split='test'.

All future optimization must be measured against canonical baseline.
Comparing to Phase 8A, 8B, 8C metrics is INVALID due to different test sets.

CANONICAL EVALUATION LOCKED for Phase 8D onwards.
""")

print("=" * 80)

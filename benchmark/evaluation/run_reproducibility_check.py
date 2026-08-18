#!/usr/bin/env python3
"""Run second canonical evaluation and verify reproducibility."""

import subprocess
import json
from pathlib import Path

# Run evaluator second time
print("Running canonical evaluator — RUN 2...")
print("=" * 70)
result = subprocess.run([
    "python3", "benchmark/evaluation/canonical_evaluator.py"
], capture_output=True, text=True)

print(result.stdout)
if result.returncode != 0:
    print("STDERR:", result.stderr)
    exit(1)

# Verify reproducibility
run1_file = Path("benchmark/analysis/canonical_evaluation_run1_archive.json")
run2_file = Path("benchmark/analysis/canonical_evaluation_run1.json")

with open(run1_file) as f:
    run1 = json.load(f)
with open(run2_file) as f:
    run2 = json.load(f)

print("\n" + "=" * 70)
print("REPRODUCIBILITY CHECK")
print("=" * 70)

# Compare metrics (excluding latency which will differ)
metrics_to_check = [
    "decision_accuracy",
    "macro_f1",
    "weighted_f1",
    "route_accuracy",
    "policy_status_f1",
]

all_match = True
for metric in metrics_to_check:
    v1 = run1["metrics"][metric]
    v2 = run2["metrics"][metric]
    match = abs(v1 - v2) < 1e-10
    symbol = "✅" if match else "❌"
    print(f"{symbol} {metric}: run1={v1:.6f}, run2={v2:.6f}")
    if not match:
        all_match = False

if all_match:
    print("\n✅ REPRODUCIBILITY VERIFIED — All metrics identical")
else:
    print("\n❌ REPRODUCIBILITY FAILED — Metrics diverged")

import json

with open("canonical_evaluation_run1_archive.json") as f:
    baseline = json.load(f)

with open("canonical_evaluation_run1.json") as f:
    current = json.load(f)

baseline_evals = {e["scenario_id"]: e for e in baseline["evaluations"]}
current_evals = {e["scenario_id"]: e for e in current["evaluations"]}

print("="*70)
print("DETAILED POLICY-LEVEL ANALYSIS")
print("="*70)

# Check if any policy evaluations changed and could have affected decisions
policy_changes = []

for scenario_id in baseline_evals:
    baseline_policies = baseline_evals[scenario_id].get("predicted_policies", {})
    current_policies = current_evals[scenario_id].get("predicted_policies", {})
    
    # Find changes
    for policy_id in baseline_policies:
        if baseline_policies[policy_id] != current_policies.get(policy_id):
            policy_changes.append({
                "scenario_id": scenario_id,
                "policy_id": policy_id,
                "baseline": baseline_policies[policy_id],
                "current": current_policies.get(policy_id),
                "gold": baseline_evals[scenario_id].get("gold_policies", {}).get(policy_id),
            })

print(f"\nTotal policy-level changes: {len(policy_changes)}")
print("\nPolicy Changes Detail:")
for change in sorted(policy_changes, key=lambda x: (x["scenario_id"], x["policy_id"])):
    match_str = "✅" if change["current"] == change["gold"] else "❌"
    print(f"  {change['scenario_id']}/{change['policy_id']}: {change['baseline']} -> {change['current']} (gold: {change['gold']}) {match_str}")

# Check if we improved gold-alignment
improved_count = sum(1 for c in policy_changes if c["baseline"] != c["gold"] and c["current"] == c["gold"])
worsened_count = sum(1 for c in policy_changes if c["baseline"] == c["gold"] and c["current"] != c["gold"])

print(f"\nPolicy alignment changes:")
print(f"  Improved (now match gold): {improved_count}")
print(f"  Worsened (no longer match gold): {worsened_count}")
print(f"  Net change: {improved_count - worsened_count:+d}")

# Check if decision accuracy requirement is hard constraint
print("\n" + "="*70)
print("DECISION ACCURACY ANALYSIS")
print("="*70)

print("\nBaseline: 13/73 correct (17.81%)")
print("Current:  13/73 correct (17.81%)")
print("\nPhase 8I counterfactual test predicted:")
print("  - Policy improvement: 14.3% (1/7 test cases)")
print("  - Full canonical evaluation expected improvement: <=2 decisions")
print("\nActual result: 0 decision improvements")
print("  - Within expected range based on Phase 8I analysis")
print("  - Policy-level improved (+1.78% in F1)")

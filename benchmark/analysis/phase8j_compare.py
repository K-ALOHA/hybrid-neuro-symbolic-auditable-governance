import json
from collections import defaultdict

with open("canonical_evaluation_run1_archive.json") as f:
    baseline = json.load(f)

with open("canonical_evaluation_run1.json") as f:
    current = json.load(f)

# Check per-policy metrics
print("POLICY-LEVEL RESULTS COMPARISON")
print("="*70)

baseline_scenarios = {r["scenario_id"]: r for r in baseline.get("scenario_results", [])}
current_scenarios = {r["scenario_id"]: r for r in current.get("scenario_results", [])}

# Compare policy statuses across all scenarios
policy_stats_baseline = defaultdict(lambda: {"correct": 0, "total": 0})
policy_stats_current = defaultdict(lambda: {"correct": 0, "total": 0})

for scenario_id in baseline_scenarios:
    baseline_result = baseline_scenarios[scenario_id]
    current_result = current_scenarios.get(scenario_id, {})
    
    baseline_policies_eval = baseline_result.get("policy_evaluations", {})
    current_policies_eval = current_result.get("policy_evaluations", {})
    
    for policy_id, baseline_status in baseline_policies_eval.items():
        gold_status = baseline_result.get("policy_evaluations_gold", {}).get(policy_id)
        if gold_status:
            policy_stats_baseline[policy_id]["total"] += 1
            if baseline_status == gold_status:
                policy_stats_baseline[policy_id]["correct"] += 1
    
    for policy_id, current_status in current_policies_eval.items():
        gold_status = current_result.get("policy_evaluations_gold", {}).get(policy_id)
        if gold_status:
            policy_stats_current[policy_id]["total"] += 1
            if current_status == gold_status:
                policy_stats_current[policy_id]["correct"] += 1

policies_to_check = ["P003", "P006", "P007", "P009", "P010"]

for policy_id in policies_to_check:
    baseline_stat = policy_stats_baseline.get(policy_id, {"correct": 0, "total": 0})
    current_stat = policy_stats_current.get(policy_id, {"correct": 0, "total": 0})
    
    baseline_acc = baseline_stat["correct"] / baseline_stat["total"] if baseline_stat["total"] > 0 else 0
    current_acc = current_stat["correct"] / current_stat["total"] if current_stat["total"] > 0 else 0
    
    delta = current_acc - baseline_acc
    delta_str = f"{delta:+.4f}" if delta != 0 else "SAME"
    
    print(f"\n{policy_id}:")
    print(f"  Baseline: {baseline_stat['correct']}/{baseline_stat['total']} ({baseline_acc:.2%})")
    print(f"  Current:  {current_stat['correct']}/{current_stat['total']} ({current_acc:.2%})")
    print(f"  Delta:    {delta_str}")

print("\n" + "="*70)
print("OVERALL METRICS")
print("="*70)

print(f"\nDecision Accuracy: {baseline['metrics']['decision_accuracy']:.4f} → {current['metrics']['decision_accuracy']:.4f}")
print(f"Policy Status F1: {baseline['metrics']['policy_status_f1']:.4f} → {current['metrics']['policy_status_f1']:.4f}")
print(f"Route Accuracy: {baseline['metrics']['route_accuracy']:.4f} → {current['metrics']['route_accuracy']:.4f}")

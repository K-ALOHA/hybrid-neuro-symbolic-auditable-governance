#!/usr/bin/env python
"""Comprehensive policy semantic diagnosis across all 73 test scenarios."""

import json
from pathlib import Path
from collections import defaultdict
import sys

root = Path(__file__).resolve().parent.parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from pipeline import GovernancePipeline

inputs_dir = root / 'benchmark' / 'inputs'
gold_dir = root / 'benchmark' / 'gold'

# Load policy registry to understand policy scope
policy_registry = json.loads((root / 'policy' / 'registry' / 'policies.json').read_text())
policies_by_id = {p['policy_id']: p for p in policy_registry.get('policies', [])}

pipe = GovernancePipeline()

# Collect all test scenarios
test_pairs = []
for inp_path in sorted(inputs_dir.glob('S*.json')):
    sid = inp_path.stem
    inp = json.loads(inp_path.read_text())
    if inp.get('metadata', {}).get('split') == 'test':
        gold_path = gold_dir / f'{sid}.json'
        if gold_path.exists():
            gold = json.loads(gold_path.read_text())
            test_pairs.append((sid, inp, gold))

print(f"Analyzing {len(test_pairs)} test scenarios...")
print()

# Analyze each scenario
policy_mismatches = []
scenarios_by_category = defaultdict(list)

for sid, inp, gold in test_pairs:
    out = pipe.run(
        inp['input']['request_text'],
        evidence=inp.get('evidence'),
        context=inp.get('context'),
    )
    
    # Get predicted policies
    gov = out['governor']
    pred_policies = gov.get('policy_results', [])
    pred_policy_ids = set(p['policy_id'] for p in pred_policies)
    
    # Get gold policies
    gold_applicable = gold.get('ground_truth', {}).get('applicable_policies', [])
    gold_policies = gold.get('ground_truth', {}).get('policy_results', [])
    gold_policy_ids = set(p['policy_id'] for p in gold_policies) if gold_policies else set(gold_applicable)
    
    # Quick status comparison
    pred_statuses = {p['policy_id']: p.get('status', 'UNKNOWN') for p in pred_policies}
    gold_statuses = {}
    if gold_policies:
        gold_statuses = {p['policy_id']: p.get('status', 'UNKNOWN') for p in gold_policies}
    else:
        # Use applicable_policies from gold as baseline
        for policy_id in gold_applicable:
            gold_statuses[policy_id] = 'PASS'  # Assume PASS for applicable policies
    
    # Detect mismatches
    all_policy_ids = pred_policy_ids | gold_policy_ids
    
    has_mismatch = False
    mismatches = []
    
    for policy_id in sorted(all_policy_ids):
        pred_status = pred_statuses.get(policy_id, 'NOT_EVALUATED')
        gold_status = gold_statuses.get(policy_id, 'NOT_APPLICABLE')
        
        if pred_status != gold_status:
            has_mismatch = True
            mismatches.append({
                'policy_id': policy_id,
                'predicted': pred_status,
                'gold': gold_status,
                'policy_name': policies_by_id.get(policy_id, {}).get('name', 'Unknown'),
            })
    
    if has_mismatch:
        policy_mismatches.append({
            'scenario_id': sid,
            'request_text': inp['input']['request_text'][:80],
            'route': inp['context'].get('procurement_route'),
            'amount': inp['context'].get('amount'),
            'predicted_policies': sorted(list(pred_policy_ids)),
            'gold_policies': sorted(list(gold_policy_ids)),
            'mismatches': mismatches,
            'mismatch_count': len(mismatches),
        })

print(f"Scenarios with policy mismatches: {len(policy_mismatches)} out of {len(test_pairs)}")
print()

# Summary by policy
policy_failure_count = defaultdict(int)
for scenario in policy_mismatches:
    for m in scenario['mismatches']:
        policy_failure_count[m['policy_id']] += 1

print("Failure frequency by policy:")
for pid in sorted(policy_failure_count.keys()):
    count = policy_failure_count[pid]
    policy_name = policies_by_id.get(pid, {}).get('name', 'Unknown')
    print(f"  {pid} ({policy_name}): {count} scenarios")

print()
print(f"Total unique policies with issues: {len(policy_failure_count)}")
print(f"Total policy mismatch instances: {sum(policy_failure_count.values())}")

# Save detailed analysis
output_file = root / 'benchmark' / 'analysis' / 'policy_mismatches_detailed.json'
with open(output_file, 'w') as f:
    json.dump({
        'total_test_scenarios': len(test_pairs),
        'scenarios_with_policy_mismatches': len(policy_mismatches),
        'failure_count_by_policy': dict(policy_failure_count),
        'scenarios': policy_mismatches[:10],  # First 10 for preview
    }, f, indent=2)

print(f"\nDetailed analysis saved to: {output_file}")
print()
print("Sample mismatches (first 5 scenarios):")
for scenario in policy_mismatches[:5]:
    print(f"\n{scenario['scenario_id']} (Route: {scenario['route']}, Amount: {scenario['amount']}):")
    print(f"  Predicted policies: {scenario['predicted_policies']}")
    print(f"  Gold policies: {scenario['gold_policies']}")
    for m in scenario['mismatches'][:3]:
        print(f"    {m['policy_id']}: pred={m['predicted']}, gold={m['gold']}")

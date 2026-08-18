#!/usr/bin/env python
"""Detailed policy diagnostic with root cause analysis."""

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

# Load policies
policy_registry = json.loads((root / 'policy' / 'registry' / 'policies.json').read_text())
policies_by_id = {p['policy_id']: p for p in policy_registry.get('policies', [])}

pipe = GovernancePipeline()

# Collect test scenarios
test_pairs = []
for inp_path in sorted(inputs_dir.glob('S*.json')):
    sid = inp_path.stem
    inp = json.loads(inp_path.read_text())
    if inp.get('metadata', {}).get('split') == 'test':
        gold_path = gold_dir / f'{sid}.json'
        if gold_path.exists():
            gold = json.loads(gold_path.read_text())
            test_pairs.append((sid, inp, gold))

# Categorize failures
failures_by_type = defaultdict(list)

for sid, inp, gold in test_pairs:
    out = pipe.run(
        inp['input']['request_text'],
        evidence=inp.get('evidence'),
        context=inp.get('context'),
    )
    
    gov = out['governor']
    pred_policies = gov.get('policy_results', [])
    pred_policy_ids = {p['policy_id']: p for p in pred_policies}
    
    gold_applicable = gold.get('ground_truth', {}).get('applicable_policies', [])
    gold_policies = gold.get('ground_truth', {}).get('policy_results', [])
    
    # Build gold status map
    gold_status_map = {}
    if gold_policies:
        gold_status_map = {p['policy_id']: p.get('status', 'UNKNOWN') for p in gold_policies}
    else:
        for pid in gold_applicable:
            gold_status_map[pid] = 'PASS'
    
    # Check for mismatches
    all_pids = set(pred_policy_ids.keys()) | set(gold_status_map.keys())
    
    for pid in all_pids:
        pred = pred_policy_ids.get(pid)
        pred_status = pred.get('status') if pred else 'NOT_EVALUATED'
        gold_status = gold_status_map.get(pid, 'NOT_APPLICABLE')
        
        # Determine if mismatch
        if pred_status != gold_status:
            # Categorize the failure
            category = 'UNKNOWN'
            
            if pred_status == 'NOT_EVALUATED' and gold_status in ['PASS', 'FAIL']:
                category = 'POLICY_SCOPE'  # Policy should be evaluated but isn't
            elif pred_status == 'UNKNOWN' and gold_status in ['PASS', 'FAIL']:
                category = 'CONDITION_EVALUATION'  # Can't evaluate condition
            elif pred_status == 'REVIEW_REQUIRED' and gold_status == 'PASS':
                category = 'EVIDENCE_SEMANTICS'  # Evidence interpretation differs
            elif pred_status == 'FAIL' and gold_status in ['PASS', 'REVIEW_REQUIRED']:
                category = 'THRESHOLD_SEMANTICS'  # Threshold interpretation differs
            elif gold_status == 'NOT_APPLICABLE' and pred_status in ['PASS', 'FAIL', 'REVIEW_REQUIRED']:
                category = 'POLICY_SCOPE'  # Policy shouldn't be evaluated for this route/amount
            
            failures_by_type[category].append({
                'scenario_id': sid,
                'policy_id': pid,
                'policy_name': policies_by_id.get(pid, {}).get('name', 'Unknown'),
                'route': inp['context'].get('procurement_route'),
                'amount': inp['context'].get('amount'),
                'predicted': pred_status,
                'gold': gold_status,
                'explanation': pred.get('explanation', '') if pred else '',
            })

# Summary
print("POLICY FAILURE CATEGORIZATION")
print("=" * 60)
print()

for category in sorted(failures_by_type.keys()):
    failures = failures_by_type[category]
    print(f"\n{category}: {len(failures)} instances")
    
    # Group by policy
    by_policy = defaultdict(int)
    for f in failures:
        by_policy[f['policy_id']] += 1
    
    for pid in sorted(by_policy.keys()):
        count = by_policy[pid]
        policy_name = policies_by_id.get(pid, {}).get('name', 'Unknown')
        print(f"  {pid} ({policy_name}): {count}")

print("\n" + "=" * 60)
print(f"Total unique failure categories: {len(failures_by_type)}")
print(f"Total failure instances: {sum(len(v) for v in failures_by_type.values())}")

# Save detailed results
output = {
    'total_test_scenarios': len(test_pairs),
    'failure_categories': {
        cat: {
            'count': len(failures),
            'by_policy': dict(defaultdict(
                int,
                **{f['policy_id']: sum(1 for f2 in failures if f2['policy_id'] == f['policy_id']) 
                   for f in failures}
            )),
            'sample_failures': [
                {
                    'scenario': f['scenario_id'],
                    'policy': f['policy_id'],
                    'route': f['route'],
                    'amount': f['amount'],
                    'predicted': f['predicted'],
                    'gold': f['gold'],
                }
                for f in failures[:3]
            ]
        }
        for cat, failures in failures_by_type.items()
    }
}

output_file = root / 'benchmark' / 'analysis' / 'policy_diagnosis_categorized.json'
with open(output_file, 'w') as f:
    json.dump(output, f, indent=2)

print(f"\nDetailed analysis saved to: {output_file}")

# Print detailed sample for each category
print("\n" + "=" * 60)
print("SAMPLE FAILURES BY CATEGORY")
print("=" * 60)

for category in sorted(failures_by_type.keys()):
    failures = failures_by_type[category][:3]
    print(f"\n{category}:")
    for f in failures:
        print(f"  {f['scenario_id']} / {f['policy_id']}: {f['predicted']} (expected {f['gold']})")
        print(f"    Route: {f['route']}, Amount: {f['amount']}")

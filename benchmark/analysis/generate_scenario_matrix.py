#!/usr/bin/env python
"""Generate detailed scenario-by-scenario failure matrix."""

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

# Analyze and categorize all scenarios
scenario_analysis = []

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
    
    gold_status_map = {}
    if gold_policies:
        gold_status_map = {p['policy_id']: p.get('status', 'UNKNOWN') for p in gold_policies}
    else:
        for pid in gold_applicable:
            gold_status_map[pid] = 'PASS'
    
    # Find mismatches
    all_pids = set(pred_policy_ids.keys()) | set(gold_status_map.keys())
    mismatches = []
    primary_category = None
    
    for pid in all_pids:
        pred = pred_policy_ids.get(pid)
        pred_status = pred.get('status') if pred else 'NOT_EVALUATED'
        gold_status = gold_status_map.get(pid, 'NOT_APPLICABLE')
        
        if pred_status != gold_status:
            # Categorize
            category = 'UNKNOWN'
            if pred_status == 'NOT_EVALUATED' and gold_status in ['PASS', 'FAIL']:
                category = 'POLICY_SCOPE'
            elif pred_status == 'UNKNOWN' and gold_status in ['PASS', 'FAIL']:
                category = 'CONDITION_EVALUATION'
            elif pred_status == 'REVIEW_REQUIRED' and gold_status == 'PASS':
                category = 'EVIDENCE_SEMANTICS'
            elif pred_status == 'FAIL' and gold_status in ['PASS', 'REVIEW_REQUIRED']:
                category = 'THRESHOLD_SEMANTICS'
            elif gold_status == 'NOT_APPLICABLE' and pred_status in ['PASS', 'FAIL', 'REVIEW_REQUIRED', 'UNKNOWN']:
                category = 'POLICY_SCOPE'
            
            mismatches.append({
                'policy_id': pid,
                'predicted': pred_status,
                'gold': gold_status,
                'category': category,
            })
            
            if not primary_category:
                primary_category = category
    
    if mismatches:
        scenario_analysis.append({
            'scenario_id': sid,
            'route': inp['context'].get('procurement_route'),
            'amount': inp['context'].get('amount'),
            'request_preview': inp['input']['request_text'][:60],
            'mismatch_count': len(mismatches),
            'primary_category': primary_category,
            'mismatches': mismatches,
            'predicted_policies': list(pred_policy_ids.keys()),
            'gold_policies': list(gold_status_map.keys()),
        })

# Generate markdown table
markdown_lines = [
    "## Appendix: Scenario-by-Scenario Failure Matrix",
    "",
    "### Legend",
    "- **Primary Category:** First failure type encountered in scenario",
    "- **Mismatch Count:** Number of policies with status divergence",
    "- **Categories:** CONDITION_EVALUATION | POLICY_SCOPE | THRESHOLD_SEMANTICS | EVIDENCE_SEMANTICS | UNKNOWN",
    "",
    "### Full Scenario Matrix (66 scenarios with failures)",
    "",
    "| Scenario | Route | Amount | Category | Mismatches | Policies | Gold Policies |",
    "|----------|-------|--------|----------|------------|----------|---------------|",
]

# Group by primary category
by_category = defaultdict(list)
for sa in scenario_analysis:
    by_category[sa['primary_category']].append(sa)

for category in sorted(by_category.keys()):
    scenarios = by_category[category]
    for sa in sorted(scenarios, key=lambda x: int(x['scenario_id'][1:])):
        markdown_lines.append(
            f"| {sa['scenario_id']} | {sa['route']} | {sa['amount']:,} | "
            f"**{sa['primary_category']}** | {sa['mismatch_count']} | "
            f"{','.join(sorted(sa['predicted_policies']))} | "
            f"{','.join(sorted(sa['gold_policies']))} |"
        )

markdown_content = "\n".join(markdown_lines)

# Save to file
output_file = root / 'benchmark' / 'analysis' / 'SCENARIO_MATRIX.md'
with open(output_file, 'w') as f:
    f.write(markdown_content)

print(f"Scenario matrix saved to: {output_file}")
print()
print("Scenarios by primary failure category:")
for cat in sorted(by_category.keys()):
    print(f"  {cat}: {len(by_category[cat])} scenarios")

# Also save JSON for reference
json_output = {
    'total_failing_scenarios': len(scenario_analysis),
    'scenarios': scenario_analysis,
    'summary_by_category': {
        cat: {
            'count': len(scenarios),
            'scenario_ids': [s['scenario_id'] for s in scenarios]
        }
        for cat, scenarios in by_category.items()
    }
}

json_file = root / 'benchmark' / 'analysis' / 'scenario_failure_matrix.json'
with open(json_file, 'w') as f:
    json.dump(json_output, f, indent=2)

print(f"JSON matrix saved to: {json_file}")

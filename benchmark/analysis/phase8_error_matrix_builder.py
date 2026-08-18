import json
from pathlib import Path
from collections import defaultdict

root = Path(__file__).resolve().parents[2]
results_dir = root / 'benchmark' / 'results'
gold_dir = root / 'benchmark' / 'gold'
inputs_dir = root / 'benchmark' / 'inputs'

# Load current results
neuro_results_file = results_dir / 'neuro_symbolic_results.json'
neuro_results = json.loads(neuro_results_file.read_text(encoding='utf-8'))

# Group by scenario (there are 2 entries per scenario: one for Neuro-Symbolic, one baseline)
ns_by_sid = {}
for item in neuro_results:
    sid = item['scenario_id']
    if sid not in ns_by_sid:
        ns_by_sid[sid] = item

# Build error matrix
errors = defaultdict(list)
correct = []

for sid in sorted(ns_by_sid.keys()):
    pred = ns_by_sid[sid]
    gold_data = json.loads((gold_dir / f'{sid}.json').read_text(encoding='utf-8'))
    gold = gold_data['ground_truth']
    
    pred_decision = pred.get('predicted_decision')
    gold_decision = gold.get('final_decision')
    pred_route = pred.get('predicted_route')
    gold_route = gold.get('procurement_route')
    pred_policies = {p.get('policy_id'): p.get('status') for p in pred.get('predicted_policy_results', []) if isinstance(p, dict)}
    gold_policies = set(gold.get('applicable_policies', []))
    
    if pred_decision == gold_decision:
        correct.append(sid)
        continue
    
    # Categorize the error
    input_data = json.loads((inputs_dir / f'{sid}.json').read_text(encoding='utf-8'))
    request = input_data['input']['request_text']
    
    error_type = None
    if pred_route != gold_route:
        error_type = 'route_mismatch'
    else:
        # route matches but decision differs
        if pred_decision in {'INSUFFICIENT_EVIDENCE', 'ESCALATE', 'REVIEW_REQUIRED'} and gold_decision == 'PROCEED':
            error_type = 'over_escalation'
        elif pred_decision in {'PROCEED', 'CONDITIONALLY_ALLOWED'} and gold_decision in {'INSUFFICIENT_EVIDENCE', 'ESCALATE'}:
            error_type = 'under_escalation'
        elif pred_decision == 'REJECT' and gold_decision != 'REJECT':
            error_type = 'false_rejection'
        else:
            error_type = 'decision_synthesis'
    
    errors[error_type].append({
        'scenario_id': sid,
        'request': request,
        'pred_decision': pred_decision,
        'gold_decision': gold_decision,
        'pred_route': pred_route,
        'gold_route': gold_route,
        'pred_policies': pred_policies,
        'gold_policies': list(gold_policies),
    })

# Write summary
summary = {
    'correct_count': len(correct),
    'correct_scenarios': correct,
    'error_summary': {k: len(v) for k, v in errors.items()},
    'total_errors': sum(len(v) for v in errors.values()),
    'decision_accuracy': len(correct) / (len(correct) + sum(len(v) for v in errors.values())),
    'error_details': {}
}

for error_type, examples in sorted(errors.items(), key=lambda x: -len(x[1])):
    summary['error_details'][error_type] = examples

out_file = root / 'benchmark' / 'analysis' / 'phase8_error_matrix.json'
out_file.write_text(json.dumps(summary, indent=2), encoding='utf-8')
print('WROTE', out_file)
print('DECISION_ACCURACY', summary['decision_accuracy'])
print('ERROR_SUMMARY', summary['error_summary'])
print('LARGEST_CLUSTER', max(errors.items(), key=lambda x: len(x[1]))[0] if errors else 'none')

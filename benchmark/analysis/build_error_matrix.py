import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
results = json.load(open(ROOT / 'results' / 'neuro_symbolic_results.json'))
forensic = json.load(open(ROOT / 'analysis' / 'forensic_traces.json'))
splits = json.load(open(ROOT / 'splits.json'))
tests = set(splits['splits']['test'])

gold_dir = ROOT / 'gold'

matrix = {}
summary = {'total_test': len(tests), 'incorrect': []}

# map results by scenario (results may contain duplicates; pick last occurrence)
res_map = {}
for r in results:
    res_map[r['scenario_id']] = r

for sid in sorted(tests):
    r = res_map.get(sid)
    gold = json.load(open(gold_dir / f'{sid}.json'))
    gold_route = gold['ground_truth'].get('procurement_route')
    gold_decision = gold['ground_truth'].get('final_decision')
    gold_policy_statuses = gold['ground_truth'].get('policy_statuses', {})

    # find forensic entry
    f = next((x for x in forensic if x['scenario'] == sid), {})
    neural_route = None
    if f and 'neural' in f and f['neural'] and 'procurement_route' in f['neural'].get('extraction',{}):
        neural_route = f['neural']['extraction'].get('procurement_route')

    pred_route = r.get('predicted_route') if r else None
    pred_decision = r.get('predicted_decision') if r else None
    pred_policies = {p['policy_id']: p for p in (r.get('predicted_policy_results') or [])}

    entry = {
        'scenario': sid,
        'gold_route': gold_route,
        'pred_route': pred_route,
        'neural_route': neural_route,
        'gold_decision': gold_decision,
        'pred_decision': pred_decision,
        'gold_policy_statuses': gold_policy_statuses,
        'pred_policy_statuses': {k: v.get('status') for k, v in pred_policies.items()},
        'pred_policy_details': pred_policies,
    }

    # determine first divergence
    first_div = None
    if pred_route != gold_route:
        # if neural route differs and matches pred_route, extraction issue
        if neural_route and neural_route != gold_route and neural_route == pred_route:
            first_div = 'extraction'
        else:
            first_div = 'route_selection'
    else:
        # check policy mismatches
        for pid, gold_status in gold_policy_statuses.items():
            pred = pred_policies.get(pid)
            if not pred:
                first_div = 'policy_evaluation'
                break
            if pred.get('status') != gold_status:
                first_div = 'policy_evaluation'
                break
    if first_div is None and pred_decision != gold_decision:
        first_div = 'decision_mapping'

    entry['first_divergence'] = first_div or 'none'
    matrix[sid] = entry
    if entry['first_divergence'] != 'none':
        summary['incorrect'].append(sid)

open(ROOT / 'analysis' / 'error_matrix.json','w').write(json.dumps({'matrix': matrix, 'summary': summary}, indent=2))
print('Wrote analysis/error_matrix.json')

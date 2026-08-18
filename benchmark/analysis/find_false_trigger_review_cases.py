import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
results = json.load(open(ROOT / 'results' / 'neuro_symbolic_results.json'))
splits = json.load(open(ROOT / 'splits.json'))
tests = splits['splits']['test']

by_policy = {}
details = []
for entry in results:
    sid = entry.get('scenario_id')
    if sid not in tests:
        continue
    preds = entry.get('predicted_policy_results', [])
    gold = json.load(open(ROOT / 'gold' / f'{sid}.json'))
    gold_statuses = gold.get('ground_truth', {}).get('policy_statuses', {})
    for p in preds:
        pid = p['policy_id']
        if p.get('trigger_result') == 'FALSE' and p.get('status') == 'REVIEW_REQUIRED' and gold_statuses.get(pid) == 'PASS':
            by_policy.setdefault(pid, []).append(sid)
            details.append({'scenario': sid, 'policy': pid, 'pred': p, 'gold': gold_statuses.get(pid)})

out = {'by_policy': by_policy, 'cases': details}
open(ROOT / 'analysis' / 'false_trigger_review_cases.json','w').write(json.dumps(out, indent=2))
print('Wrote analysis/false_trigger_review_cases.json')
